# Stage-2 Deep Dive: BPE Pre-Tokenizer / Byte-Encoding Speedup (`#33164` + Merged `#32859`) & Fail-Closed KLD Chunking (`#32257` vs `#28169`)

**Date:** 2026-11-29 · **Intake IDs Covered:** `intake-3059`, `intake-3060`, `intake-3065` (+ upstream merge status update on existing **`intake-2829`** `#32859`)  
**Champion Baseline Inspected:** `C23` = `/mnt/raid0/llm/llama.cpp-experimental @ 5b1b1b733334e7ec703672b38d0ee085cd6f21b0`  
**Hardware & Governance Grounding:** AMD EPYC 9655 (96C/192T Zen 5, DDR5-5600 `485.9–539.3 GB/s` post-2026-11-29) + AMD Instinct MI210 (`gfx90a`, 64 GB HBM2e, ROCm 6.2) · `MEASUREMENT.md` Annex V (`P-KLD-1`, ratified `2026-11-22`) & `measurement-sufficiency.md`.

---

## Executive Synthesis & Stage-3 Action Posture

| Intake ID | Source | Upstream State | `C23` (`5b1b1b733`) Status | EPYC 9655 + MI210 Operational Impact | Recommended Stage-3 Posture |
|---|---|---|---|---|---|
| **`intake-3059`** | [`ggml-org/llama.cpp#33164`](https://github.com/ggml-org/llama.cpp/pull/33164) | **MERGED** (`2026-11-28`, `a43d06ef9`, `CISC` + `ngxson` approved) | Absent (`src/unicode.cpp` applies with offsets; 1-line edit in `src/unicode.h`; `tests/test-unicode.cpp` absent) | **CONFIRMED `qwen35` HIT:** all 5 live served Qwen3.6/3.8 GGUFs use `tokenizer.ggml.pre == qwen35` (`byte_encode = true`, identical hot path to `qwen2`); composes multiplicatively with merged `#32859` (`~58–60%+` combined tokenization speedup) | **`worth_investigating`**: re-anchor & run `TOK-BPE-TIME-1` on `C23`; bundle `#32859 + #33164` (`~100` lines) into C24 |
| **`intake-2829`** *(existing — status update)* | [`ggml-org/llama.cpp#32859`](https://github.com/ggml-org/llama.cpp/pull/32859) | **NOW MERGED** (`2026-11-24`, `2a487782f`; was OPEN on `2026-11-23`) | Absent (`src/llama-vocab.cpp:274,657,1833` still unpatched) | Satisfies `TOK-BPE-TIME-1`'s human-review prerequisite and provides the upstream baseline on top of which `#33164` was benchmarked | Update existing `intake-2829` notes to record upstream merge `2a487782f` & bundle with `#33164` |
| **`intake-3060`** | [`ggml-org/llama.cpp#32257`](https://github.com/ggml-org/llama.cpp/pull/32257) | **MERGED** (`2026-11-28`, `918fe468d`, `CISC` + `pwilkin` approved) | Applies byte-cleanly at `perplexity.cpp:1719` (`rc = 0`) | Cuts dev/search KLD wall time linearly (`N/M`) reusing one base logits file — **but silently clamps `--chunks > file_n_chunk` and exits `0`** | **`adopt_component`**: do NOT cherry-pick raw silent clamp; combine with `#28169` + `bool kl_divergence()` in C24 |
| **`intake-3065`** | [`ggml-org/llama.cpp#28169`](https://github.com/ggml-org/llama.cpp/pull/28169) | **OPEN** (`bca2dd812`, approved by `ggerganov` `2026-10-12`, blocked on 2nd review) | Context matches `perplexity.cpp:1738-1756` (+16 offset; **compile-collides** with `#32257` on `const int n_chunk`) | Superior fail-closed `params.n_chunks > n_chunk_file` design — **but still exits `0` via `static void kl_divergence()`** and leaves `n_ctx`/`n_vocab` fail-open bugs unfixed | **`adopt_patterns`**: fold fail-closed check + `bool kl_divergence()` + `n_ctx`/`n_vocab` `return false` + wrapper hardening in `gates.py` |

---

## 1. BPE Pre-Tokenizer & Byte-Encoding Speedup (`intake-3059` + Merged `intake-2829`)

### 1.1 Primary-Source Verification of `#33164` (`intake-3059`)

- **Metadata:** Merged `2026-11-28T21:28:56Z` (`a43d06ef90598b075210208f4f21a2a6f00e05d4`, 3 commits, `+59/-50` across `src/unicode.cpp`, `src/unicode.h`, `tests/test-unicode.cpp`; author `IsNot-10`, same author as `#32859` / `intake-2829`; approved by `CISC` and `ngxson`; 16 CI checks passed).
- **Five actual merged optimizations (steering understated by missing two post-review commits):**
  1. Drops the redundant `unicode_cpts_from_utf8` → `unicode_cpt_to_utf8` round-trip in `unicode_byte_encoding_process()` (sound because `#11729` `2d219b389`, already in `C23`, replaces invalid bytes with `U+FFFD` in `unicode_cpts_from_utf8()` so `unicode_regex_split()` words are strictly valid UTF-8).
  2. Pre-reserves `bpe_encoded_words.reserve(bpe_words.size())`, uses `emplace_back()`, and reserves `encoded_token.reserve(word.size() * 2)` (exact upper bound since max GPT-2 byte-mapped codepoint is `256 + 67 = 323 < 0x800`).
  3. Replaces per-codepoint temporary `std::string` in `unicode_regex_split()` with a shared append-in-place overload `static void unicode_cpt_to_utf8(uint32_t cpt, std::string & out)` (PR description prose still outdatedly says "Inline", flagged by `ngxson`).
  4. Changes `unicode_byte_to_utf8(uint8_t)` return type from `std::string` to `const std::string &`.
  5. **Post-benchmark commit `002cf7a`:** replaces `std::unordered_map<uint8_t, std::string>` with **`static const std::array<std::string, 256>`** (`O(1)` direct array index, eliminating per-byte hashing!).
- **Benchmarks & Caveats (`~180 KB` text, 3 interleaved rounds, median; `test-tokenizer-0` 15/15 pass):**
  - `llama-bpe`: `9.98 → 5.99 ms` (**`-40%`**) · `qwen2`: `20.00 → 16.39 ms` (**`-18%`**) · `command-r`: `23.16 → 19.87 ms` (**`-14%`**) · `gemma-4`: `19.42 → 18.65 ms` (`-4%`) · `deepseek-llm`: `79.26 → 75.02 ms` (`-5%`).
  - **Caveats:** (a) CPU model, compiler flags, and corpus text are **not stated**; (b) the PR description was never edited after commit `002cf7a` landed `std::array<std::string, 256>`, so merged `a43d06e` should beat the reported table on byte-encoded vocabs; (c) why vocabs diverged — `gemma-4` sets `byte_encode = false` (`llama-vocab.cpp:526`, skipping `unicode_byte_encoding_process` entirely), while `deepseek-llm` lacks a custom C++ splitter and spends ~90% of its 79 ms inside slow `std::regex_iterator` (`unicode_regex_split_stl`).

### 1.2 Direct On-Disk GGUF Proof (`qwen35`) & Multiplicative Composition with Merged `intake-2829` (`#32859`)

1. **Resolves `intake-2829`'s uncited `qwen35` caveat via binary GGUF header scan on host (`/mnt/raid0/llm/models/`):**
   - `Qwen3.8-27B-Q8_0.gguf`, `Qwen3.8-27B-DFlash2-Q8_0.gguf`, `Qwen3.6-35B-A3B-MTP-Q8_0.gguf`, `Qwen3.8-Flash-Next-UD-IQ4_XS-00001-of-00003.gguf`, and `mtp-Qwen3.8-Flash-Next-shared-Q8_0.gguf` **ALL carry `tokenizer.ggml.pre == "qwen35"`**.
   - Direct inspection of `C23` (`src/llama-vocab.cpp:373-388,552,605`; `src/unicode.cpp:630-750,1061-1064,1376-1406`) proves `LLAMA_VOCAB_PRE_TYPE_QWEN35` inherits **`byte_encode = true`**, runs an `O(n)` hand-written C++ splitter nearly identical to `qwen2` (differing only in `flags.is_accent_mark` for `\p{M}`), and shares **100% of the optimized `unicode_regex_split` → `unicode_byte_encoding_process` → `unicode_byte_to_utf8` → `llm_tokenizer_bpe_session::tokenize` hot path** with `qwen2`!
2. **Upstream status update on existing `intake-2829` (`ggml-org/llama.cpp#32859`):**
   - When `intake-2829` was ingested on `2026-11-23`, PR `#32859` was OPEN with automated GLM-5.3 review only.
   - **`#32859` MERGED upstream on `2026-11-24` as commit `2a487782f`**, satisfying `TOK-BPE-TIME-1`'s human-review prerequisite and forming the exact `master` baseline on top of which `#33164` was measured!
   - Both `#32859` (Phase 2: BPE merge loop `string_view` + length-based staleness check, `-49%` on `qwen2`) and `#33164` (Phase 1: pre-tokenizer + `std::array<std::string, 256>` byte encoding, `-18%+` on `qwen2`) are absent from `C23 5b1b1b733` and compose orthogonally for an estimated **`~1 - (1 - 0.49)(1 - 0.18) ≈ 58%` (`~2.4×`, likely `> 60%` post-`std::array`) reduction** on served `qwen35` tokenization.
3. **Porting to `C24` + remaining headroom:**
   - `#33164` applies cleanly to `C23 src/unicode.cpp` (line offsets `-14..-452`), needs a 1-line hand-edit in `src/unicode.h` (`std::string` → `const std::string &`; all C23 callers at `llama-vocab.cpp:3857` and `unicode.cpp:207` are strictly read-only), and moves its unit test out of absent `tests/test-unicode.cpp` into `test-tokenizer-0` (alongside already-registered `test-tokenizer-0-qwen2` and `test-tokenizer-0-qwen35`).
   - *Remaining headroom (if `TOK-BPE-TIME-1` shows `>= 2%` cached-turn TTFT share):* `unicode_regex_split_custom_qwen35()` still calls `unicode_cpts_from_utf8(text)` a **second time** inside the custom splitter; passing `cpts` by reference or slicing UTF-8 byte offsets via `std::string_view` would remove that duplicate full-prompt decode.

---

## 2. Fail-Closed KLD Chunking (`intake-3060` `#32257` vs `intake-3065` `#28169`)

### 2.1 Side-by-Side Technical Comparison Against `C23` (`5b1b1b733`) & `P-KLD-1 §V7`

- **`intake-3060` (`#32257`, `EAddario`, MERGED `2026-11-28` `918fe468d`, `+4/-0` in `tools/perplexity/perplexity.cpp`, fixes `#32264`):** Inserts `if (params.n_chunks >= 0) { n_chunk = std::min(n_chunk, params.n_chunks); }` right after reading all `size_t(n_ctx) * n_chunk_file` tokens (`C23` exact line 1719, `git apply --check` rc = 0). Preserves binary `_logits_` file stream alignment and sizes `kld_values`/`p_diff_values`/ETA/EAR consistently — **but silently clamps `params.n_chunks > n_chunk_file` and exits `0`!**
- **`intake-3065` (`#28169`, `masel`, OPEN `bca2dd812`, `+11/-3`, approved by `ggerganov` `2026-10-12`, blocked on 2nd approval):** Renames header count to `n_chunk_file`, rejects `params.n_chunks > n_chunk_file` with `LOG_ERR` + `return;`, sets `const int n_chunk`, and reads all `size_t(n_ctx) * n_chunk_file` tokens. *(Subtle merge hazard: GitHub reports `mergeable: true` because the two diffs touch different lines, yet merging `#28169` onto `#32257` fails to compile because `#28169` declares `const int n_chunk` while `#32257` assigns to `n_chunk`!)*

| Edge Case / Invariant | `C23` (`5b1b1b733`) | `#32257` (`918fe46`, merged) | `#28169` (`bca2dd8`, open) | `P-KLD-1 §V7` Requirement |
|---|---|---|---|---|
| `0 < --chunks < n_chunk_file` | **BUG:** ignores flag, computes all | Prefix `0..N-1`, stream aligned | Prefix `0..N-1`, stream aligned | Valid for **futility-only** dev/search screens (prefix truncates cluster coverage §V3) |
| **`--chunks > n_chunk_file`** | Ignores flag, computes `n_chunk_file` | **SILENT CLAMP** via `std::min`, exits `0`! | `LOG_ERR` + early `return`, **STILL EXITS `0`!** | **MUST exit non-zero and write NO metrics** |
| **`--chunks == 0`** or **`< -1`** | Ignored | `0` → `kld.count < 100` returns, **exits `0`**; `< -1` treated as all | Same: **exits `0`** silently | Refuse invalid request (non-zero exit) |
| **`n_ctx > llama_n_ctx(ctx)` (`L1735`)** | `LOG_ERR`, **NO `return`!** Continues decode! | Unchanged (**fail-open bug!**) | Unchanged (**fail-open bug!**) | Refuse context mismatch (non-zero exit) |
| **`n_vocab != llama_vocab_n_tokens` (`L1748`)** | `LOG_ERR`, **NO `return`!** Reads wrong vocab stride! | Unchanged (**fail-open bug!**) | Unchanged (**fail-open bug!**) | **Explicit §V7 refusal** (non-zero exit) |
| **Any `return;` in `kl_divergence()`** | `void` fn → `llama_perplexity()` returns **`0`**! | Unchanged (exits **`0`**!) | Unchanged (exits **`0`**!) | Every I/O, decode, or count failure must exit non-zero |

### 2.2 Local Governance Corrections & Live Wrapper Audit (`gates.py:3800-3923`)

1. **Governance correction against steering note:**
   - **`GATE-PPL-LNRATIO-ARTIFACT` was CLOSED `2026-11-24`** (`handoffs/archived/2026-11-pre-reset/kernel-champion-and-promotion.md:274` — the `~0.0011` offset was refuted by A/A `ln 0.000000`; live C11+ gates use `KLD <= 0.003 + |dPPL| <= 0.5%`).
   - Under **`MEASUREMENT.md` Annex V (`P-KLD-1`, ratified `2026-11-22`)**, `llama-perplexity --kl-divergence` is formally classified as a **lossy truncated instrument** (`instrument=llama-perplexity-u16w16`, 16-nat `uint16` window, `2.44e-4` nat step), its printed `±` is an inadmissible per-token SE, and universal thresholds like `KLD < 1e-3` cannot gate formal claims (§V6). Subset chunking (`N < M`) linearly speeds up **futility-only development screens** (`POST1129-IQK-FA-BUILD`, `KVQ-ROT-KLD-1`, `P-AK-SEARCH-1-A5`) reusing one base logits file, while widening SE by `√(M/N)` and truncating prefix source-document clusters (§V3). Signed `P-KLD-1` claims still require full-corpus runs + cluster bootstrap (`B >= 1000`, `>= 20` clusters).
2. **Live local wrapper audit (`epyc-inference-research/scripts/kernel_rnd/autokernel/loop/gates.py:3800-3923`):**
   - `graph_kld_run()` (`L3840-3852`) runs `subprocess.run(...)` for `mode="base"` and `mode="kld"`, **never inspects `p.returncode`**, and unconditionally reuses `Path(base_logits)` if it exists on disk (even if created with fewer chunks, mismatched `n_ctx`, or truncated!).
   - `parse_graph_kld()` (`L3815-3827`) never parses `kl_divergence: computing over %d chunks, n_ctx=%d`, never checks `observed_chunks == requested_chunks`, never rejects `LOG_ERR` or `EAR Pinsker check: FAIL`, and never guards against `NaN`/`Inf` or negative `Minimum KLD`.
3. **Combined C24 Recommendation (do NOT cherry-pick `#32257` or `#28169` in isolation):**
   - **C24 `tools/perplexity/perplexity.cpp` commit** (citing `#32257` `918fe46` + `#28169` `bca2dd8` provenance): change `static void kl_divergence(...)` → **`static bool kl_divergence(...)`** (`llama_perplexity()` returns `1` on `false`); add missing `return false;` on `n_ctx > llama_n_ctx(ctx)` and `n_vocab != llama_vocab_n_tokens(vocab)`; reject `n_chunk_file <= 0`, `params.n_chunks == 0 || params.n_chunks < -1`, and `params.n_chunks > n_chunk_file` before token read; fail closed on `kld.count < 100` (and optionally NaN/Inf/negative `KL_t`); ship a synthetic `_logits_` fixture unit test covering `--chunks ∈ {-1, 0, 2, 5, 6}` and `n_vocab` mismatch (per V6R-4b).
   - **Defense-in-depth wrapper hardening (`gates.py` + `P-KLD-1` runners):** enforce `p.returncode == 0`, verify the 20-byte `_logits_` binary header + SHA-256 before reusing `base_logits`, assert `observed_chunks == requested_chunks` and `observed_n_ctx == expected_ctx` from stdout/stderr, and refuse on any `LOG_ERR` / `EAR Pinsker check: FAIL` / `NaN`/`Inf` / negative KLD.

---

## 3. Derived-Actionables & Declined Sources Ledger

| Action ID | Source(s) | Proposed Owner Handoff | Concrete Action / Probe or Decline |
|---|---|---|---|
| `ACT-B2-10` | `intake-3059`, `intake-2829` | `cpu-decode-roofline-program.md` / `kernel-champion-and-promotion.md` | Update `intake-2829` notes (`#32859` merged `2026-11-24` `2a487782f`); re-anchor `TOK-BPE-TIME-1` from `C19` to `C23 5b1b1b733` (confirming `qwen35` across all 5 served GGUFs); time a 100k-token orchestrator prompt and bundle `#32859 + #33164` (`~100` lines + `test-tokenizer-0-qwen2/qwen35` + 20-prompt token-ID identity check) into C24. |
| `ACT-B2-11` | `intake-3060`, `intake-3065` | `benchmark-suites.md` / `kernel-champion-and-promotion.md` | Fold combined fail-closed `--chunks` + `static bool kl_divergence()` + `n_ctx`/`n_vocab` `return false` + synthetic `_logits_` unit test into C24 `tools/perplexity/perplexity.cpp` for futility-only dev/search KLD screens. |
| `ACT-B2-12` | `intake-3060`, `intake-3065` | `autokernel-loop.md` / `benchmark-suites.md` | Harden `gates.py:3815-3892` (`graph_kld_run` / `parse_graph_kld`) to enforce `returncode == 0`, 20-byte `_logits_` header + SHA-256 verification, `observed_chunks == requested_chunks`, and `P-KLD-1 §V7` error/EAR/NaN refusals. |
| `DEC-B2-5` | `intake-3059`, `intake-3060` | *(declined surfaced)* | Declined surfaced sources: `llama.cpp#11729` (merged `2025-02-07` `2d219b389`, `U+FFFD` invariant already verified in `C23`), `llama.cpp#32264` (closed issue fixed by `#32257`), `llama.cpp#33290` (sibling open NVFP4 PR by `IsNot-10`, unrelated to tokenization). |
