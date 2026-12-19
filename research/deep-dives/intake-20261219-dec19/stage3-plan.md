# Stage-3 Synthesis & Action Plan — Dec 19, 2026 (`intake-20261219-dec19`)

**format_version:** `2`
**Run ID:** `intake-20261219-dec19` | **Target KB IDs (Stage 4):** `intake-4300`..`intake-4342` (plus mandatory full re-read update to `intake-4221`)
**Canonical Views Grounded Against:** `epyc-root-main@19afcc160` (`4,295` KB rows, max `intake-4299`), `epyc-orchestrator-main@f7d2063f` (Wave BR live; Wave BQ reverted at `a9db1cb0`), `epyc-inference-research-main@95be5289e`, `llama.cpp@b50185a54`
**Staging Dir:** `/mnt/raid0/llm/tmp/dive-20261219/` (ZERO repo mutations performed prior to approval)

> [!IMPORTANT]
> **Verification Receipts (`stage2-quality/v1.1`):**
> - **Full-Run Quality Audit (`audit_stage2_quality.py --verify-capabilities --prior-index`):** **`PASS exit=0`**, `report_sha256=f15c2b2ad5589ca0`, **`0` findings, `0` warnings** across all **`43` entries** (`17` Wave-0 `d01..d17` + `17` Wave-1 `e01..e17` + `9` Wave-2 `e18..e26`, clean saturation at Wave 2 with `0/63` Wave-3 expands), all **`15/15` frontier workers** (`gpt-6.1-sol` + `claude/opus --max-turns 70`), and `stack_capabilities.snapshot.yaml` persisted.
> - **Automated Claim-Grouped SC76 Audit (`run_sc76_audit.py`):** **`314` anchored claim groups audited** (`9` quarantined inline claims in `d16`/`d17` cleanly skipped as `stage1-unverified`); **`0` `not_entailed`**, `0` `missing`, `0` `duplicates`, `0` `rc_fail` after applying `45` verbatim-verified claim/table-header overrides stored in `sc76_overrides.json` for Stage-4 filing (fixing real worker drift including `v44B` → `v49B` on `d15#6`, baseline `b788075` vs PR-arm on `e23#6`, and missing table headers).
> - **External Content Quarantine:** `[INLINE-1]` (`d16`) and `[INLINE-2]` (`d17`) remain strictly `stage1-unverified`; zero unverified thread numbers are promoted as local evidence.

---

## 1. Executive Highlights & Key Wave-1/Wave-2 Discoveries

