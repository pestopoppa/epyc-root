# d10 — llama.cpp MTP PRs #33778 (qwen4exp hnorm) and #29143 (qwen35 d2t)

Retrieved 2026-12-06. Sources: merge commits 0a069810e605f3d5486bfea489164dba46647614 and 04b24aa534b51bb268162bf5e80bc9c81a3a5dbe (message + diff on disk), post-merge files registered under `$S/src/pr33778-*`, `pr29143-*`. PR web pages, PR bodies and issue #33723 were blocked and are NOT-FOUND-IN-SOURCE.

## Entry 1: pr33778 (intake-3592) — qwen4exp MTP hidden norm over full hc*n_embd

### Claim table
| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 0 | `nextn.hnorm` now loads as flat 1-D `{hc_dim}` (no ALLOW_RESHAPE), was `{n_embd, hc}`; GGUF unchanged | CONFIRMED | qwen4exp.cpp load_arch_tensors hunk |
| 1 | Norm moved before the reshape: `build_norm(h, hnorm)` on `[hc*n_embd, n_tokens]`, then `reshape_3d(n_embd, hc, n_tokens)`; before: reshape then per-stream norm | CONFIRMED | graph_mtp ctor hunk |
| 2 | Target output unchanged: only the MTP-only tensor load and graph_mtp edited | CONFIRMED (author statement + code reading; no bit-exact run here) | two hunks only; trunk emits `h_nextn` earlier |
| 3 | Acceptance gain is on self-fed steps (d3, Q4_K_M, GB10); depth-1 behaviour | PARTIAL | code puts the new norm on every draft step including d1; "depth 1 unchanged" is not in the commit text |
| 4 | 66.8 -> 73.2 % (code copy/edit), 46.0 -> 47.5 % (chat), issue #33723, "HF matches old" | NOT-FOUND-IN-SOURCE | commit message has no figures; it says only "improves on self-fed draft steps" and that vLLM and SGLang use one RMSNorm over the whole residual |

### What the code settles
- Tensor: `blk.<il>.nextn.hnorm.weight` (`LLM_TENSOR_NEXTN_HNORM`), shape `{hc*n_embd}`, loaded with `mtp_flags` (skipped when MTP not loaded).
- Before: weight viewed as `{n_embd, hc}`; input reshaped to `(n_embd, hc, n_tokens)`; RMS over n_embd per stream (4 statistics per token). After: RMS over the whole `hc*n_embd` vector (1 statistic), then reshape. Gamma elements map identically (flat row-major), so only the normalizer changes.
- Why target is unchanged: the edit is in `graph_mtp` (draft graph) and the nextn tensor load; the trunk graph emits `h_nextn` unmodified before any of this.
- Depth: `inp->h` is the trunk residual on draft step 1 and the MTP block's own residual (`"the next draft step reads this residual as its h"`) afterwards. The hnorm is on the path at all depths, so draft logits can change at d1. The commit states the gain only for self-fed steps. Inference (not source): trunk streams likely have similar RMS (per-stream and global agree closely), whereas the MTP block's own output streams can drift in scale, so the mismatch grows with self-feeding.

### Principles and hardware
| Principle | MI210 | Zen 5 |
|---|---|---|
| Match the reference normalizer (one RMS over hc*n_embd) | works; ~6-line cherry-pick, a row-reduce, cost negligible | works; same |
| Draft-only change, target bit-identical | works | works |
Caveat: our Q38FN uses the same qwen4exp graph_mtp (speculative-decoding.md:L62 @ 5d731fe); its trained convention is unknown, so A/B it, do not assume.

