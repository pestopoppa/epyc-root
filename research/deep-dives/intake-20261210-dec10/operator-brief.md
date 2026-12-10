# Operator Brief — Dec 10, 2026 Morning Brief (`intake-3815..intake-3873`)

- **Lane HEAD:** `1447dcc2fd393ecb75dafaa9ee7c2ffd28703969` | **Frozen Champion:** `fdfabc802` (**UNTOUCHED**; all kernel work strictly post-v12)
- **Corpus:** 31 submitted sources (`26` new external + `1` inline `@SethBurkart` + `4` KB re-encounters) + 32 expansions across **3 Stage-2 waves** (natural saturation below 4-wave cap) = **59 new entries** (`58` `dive-verified`, `1` `stage1-unverified`).
- **Verification:** `244/244` (`100%`) raw anchors stamped `found: True`; per-claim `haiku` second-reader audit: `181 yes`, `60 partial`, `3 no` (`intake-3856[1]`, `3861[3]`, `3863[3]` — surfaced transparently and excluded from plan proof).

## 1. Highest-Impact Findings (Immediate Attention)
1. **Urgent Bug Caught in Yesterday's `EVL-14` Gate (`P7` `EVL14-TARGET-GUARD-AND-INFRARSI-GATE-1`):** Code audit of `epyc-orchestrator@b79e4975` (`w2d` + `w3b`) proved the newly landed `EvoSkillQA` gate checks `delta < -tau` only on historical/cluster-adjacent partitions — admitting candidates even if **`target` drops `1 -> 0`**. `P7` fixes this fail-closed and adds InfraRSI's confirmation re-run, measured A/A noise floor, and Reopen/Protect replay.
2. **Zero-Colab DMTP & Long-Context Speculation (`P2`):** Wave-3 safetensors inspection (`w3a`) confirmed `Piggy12/Qwen3.8-27B-DMTP` matches **81/83 stock DFlash2 tensors** (needs only 2-tensor residual + MTP-first driver; **zero Colab spend**), while `Qwen4-35B-A3B-dmtp` requires a new HC/output-gate/MRoPE graph and is gated on an offline premise win. Separately, LongSpark's training-free **256-token window** can be screened offline via a metadata override on a copy of our existing DFlash2 GGUF alongside HiDraft GPU-resident page selection.
3. **Real Post-v12 MI210 Kernel Gap (`P1`):** Champion `fdfabc802` already has DPP `warp_reduce_sum` and GDN column-group layout, but `common.cuh:543` **`warp_reduce_max` still emits `ds_bpermute` shuffles** (feeding `quantize_q8_1`, `topk-moe`, `fattn-vec`). Queued strictly post-v12 with AITER `hip_reduce.h` DPP max + whole-row `Q8_0` GEMV microbench + PR `#33618` negative expert-ID skip conformance.
4. **Pre-Cherry-Pick Hybrid Checkpoint Gaps (`P4`):** `llamAmpere #168/#171/v0.8.2.3` (`d02`, `w2b`, `w3b`) showed frozen `fdfabc802` falls back on refused *target* `seq_rm`, but the **draft path still aborts** (`common_context_seq_rm`), failed in-memory partial loads still abort, and `6d5698f0d` omits Qwen4 `>8K` rolling-indexer raw-tail round-trip checks. `P4` hardens these before post-v12 cherry-pick and prototypes Basalt-style bounded staged disk persistence.
5. **Clear NO-GOs / Narrowed Claims:** `video-memory-ctf` cold-KV codec (**NO-GO `K1`** — no code/license, Zen 5 AV1 ~0.24 GB/s << ~36 GB/s H2D breakeven); `plasm` 535 tok/s contradicted by own `ARCHITECTURE.md` (367.81), gfx1201-only, lossy repack rejected (**`K4`**), 2-bit head screen safe only for draft head (`P2`); `Context Sparsity` batch-1 indexer gain is `1.46x` not `10x` (`M4`); `Anydev-Auto` `10.1x` came from hand-tuned verifiers (`d08`).

## 2. Stage-3 Plan Summary (`8` Packets, `13` Boxes, `6` Monitors, `6` Closures)
- **Immediate `[non-inference]` work (`P2`–`P8`, 11 boxes — zero v12 freeze contact, ready for S3/S2 spare cores on approval):**
  - `P2` (`INF-50`): `INF50-HIDRAFT-AND-WIN256-PROBE-1`, `INF50-DMTP-27B-AND-Q38FN-REPLAY-1`, `INF50-PLASM-2BIT-HEAD-SCREEN-1`
  - `P3` (`INF-80`): `IQ-PAIR1-TRELLIS-AND-ENTROPY-AUDIT-1`
  - `P4` (`RTG-58`): `KPF-INDEXER-ROLLBACK-AND-BYTE-BUDGET-1`, `KPF-STAGED-DISK-CONVERSATION-1`
  - `P5` (`INF-59`): `INF59-AUTHORITY-TIER-AND-SOCKET-SCREEN-1`
  - `P6` (`RTG-08`): `CM-PREFIX-FREEZE-AND-AUTHORITY-AUDIT-1`
  - `P7` (`EVL-14`, urgent): `EVL14-TARGET-GUARD-AND-INFRARSI-GATE-1`
  - `P8` (`EVL-10`/`UFH-01`): `REPL-EMB-LIMIT-RRF-CONTROL-1`, `HARNESS-BROKER-STDOUT-FD-HANG-1`
- **Strictly Post-v12 `[inference]` queue (`P1`, 2 boxes):** `MI210-DPP-WARP-REDUCE-MAX-1`, `MI210-WVSPLITK-WHOLE-ROW-GEMV-1`.
- **Colab (`INF-89`):** **ZERO new Colab training jobs added** (`M1`); Qwen4 own-harness RL stays BLOCKED (`-8.00 pp`).