1. **Wave-1 Caught Two Mandatory Upstream Bugfixes to `llama.cpp` `b13495` (`#35021`):** Expanding `#35021` surfaced upstream follow-up PRs **`#35193`** (`vocab : initialize regex match outputs` — required for GCC 14+ `-Werror` builds) and **`#35163`** (`vocab : fix Unicode case splitting for GPT4O and TEKKEN` — required if TEKKEN/GPT4O models such as Mistral 5 are served; leaves Qwen4 `QWEN35` byte-identical). Bundling all three (`#35021 + #35193 + #35163`) on our next `v14` rebase prevents shipping a broken build/tokenizer.
2. **Wave-1 Exposed Galactic Constants in `thinmatmul` (`e01` `main.tex`):** Public `main.tex` proves an asymptotic `O(N^2)` construction with `C_delta = exp(O(delta^{-3/2} log(1/delta)))` and narrow-panel square side `s = 2^{8192t}` (`>= 2^{131072}`), while Pathway's claimed 23% BF16 / 37% FP8 GPU kernels are closed-source and patent-filed. **Declined** for MI210/Zen 5 prototyping (saved wasted kernel hours).
3. **Wave-2 Exhaustive Code Audit of `cortex_lab/gguf_xray.py` (`e22`) & CORTEX Paper III (`d15`/`e14`):** `w2c` audited the full `44.7 KB` Python source and reproduced concrete **MXFP4 parity failures**, **unvalidated HTTP Range fetches**, **parser bounds bugs**, and **non-identifiable surgery/distortion labels**. Combined with Paper III's unreplicated single-author synthetic algebra, we recommend **`0 G4-h` (DECLINE)** on the `1–3 G4-h` Colab organ-graft pilot and **`HOLD`** on adopting `gguf_xray.py` as a dependency (retaining only the hardened remote HTTP-Range GGUF header inspection pattern as an optional tiny `gguf-py` utility).
4. **Wave-2 Code Audit of `Strata` (`e20`/`e25`/`e26`) Gives an Exact Comparator for `C24-MOE-CACHE`:** Extracted exact `nc_live_cache.hpp` eviction rules (`warm = prompt_freq + 2*decode_heat`, 128-row heat halving, miss admission `heat >= 2`, event-fenced 1-spare-slot `3.1875 MiB/layer` async publication, inline staged-slab prefill warming `>=128 rows`, max `64` swaps/layer/chunk) — and verified that Strata's own `nc_unit_test.cpp` lacks KLD and Base==MTP assertions, so our local replay/gate will enforce them.
5. **Wave-2 Verified Two Directly Transferable Hardware Primitives:**
   - **`Mistral5-NemoChonk-Preview` PR `#16` (`e23`):** Portable **bitwise E4M3FN decode/saturating-encode** + BF16 MQA / FP32 accumulation transfers mathematically to **`gfx90a`** (which also lacks native FP8); `w2c` also caught that `Inf` is missing from PR `#16`'s 9,222-input in-tree test list.
   - **`03-lop3-net/layers.py` (`e21`):** NumPy verification confirmed `export_imm8()` truth-table bit orientation transfers **1-to-1 verbatim** to **Zen 5 AVX-512 `vpternlogd`** (`wire_a->dest, wire_b->src2, wire_c->src3`, SWAR `32 uint32 = 2 zmm`, L1D-resident within `32 KiB` L1I), while catching two latent bugs in `layers.py`. (`gfx90a` lacks `gfx950` `bitop3` -> CPU-only transfer.)
6. **Formal Governance Confirmation on JEPA (`d13`/`d14` `why-jepa-can-fail`):** Machine-checked Lean 4 counterexamples (153 modules) formally prove JEPA/LeJEPA/SIGReg/LeWM/SADL objectives can discard predictable task variables at every optimum — directly reinforcing yesterday's closed `MEMRL-SADL-SIGREG-GEOMETRY-DIAG-1` (`STOP_NO_DOWNSTREAM_REGRET`) and keeping Colab `P1-P3` at `0 G4-h`.

---

## 2. Hardware-Lens Extraction Matrix (`MI210 gfx90a` vs. `EPYC 9655 Zen 5`)