### Operator "Specifically" answers
- Shape/name/placement: above. Target unchanged because draft-only. Depth: code does not restrict to d>=2; reported benefit is on self-fed steps; d1 effect not determinable without a run.
- Lane: fork is atop `v11 32a68f07a` with Qwen4 synced on Dec 4 (#33380 -> #33626 -> #31185, model-evaluation-queue.md:L362 @ 5d731fe); Dec 5 v12 chains say "no upstream rebase" (progress/2026-12/2026-12-05-s2.md:L22,L28). 0a06981 merged Dec 5 07:45Z, after that sync, so the fork very likely lacks it. Host check: `git merge-base --is-ancestor 0a069810 HEAD`; grep the fork's `qwen4exp.cpp` for `build_norm(h, layer.nextn.hnorm`.
- Re-measure (MI210 and Zen 5): acceptance per draft position at d=2/3 before/after (Chain #86 d=2 baseline: 70.5/55.5/62.5 % at d0/d8k/d32k, s2.md:L3-L12). Sufficiency: 40 prompts (20 code edit, 20 chat), greedy, >=256 tokens, paired; ~10k drafted tokens/arm gives SE ~0.5 pp (unpaired diff ~0.7 pp). Reported +6.4 pp ~9 sigma, +1.5 pp ~2 sigma (marginal). Stop-on-answer: >=3 pp at pos2+pos3, CI excludes 0, after 20 prompts. Stop-on-futility: |delta| <1 pp with CI width <2 pp after 40. Also verify 0 no-spec token diffs and nextn.hnorm GGUF rank (new loader is strict).

### Actionables ledger
1. task: host check + paired A/B on Qwen4-35B-A3B (MI210 np=1, Zen 5 48T) — owner model-evaluation-queue.md#qwen-mtp-llamacpp-port.
2. task: dump `nextn.hnorm` shape in every Qwen4/Q38FN MTP GGUF before cherry-pick.
3. task: separate A/B on Q38FN.

Artifact audit: clean (see end).

## Entry 2: pr29143 (intake-3593) — d2t draft-vocabulary trim for qwen35/qwen35moe MTP

### Claim table
| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 0 | `d2t`: 1-D I64 tensor `d2t` (`LLM_TENSOR_D2T`), absolute target ids; created when `ml.load_mtp && nf.trunk != 0 && d2t present`; length = draft vocab | CONFIRMED | qwen35.cpp/qwen35moe.cpp load; dflash.cpp I64 assert; DSpark converter writes I64 |
| 1 | Not a gather of target head rows: output/shared_head tensors are created `{n_embd, n_vocab_out}` (physically trimmed); assert head rows == d2t length; logits scattered into a -INF full-vocab F32 tensor with `ggml_set_rows` | CONFIRMED | graph_mtp hunk |
| 2 | d2t absent: `n_vocab_out = n_vocab`, old path; combined trunk+MTP GGUF (`nf.trunk == 0`) ignores d2t | CONFIRMED | `nextn_flags()` sets trunk NOT_REQUIRED only when first trunk layer is missing |
| 3 | Only qwen35, qwen35moe; qwen4exp has none; no converter in this commit; in-tree d2t writers are DSpark/DFlash2 and EAGLE-3 converters, none for the Qwen MTP mixin | CONFIRMED for tree at 04b24aa; later/other converter NOT-FOUND-IN-SOURCE | diff = 2 files; grep |
| 4 | No performance numbers in the merge text | CONFIRMED | message is the title plus two bullets |

### Mechanism
Validation: loader asserts head rows == `d2t->ne[0]` at graph build. Per-id validation (range, duplicates, size, offset-to-absolute) exists only in the DSpark converter (`data + arange`, out-of-range and duplicate checks), not for the MTP path. Draft ids map back by scatter: row i of the trimmed logits lands at target id `d2t[i]`; every other id stays -INF, so the draft cannot propose trimmed-out tokens (acceptance can only drop, never exceed the full head). Extra cost per step: allocate+fill+scatter over n_vocab F32 (O(V), small versus the matmul but nonzero; downstream sampler still scans V).

### Principles and hardware
| Principle | MI210 | Zen 5 |
|---|---|---|
| Trim draft lm_head rows (matmul shrinks to draft_vocab) | works with change: needs a trimmed head + d2t GGUF (no producer); gain bounded by lm_head share (390.7 us of 6415.9 us GPU-busy per Q4 trunk token = 6.1 %, s1.md:L8; per-draft-step share unmeasured) | works with change: lm_head is memory-bound, saving ~ rows*bytes; same weight gap |
| d2t scatter via set_rows(I64) | works (generic ggml op; loader probes device support) | works |

### Lane overlap
Fork already has runtime `LLAMA_MTP_DRAFT_VOCAB` (32k sub-head, `5b1b1b733`). Measured on Q38FN CPU 48T (speculative-decoding.md:L30 @ 5d731fe): d1k +14.91 % (acc 0.7949 vs 0.7876), d32k -4.44 % with acc -4.18 pp; verdict KEEP_EXACT. FR-Spec vocab-trim P7 declined 2026-11-03 (model-evaluation-queue.md:L368). Upstream d2t does not cover qwen4exp, so it would not replace the fork's sub-head on Qwen4/Q38FN.

### Operator answers
Fork status: Dec 4 sync + "no upstream rebase" => 04b24aa not in fork; host check `git merge-base --is-ancestor 04b24aa5 HEAD`, grep qwen35.cpp for `d2t_meta`. Re-measure: lm_head us per draft step with full vs trimmed (32k sub-head stand-in), MI210 rocprofv3 and Zen 5 graph timing, 3 reps (deterministic per-kernel, spread <2 %); stop-on-futility if lm_head <5 % of the draft step on both devices. Acceptance impact needs a trained trimmed head; none identified.

### Actionables ledger
1. task: measure lm_head share per draft step (stand-in sub-head).
2. monitor: find/train a Qwen MTP checkpoint with draft_vocab_size and a d2t producer.
3. knowledge-only: carry 04b24aa on next upstream sync; verify absent-d2t path identical.

## Dive-surfaced sources
None (PR body and issue #33723 blocked; no further URLs seen).

Artifact audit: clean