| Source / Cluster | Core Performance Principle | MI210 (`gfx90a`, CDNA2, wave64, 64 KB LDS, no FP8/FP4) | EPYC 9655 (`Zen 5`, AVX-512, 32 KiB L1I, NPS4) | Stage-3 Verdict |
|---|---|---|---|---|
| `thinmatmul` (`d01`, `e01`) | Algebraic `O(N^2)` bilinear panel sharing + additive transforms | **Non-transfer (public):** galactic `s = 2^{8192t}` constant; commercial GPU kernels closed/patented | **Non-transfer (public):** same galactic constant; no finite-size crossover in `main.tex` | **M1 / Decline prototype** |
| `Strata` (`d02`, `d03`, `e02`, `e20`, `e25`, `e26`) | Integer-heat live VRAM expert cache (`heat>=2`, 128-row halving), 1-spare-slot event-fenced async admission, inline staged-slab prefill warming (`>=128` rows), Q6 dense / MXFP4 experts | **Transferable policy & async design:** equal-memory MI210 (`64 GB`) + EPYC RAM replay comparator against `ClassLRU`/`C24-MOE-CACHE`; MXFP4 decode needs `gfx90a` BF16/FP16 software unpack check | **Transferable cold-expert path:** CPU miss execution + staged prefill slab policy directly testable in offline trace replay first | **P1** (`[non-inference]` replay first) |
| `NemoChonk` `#735`/`#744`/PR `#15`/PR `#16` (`d04`, `e03`, `e04`, `e15`–`e17`, `e23`, `e24`) | Bitwise E4M3FN decode/encode + BF16 MQA; fused FP32-register Householder GDP decode; isolated `RoutedMoEOverlap` scratch; skinny GEMMs; local greedy argmax | **Transferable primitives:** bitwise E4M3FN (`e23`) directly bridges `gfx90a`'s lack of native FP8; isolated overlap scratch + skinny GEMMs + in-register recurrent state apply on `v14`; local argmax already `covered`; SM120 CuTeDSL/NVFP4/Humming non-transfer | **Partial:** CPU FP32 reference oracle for bitwise E4M3FN parity (incl. missing `Inf` test case) & pinned Nano config/contract | **P2** + **M2** |
| `02-pte-tuning` (`d05`, `e05`) | Linux `MAP_SHARED` `4 KiB` page-pair permutations over immutable physical weights | **Non-transfer:** GPU VMM granularity (`2 MiB`) is 512× coarser than `4 KiB` | **BF16-only:** quantized GGUF (`Q4_K_M`/`IQ4_XS`/`MXFP4`) and repack break `4 KiB` row alignment | **M3 / Decline quantized prod** |
| `03-lop3-net` (`d06`, `e06`, `e21`) | Trained 3-input Boolean LUTs compiled to immediate ternary instructions | **Non-transfer:** `gfx90a` lacks `gfx950` `bitop3` LUT ISA instruction | **1-to-1 Transfer:** `export_imm8()` maps verbatim to AVX-512 `vpternlogd` (`a->dest, b->src2, c->src3`), SWAR `32 uint32 = 2 zmm`, L1D-resident within `32 KiB` L1I | **P3** (`[non-inference]` micro-router proto) |
| `llama.cpp` `b13495` (`d08`, `e07`, `e18`, `e19`) | Dedicated pre-tokenizer regex engine (`#35021`) + init fix (`#35193`) + Unicode case split (`#35163`) | N/A (host CPU tokenization) | **Direct Transfer:** eliminates `std::regex` stack/perf cliffs; bundle all 3 PRs cleanly on `v14` rebase (`b50185a54` has 4 context conflicts) | **P4** |
| `llama.cpp` `b13499` (`d09`, `e08`) | Apply attention output gate directly to strided 3D view, drop `CONT` (`#35118`) | **Verify on `gfx90a`:** removes 10 copy kernels on Qwen4 `pp512`, but MUST confirm it does not displace local `CONT`-based HIP gate/FA fusion or CDNA2 prequantization | **Monitor:** CPU strided sigmoid/mul fallback | **Fold → `HIP-GATED-RMSNORM-SIGMOID-VIEW-1`** |
| `DuckIR`/`PDX`/`SuperKMeans`/`2608.14648` (`d11`, `d12`, `e10`–`e13`) | Per-row-group PDX-IVF, `VPDPBUSD` u8 vertical blocks, `SQ8`/`RabitQ+SQ4` clustering | **Low priority:** wave64 covers 64-dim PDX block in 1 access, but no GPU index-build consumer | **Transferable when needed:** AVX-512 VNNI `VPDPBUSD` + `PSHUFB` FastScan; unnecessary at current MemRL scale (`8,187` rows, `<1` row group) | **M4** (scale trigger) |

---

## 3. Complete Operator Steering Reconciliation (All 17 Wave-0 Entries / 13 Steering Topics)

| # | Wave-0 (+ Expansions) | Operator Steering Question | Verified Stage-2/2b Finding & Disposition |
|---|---|---|---|
| 1 | `d01` (+`e01`) `thinmatmul` | Check skinny-GEMM bilinear decomposition on `gfx90a` BF16/FP16 & Zen 5 AVX-512 | Public `main.tex` uses galactic `s = 2^{8192t}` constant (`C_delta = exp(O(delta^{-3/2} log(1/delta)))`); commercial GPU kernels are closed/patented. → **M1 + Decline prototype** |
| 2 | `d02`, `d03` (+`e02`, `e20`, `e25`, `e26`) `Strata` | Blueprint for single-MI210 (`64 GB`) + EPYC RAM MoE caching, prefill warming, Q6/4-bit KLD gate | Exact `nc_live_cache.hpp` integer-heat & 1-spare-slot async protocol extracted; `nc_unit_test.cpp` lacks KLD/Base==MTP assertions. → **P1** (offline `ClassLRU` replay comparator + strict KLD gate) |
| 3 | `d04` (+`e03`, `e04`, `e15`–`e17`, `e23`, `e24`) `local-ai-registry#735` / `NemoChonk` | Extract MTP local argmax, fused Householder GDP, skinny GEMMs, `RoutedMoEOverlap` for `gfx90a`/Zen 5 | Local argmax already `covered`; PR `#16` bitwise E4M3FN + BF16 MQA & `e03` isolated overlap scratch / skinny GEMMs / in-register FP32 recurrent state transfer cleanly. → **P2 + M2** |
| 4 | `d05` (+`e05`) `02-pte-tuning` | Check Linux 4 KiB page-pair swap adapters on EPYC CPU | Works only on immutable BF16 `MAP_SHARED` weights; quantized GGUF/repack breaks 4 KiB row alignment and GPU VMM is 2 MiB. → **M3 + Decline quantized prod** |
| 5 | `d06` (+`e06`, `e21`) `03-lop3-net` | Check SM86 `LOP3.LUT` transfer to Zen 5 `vpternlogd` / `32 KiB` L1I & `gfx90a` `32 KiB` L1I | `export_imm8()` transfers 1-to-1 verbatim to Zen 5 AVX-512 `vpternlogd` (2 latent bugs caught in `layers.py`); `gfx90a` lacks `bitop3`. → **P3** (offline AVX-512 micro-classifier proto) |
| 6 | `d07` `brainfuck-inside` (`intake-4221`) | Mandatory full re-read (`stage2-quality/v1`) | Full `31.2 KB` README read, `+3` anchored claims; `K1` knowledge-only confirmed (retain benign emulator validation discipline only). → **K1** |
| 7 | `d08` (+`e07`, `e18`, `e19`) `llama.cpp` `b13495` (`#35021`) | Pre-tokenizer regex engine uplift | Wave-1/2 discovered mandatory follow-ups `#35193` (GCC 14 `-Werror` init fix) & `#35163` (TEKKEN/GPT4O Unicode case split; Qwen4 unaffected). Not in `b50185a54`. → **P4** |
| 8 | `d09` (+`e08`) `llama.cpp` `b13499` (`#35118`) | Strided attention output gate (`qwen4exp.cpp`) | Directly overlaps open `HIP-GATED-RMSNORM-SIGMOID-VIEW-1` (`autokernel-loop.md:570`); must guard against displacing local HIP fusion / CDNA2 prequant. → **Fold into `HIP-GATED-RMSNORM-SIGMOID-VIEW-1`** |
| 9 | `d10` (+`e09`) `FibonaAI/repl-mode` | Persistent REPL + `'pure'` tool-removal ablation | Our orchestrator already has persistent Python REPL + CM-5 handles + Landlock isolation; only new datum is `'pure'` stdlib-only arm (`-6.6%` to `-19.2%` cost, mixed score). Never adopt unsandboxed OpenCode model. → **P5 + Decline unsandboxed model** |
| 10 | `d11`, `d12` (+`e10`–`e13`) `DuckIR` / `PDX` / `SuperKMeans` / `2608.14648` | Local per-row-group vector index / quantized clustering for MemRL / `CorpusStore` | MemRL has `8,187` routing rows (`<1` row group; `IndexFlatIP` exact scan dominates). Alpha MIT extension needs DuckDB `>=2.0`. → **M4** (scale trigger for `CorpusStore` / `>250K` rows) |
| 11 | `d13`, `d14` `why-jepa-can-fail` | Lean 4 impossibility proofs for JEPA/LeJEPA/SIGReg/LeWM/SADL | Formally confirms closed `J1` (`MEMRL-SADL-SIGREG-GEOMETRY-DIAG-1`) `STOP_NO_DOWNSTREAM_REGRET` & keeps Colab `P1-P3` at `0 G4-h`. → **Governance fold (memory + colab handoffs) + Decline unanchored MemRL regularizers** |
| 12 | `d15` (+`e14`, `e22`) CORTEX Paper III + `gguf_xray.py` | Evaluate `1–3 G4-h` Colab organ-graft pilot & zero-GPU GGUF X-Ray CLI | Unreplicated synthetic algebra → **Decline `1–3 G4-h` Colab pilot (`0 G4-h`)**. `gguf_xray.py` has reproduced MXFP4 parity, HTTP Range, parser bounds, and label non-identifiability bugs → **Hold component**, optional **P6** tiny hardened `gguf-py` remote-header utility |
| 13a | `d16` `[INLINE-1]` (`@niandwo`, `stage1-unverified`) | Role-based Qwen4-35B-A3B vs Qwen3.8-Flash-Next coding switch | Live stack already escalates `:8070` Qwen4 → `:8083` Q38FN (post-BQ revert `a9db1cb0`). Propose controlled local repair-inclusive coding probe (zero `@niandwo` numbers cited as evidence). → **P7** |
| 13b | `d17` `[INLINE-2]` (`@Alezander9`, `stage1-unverified`) | Skydive continuous loop rebuild (frame-diff, newest-frame, streamed short commands) | Offline prep for `SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1` & `SPEECH-MACOS-SCREEN-SIDECAR-GATE-1` already landed (`EIR@587f85874`, `EIR@359323e5c`, `p95=0.15 ms`). → **Fold optional arm into `SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1`** |

---

## 4. Proposed Action Packets (Deduplicated Against Live Handoffs)

### New Bounded Tasks (`P1`–`P7`)

| Packet | Proposed Task ID | Type & Owner | Target Handoff | Concrete Scope & Stop / Pass Rule |
|---|---|---|---|---|
| **P1** | `MOE-CACHE-STRATA-HEAT-REPLAY-1` | `[non-inference]` → optional `[inference]` (`S2`/`S3`, then `S1`) | `deepseek-v41-flash-evaluation.md` (alongside `MOE-CACHE-HOST-SWIGLU-KLD-FIX-1`) | Offline trace replay comparing Strata's `nc_live_cache.hpp` policy (`warm = prompt_freq + 2*decode_heat`, 128-row halving, `heat>=2` admission, 1-spare-slot event-safe publication, inline staged-slab prefill warming `>=128 rows`, max `64` swaps/layer) against `ClassLRU` on held-out `INF-72-RT1` Q38FN & DS41 traces (`0` GPU contact). **Stop/GO:** advance to an equal-memory MI210 prototype (with mandatory KLD `< 0.008 nats` + Base==MTP parity gate) ONLY if offline miss-rate/transfer-bytes beats `ClassLRU` by `>=5%` on equal resident slots. |
| **P2** | `HIP-E4M3FN-AND-GDP-SKINNY-PROBE-1` | `[non-inference]` unit/ref → `[inference]` microbench (`S1`) | `kernel-champion-and-promotion.md` (v14 experimental branch) | Two isolated `gfx90a` probes off `e03`/`e16`/`e23`: (1) Implement & unit-test PR `#16`'s bitwise E4M3FN decode/saturating-encode + BF16/FP32 dot helper on CPU+HIP (adding the missing `Inf` special-case test & strict FN vs FNUZ checks — reusable across `gfx90a` FP8 models), and (2) benchmark isolated per-overlap scratch + skinny GEMM tile specialization on representative Qwen4/GDP decode shapes (`N <= 8`). **Stop/GO:** exact bit-parity across all 256 E4M3FN bytes + `Inf`/subnormal edge cases; keep skinny/overlap changes ONLY if `>=3%` microbench win with zero regression on `v14`. |
| **P3** | `ROUTE-VPTERNLOGD-MICROCLASSIFIER-PROTO-1` | `[non-inference]` (`S2`/`S3`) | `routing-program.md` | Build a tiny offline Zen 5 AVX-512 `vpternlogd` compiled micro-classifier prototype from `03-lop3-net` (`e06`/`e21`), fixing the two `layers.py` static defects (direct depth-1 output mismatch & clipped-input branch stride), fitting within `<= 32 KiB` L1I (`L1D`-resident SWAR `2 zmm`), and screening on frozen `TD-29` routing / `SPEECH-MACOS-SCREEN-SIDECAR-GATE-1` telemetry vs our current linear/rule baseline. **Stop/GO:** `100%` exhaustive truth-table parity against Python reference + calibrated confidence fallback; promote to shadow only if accuracy matches/beats incumbent at `<5 us` p95 including feature packing. |
| **P4** | `LLAMA-PRETOKENIZER-REGEX-UPLIFT-1` | `[non-inference]` rebase/parity (`S1`/`S2`) | `kernel-champion-and-promotion.md` (`v14` rebase track) | Forward-port the complete 3-PR bundle **`llama.cpp` `#35021 + #35193 + #35163`** (`b13495` dedicated regex engine + match-output init fix + TEKKEN/GPT4O Unicode case split) onto our experimental `v14` branch (resolving the 4 context conflicts against `b50185a54`). **Stop/GO:** warning-clean GCC 14+ `-Werror` build, `100%` token-ID parity on Qwen4 (`QWEN35`), Q38FN, DS41F, and TEKKEN test corpora, zero stack overflow on 1 MB stack; measure CPU prompt-tokenization delta separately. |
| **P5** | `HARNESS-REPL-PURE-STDLIB-ARM-1` | `[non-inference]` wiring → `[inference]` A/B (`S3`) | `harness-program.md` | Add a default-OFF `pure_stdlib` tool-surface arm (hiding redundant predefined file/Bash wrapper tools while preserving our **sandboxed** persistent Python REPL + CM-5 handles + Landlock/`PermissionPlan` boundary) to the orchestrator's tool-surface A/B suite (`:8070` Qwen4-35B-A3B). **Stop/GO:** measure total tokens per solved task + completion pass-rate across `>=30` paired coding/repo tasks (`>=2` seeds); keep default-OFF unless pass-rate is non-inferior (`>= -1 pp`) with `>=10%` token/cost savings. |
| **P6** *(Optional / Low)* | `QUANT-REMOTE-GGUF-HEADER-PROBE-1` | `[non-inference]` (`S3`/`S2`, `<2h`) | `quantization-and-low-bit.md` | Extract ONLY the validated remote-inventory concept from `e22` (`gguf_xray.py` itself is HELD): write a tiny hardened Python script using our trusted `gguf-py` + bounded HTTP `Range` validation (explicit status-206 / `Content-Range` / size cap checks) to inspect HF GGUF tensor types, quant mix, and MTP presence before multi-GB downloads (`AtomicChat`, `FTQ`, `NemoChonk`). *(Operator: approve or drop to `M`.)* |
| **P7** | `ROUTE-QWEN4-VS-Q38FN-REPAIR-INCLUSIVE-PROBE-1` | `[non-inference]` harness → `[inference]` probe (`S3`) | `routing-program.md` | Pre-registered local A/B probe (inspired by quarantined `[INLINE-1]` `d16` hypothesis; zero external numbers cited as evidence) comparing our live `:8070` Qwen4-35B-A3B failure-triggered escalation against earlier `:8083` Qwen3.8-Flash-Next specialist routing on frozen paired multi-file backend/API/security tasks, scored by **repair-inclusive wall-clock time** and automated test/security pass rate (separating dataset-prep throughput from coding accuracy). **Stop/GO:** adjust specialist pre-routing threshold ONLY if earlier Q38FN selection cuts repair-inclusive wall time or raises pass rate at `p < 0.05` without hurting throughput-bound dataset tasks. |

### Folds Into Existing Open Tasks (Zero Duplicate Boxes)

1. **Fold `b13499` / PR `#35118` (`d09`, `e08`) → existing `HIP-GATED-RMSNORM-SIGMOID-VIEW-1` (`autokernel-loop.md:570`, `S1`):**
   - Amend scope to evaluate `#35118`'s strided-view `sigmoid` + `CONT` removal on `qwen4exp.cpp` / `qwen35*.cpp` alongside G5 fused gated RMSNorm, adding `e08`'s explicit regression check that removing `CONT` does not displace local `CONT`-based HIP gate/FA fusion or CDNA2 output-projection prequantization.
2. **Fold `[INLINE-2]` (`d17`, `stage1-unverified`) → existing `SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1` (`speech-and-multimodal.md:439`, `S3`):**
   - Append an optional comparison arm (once real operator macOS 14+ recordings arrive; offline prep already done at `EIR@587f85874` / `EIR@359323e5c`) comparing serial turn-taking against **newest-frame coalescing over a persistent connection + cancellation-aware streamed short-command parsing** (marked strictly as an unverified hypothesis).
3. **Fold `why-jepa-can-fail` (`d13`, `d14`) → governance notes in `memory-program.md` (alongside closed `MEMRL-SADL-SIGREG-GEOMETRY-DIAG-1`) and `colab-training-program.md`:**
   - Codifies Theorem-6 slow-nuisance unequal-retention synthetic control + fixed downstream-regret gate as mandatory preconditions for any future representation-regularizer or JEPA probe.

---

## 5. Monitors (`M1`–`M4`), Knowledge-Only (`K1`), and Clean Declines

- **Monitors:**
  - **M1 (`thinmatmul` / Pathway skinny-GEMM):** Monitor for any open-source finite-size FP16/BF16 kernel release or non-galactic practical decomposition (`d01`, `e01`).
  - **M2 (`NemoChonk-Nano-95B-A7B`):** Monitor upstream GGUF / ROCm GDP + sparse-MQA serving support against pinned architecture contract (`d04`, `e17`, `e24`).
  - **M3 (`02-pte-tuning` Linux BF16 page swaps):** Monitor only if a multi-tenant immutable BF16 CPU serving workload is adopted (`d05`, `e05`).
  - **M4 (`DuckIR` / `PDX` / `SuperKMeans` / `2608.14648`):** Re-check after `DuckIR` Beta (Q1 2027, DuckDB `>=2.0`) if `src/aggregation/store.py` (`CorpusStore`) adopts DuckDB, OR if any MemRL/SkillBank/trace store outgrows exact `IndexFlatIP` (`>250K` rows or `>10 ms` p95 retrieval) (`d11`, `d12`, `e10`–`e13`).
- **Knowledge-Only (`K1`):**
  - `brainfuck-inside` (`d07`, mandatory full re-read of `intake-4221`): Transmeta CMS firmware experiment; retain only benign emulator/execution-layer validation discipline.
- **Clean Declines:**
  - **Decline 1 (`thinmatmul` local prototype):** Public manuscript's asymptotic construction requires galactic matrix sizes (`s >= 2^{131072}`), and practical commercial kernels are closed-source and patent-filed (`d01`, `e01`).
  - **Decline 2 (`02-pte-tuning` on quantized production weights):** Quantized GGUF blocks and llamafile repacks destroy `4 KiB` row-page alignment, and MI210 GPU virtual memory granularity (`2 MiB`) is 512× too coarse (`d05`, `e05`).
  - **Decline 3 (`repl-mode` unsandboxed execution model):** OpenCode plugin bypasses permission checks; never weaken our Landlock/permission boundary (`d10`, `e09`).
  - **Decline 4 (CORTEX Colab organ-graft pilot, `gguf_xray.py` component adoption, and unanchored JEPA/SIGReg MemRL regularizers):** CORTEX Paper III is unreplicated synthetic algebra (`0 G4-h` spent); `gguf_xray.py` failed independent code audit on MXFP4 parity, unvalidated HTTP ranges, parser bounds, and non-identifiable surgery labels; Lean 4 counterexamples confirm unanchored marginal geometry regularizers can destroy task-predictive dimensions (`d13`–`d15`, `e14`, `e22`).

---

## 6. Colab `INF-89` Budget Impact (`S4`)

| Ledger Item | Value |
|---|---|
| Starting Monthly Pool (2026-12, Google AI Ultra 20x) | `2,500 CU` (`~202.4 G4-h` @ `12.35 CU/hr`) |
| Settled Remaining Balance (`2026-12-18`, post-`S4` A100 run) | **`2,344.73 CU`** (`~189.9 G4-h`) |
| New Colab Spend Requested by `intake-20261219-dec19` | **`0.0 G4-h` (`0 CU`)** |
| Explicit Holds / Declines | CORTEX organ-graft pilot (`1–3 G4-h`) **DECLINED (`0 G4-h`)**; JEPA `P1-P3` reinforced at **`0 G4-h`** |

---

## 7. Operator Decisions Needed Before Stage 4

1. **Approve Stage-4 filing** of all `43` entries (`intake-4300`..`intake-4342` + updated `intake-4221` full re-read, with all `45` verified SC76 overrides applied) + handoff updates + dispatch (`P1`–`P7` and 2 folds)?
2. **Confirm `0 G4-h` decline on CORTEX organ-graft pilot** (and confirm **`P6`** optional remote GGUF header utility: keep or drop to monitor)?
