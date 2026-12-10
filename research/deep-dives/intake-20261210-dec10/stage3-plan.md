# Research Intake Stage-3 Plan — Dec 10, 2026 Morning Brief (`intake-3815..intake-3873`)

- **Session ID:** `dec10-2026-morning-brief` | **Date:** `2026-12-10` | **Lane HEAD:** `1447dcc2fd393ecb75dafaa9ee7c2ffd28703969` | **Frozen Champion Audited:** `fdfabc802` (Wave 40 Final Unified Super-Champion — UNTOUCHED)
- **Corpus processed (3 Stage-2 waves; natural saturation reached below 4-wave cap):** `31` submitted sources (`26` new external `intake-3815..3840` + `1` inline `@SethBurkart` `intake-3841` + `4` KB re-encounters `intake-112` Megatron-LM, `intake-2467` disaggregated-quantization, `intake-2988` DFly2, `intake-2999` AngelSpec) + `10` Stage-1 Phase-3 expansions (`intake-3842..3851`) + `16` Wave-2 expansions (`intake-3852..3867`) + `6` Wave-3 expansions (`intake-3868..3873`) = **`59` new entries** (`58` `dive-verified`, `1` `stage1-unverified` [`intake-3841` inline]).
- **Raw-anchor verification:** `244/244` (`100.0%`) new claim anchors verified and stamped `found: True` (`validate_intake.sh --check-anchors --write-marks` exit `0`; `6,737` global verified; `0` new stale lane anchors).
- **Subagent count by model (Stages 1–2, Waves 1–3 + Audits):** `2 × opus` (`d01`, `d03`), `3 × gpt-6.1-sol` (`d02`, `d04`, `w2a`), `7 × sonnet` (`d05`, `d06`, `d08`, `d10`, `w2c`, `w2d`, `w3a`), `4 × gpt-6.1-terra` (`d07`, `d09`, `w2b`, `w3b`), `10 × haiku` (`6` Stage-1 extraction batches + `4` per-claim second-reader entailment shards) = **26 workers total** (all pinned to `nice -n 19 taskset -c 20-23`, `HIP_VISIBLE_DEVICES=-1`, ZERO GPU).
- **Stage-3 guardrail:** ZERO unverified metrics from `intake-3841` (`stage1-unverified` inline `@SethBurkart`) or the 3 second-reader `NO` anchors (`intake-3856[1]`, `intake-3861[3]`, `intake-3863[3]`) are relied upon as proof. ZERO handoffs have been edited (`git status handoffs/` clean).

## Executive Summary & Action Architecture (`8` Packets, `13` Boxes, `6` Monitors, `6` Closures)

| Packet | Owner Handoff | Boxes | Core Decision / Deliverable |
|---|---|---|---|
| P1 | `kernel-champion-and-promotion.md` (`INF-65/82`) | `MI210-DPP-WARP-REDUCE-MAX-1`, `MI210-WVSPLITK-WHOLE-ROW-GEMV-1` | **Strictly post-v12** MI210 gfx90a DPP `warp_reduce_max` (`common.cuh:543`) ISA audit/port, bounded whole-row `Q8_0` bs=1 GEMV microbench, and PR `#33618` negative expert-ID skip conformance across HIP MoE kernels. |
| P2 | `speculative-decoding.md` (`INF-50`) | `INF50-HIDRAFT-AND-WIN256-PROBE-1`, `INF50-DMTP-27B-AND-Q38FN-REPLAY-1`, `INF50-PLASM-2BIT-HEAD-SCREEN-1` | Zero-Colab, zero-champion-contact offline probes: HiDraft GPU-resident page selection + training-free 256-tok GGUF window override; offline replay of released `Piggy12` `27B-DMTP` (81/83 stock DFlash2 tensors) & `Q38FN-dmtp`; plasm 2-bit chunk-winner draft-head recall screen vs `SVD r=128`/`FlashHead`. |
| P3 | `quantization-and-low-bit.md` (`INF-80`) | `IQ-PAIR1-TRELLIS-AND-ENTROPY-AUDIT-1` | Offline GGUF entropy-slack audit (drop MINE if slack `<1.5 bpw`), standalone Basalt STQ PAIR1 21×65,536 parity + Zen 5 AVX-512 single-expert screen, and INF-80 provenance separation (edited vs stock, exact vs mode-biased). |
| P4 | `kv-cache-program.md` (`RTG-58`) | `KPF-INDEXER-ROLLBACK-AND-BYTE-BUDGET-1`, `KPF-STAGED-DISK-CONVERSATION-1` | Pre-cherry-pick hardening of `6d5698f0d` (draft `seq_rm` abort parity, failed partial-load fallback, Qwen4 `>8K` rolling-indexer tail, pin-safe byte budget, `>512`-tok prefix fixtures) + fault-tested staged disk conversation prototype (Basalt `.bcs` pattern). |
| P5 | `long-context-program.md` (`INF-59`) | `INF59-AUTHORITY-TIER-AND-SOCKET-SCREEN-1` | Port AuthorityKV Apache-2.0 tier-then-score keep-set rule with fail-closed offset validation (fixing upstream silent out-of-range drop) + authority-boundary pooling guards + matched-bytes `SOCKET` arm in the 27B offline frontier harness. |
| P6 | `context-and-token-economy.md` (`RTG-08`) | `CM-PREFIX-FREEZE-AND-AUTHORITY-AUDIT-1` | Non-inference `epyc-orchestrator` request-assembly audit enforcing MiniMax Code Prefix/Window Freeze (zero mid-window history/tool rewrites; zero CC-BY 3.0 imports) + authentic untrusted-tool provenance conflict fixtures. |
| P7 | `eval-tower-program.md` (`EVL-14`) | `EVL14-TARGET-GUARD-AND-INFRARSI-GATE-1` | **URGENT BUGFIX** in `epyc-orchestrator@b79e4975`: fix verified `EvoSkillQA` gate bug that admits candidates even when `target` drops `1->0`, plus InfraRSI confirmation re-run, measured A/A noise floor, Reopen/Protect replay, and device-scoped experience provenance. |
| P8 | `memory-program.md` + `harness-program.md` | `REPL-EMB-LIMIT-RRF-CONTROL-1`, `HARNESS-BROKER-STDOUT-FD-HANG-1` | LIMIT-small 46-doc + synonym control cell (`BM25`, `EG2@256`, `EG2@768`, `RRF_K=60`, `+reranker`) + deterministic `broker_v6.py:1197` inherited-stdout-FD hang probe & fix. |

## Running `INF-89` Colab Ultra 20x Training Backlog Status

- **ZERO new Colab training jobs added today.** Released `Piggy12` DMTP drafters (`Qwen3.8-27B-DMTP`, `Qwen3.8-next-120b-dmtp`, `Qwen4-35B-A3B-dmtp`) allow zero-Colab offline premise validation (`P2` `INF50-DMTP-27B-AND-Q38FN-REPLAY-1`) before spending any GPU-hours; DMTP's dual-anchor layout is recorded as a dependency note on `COLAB-DF2-BLOCK16-SWEEP-1` and `COLAB-SELECTOR-FIT-1` (`M1`).
- `LongSpark` (`3861/3870`) stays monitor-only (its training-free 256-tok window arm needs zero training); `Opera-1` (`3829`) stays monitor-only (same-judge bias, zero GPU-hours disclosed); Qwen4 own-harness RL remains **BLOCKED** by `HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO` (`-8.00 pp`).

## Hardware Principles Synthesis (MI210 `gfx90a` CDNA2 vs Zen 5 EPYC AVX-512 NPS4)

| Principle / Source | MI210 `gfx90a` (wave64, 64 KB LDS, no FP8) | Zen 5 EPYC (AVX-512, NPS4, 96 MiB L3/quarter) | Stage-3 Disposition |
|---|---|---|---|
| **DPP wave64 `warp_reduce_max`** (`3815`, `3853`) | Champion `fdfabc802` already uses DPP for `warp_reduce_sum` + GDN column-group layout, but `common.cuh:543` `warp_reduce_max` still emits `ds_bpermute` shuffles. DPP max is bit-exact. | N/A (GPU warp primitive) | `P1` (`MI210-DPP-WARP-REDUCE-MAX-1`, post-v12) |
| **Whole-row wave GEMV + 4×16B NT loads** (`3815`) | Champion `eight_warp_q8_cdna2` splits K across 8 warps; whole-row wave ownership untested on gfx90a (MI325X 4.8–5.4 TB/s does not transfer directly). | N/A | `P1` (`MI210-WVSPLITK-WHOLE-ROW-GEMV-1`, post-v12) |
| **L3-resident CPU drafter + 2-bit head screen** (`3816`) | `plasm` kernels are gfx1201-only (rejected); lossy `Q8_0->Q4_0` repack rejected. | 272 MiB Q8_0 drafter needs 12 CCDs (384 MiB L3), conflicting with NPS4 quarter-socket 96 MiB L3; 2-bit uniform 4-level chunk-winner screen safe ONLY for draft head. | `P2` (`INF50-PLASM-2BIT-HEAD-SCREEN-1`), `M2`, `K4` |
| **Wave32 HIP EXL3 emulation & PHOTON ring** (`3817`, `3850`) | `nefon` HIP shim truncates ballots to 32 bits, ignores masks, and uses 65,536 B dynamic LDS on GDN fallback; we already have native CDNA2 EXL3. | Prefix-ring metadata / `>512`-tok system-prefix pinning contract is host-side. | `P4` (`KPF-INDEXER-ROLLBACK-AND-BYTE-BUDGET-1`), `M3`, `M5` |
| **STQ PAIR1 trellis & staged `.bcs` disk store** (`3818`) | Basalt MXFP8 uses Blackwell PTX (declined); PAIR1 is portable via FP16 MFMA if CPU screen wins. | AVX-512 VNNI/VBMI PAIR1 pair-major decode (21 rates 1.50–4.00 bpw, distinct from EXL3 `mul1/mcg`) + cooperative staged disk writes. | `P3` (`IQ-PAIR1-TRELLIS-AND-ENTROPY-AUDIT-1`), `P4` (`KPF-STAGED-DISK-CONVERSATION-1`), `K4` |
| **Weight entropy coding (`MINE` / `EntQuant`)** (`3819`, `3845`) | tANS tables fit 64 KB LDS, but MI210 ALU/BW ratio (~0.99 vs 2.2–2.6 on RTX) + lossless BF16 (~11 bpw > our 8.5 bpw `Q8_0`) make gains unlikely unless GGUF slack `>=1.5 bpw`. EntQuant FP8 absent. | Offline GGUF entropy-slack audit runs cheaply on CPU. | `P3` (`IQ-PAIR1-TRELLIS-AND-ENTROPY-AUDIT-1`), `K4` |
| **Cold-KV video/image codec (`video-memory-ctf`)** (`3827`) | MI210 PCIe H2D transfer requires ~36 GB/s decode breakeven; no codec code or license in repo. | Zen 5 4T AV1 decode ~0.24 GB/s (~150× too slow). | `K1` (NO-GO) |
| **ROCm mono-layer decode fusion** (`3852`, `3871`) | `vLLM #60731` requires gfx942 FP8 (absent on CDNA2); `vLLM #62131` DSpark diff omits grid/LDS allocation -> profile Wave 40 DSpark launches first. | N/A | `M2`, `M3` |

## Per-Claim Second-Reader Entailment Audit (`haiku`, 244 Anchors)

- **Summary:** `total_anchors=244`, `yes=181` (`74.2%`), `partial=60` (`24.6%`), `no=3` (`1.2%`) across 4 parallel `haiku` shards covering all 58 external Dec 10 entries (`intake-3815..3840`, `intake-3842..3873`; inline `intake-3841` has 0 anchors).
- **Disagreements surfaced to operator (NEVER auto-overturned; excluded from plan proof):**
  - `intake-3856` claim `1` (`nefon PR #1`): quote describes LazyPHOTON disarm rather than recall loss or metadata-replay repair.
  - `intake-3861` claim `3` (`LongSpark`): quote lacks any comparison result against LongSpark.
  - `intake-3863` claim `3` (`sglang-dmtp`): quote is unrelated to the eight-slot layout.

## Minimum-Rigor Controls, Dependencies & Safe Concurrency

- **Six-control floor:** Every empirical offline screen/probe (`P1` post-v12 microbench, `P2` HiDraft/DMTP/2-bit probes, `P3` entropy/PAIR1 screens, `P5` SOCKET/AuthorityKV frontier, `P8` LIMIT control) freezes source/model/input manifests and incumbent baselines (`fdfabc802`, `2048`-window DFlash2, `SVD r=128`/`FlashHead`, `QSA/LSA`/`Lux`, `BM25`/`EG2@256`), retains per-item raw outputs and complete invalid/failure denominators, reserves held-out splits, and predeclares stop-on-answer/promotion rules. Deterministic infrastructure/bugfix tasks (`P4` rollback/disk fault injection, `P6` prefix-freeze audit, `P7` EVL-14 bugfix, `P8` `broker_v6` FD probe) enforce failing-before/passing-after mutation and fault-injection fixtures.
- **Safe concurrency & v12 freeze preservation:** All **11 `[non-inference]` boxes (`P2`..`P8`)** are strictly zero-champion-contact and can dispatch concurrently on S3 and S2 spare cores immediately upon operator approval (with `P7` `EVL14-TARGET-GUARD-AND-INFRARSI-GATE-1` highest priority to fix the live target-drop admission bug in `epyc-orchestrator@b79e4975`). Both **`[inference]` boxes (`P1`)** are strictly **post-v12** (queued after `fdfabc802` promotion).

## Proposed Handoff Boxes & Compiled Brief Specs (Stage 4 applies via `handoff_box.py add --brief`)

### `MI210-DPP-WARP-REDUCE-MAX-1` (`P1` -> `handoffs/active/kernel-champion-and-promotion.md` :: `c22-signed-experimental-checks`)
```markdown
- [ ] **MI210-DPP-WARP-REDUCE-MAX-1** [inference] Post-v12 only (after fdfabc802 v12 promotion): ISA-inspect gfx90a quantize_q8_1, topk-moe, and fattn-vec for ds_bpermute emitted by warp_reduce_max (ggml/src/ggml-cuda/common.cuh:543 @fdfabc802), and port AITER-style guarded width-32/64 DPP warp_reduce_max on an experimental branch with bit-exact max parity and ABBA decode timing.
      · done when: Post-v12 gfx90a ISA disassembly receipt filed; if ds_bpermute >= 1% of step, experimental DPP warp_reduce_max branch passes bit-exact max TBO/KLD parity, 0-spill/0-hazard checks, and 3-pair ABBA receipt with KEEP/DROP verdict.
      · gate: none        · inputs: `research/deep-dives/intake-20261210-dec10/d01-lxe-and-plasm-kernels.md` `research/deep-dives/intake-20261210-dec10/w2a-rocm-dpp-and-moe-prs.md`
      · stop rule: Stop-on-answer after ISA inspection if ds_bpermute share < 1% (DROP without kernel edit); otherwise stop after 3 ABBA pairs on Qwen4-35B-A3B and Q38FN if decode gain < 0.3% or any parity/spill regression.
```
- **Brief `--where`:** `epyc-llama:ggml/src/ggml-cuda/common.cuh` | **Brief `--approach`:** `Inspect compiled gfx90a ISA for quantize.cu:116/229, topk-moe, and fattn-vec; replace plain ds_bpermute shuffle max loop with guarded wave64 DPP row_shr/quad_perm reduction matching AITER hip_reduce.h while keeping wave32 fallback intact.` | **Brief `--acceptance`:** `gfx90a ISA audit + bit-exact max parity TBO + 3-pair ABBA JSON receipt filed with KEEP/DROP verdict.`

### `MI210-WVSPLITK-WHOLE-ROW-GEMV-1` (`P1` -> `handoffs/active/kernel-champion-and-promotion.md` :: `c22-signed-experimental-checks`)
```markdown
- [ ] **MI210-WVSPLITK-WHOLE-ROW-GEMV-1** [inference] Post-v12 only (after fdfabc802 v12 promotion): run a bounded MI210 Q8_0 bs=1 GEMV microbench testing whole-row wave ownership (YT in {4,8} rows over K, 4x 16B NT loads in flight) against eight_warp_q8_cdna2 across N in {2048,5120,248320}, and forward-port PR #33618 negative expert-ID skip conformance across local HIP MMVQ, ADD_ID, MMVF, and MMQ kernels on an experimental branch.
      · done when: Post-v12 isolated MI210 Q8_0 GEMV ABBA HBM-bandwidth receipt filed with KEEP/DROP verdict, and deterministic negative expert-ID skip unit tests pass on CPU and ROCm0.
      · gate: none        · inputs: `research/deep-dives/intake-20261210-dec10/d01-lxe-and-plasm-kernels.md` `research/deep-dives/intake-20261210-dec10/w2a-rocm-dpp-and-moe-prs.md`
      · stop rule: Stop-on-answer on GEMV after 3 ABBA microbench pairs at N in {2048,5120,248320} if HBM bandwidth gain < 3% over eight_warp_q8_cdna2; negative-ID skip conformance runs independently as a deterministic correctness pass.
```
- **Brief `--where`:** `epyc-llama:ggml/src/ggml-cuda/mmvq.cu, epyc-llama:ggml/src/ggml-cuda/mmq.cu` | **Brief `--approach`:** `Benchmark wave-owns-row Q8_0 bs=1 GEMV with 4x 16B NT loads on MI210 post-v12 before touching production dispatch; independently add PR #33618 negative expert-ID skip guards across HIP MoE kernels with deterministic TBO fixtures.` | **Brief `--acceptance`:** `MI210 Q8_0 GEMV ABBA receipt + deterministic negative expert-ID TBO PASS on CPU/ROCm0.`

### `INF50-HIDRAFT-AND-WIN256-PROBE-1` (`P2` -> `handoffs/active/speculative-decoding.md` :: `dflash2-block-drafter-experimental-build`)
```markdown
- [ ] **INF50-HIDRAFT-AND-WIN256-PROBE-1** [non-inference] Run a zero-champion-contact offline long-context acceptance-ceiling probe on existing 2048-window DFlash2/DSpark GGUFs (32K-128K prefixes) comparing (a) incumbent 2048 window, (b) training-free 256-token window metadata override (dflash.attention.sliding_window=256 on a copied GGUF), and (c) HiDraft target-attention page selection (GPU-resident first; defer host-DRAM tier), and annotate INF50-FREELONG-DISTANCE-DIAG-1 that its 4K-32K NO-GO does not bound HiDraft.
      · done when: Offline acceptance-ceiling JSON receipt in epyc-inference-research reports per-depth mean accepted length and draft-cost delta across 2048-window, 256-window, and HiDraft GPU-resident page selection with GO/DROP verdict, plus INF50-FREELONG-DISTANCE-DIAG-1 boundary note.
      · gate: none        · inputs: `research/deep-dives/intake-20261210-dec10/d05-hidraft-dmtp-dfly2.md` `research/deep-dives/intake-20261210-dec10/w2c-rift-longspark-dmtp-runtime.md` `research/deep-dives/intake-20261210-dec10/w3a-dmtp-drafters-and-longspark.md`
```
- **Brief `--where`:** `epyc-inference-research:scripts/benchmark/` | **Brief `--approach`:** `Evaluate training-free 256-token GGUF metadata override and offline HiDraft target-attention page selection against our 2048-window baseline on frozen 32K-128K traces without modifying frozen fdfabc802 or incurring Colab training spend.` | **Brief `--acceptance`:** `Offline JSON receipt reports acceptance length and draft overhead across all three arms with GO/DROP verdict and FREELONG boundary annotation.`

### `INF50-DMTP-27B-AND-Q38FN-REPLAY-1` (`P2` -> `handoffs/active/speculative-decoding.md` :: `dflash2-block-drafter-experimental-build`)
```markdown
- [ ] **INF50-DMTP-27B-AND-Q38FN-REPLAY-1** [non-inference] Run a zero-Colab-spend offline DMTP premise replay comparing native MTP vs stock DFlash2 vs released DMTP weights (Piggy12/Qwen3.8-27B-DMTP matching 81/83 stock DFlash2 tensors; plus Piggy12/Qwen3.8-next-120b-dmtp) on frozen shared prefixes, checking sliding-window config parity (unbounded vs 2048) and license provenance, and gating both a llama.cpp DFlash2T1LowRankResidualDraftModel converter/driver port and any heavier Qwen4-35B-A3B-dmtp HC/output-gate/MRoPE graph port.
      · done when: Offline CPU/torch DMTP replay JSON receipt filed reporting T1 and block acceptance length vs native MTP and stock DFlash2 (plus license/window provenance check) with explicit GO/DROP verdict gating any converter or Qwen4 graph port.
      · gate: none        · inputs: `research/deep-dives/intake-20261210-dec10/d05-hidraft-dmtp-dfly2.md` `research/deep-dives/intake-20261210-dec10/w2c-rift-longspark-dmtp-runtime.md` `research/deep-dives/intake-20261210-dec10/w3a-dmtp-drafters-and-longspark.md`
```
- **Brief `--where`:** `epyc-inference-research:scripts/benchmark/` | **Brief `--approach`:** `Run an offline CPU/torch acceptance replay on released Piggy12 Qwen3.8-27B-DMTP and Q38FN-dmtp weights against stock DFlash2 and native MTP before writing any llama.cpp converter/graph code; record DMTP dual-anchor layout dependency for COLAB-DF2-BLOCK16-SWEEP-1.` | **Brief `--acceptance`:** `Offline DMTP premise replay JSON receipt with per-prefix acceptance lengths, window/license check, and GO/DROP gate filed.`

### `INF50-PLASM-2BIT-HEAD-SCREEN-1` (`P2` -> `handoffs/active/speculative-decoding.md` :: `dflash2-block-drafter-experimental-build`)
```markdown
- [ ] **INF50-PLASM-2BIT-HEAD-SCREEN-1** [non-inference] Run an offline-only draft-head recall screen on captured Qwen4 draft hidden states comparing plasm's uniform 4-level 2-bit per-128-row chunk-winner screen + 256-row exact rescore against our SVD r=128 and FlashHead baselines (strictly draft head only; never approximate target LM head; rejects lossy Q8_0->Q4_0 repack).
      · done when: Offline draft-head recall JSON receipt reports top-1/top-8/top-16 recall and byte traffic vs SVD r=128 and FlashHead on captured Qwen4 draft hidden states with GO/DROP verdict.
      · gate: none        · inputs: `research/deep-dives/intake-20261210-dec10/d01-lxe-and-plasm-kernels.md`
```
- **Brief `--where`:** `epyc-inference-research:scripts/benchmark/` | **Brief `--approach`:** `Implement plasm's uniform 4-level 2-bit chunk-winner draft-head screener offline in Python against captured Qwen4 draft hidden states and benchmark recall/bytes directly against SVD r=128 and FlashHead.` | **Brief `--acceptance`:** `Offline JSON receipt with top-k recall and byte-traffic comparison against SVD r=128/FlashHead and GO/DROP verdict.`

### `IQ-PAIR1-TRELLIS-AND-ENTROPY-AUDIT-1` (`P3` -> `handoffs/active/quantization-and-low-bit.md` :: `iqk-iquant-enablement`)
```markdown
- [ ] **IQ-PAIR1-TRELLIS-AND-ENTROPY-AUDIT-1** [non-inference] Run (a) an offline entropy-slack audit of our deployed Q8_0, Q4_K_M, and IQ4_XS GGUFs (dropping MINE/tANS immediately if entropy headroom < 1.5 bpw), (b) an isolated Basalt STQ PAIR1 trellis parity fixture (21 rates x 65,536 codewords + Zen 5 AVX-512 5120x2304 routed-expert microbench vs IQ2/MXFP4, keeping PAIR1 metadata distinct from EXL3 mul1/mcg), and (c) enforce INF-80 provenance separation across edited vs stock weights, whole-pack precision changes, and exact vs mode-biased drafting.
      · done when: Offline GGUF entropy-slack receipt (GO/DROP on MINE), PAIR1 21x65536 codeword parity + Zen 5 single-expert byte/throughput receipt, and INF-80 provenance checklist update are filed.
      · gate: none        · inputs: `research/deep-dives/intake-20261210-dec10/d02-nefon-basalt-llamampere.md` `research/deep-dives/intake-20261210-dec10/d03-mine-entquant-signround-disagg.md`
```
- **Brief `--where`:** `epyc-inference-research:scripts/benchmark/` | **Brief `--approach`:** `Measure empirical Shannon/tANS slack on deployed GGUF tensors first (stop if < 1.5 bpw); independently build a standalone PAIR1 codeword parity + Zen 5 AVX-512 single-expert screen without polluting EXL3 mul1/mcg types; document strict provenance controls.` | **Brief `--acceptance`:** `Entropy-slack JSON receipt + PAIR1 parity/microbench receipt + INF-80 provenance guard filed.`

### `KPF-INDEXER-ROLLBACK-AND-BYTE-BUDGET-1` (`P4` -> `handoffs/active/kv-cache-program.md` :: `kv-prefix-fork-and-paged-attention`)
```markdown
- [ ] **KPF-INDEXER-ROLLBACK-AND-BYTE-BUDGET-1** [non-inference] Before post-v12 cherry-pick of KPF-CKPT-THINNING-25592-RESTORE-1 (6d5698f0d), audit and add regression fixtures for (a) draft-path common_context_seq_rm abort parity and failed in-memory partial-state load fallback (fdfabc802 server-context.cpp:6196-6305), (b) Qwen4 >8K rolling-indexer raw-tail round-trip ownership (confirming no silent abort or drift across ring wrap), (c) optional byte-budget accounting including spare/in-flight buffers while strictly preserving pinned KPF/PFXC anchors, and (d) model-free full-system/tools prefix eligibility (>512 tokens, 2048-token boundaries).
      · done when: Deterministic hybrid/indexer rollback, failed-load fallback, >8K ring-wrap, byte-budget pin-preservation, and >512-token prefix-eligibility fixtures pass on the experimental branch without reopening general checkpoint thinning.
      · gate: none        · inputs: `research/deep-dives/intake-20261210-dec10/d02-nefon-basalt-llamampere.md` `research/deep-dives/intake-20261210-dec10/w2b-nefon-and-llamampere-resume.md` `research/deep-dives/intake-20261210-dec10/w3b-dspark-mono-infrarsi-ckpt-abort.md`
```
- **Brief `--where`:** `epyc-llama:tools/server/server-context.cpp, epyc-llama:src/llama-memory-hybrid-idx.cpp` | **Brief `--approach`:** `Add targeted server/indexer rollback-refusal and failed-partial-load fallback tests on the experimental checkpoint branch (6d5698f0d) before post-v12 cherry-pick; verify byte-budget pin refusal and model-free prefix boundary contracts without re-doing completed thinning.` | **Brief `--acceptance`:** `Deterministic server/indexer rollback + byte-budget + prefix-eligibility unit/integration tests PASS and audit receipt filed.`

### `KPF-STAGED-DISK-CONVERSATION-1` (`P4` -> `handoffs/active/kv-cache-program.md` :: `kv-prefix-fork-and-paged-attention`)
```markdown
- [ ] **KPF-STAGED-DISK-CONVERSATION-1** [non-inference] Prototype bounded staged disk conversation save/restore reusing existing EPYC full-state/host-mirror serialization and explicit session ownership (Basalt v0.7.2 cooperative staging pattern), gating any adoption on unrelated-slot decode progress during slow writes, corrupt-file/ENOSPC/canceled-write rollback preserving the prior snapshot, and exact target/draft/recurrent round-trip parity.
      · done when: Experimental staged disk persistence prototype passes exact round-trip, unrelated-slot progress under slow write, wrong-identity, corrupt-file, ENOSPC, and cancel-rollback fixtures, with p95/p99 ITL and temp-RSS receipt filed.
      · gate: none        · inputs: `research/deep-dives/intake-20261210-dec10/d02-nefon-basalt-llamampere.md`
```
- **Brief `--where`:** `epyc-llama:tools/server/server-context.cpp` | **Brief `--approach`:** `Decouple existing inline disk slot-save/restore into bounded staged writes with atomic manifest publish and RAII temp cleanup; validate fault-injection and multi-slot non-stall behavior before measuring resume TTFT.` | **Brief `--acceptance`:** `Fault-injection + round-trip + unrelated-slot non-stall tests PASS and bounded ITL/RSS receipt filed.`

### `INF59-AUTHORITY-TIER-AND-SOCKET-SCREEN-1` (`P5` -> `handoffs/active/long-context-program.md` :: `attention-matching-kv-compaction`)
```markdown
- [ ] **INF59-AUTHORITY-TIER-AND-SOCKET-SCREEN-1** [non-inference] Port AuthorityKV's Apache-2.0 training-free protected/eligible/demoted tier-then-score ordering rule into the INF-59 KV-compaction evaluator (failing closed on out-of-range/missing orchestrator token offsets instead of silently dropping them, sorting kept indices by position, and preventing Lux/PHOTON pooling from mixing protected and untrusted spans), and add a matched-bytes SOCKET data-agnostic selector arm alongside QSA/LSA and Lux in the existing offline 27B KV frontier harness.
      · done when: INF-59 evaluator enforces fail-closed authority-tier keep-set ordering and authority-boundary-safe pooling with unit tests passing, and offline 27B frontier JSON receipt includes matched-bytes SOCKET vs QSA/LSA/Lux comparison.
      · gate: none        · inputs: `research/deep-dives/intake-20261210-dec10/d06-video-kv-context-sparsity-socket-hysparse2.md` `research/deep-dives/intake-20261210-dec10/d07-authoritykv-and-anchorkv.md` `research/deep-dives/intake-20261210-dec10/w2d-kvtc-authoritykv-infrarsi-mcodestack.md`
```
- **Brief `--where`:** `epyc-inference-research:scripts/benchmark/` | **Brief `--approach`:** `Implement the standalone tier-then-score rule (not KVPress wrapper) with strict out-of-range rejection and span-boundary pooling guards; add SOCKET's data-agnostic selector as one matched-byte column in the existing 27B offline frontier harness.` | **Brief `--acceptance`:** `Fail-closed authority-tier unit tests PASS + offline 27B frontier JSON receipt including SOCKET arm filed.`

### `CM-PREFIX-FREEZE-AND-AUTHORITY-AUDIT-1` (`P6` -> `handoffs/active/context-and-token-economy.md` :: `tool-output-compression`)
```markdown
- [ ] **CM-PREFIX-FREEZE-AND-AUTHORITY-AUDIT-1** [non-inference] Run a one-off non-inference audit of epyc-orchestrator request assembly enforcing MiniMax Code's Prefix/Window Freeze invariant (no volatile fields in stable prefix, admitted history and declared tool catalogs never rewritten between compactions, extra requests and tool-call errors counted alongside prompt tokens; zero CC-BY 3.0 mcode-stack files imported), and extend pinned-governance compaction evaluation with authentic orchestrator role/provenance untrusted-tool conflict spans.
      · done when: Request-assembly prefix-stability audit receipt and deterministic unit tests pass (verifying zero mid-window prefix/tool mutation and authentic untrusted-tool provenance preservation under compaction).
      · gate: none        · inputs: `research/deep-dives/intake-20261210-dec10/d07-authoritykv-and-anchorkv.md` `research/deep-dives/intake-20261210-dec10/d08-minimax-code-and-anydev-auto.md` `research/deep-dives/intake-20261210-dec10/w2d-kvtc-authoritykv-infrarsi-mcodestack.md`
```
- **Brief `--where`:** `epyc-orchestrator:src/context/` | **Brief `--approach`:** `Audit live request assembly against volatile-prefix, history-rewrite, and tool-catalog-drift checks; add authentic untrusted-tool conflict fixtures to the pinned-governance compaction test suite without copying any CC-BY 3.0 mcode-stack assets.` | **Brief `--acceptance`:** `Prefix-stability audit receipt + targeted pytest + ruff PASS with zero mid-window mutation and zero CC-BY imports.`

### `EVL14-TARGET-GUARD-AND-INFRARSI-GATE-1` (`P7` -> `handoffs/active/eval-tower-program.md` :: `fable5-window2-findings-01-optimizer-integrity`)
```markdown
- [ ] **EVL14-TARGET-GUARD-AND-INFRARSI-GATE-1** [non-inference] HIGH-PRIORITY BUGFIX: repair the verified EVL-14 EvoSkillQA admission defect in epyc-orchestrator@b79e4975 (which checks delta < -tau only on historical and cluster-adjacent partitions and admits candidates even when target drops 1->0), requiring a predeclared positive target improvement and fail-closed refusal on missing/invalid results; add InfraRSI-style independent confirmation re-run, measured A/A noise-floor calibration for tau, Reopen+Protect paired verifier replay cases, device/software-scoped experience provenance, and separate rejection classes (integration failure vs measured slowdown).
      · done when: Target-drop admission bug fixed with failing-before/passing-after unit tests (target 1->0 and missing/invalid results rejected), confirmation-rerun + A/A noise-floor + Reopen/Protect + provenance-scoped experience gate tests PASS and ruff clean.
      · gate: none        · inputs: `research/deep-dives/intake-20261210-dec10/d08-minimax-code-and-anydev-auto.md` `research/deep-dives/intake-20261210-dec10/w2d-kvtc-authoritykv-infrarsi-mcodestack.md` `research/deep-dives/intake-20261210-dec10/w3b-dspark-mono-infrarsi-ckpt-abort.md`
```
- **Brief `--where`:** `epyc-orchestrator:scripts/autopilot/skill_efficacy_paired_ab.py` | **Brief `--approach`:** `Enforce positive target-delta requirement and fail-closed handling directly inside the EVL-14 admission gate; layer InfraRSI independent confirmation re-run, measured A/A noise floor, Reopen/Protect verifier pairs, and scoped experience metadata.` | **Brief `--acceptance`:** `Targeted pytest (including target 1->0, missing/invalid, Reopen/Protect, and noise-floor fixtures) + ruff PASS.`

### `REPL-EMB-LIMIT-RRF-CONTROL-1` (`P8` -> `handoffs/active/memory-program.md` :: `repl-session-memory-maturity`)
```markdown
- [ ] **REPL-EMB-LIMIT-RRF-CONTROL-1** [non-inference] Add a LIMIT-small (46 documents, all pairs) plus synonym-variant control cell to the REPL-EMB evaluation suite comparing BM25, EG2@256, EG2@768, RRF(BM25+EG2, RRF_K=60), and +reranker, verifying that RRF does not demote BM25-only hits relative to BM25 alone and slicing recall by lexical-overlap vs paraphrase.
      · done when: LIMIT-small + synonym control cell runs cleanly in REPL-EMB eval emitting recall@k sliced by lexical-overlap vs paraphrase across BM25, EG2@256, EG2@768, RRF, and +reranker with RRF demotion assertion checked.
      · gate: none        · inputs: `research/deep-dives/intake-20261210-dec10/d10-limit-fastsh-monitor-familiar-ideogram.md`
```
- **Brief `--where`:** `epyc-orchestrator:tests/unit/` | **Brief `--approach`:** `Add the 46-document combinatorial LIMIT-small + synonym control fixture to REPL-EMB eval comparing 256d vs 768d embeddings and checking RRF_K=60 against pure BM25 on exact lexical matches.` | **Brief `--acceptance`:** `REPL-EMB LIMIT control eval JSON receipt + targeted pytest + ruff PASS.`

### `HARNESS-BROKER-STDOUT-FD-HANG-1` (`P8` -> `handoffs/active/harness-program.md` :: `agentic-serving-harness-fixes`)
```markdown
- [ ] **HARNESS-BROKER-STDOUT-FD-HANG-1** [non-inference] Run a deterministic unit probe on broker_v6.py:1197 (communicate()) with a shell command that exits while a background child inherits stdout/stderr FDs (e.g. sleep 30 & echo done), and if it hangs until timeout apply bounded pipe-EOF/process-group cleanup without breaking normal streaming commands.
      · done when: Deterministic background-child FD-inheritance regression test added and passing in bounded time (<< timeout) alongside existing broker_v6 unit tests and ruff clean.
      · gate: none        · inputs: `research/deep-dives/intake-20261210-dec10/d10-limit-fastsh-monitor-familiar-ideogram.md`
```
- **Brief `--where`:** `epyc-orchestrator:scripts/session/broker_v6.py` | **Brief `--approach`:** `Reproduce the inherited-stdout-FD hang in an isolated pytest on broker_v6.py:1197; if confirmed, add bounded post-leader-exit pipe drain / process-group FD handling with regression coverage.` | **Brief `--acceptance`:** `Targeted broker_v6 pytest (including inherited-FD background child case) + ruff PASS.`

## Monitors & Closures

| Monitor | Owner Handoff | Trigger & Scope |
|---|---|---|
| M1 | `handoffs/active/colab-training-program.md` | INF-89 Colab governance record: ZERO new Colab training jobs added today. DMTP premise check (P2) reuses released Piggy12 weights at zero training cost; record DMTP dual-anchor as a layout dependency for COLAB-DF2-BLOCK16-SWEEP-1 and COLAB-SELECTOR-FIT-1; keep LongSpark (3861/3870) and Opera-1 (3829, same-judge bias, no GPU-hours) monitor-only; Qwen4 own-harness RL remains BLOCKED (-8.00 pp NO_GO). |
| M2 | `handoffs/active/speculative-decoding.md` | Monitor-only triggers for INF-50: (a) HiDraft (3825/3826) public code release; (b) post-v12 Wave 40 DSpark layer-launch profile on gfx90a before any vLLM #62131 (3871) BF16/Q8 mono-fusion prototype; (c) MiMiMo (3830) and UpLoop (3849) looped-LM weights under existing M1 K0 parity gate; (d) DFly2 (intake-2988/2999 re-encounter) native-sparse drafter design reference; (e) plasm (3816) 12-CCD L3-sharded CPU drafter sizing note (conflicts with NPS4 96 MiB quarter-socket L3). |
| M3 | `handoffs/active/kernel-champion-and-promotion.md` | Monitor post-v12 upstream HIP/MoE/PLE items: (a) llama.cpp #33963/#32076 (3820/3855) in-graph MoE cache (currently excludes HIP; requires minimal HIP mapped-host publish/complete litmus first); (b) llama.cpp #34164 (3821) Qwen4 PLE direct depthwise conv (frozen HIP path requires F32 vs our shifted-sum PLE); (c) vLLM #60731 (3852) gfx942 FP8 mono-layer fallback patterns (CDNA2 has no FP8); (d) nefon PR #2 (3850) wave32 EXL3 shim reference (revisit only if native CDNA2 MFMA EXL3-4 screen is prioritized). |
| M4 | `handoffs/active/long-context-program.md` | Monitor-only triggers for INF-59: (a) KVTC (3864) storage-only PCA transform coding (reopen ONLY if KV save/restore/offload bytes become a measured bottleneck; 20x is vs FP16, ~5-6x vs q4_0); (b) Context Sparsity (3840, batch-1 indexer gain is 1.46x, not 10x); (c) AnchorKV (3844) harm-anchor soft penalty secondary to AuthorityKV hard tiers. |
| M5 | `handoffs/active/kv-cache-program.md` | Monitor-only triggers for KPF: (a) nefon (3817/3856/3857) --session-resume 134K passkey recall (PR #4 re-enabled PHOTON end-checkpoint without explicit --session-resume proof); (b) llamAmpere (3851) mmproj rotation and spare-plan allocation fallback; (c) preserve completed KPF-CKPT-THINNING-25592-RESTORE-1 (6d5698f0d) without reopening general thinning. |
| M6 | `handoffs/active/quantization-and-low-bit.md` | Monitor-only for INF-80: SignRoundV2 (3846, pre-tuning re-derives llama.cpp imatrix with no GGUF/KLD proof) and Disaggregated Quantization (intake-2467 re-encounter; FP4 absent on MI210, quality leg already measured by NEW-13). |

| Closure | Owner Handoff | Rationale & Disposition |
|---|---|---|
| K1 | `handoffs/active/long-context-program.md` | NO-GO / Declined: video-memory-ctf (3827) ships no codec code and no license, X-thread AV1 12.78x / JPEG 6.80x / 268 ms figures are absent from repo, and Zen 5 4T AV1 decode (~0.24 GB/s) is orders of magnitude below the ~36 GB/s needed to beat MI210 H2D transfer. |
| K2 | `handoffs/active/speculative-decoding.md` | Not Applicable: RIFT (3860) explicitly excludes tail-augmented drafters (DFlash2/DSpark); its single MTP probe does not refute HiDraft. |
| K3 | `handoffs/active/kernel-champion-and-promotion.md` | Not Applicable / Declined: llama.cpp #34209 (3822) is RDNA2 gfx1032-only (champion CDNA2 crossovers are already earlier); NoCompiler (3823) targets RV64/AArch64/Thumb-2 with modeled llvm-mca cycles (no x86-64/AMDGCN); NVIDIA GTP (3824) + Megatron-LM (intake-112 re-encounter) is 12,288-GPU distributed training. |
| K4 | `handoffs/active/quantization-and-low-bit.md` | Declined: plasm (3816) lossy Q8_0->Q4_0 dense/LM-head repack and gfx1201-only kernels; Basalt (3818) Blackwell-only MXFP8 block-scaled PTX; EntQuant (3845) FP8 entropy rate (absent on MI210, 1.5-2x slower than BF16, NVIDIA nvCOMP-only). |
| K5 | `handoffs/active/eval-tower-program.md` | Knowledge-only / Declined: HySparse2 (3848) requires pretraining from scratch; @SethBurkart donor weight bank (intake-3841, stage1-unverified) is quarantined inline pretraining material with zero verified artifacts (zero metrics cited); Antinuous Monitor (3834) is a closed agent-monitoring product. |
| K6 | `handoffs/active/speech-and-multimodal.md` | Knowledge-only / Not Applicable: Familiar-1 (3837) has unreleased weights and unequal eval time limits (120s vs 750s; speech background only); Ideogram-4.6-dev (3838) is a 9B image-editing model with zero EPYC/MI210 text-serving priority. |

## Complete recommendation mapping

| Ledger row | Source or review | Retained recommendation | Terminal plan mapping |
|---|---|---|---|
| D10-01 | research/deep-dives/intake-20261210-dec10/d01-lxe-and-plasm-kernels.md, research/deep-dives/intake-20261210-dec10/w2a-rocm-dpp-and-moe-prs.md | Post-v12 only (after fdfabc802 v12 promotion): ISA-inspect gfx90a quantize_q8_1, topk-moe, and fattn-vec for ds_bpermute emitted by warp_reduce_max (ggml/src/ggml-cuda/common.cuh:543 @fdfabc802), and port AITER-style guarded width-32/64 DPP warp_reduce_max on an experimental branch with bit-exact max parity and ABBA decode timing. | P1 / MI210-DPP-WARP-REDUCE-MAX-1 |
| D10-02 | research/deep-dives/intake-20261210-dec10/d01-lxe-and-plasm-kernels.md, research/deep-dives/intake-20261210-dec10/w2a-rocm-dpp-and-moe-prs.md | Post-v12 only (after fdfabc802 v12 promotion): run a bounded MI210 Q8_0 bs=1 GEMV microbench testing whole-row wave ownership (YT in {4,8} rows over K, 4x 16B NT loads in flight) against eight_warp_q8_cdna2 across N in {2048,5120,248320}, and forward-port PR #33618 negative expert-ID skip conformance across local HIP MMVQ, ADD_ID, MMVF, and MMQ kernels on an experimental branch. | P1 / MI210-WVSPLITK-WHOLE-ROW-GEMV-1 |
| D10-03 | research/deep-dives/intake-20261210-dec10/d05-hidraft-dmtp-dfly2.md, research/deep-dives/intake-20261210-dec10/w2c-rift-longspark-dmtp-runtime.md, research/deep-dives/intake-20261210-dec10/w3a-dmtp-drafters-and-longspark.md | Run a zero-champion-contact offline long-context acceptance-ceiling probe on existing 2048-window DFlash2/DSpark GGUFs (32K-128K prefixes) comparing (a) incumbent 2048 window, (b) training-free 256-token window metadata override (dflash.attention.sliding_window=256 on a copied GGUF), and (c) HiDraft target-attention page selection (GPU-resident first; defer host-DRAM tier), and annotate INF50-FREELONG-DISTANCE-DIAG-1 that its 4K-32K NO-GO does not bound HiDraft. | P2 / INF50-HIDRAFT-AND-WIN256-PROBE-1 |
| D10-04 | research/deep-dives/intake-20261210-dec10/w2c-rift-longspark-dmtp-runtime.md, research/deep-dives/intake-20261210-dec10/w3a-dmtp-drafters-and-longspark.md | Run a zero-Colab-spend offline DMTP premise replay comparing native MTP vs stock DFlash2 vs released DMTP weights (Piggy12/Qwen3.8-27B-DMTP matching 81/83 stock DFlash2 tensors; plus Piggy12/Qwen3.8-next-120b-dmtp) on frozen shared prefixes, checking sliding-window config parity (unbounded vs 2048) and license provenance, and gating both a llama.cpp DFlash2T1LowRankResidualDraftModel converter/driver port and any heavier Qwen4-35B-A3B-dmtp HC/output-gate/MRoPE graph port. | P2 / INF50-DMTP-27B-AND-Q38FN-REPLAY-1 |
| D10-05 | research/deep-dives/intake-20261210-dec10/d01-lxe-and-plasm-kernels.md | Run an offline-only draft-head recall screen on captured Qwen4 draft hidden states comparing plasm's uniform 4-level 2-bit per-128-row chunk-winner screen + 256-row exact rescore against our SVD r=128 and FlashHead baselines (strictly draft head only; never approximate target LM head; rejects lossy Q8_0->Q4_0 repack). | P2 / INF50-PLASM-2BIT-HEAD-SCREEN-1 |
| D10-06 | research/deep-dives/intake-20261210-dec10/d02-nefon-basalt-llamampere.md, research/deep-dives/intake-20261210-dec10/d03-mine-entquant-signround-disagg.md | Run (a) an offline entropy-slack audit of our deployed Q8_0, Q4_K_M, and IQ4_XS GGUFs (dropping MINE/tANS immediately if entropy headroom < 1.5 bpw), (b) an isolated Basalt STQ PAIR1 trellis parity fixture (21 rates x 65,536 codewords + Zen 5 AVX-512 5120x2304 routed-expert microbench vs IQ2/MXFP4, keeping PAIR1 metadata distinct from EXL3 mul1/mcg), and (c) enforce INF-80 provenance separation across edited vs stock weights, whole-pack precision changes, and exact vs mode-biased drafting. | P3 / IQ-PAIR1-TRELLIS-AND-ENTROPY-AUDIT-1 |
| D10-07 | research/deep-dives/intake-20261210-dec10/d02-nefon-basalt-llamampere.md, research/deep-dives/intake-20261210-dec10/w2b-nefon-and-llamampere-resume.md, research/deep-dives/intake-20261210-dec10/w3b-dspark-mono-infrarsi-ckpt-abort.md | Before post-v12 cherry-pick of KPF-CKPT-THINNING-25592-RESTORE-1 (6d5698f0d), audit and add regression fixtures for (a) draft-path common_context_seq_rm abort parity and failed in-memory partial-state load fallback (fdfabc802 server-context.cpp:6196-6305), (b) Qwen4 >8K rolling-indexer raw-tail round-trip ownership (confirming no silent abort or drift across ring wrap), (c) optional byte-budget accounting including spare/in-flight buffers while strictly preserving pinned KPF/PFXC anchors, and (d) model-free full-system/tools prefix eligibility (>512 tokens, 2048-token boundaries). | P4 / KPF-INDEXER-ROLLBACK-AND-BYTE-BUDGET-1 |
| D10-08 | research/deep-dives/intake-20261210-dec10/d02-nefon-basalt-llamampere.md | Prototype bounded staged disk conversation save/restore reusing existing EPYC full-state/host-mirror serialization and explicit session ownership (Basalt v0.7.2 cooperative staging pattern), gating any adoption on unrelated-slot decode progress during slow writes, corrupt-file/ENOSPC/canceled-write rollback preserving the prior snapshot, and exact target/draft/recurrent round-trip parity. | P4 / KPF-STAGED-DISK-CONVERSATION-1 |
| D10-09 | research/deep-dives/intake-20261210-dec10/d06-video-kv-context-sparsity-socket-hysparse2.md, research/deep-dives/intake-20261210-dec10/d07-authoritykv-and-anchorkv.md, research/deep-dives/intake-20261210-dec10/w2d-kvtc-authoritykv-infrarsi-mcodestack.md | Port AuthorityKV's Apache-2.0 training-free protected/eligible/demoted tier-then-score ordering rule into the INF-59 KV-compaction evaluator (failing closed on out-of-range/missing orchestrator token offsets instead of silently dropping them, sorting kept indices by position, and preventing Lux/PHOTON pooling from mixing protected and untrusted spans), and add a matched-bytes SOCKET data-agnostic selector arm alongside QSA/LSA and Lux in the existing offline 27B KV frontier harness. | P5 / INF59-AUTHORITY-TIER-AND-SOCKET-SCREEN-1 |
| D10-10 | research/deep-dives/intake-20261210-dec10/d08-minimax-code-and-anydev-auto.md, research/deep-dives/intake-20261210-dec10/w2d-kvtc-authoritykv-infrarsi-mcodestack.md | Run a one-off non-inference audit of epyc-orchestrator request assembly enforcing MiniMax Code's Prefix/Window Freeze invariant (no volatile fields in stable prefix, admitted history and declared tool catalogs never rewritten between compactions, extra requests and tool-call errors counted alongside prompt tokens; zero CC-BY 3.0 mcode-stack files imported), and extend pinned-governance compaction evaluation with authentic orchestrator role/provenance untrusted-tool conflict spans. | P6 / CM-PREFIX-FREEZE-AND-AUTHORITY-AUDIT-1 |
| D10-11 | research/deep-dives/intake-20261210-dec10/w2d-kvtc-authoritykv-infrarsi-mcodestack.md, research/deep-dives/intake-20261210-dec10/w3b-dspark-mono-infrarsi-ckpt-abort.md | HIGH-PRIORITY BUGFIX: repair the verified EVL-14 EvoSkillQA admission defect in epyc-orchestrator@b79e4975 (which checks delta < -tau only on historical and cluster-adjacent partitions and admits candidates even when target drops 1->0), requiring a predeclared positive target improvement and fail-closed refusal on missing/invalid results; add InfraRSI-style independent confirmation re-run, measured A/A noise-floor calibration for tau, Reopen+Protect paired verifier replay cases, device/software-scoped experience provenance, and separate rejection classes (integration failure vs measured slowdown). | P7 / EVL14-TARGET-GUARD-AND-INFRARSI-GATE-1 |
| D10-12 | research/deep-dives/intake-20261210-dec10/d10-limit-fastsh-monitor-familiar-ideogram.md | Add a LIMIT-small (46 documents, all pairs) plus synonym-variant control cell to the REPL-EMB evaluation suite comparing BM25, EG2@256, EG2@768, RRF(BM25+EG2, RRF_K=60), and +reranker, verifying that RRF does not demote BM25-only hits relative to BM25 alone and slicing recall by lexical-overlap vs paraphrase. | P8 / REPL-EMB-LIMIT-RRF-CONTROL-1 |
| D10-13 | research/deep-dives/intake-20261210-dec10/d10-limit-fastsh-monitor-familiar-ideogram.md | Run a deterministic unit probe on broker_v6.py:1197 (communicate()) with a shell command that exits while a background child inherits stdout/stderr FDs (e.g. sleep 30 & echo done), and if it hangs until timeout apply bounded pipe-EOF/process-group cleanup without breaking normal streaming commands. | P8 / HARNESS-BROKER-STDOUT-FD-HANG-1 |
| D10-14 | research/deep-dives/intake-20261210-dec10/d05-hidraft-dmtp-dfly2.md, research/deep-dives/intake-20261210-dec10/d09-opera1-mimimo-uploop-gtp.md, research/deep-dives/intake-20261210-dec10/w2c-rift-longspark-dmtp-runtime.md | INF-89 Colab governance record: ZERO new Colab training jobs added today. DMTP premise check (P2) reuses released Piggy12 weights at zero training cost; record DMTP dual-anchor as a layout dependency for COLAB-DF2-BLOCK16-SWEEP-1 and COLAB-SELECTOR-FIT-1; keep LongSpark (3861/3870) and Opera-1 (3829, same-judge bias, no GPU-hours) monitor-only; Qwen4 own-harness RL remains BLOCKED (-8.00 pp NO_GO). | M1 |
| D10-15 | research/deep-dives/intake-20261210-dec10/d01-lxe-and-plasm-kernels.md, research/deep-dives/intake-20261210-dec10/d05-hidraft-dmtp-dfly2.md, research/deep-dives/intake-20261210-dec10/d09-opera1-mimimo-uploop-gtp.md, research/deep-dives/intake-20261210-dec10/w3b-dspark-mono-infrarsi-ckpt-abort.md | Monitor-only triggers for INF-50: (a) HiDraft (3825/3826) public code release; (b) post-v12 Wave 40 DSpark layer-launch profile on gfx90a before any vLLM #62131 (3871) BF16/Q8 mono-fusion prototype; (c) MiMiMo (3830) and UpLoop (3849) looped-LM weights under existing M1 K0 parity gate; (d) DFly2 (intake-2988/2999 re-encounter) native-sparse drafter design reference; (e) plasm (3816) 12-CCD L3-sharded CPU drafter sizing note (conflicts with NPS4 96 MiB quarter-socket L3). | M2 |
| D10-16 | research/deep-dives/intake-20261210-dec10/d02-nefon-basalt-llamampere.md, research/deep-dives/intake-20261210-dec10/d04-llamacpp-prs-and-nocompiler.md, research/deep-dives/intake-20261210-dec10/w2a-rocm-dpp-and-moe-prs.md | Monitor post-v12 upstream HIP/MoE/PLE items: (a) llama.cpp #33963/#32076 (3820/3855) in-graph MoE cache (currently excludes HIP; requires minimal HIP mapped-host publish/complete litmus first); (b) llama.cpp #34164 (3821) Qwen4 PLE direct depthwise conv (frozen HIP path requires F32 vs our shifted-sum PLE); (c) vLLM #60731 (3852) gfx942 FP8 mono-layer fallback patterns (CDNA2 has no FP8); (d) nefon PR #2 (3850) wave32 EXL3 shim reference (revisit only if native CDNA2 MFMA EXL3-4 screen is prioritized). | M3 |
| D10-17 | research/deep-dives/intake-20261210-dec10/d06-video-kv-context-sparsity-socket-hysparse2.md, research/deep-dives/intake-20261210-dec10/d07-authoritykv-and-anchorkv.md, research/deep-dives/intake-20261210-dec10/w2d-kvtc-authoritykv-infrarsi-mcodestack.md | Monitor-only triggers for INF-59: (a) KVTC (3864) storage-only PCA transform coding (reopen ONLY if KV save/restore/offload bytes become a measured bottleneck; 20x is vs FP16, ~5-6x vs q4_0); (b) Context Sparsity (3840, batch-1 indexer gain is 1.46x, not 10x); (c) AnchorKV (3844) harm-anchor soft penalty secondary to AuthorityKV hard tiers. | M4 |
| D10-18 | research/deep-dives/intake-20261210-dec10/d02-nefon-basalt-llamampere.md, research/deep-dives/intake-20261210-dec10/w2b-nefon-and-llamampere-resume.md | Monitor-only triggers for KPF: (a) nefon (3817/3856/3857) --session-resume 134K passkey recall (PR #4 re-enabled PHOTON end-checkpoint without explicit --session-resume proof); (b) llamAmpere (3851) mmproj rotation and spare-plan allocation fallback; (c) preserve completed KPF-CKPT-THINNING-25592-RESTORE-1 (6d5698f0d) without reopening general thinning. | M5 |
| D10-19 | research/deep-dives/intake-20261210-dec10/d03-mine-entquant-signround-disagg.md | Monitor-only for INF-80: SignRoundV2 (3846, pre-tuning re-derives llama.cpp imatrix with no GGUF/KLD proof) and Disaggregated Quantization (intake-2467 re-encounter; FP4 absent on MI210, quality leg already measured by NEW-13). | M6 |
| D10-20 | research/deep-dives/intake-20261210-dec10/d06-video-kv-context-sparsity-socket-hysparse2.md | NO-GO / Declined: video-memory-ctf (3827) ships no codec code and no license, X-thread AV1 12.78x / JPEG 6.80x / 268 ms figures are absent from repo, and Zen 5 4T AV1 decode (~0.24 GB/s) is orders of magnitude below the ~36 GB/s needed to beat MI210 H2D transfer. | K1 |
| D10-21 | research/deep-dives/intake-20261210-dec10/w2c-rift-longspark-dmtp-runtime.md | Not Applicable: RIFT (3860) explicitly excludes tail-augmented drafters (DFlash2/DSpark); its single MTP probe does not refute HiDraft. | K2 |
| D10-22 | research/deep-dives/intake-20261210-dec10/d04-llamacpp-prs-and-nocompiler.md, research/deep-dives/intake-20261210-dec10/d09-opera1-mimimo-uploop-gtp.md | Not Applicable / Declined: llama.cpp #34209 (3822) is RDNA2 gfx1032-only (champion CDNA2 crossovers are already earlier); NoCompiler (3823) targets RV64/AArch64/Thumb-2 with modeled llvm-mca cycles (no x86-64/AMDGCN); NVIDIA GTP (3824) + Megatron-LM (intake-112 re-encounter) is 12,288-GPU distributed training. | K3 |
| D10-23 | research/deep-dives/intake-20261210-dec10/d01-lxe-and-plasm-kernels.md, research/deep-dives/intake-20261210-dec10/d02-nefon-basalt-llamampere.md, research/deep-dives/intake-20261210-dec10/d03-mine-entquant-signround-disagg.md | Declined: plasm (3816) lossy Q8_0->Q4_0 dense/LM-head repack and gfx1201-only kernels; Basalt (3818) Blackwell-only MXFP8 block-scaled PTX; EntQuant (3845) FP8 entropy rate (absent on MI210, 1.5-2x slower than BF16, NVIDIA nvCOMP-only). | K4 |
| D10-24 | research/deep-dives/intake-20261210-dec10/d06-video-kv-context-sparsity-socket-hysparse2.md, research/deep-dives/intake-20261210-dec10/d10-limit-fastsh-monitor-familiar-ideogram.md | Knowledge-only / Declined: HySparse2 (3848) requires pretraining from scratch; @SethBurkart donor weight bank (intake-3841, stage1-unverified) is quarantined inline pretraining material with zero verified artifacts (zero metrics cited); Antinuous Monitor (3834) is a closed agent-monitoring product. | K5 |
| D10-25 | research/deep-dives/intake-20261210-dec10/d10-limit-fastsh-monitor-familiar-ideogram.md | Knowledge-only / Not Applicable: Familiar-1 (3837) has unreleased weights and unequal eval time limits (120s vs 750s; speech background only); Ideogram-4.6-dev (3838) is a 9B image-editing model with zero EPYC/MI210 text-serving priority. | K6 |

## Stage-3 filing payload

```json
{
  "format_version": 2,
  "entry_updates": [
    {
      "id": "intake-3815",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / MI210-DPP-WARP-REDUCE-MAX-1 and MI210-WVSPLITK-WHOLE-ROW-GEMV-1 test gfx90a DPP warp_reduce_max and whole-row Q8_0 GEMV post-v12."
      ]
    },
    {
      "id": "intake-3816",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / INF50-PLASM-2BIT-HEAD-SCREEN-1 screens uniform 2-bit chunk-winner draft head offline; M2 logs NPS4 L3 note; K4 declines lossy Q8_0->Q4_0 repack and gfx1201 kernels."
      ]
    },
    {
      "id": "intake-3817",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / KPF-INDEXER-ROLLBACK-AND-BYTE-BUDGET-1 adds >512-tok prefix eligibility fixtures; M5 monitors --session-resume 134K recall; P3 enforces edited-vs-stock weight provenance."
      ]
    },
    {
      "id": "intake-3818",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md",
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 / IQ-PAIR1-TRELLIS-AND-ENTROPY-AUDIT-1 tests PAIR1 trellis on Zen 5; P4 / KPF-STAGED-DISK-CONVERSATION-1 prototypes staged disk persistence; K4 declines Blackwell MXFP8."
      ]
    },
    {
      "id": "intake-3819",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 / IQ-PAIR1-TRELLIS-AND-ENTROPY-AUDIT-1 runs offline GGUF entropy-slack audit gating any MI210 tANS work (drop if slack < 1.5 bpw)."
      ]
    },
    {
      "id": "intake-3820",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 monitors llama.cpp #33963 in-graph MoE cache (CUDA-only; requires HIP mapped-host publish/complete litmus before any port)."
      ]
    },
    {
      "id": "intake-3821",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 monitors llama.cpp #34164 Qwen4 PLE direct depthwise conv (frozen HIP direct conv requires F32 vs champion shifted-sum PLE)."
      ]
    },
    {
      "id": "intake-3822",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K3 declines llama.cpp #34209 (RDNA2 gfx1032-only crossover; champion CDNA2 crossovers are already earlier)."
      ]
    },
    {
      "id": "intake-3823",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K3 declines NoCompiler v0.1.5 (RV64/AArch64/Thumb-2 only, modeled llvm-mca cycles; no x86-64/AMDGCN)."
      ]
    },
    {
      "id": "intake-3824",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K3 retains NVIDIA GTP (2611.32057v2) as distributed 12,288-GPU training knowledge; no single-MI210 serving value."
      ]
    },
    {
      "id": "intake-3825",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / INF50-HIDRAFT-AND-WIN256-PROBE-1 screens HiDraft GPU-resident page selection offline on our 2048-window DFlash2 GGUFs; M2 watches public code release."
      ]
    },
    {
      "id": "intake-3826",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 monitors sharar-project/HiDraft (da801a4 contains no implementation code yet) while P2 runs the offline ceiling probe."
      ]
    },
    {
      "id": "intake-3827",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1 records NO-GO on video-memory-ctf as a cold-KV codec (no codec code/license; Zen 5 AV1 decode ~0.24 GB/s << ~36 GB/s H2D breakeven)."
      ]
    },
    {
      "id": "intake-3828",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/context-and-token-economy.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 / CM-PREFIX-FREEZE-AND-AUTHORITY-AUDIT-1 audits epyc-orchestrator request assembly against MiniMax Code's Prefix/Window Freeze invariant."
      ]
    },
    {
      "id": "intake-3829",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1 monitors Opera-1 under INF-89 with zero Colab spend (same Astra judge trains/evaluates, no GPU-hours or open artifacts)."
      ]
    },
    {
      "id": "intake-3830",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 monitors MiMiMo (700B HySparse2 looped experts) under existing speculative-decoding M1 K0 parity gate."
      ]
    },
    {
      "id": "intake-3831",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md",
        "handoffs/active/context-and-token-economy.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / INF59-AUTHORITY-TIER-AND-SOCKET-SCREEN-1 ports hard authority-tier keep-set ordering; P6 adds authentic untrusted-tool conflict spans."
      ]
    },
    {
      "id": "intake-3832",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P7 / EVL14-TARGET-GUARD-AND-INFRARSI-GATE-1 incorporates Reopen+Protect paired replay and separate integration-vs-slowdown verifier rejection accounting."
      ]
    },
    {
      "id": "intake-3833",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P7 / EVL14-TARGET-GUARD-AND-INFRARSI-GATE-1 notes Anydev-Auto blog companion findings on hand-tuned verifier evolution."
      ]
    },
    {
      "id": "intake-3834",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K5 retains Antinuous Monitor as closed agent-monitoring product context; no actionable EPYC harness task."
      ]
    },
    {
      "id": "intake-3835",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P8 / HARNESS-BROKER-STDOUT-FD-HANG-1 probes broker_v6.py:1197 inherited-stdout-FD hang surfaced by fastsh's pipe-stall pattern."
      ]
    },
    {
      "id": "intake-3836",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P8 / REPL-EMB-LIMIT-RRF-CONTROL-1 adds LIMIT-small 46-doc combinatorial + synonym control cell comparing BM25, EG2@256/768, and RRF_K=60."
      ]
    },
    {
      "id": "intake-3837",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K6 retains Familiar-1 as speech-lane background only (weights unreleased; unequal eval limits 120s vs 750s)."
      ]
    },
    {
      "id": "intake-3838",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K6 declines Ideogram-4.6-dev (9B image-editing model; zero EPYC/MI210 text-serving priority)."
      ]
    },
    {
      "id": "intake-3839",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / KPF-INDEXER-ROLLBACK-AND-BYTE-BUDGET-1 audits Qwen4 hybrid checkpoint/indexer rollback parity and version-scoped provenance."
      ]
    },
    {
      "id": "intake-3840",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M4 monitors Inference Time Context Sparsity (batch-1 indexer speedup is 1.46x, not 10x; H100 kernels)."
      ]
    },
    {
      "id": "intake-3841",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K5 retains inline @SethBurkart donor weight bank as quarantined stage1-unverified pretraining context (zero numbers cited in plan)."
      ]
    },
    {
      "id": "intake-3842",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/context-and-token-economy.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 / CM-PREFIX-FREEZE-AND-AUTHORITY-AUDIT-1 grounds Prefix/Window Freeze and tool-catalog stability in MiniMax Code tech report (2612.13801v1)."
      ]
    },
    {
      "id": "intake-3843",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / INF50-DMTP-27B-AND-Q38FN-REPLAY-1 replays released DMTP drafter weights offline at zero Colab cost; M1 logs COLAB-DF2 layout dependency."
      ]
    },
    {
      "id": "intake-3844",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M4 monitors AnchorKV soft harm-anchor penalty secondary to AuthorityKV's hard orchestrator-metadata tier rule (P5)."
      ]
    },
    {
      "id": "intake-3845",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K4 declines EntQuant (FP8 entropy rate absent on MI210, 1.5-2x slower than BF16, NVIDIA nvCOMP-only)."
      ]
    },
    {
      "id": "intake-3846",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M6 monitors SignRoundV2 (pre-tuning re-derives llama.cpp imatrix; no GGUF/KLD proof)."
      ]
    },
    {
      "id": "intake-3847",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / INF59-AUTHORITY-TIER-AND-SOCKET-SCREEN-1 adds SOCKET data-agnostic selector arm to the existing offline 27B KV frontier harness."
      ]
    },
    {
      "id": "intake-3848",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K5 retains HySparse2 as pretraining-from-scratch architecture context; no post-hoc serving port."
      ]
    },
    {
      "id": "intake-3849",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 monitors UpLoop (Qwen3-4B SFT ~13B tokens, unreleased code) under speculative-decoding M1."
      ]
    },
    {
      "id": "intake-3850",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 monitors nefon PR #2 wave32 HIP shim as reference only; P4 tests >512-tok prefix-pinning contract where PR #2 description was overturned."
      ]
    },
    {
      "id": "intake-3851",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / KPF-INDEXER-ROLLBACK-AND-BYTE-BUDGET-1 audits rolling-indexer raw-tail round-trip and soft byte-budget pin-preservation; M5 monitors mmproj rotation."
      ]
    },
    {
      "id": "intake-3852",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 monitors vLLM #60731 gfx942 FP8 mono-layer fallback patterns (CDNA2 lacks FP8); P1 evaluates non-FP8 gfx90a GEMV/DPP primitives."
      ]
    },
    {
      "id": "intake-3853",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / MI210-DPP-WARP-REDUCE-MAX-1 uses ROCm/aiter hip_reduce.h DPP reduction patterns to settle common.cuh:543 warp_reduce_max post-v12."
      ]
    },
    {
      "id": "intake-3854",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / MI210-WVSPLITK-WHOLE-ROW-GEMV-1 forward-ports llama.cpp #33618 negative expert-ID skip semantics across HIP MoE kernels post-v12."
      ]
    },
    {
      "id": "intake-3855",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 monitors llama.cpp #32076 CPU-share in-graph MoE follow-on (explicitly disables backend API under HIP; requires HIP litmus first)."
      ]
    },
    {
      "id": "intake-3856",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M5 monitors nefon PR #1 host-ring ancestor/refinement validity contract (second-reader NO on claim 1 excluded from plan proof)."
      ]
    },
    {
      "id": "intake-3857",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M5 monitors nefon PR #4 PHOTON end-checkpoint re-enable until explicit --session-resume 134K passkey recall is reproduced."
      ]
    },
    {
      "id": "intake-3858",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 / IQ-PAIR1-TRELLIS-AND-ENTROPY-AUDIT-1 enforces provenance separation of llamAmpere v0.8.2.2 mode-biased MTP vs exact DFlash2 and single-vs-aggregate rates."
      ]
    },
    {
      "id": "intake-3859",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / KPF-INDEXER-ROLLBACK-AND-BYTE-BUDGET-1 adds partial-cache seq_rm refusal fallback and hybrid/indexer divergence regression before post-v12 cherry-pick."
      ]
    },
    {
      "id": "intake-3860",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K2 marks RIFT not_applicable to DFlash2/DSpark (explicitly excludes tail-augmented drafters; single MTP probe does not refute HiDraft)."
      ]
    },
    {
      "id": "intake-3861",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / INF50-HIDRAFT-AND-WIN256-PROBE-1 tests training-free 256-token window arm; M1 defers trained LongSpark (second-reader NO on claim 3 excluded from plan proof)."
      ]
    },
    {
      "id": "intake-3862",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / INF50-DMTP-27B-AND-Q38FN-REPLAY-1 replays Apache-2.0 Piggy12/Qwen3.8-next-120b-dmtp offline against stock DFlash2 and native MTP at zero Colab cost."
      ]
    },
    {
      "id": "intake-3863",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / INF50-DMTP-27B-AND-Q38FN-REPLAY-1 documents sglang-dmtp runtime/adapter seam (second-reader NO on claim 3 excluded from plan proof)."
      ]
    },
    {
      "id": "intake-3864",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M4 defers KVTC storage-only PCA transform coding unless KV save/restore/offload bytes become a measured bottleneck (~5-6x vs q4_0)."
      ]
    },
    {
      "id": "intake-3865",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / INF59-AUTHORITY-TIER-AND-SOCKET-SCREEN-1 ports AuthorityKV Apache-2.0 tier rule while fixing its silent out-of-range index drop to fail closed."
      ]
    },
    {
      "id": "intake-3866",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P7 / EVL14-TARGET-GUARD-AND-INFRARSI-GATE-1 adopts InfraRSI confirmation re-run, A/A noise-floor calibration, and cross-device-scoped experience provenance."
      ]
    },
    {
      "id": "intake-3867",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/context-and-token-economy.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 / CM-PREFIX-FREEZE-AND-AUTHORITY-AUDIT-1 uses mcode-stack's prefix-cache checklist principles for request-assembly audit without importing CC-BY 3.0 files."
      ]
    },
    {
      "id": "intake-3868",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / INF50-DMTP-27B-AND-Q38FN-REPLAY-1 gates the heavier Qwen4-35B-A3B-dmtp (Apache-2.0; requires HC/output-gate/MRoPE drafter graph) on an offline premise win."
      ]
    },
    {
      "id": "intake-3869",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / INF50-DMTP-27B-AND-Q38FN-REPLAY-1 prioritizes Piggy12/Qwen3.8-27B-DMTP (81/83 stock DFlash2 tensors; check missing license and sliding-window parity) offline first."
      ]
    },
    {
      "id": "intake-3870",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / INF50-HIDRAFT-AND-WIN256-PROBE-1 adopts the zero-training 256-token DFlash2/DSpark GGUF metadata override; M1 keeps trained LongSpark MIT code monitor-only."
      ]
    },
    {
      "id": "intake-3871",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 monitors vLLM #62131 DSpark draft-layer mono fusion pending post-v12 gfx90a Wave 40 DSpark launch profiling (diff omits grid/LDS allocation)."
      ]
    },
    {
      "id": "intake-3872",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P7 / EVL14-TARGET-GUARD-AND-INFRARSI-GATE-1 fixes the verified EVL-14 target-drop bug in epyc-orchestrator@b79e4975 and imports InfraRSI verifier patterns."
      ]
    },
    {
      "id": "intake-3873",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / KPF-INDEXER-ROLLBACK-AND-BYTE-BUDGET-1 directly addresses llamAmpere #171 Qwen4 >8K rolling-indexer partial-cache seq_rm abort and draft-path parity."
      ]
    }
  ],
  "opportunity_reviews": {
    "P1": {
      "project_objective": "Post-v12 MI210 gfx90a decode kernel micro-optimizations (INF-65/INF-82) and HIP MoE negative expert-ID conformance without touching frozen v12 champion fdfabc802.",
      "implementation_ref": "epyc-llama@fdfabc802: ggml/src/ggml-cuda/common.cuh:543 (warp_reduce_max), mmvq.cu (eight_warp_q8_cdna2), mmq.cu",
      "gap": "warp_reduce_max on HIP still emits ds_bpermute shuffle loops (unlike our already-DPP warp_reduce_sum), Q8_0 bs=1 GEMV splits K across 8 warps instead of whole-row waves, and HIP MoE kernels lack complete negative expert-ID skip conformance.",
      "operational_change": "Post-v12 experimental ISA audit + DPP warp_reduce_max port, bounded whole-row Q8_0 GEMV microbench, and deterministic PR #33618 negative-ID skip conformance.",
      "benefit_direction": "positive",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "Strictly post-v12 (after fdfabc802 promotion); stop-on-answer ISA/ABBA gates with bit-exact parity and 0-spill checks.",
      "closure_basis": "Filed post-v12 checkboxes MI210-DPP-WARP-REDUCE-MAX-1 and MI210-WVSPLITK-WHOLE-ROW-GEMV-1."
    },
    "P2": {
      "project_objective": "Improve long-context speculative decoding acceptance and draft speed on Qwen3.8-27B, Q38FN, and Qwen4-35B-A3B at zero Colab training cost (INF-50).",
      "implementation_ref": "epyc-llama@fdfabc802 DFlash2/DSpark loader and 2048-window drafter GGUFs; handoffs/active/speculative-decoding.md",
      "gap": "Sliding-window drafters lose acceptance at 32K-128K; we have not tested HiDraft GPU-resident page selection, training-free 256-token window override, released Piggy12 DMTP weights (27B/Q38FN), or uniform 2-bit draft-head screening vs SVD r=128/FlashHead.",
      "operational_change": "Run three zero-champion-contact offline probes (HiDraft+win256 ceiling, released 27B/Q38FN DMTP premise replay, plasm 2-bit draft-head recall screen) gating any runtime port.",
      "benefit_direction": "positive",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Zero-champion-contact offline CPU/torch probes; zero Colab training spend; strict draft-head-only boundary for 2-bit screening.",
      "closure_basis": "Filed boxes INF50-HIDRAFT-AND-WIN256-PROBE-1, INF50-DMTP-27B-AND-Q38FN-REPLAY-1, and INF50-PLASM-2BIT-HEAD-SCREEN-1."
    },
    "P3": {
      "project_objective": "Evaluate fractional-bpw Zen 5 trellis quantization (PAIR1), verify whether deployed GGUFs have entropy-coding slack for MINE/tANS, and tighten INF-80 provenance controls (INF-80).",
      "implementation_ref": "epyc-llama@fdfabc802 ggml-cpu/exl3.cpp, iqk_gemm_ktquants.cpp; handoffs/active/quantization-and-low-bit.md",
      "gap": "Deployed GGUF entropy slack is unmeasured (MI210 ALU/BW ratio 0.99 requires >=1.5 bpw slack); Basalt PAIR1 pair-major fractional trellis differs from our mul1/mcg EXL3; multi-variable external packs blur provenance.",
      "operational_change": "Run offline GGUF entropy-slack audit (drop MINE if <1.5 bpw), isolated PAIR1 21x65536 codeword + Zen 5 AVX-512 single-expert screen, and INF-80 provenance separation.",
      "benefit_direction": "positive",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Zero-champion-contact offline/fixture benchmarks on Zen 5 spare cores; keep PAIR1 metadata distinct from EXL3.",
      "closure_basis": "Filed box IQ-PAIR1-TRELLIS-AND-ENTROPY-AUDIT-1."
    },
    "P4": {
      "project_objective": "Harden Qwen4 hybrid checkpoint rollback before post-v12 cherry-pick of 6d5698f0d and prototype non-stalling staged disk conversation persistence (RTG-58 / KPF).",
      "implementation_ref": "epyc-llama@fdfabc802 and 6d5698f0d tools/server/server-context.cpp:4823-4945, 6196-6305; src/llama-memory-hybrid-idx.cpp:385-419",
      "gap": "Frozen draft-path seq_rm still aborts on refusal, failed in-memory partial-state load still aborts, 6d5698f0d omits >8K rolling-indexer raw-tail checks and soft byte-budget pin guards, and disk slot-save/restore is inline.",
      "operational_change": "Add deterministic draft/indexer rollback, >8K ring-wrap, byte-budget pin-preservation, and >512-tok prefix-eligibility fixtures plus a fault-tested staged disk conversation prototype.",
      "benefit_direction": "positive",
      "owner": "handoffs/active/kv-cache-program.md",
      "execution_conditions": "Experimental branch off fdfabc802/6d5698f0d without touching frozen v12 or reopening general checkpoint thinning.",
      "closure_basis": "Filed boxes KPF-INDEXER-ROLLBACK-AND-BYTE-BUDGET-1 and KPF-STAGED-DISK-CONVERSATION-1."
    },
    "P5": {
      "project_objective": "Protect system/tool-policy spans from KV-compaction instruction reversals and expand our offline 27B KV selector frontier with data-agnostic SOCKET (INF-59).",
      "implementation_ref": "epyc-inference-research INF-59 KV-compaction evaluator and 27B offline frontier harness; handoffs/active/long-context-program.md",
      "gap": "Current INF-59 compaction/pooling has no orchestrator-provenance authority tier (leaving policy spans vulnerable to eviction reversals), AuthorityKV's reference wrapper silently drops out-of-range indices, and SOCKET has not been screened vs QSA/LSA/Lux.",
      "operational_change": "Port AuthorityKV's standalone tier-then-score rule with fail-closed offset validation and authority-boundary pooling guards, plus add a matched-bytes SOCKET column to the 27B offline frontier harness.",
      "benefit_direction": "positive",
      "owner": "handoffs/active/long-context-program.md",
      "execution_conditions": "Zero-champion-contact offline evaluator updates on Zen 5 spare cores.",
      "closure_basis": "Filed box INF59-AUTHORITY-TIER-AND-SOCKET-SCREEN-1."
    },
    "P6": {
      "project_objective": "Eliminate prefix-cache invalidation tax in epyc-orchestrator request assembly and evaluate untrusted-tool compaction conflicts (RTG-08).",
      "implementation_ref": "epyc-orchestrator src/context/; handoffs/active/context-and-token-economy.md",
      "gap": "Our prior in-place compaction arm lost -11.58 pp vs append-only; request assembly has not been audited against MiniMax Code's Prefix/Window Freeze invariant or authentic untrusted-tool role/provenance conflict spans.",
      "operational_change": "Run a non-inference request-assembly prefix-freeze audit and add authentic untrusted-tool provenance conflict fixtures (without importing any CC-BY 3.0 mcode-stack files).",
      "benefit_direction": "positive",
      "owner": "handoffs/active/context-and-token-economy.md",
      "execution_conditions": "Zero-inference audit + deterministic pytest/ruff in epyc-orchestrator; strict license firewall against CC-BY 3.0 assets.",
      "closure_basis": "Filed box CM-PREFIX-FREEZE-AND-AUTHORITY-AUDIT-1."
    },
    "P7": {
      "project_objective": "Fix a verified target-score-drop admission bug in EVL-14 EvoSkillQA and add InfraRSI noise-calibrated verification guards (EVL-14).",
      "implementation_ref": "epyc-orchestrator@b79e4975 scripts/autopilot/skill_efficacy_paired_ab.py; handoffs/active/eval-tower-program.md",
      "gap": "The newly landed EVL-14 gate checks delta < -tau only on historical and cluster-adjacent partitions — allowing a candidate whose target score drops 1->0 to be admitted! It also lacks independent confirmation re-run, measured A/A noise floor, and Reopen/Protect verifier replay.",
      "operational_change": "Require positive target-delta and fail-closed refusal on missing/invalid results, plus layer InfraRSI confirmation re-run, measured A/A noise calibration, Reopen/Protect replay, and device/software-scoped experience provenance.",
      "benefit_direction": "positive",
      "owner": "handoffs/active/eval-tower-program.md",
      "execution_conditions": "Immediate non-inference S3 bugfix + deterministic pytest/ruff coverage.",
      "closure_basis": "Filed high-priority bugfix box EVL14-TARGET-GUARD-AND-INFRARSI-GATE-1."
    },
    "P8": {
      "project_objective": "Guard REPL-EMB hybrid retrieval against embedding-dimension ceiling / RRF demotion and eliminate inherited-stdout-FD hangs in broker_v6 (EVL-10 / UFH-01).",
      "implementation_ref": "epyc-orchestrator REPL-EMB eval + scripts/session/broker_v6.py:1197; handoffs/active/memory-program.md and harness-program.md",
      "gap": "REPL-EMB lacks a combinatorial LIMIT-small control checking EG2@256 vs EG2@768 and whether RRF_K=60 demotes BM25-only hits; broker_v6.py:1197 communicate() may hang when a background child inherits stdout/stderr FDs.",
      "operational_change": "Add LIMIT-small + synonym control cell to REPL-EMB and run a deterministic inherited-FD hang probe/fix on broker_v6.py:1197.",
      "benefit_direction": "positive",
      "owner": "handoffs/active/memory-program.md",
      "execution_conditions": "Zero-inference S3 unit/eval tasks with targeted pytest + ruff.",
      "closure_basis": "Filed boxes REPL-EMB-LIMIT-RRF-CONTROL-1 and HARNESS-BROKER-STDOUT-FD-HANG-1."
    },
    "M1": {
      "project_objective": "Preserve INF-89 Colab training budget discipline across Dec 10 sources.",
      "implementation_ref": "handoffs/active/colab-training-program.md",
      "gap": "LongSpark requires retraining, Opera-1 discloses no GPU-hours and has same-judge bias, and DMTP can be screened with released weights first.",
      "operational_change": "Monitor-only governance: add zero new Colab jobs today; record DMTP dual-anchor layout dependency on existing DF2/selector rows.",
      "benefit_direction": "neutral",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Reopen only if offline P2 probes clear acceptance gates or Opera-1/LongSpark publish open reproducible costed artifacts.",
      "closure_basis": "Monitor record M1."
    },
    "M2": {
      "project_objective": "Track speculative-decoding code/weight releases and post-v12 DSpark launch profiling without premature ports.",
      "implementation_ref": "handoffs/active/speculative-decoding.md",
      "gap": "HiDraft repo has no code, vLLM #62131 diff lacks grid/LDS allocation, MiMiMo/UpLoop lack compatible serving weights, DFly2 needs natively sparse targets, and plasm's 12-CCD L3 conflicts with NPS4.",
      "operational_change": "Monitor-only triggers under INF-50.",
      "benefit_direction": "neutral",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Trigger only on code/weight publication or post-v12 gfx90a Wave 40 DSpark profiling.",
      "closure_basis": "Monitor record M2."
    },
    "M3": {
      "project_objective": "Track upstream HIP/MoE/PLE kernel PRs whose prerequisites are not yet met on MI210 gfx90a.",
      "implementation_ref": "handoffs/active/kernel-champion-and-promotion.md",
      "gap": "#33963/#32076 exclude HIP, #34164 HIP direct conv requires F32, vLLM #60731 relies on gfx942 FP8, and nefon PR #2 is wave32 emulation.",
      "operational_change": "Monitor-only post-v12 triggers.",
      "benefit_direction": "neutral",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "Reopen only post-v12 when HIP mapped-host litmus or native CDNA2 MFMA EXL3 need is established.",
      "closure_basis": "Monitor record M3."
    },
    "M4": {
      "project_objective": "Track storage-only KV transform coding and secondary sparsity/safety ideas under INF-59.",
      "implementation_ref": "handoffs/active/long-context-program.md",
      "gap": "KVTC only helps storage/transfer (~5-6x vs q4_0), Context Sparsity batch-1 indexer gain is 1.46x, and AnchorKV is weaker than hard AuthorityKV tiers.",
      "operational_change": "Monitor-only triggers.",
      "benefit_direction": "neutral",
      "owner": "handoffs/active/long-context-program.md",
      "execution_conditions": "Reopen KVTC only if KV save/restore/offload bytes become a measured bottleneck.",
      "closure_basis": "Monitor record M4."
    },
    "M5": {
      "project_objective": "Track external hybrid resume/lifecycle references without duplicating closed thinning work.",
      "implementation_ref": "handoffs/active/kv-cache-program.md",
      "gap": "nefon PR #4 left --session-resume 134K recall unverified; llamAmpere mmproj rotation and spare-plan fallback lack a current EPYC consumer.",
      "operational_change": "Monitor-only triggers while preserving closed KPF-CKPT-THINNING-25592-RESTORE-1.",
      "benefit_direction": "neutral",
      "owner": "handoffs/active/kv-cache-program.md",
      "execution_conditions": "Reopen only on explicit resume reproduction or multimodal projector VRAM pressure.",
      "closure_basis": "Monitor record M5."
    },
    "M6": {
      "project_objective": "Track non-GGUF quantization calibration and phase-split precision references.",
      "implementation_ref": "handoffs/active/quantization-and-low-bit.md",
      "gap": "SignRoundV2 lacks GGUF/KLD proof over imatrix; Disaggregated Quantization relies on FP4 absent on MI210 and its quality leg was already tested by NEW-13.",
      "operational_change": "Monitor-only.",
      "benefit_direction": "neutral",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Reopen only if GGUF KLD beats imatrix or FP4 hardware enters the fleet.",
      "closure_basis": "Monitor record M6."
    },
    "K1": {
      "project_objective": "Prevent wasted effort on cold-KV image/video codecs.",
      "implementation_ref": "handoffs/active/long-context-program.md",
      "gap": "video-memory-ctf has no codec code, no license, unverified X-thread numbers, and Zen 5 AV1 decode (~0.24 GB/s) is ~150x too slow to beat MI210 H2D copy.",
      "operational_change": "Closed NO-GO.",
      "benefit_direction": "none",
      "owner": "handoffs/active/long-context-program.md",
      "execution_conditions": "Closed.",
      "closure_basis": "Closure record K1."
    },
    "K2": {
      "project_objective": "Exclude incompatible speculative-decoding methods.",
      "implementation_ref": "handoffs/active/speculative-decoding.md",
      "gap": "RIFT explicitly excludes tail-augmented drafters like DFlash2/DSpark.",
      "operational_change": "Closed not_applicable.",
      "benefit_direction": "none",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Closed.",
      "closure_basis": "Closure record K2."
    },
    "K3": {
      "project_objective": "Exclude non-applicable hardware/training-scale items from EPYC kernel backlog.",
      "implementation_ref": "handoffs/active/kernel-champion-and-promotion.md",
      "gap": "#34209 is RDNA2-only, NoCompiler excludes x86-64/AMDGCN, and NVIDIA GTP/Megatron-LM targets 12,288-GPU training.",
      "operational_change": "Closed not_applicable / knowledge-only.",
      "benefit_direction": "none",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "Closed.",
      "closure_basis": "Closure record K3."
    },
    "K4": {
      "project_objective": "Decline hardware-mismatched or lossy quantization schemes.",
      "implementation_ref": "handoffs/active/quantization-and-low-bit.md",
      "gap": "plasm Q8_0->Q4_0 repack is lossy and kernels are gfx1201-only; Basalt MXFP8 is Blackwell PTX-only; EntQuant requires FP8/nvCOMP and is 1.5-2x slower than BF16.",
      "operational_change": "Closed declined.",
      "benefit_direction": "none",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Closed.",
      "closure_basis": "Closure record K4."
    },
    "K5": {
      "project_objective": "Keep pretraining-only, quarantined unverified, and closed-product sources out of active backlogs.",
      "implementation_ref": "handoffs/active/eval-tower-program.md",
      "gap": "HySparse2 is pretraining-only; inline @SethBurkart (intake-3841) is stage1-unverified with no artifacts; Antinuous Monitor is a closed product.",
      "operational_change": "Closed knowledge-only / declined.",
      "benefit_direction": "none",
      "owner": "handoffs/active/eval-tower-program.md",
      "execution_conditions": "Closed.",
      "closure_basis": "Closure record K5."
    },
    "K6": {
      "project_objective": "Exclude out-of-scope speech and image-editing items from text-serving queue.",
      "implementation_ref": "handoffs/active/speech-and-multimodal.md",
      "gap": "Familiar-1 has unreleased weights and unequal eval limits; Ideogram-4.6-dev is a 9B image editor.",
      "operational_change": "Closed knowledge-only / not_applicable.",
      "benefit_direction": "none",
      "owner": "handoffs/active/speech-and-multimodal.md",
      "execution_conditions": "Closed.",
      "closure_basis": "Closure record K6."
    }
  },
  "opportunity_scan": [
    {
      "scan_id": "SCAN-D10-01",
      "source_ref": "research/deep-dives/intake-20261210-dec10/d01-lxe-and-plasm-kernels.md, research/deep-dives/intake-20261210-dec10/w2a-rocm-dpp-and-moe-prs.md",
      "implementation_ref": "epyc-llama@fdfabc802: ggml/src/ggml-cuda/common.cuh:543 (warp_reduce_max), mmvq.cu (eight_warp_q8_cdna2), mmq.cu",
      "mechanism": "Post-v12 only (after fdfabc802 v12 promotion): ISA-inspect gfx90a quantize_q8_1, topk-moe, and fattn-vec for ds_bpermute emitted by warp_reduce_max (ggml/src/ggml-cuda/common.cuh:5",
      "consumer": "handoffs/active/kernel-champion-and-promotion.md",
      "application": "Post-v12 experimental ISA audit + DPP warp_reduce_max port, bounded whole-row Q8_0 GEMV microbench, and deterministic PR #33618 negative-ID skip conformance.",
      "disposition": "actionable",
      "ledger_ids": [
        "D10-01"
      ],
      "basis": "warp_reduce_max on HIP still emits ds_bpermute shuffle loops (unlike our already-DPP warp_reduce_sum), Q8_0 bs=1 GEMV splits K across 8 warps instead of whole-row waves, and HIP MoE kernels lack complete negative expert-ID skip conformance."
    },
    {
      "scan_id": "SCAN-D10-02",
      "source_ref": "research/deep-dives/intake-20261210-dec10/d01-lxe-and-plasm-kernels.md, research/deep-dives/intake-20261210-dec10/w2a-rocm-dpp-and-moe-prs.md",
      "implementation_ref": "epyc-llama@fdfabc802: ggml/src/ggml-cuda/common.cuh:543 (warp_reduce_max), mmvq.cu (eight_warp_q8_cdna2), mmq.cu",
      "mechanism": "Post-v12 only (after fdfabc802 v12 promotion): run a bounded MI210 Q8_0 bs=1 GEMV microbench testing whole-row wave ownership (YT in {4,8} rows over K, 4x 16B NT loads in flight) a",
      "consumer": "handoffs/active/kernel-champion-and-promotion.md",
      "application": "Post-v12 experimental ISA audit + DPP warp_reduce_max port, bounded whole-row Q8_0 GEMV microbench, and deterministic PR #33618 negative-ID skip conformance.",
      "disposition": "actionable",
      "ledger_ids": [
        "D10-02"
      ],
      "basis": "warp_reduce_max on HIP still emits ds_bpermute shuffle loops (unlike our already-DPP warp_reduce_sum), Q8_0 bs=1 GEMV splits K across 8 warps instead of whole-row waves, and HIP MoE kernels lack complete negative expert-ID skip conformance."
    },
    {
      "scan_id": "SCAN-D10-03",
      "source_ref": "research/deep-dives/intake-20261210-dec10/d05-hidraft-dmtp-dfly2.md, research/deep-dives/intake-20261210-dec10/w2c-rift-longspark-dmtp-runtime.md, research/deep-dives/intake-20261210-dec10/w3a-dmtp-drafters-and-longspark.md",
      "implementation_ref": "epyc-llama@fdfabc802 DFlash2/DSpark loader and 2048-window drafter GGUFs; handoffs/active/speculative-decoding.md",
      "mechanism": "Run a zero-champion-contact offline long-context acceptance-ceiling probe on existing 2048-window DFlash2/DSpark GGUFs (32K-128K prefixes) comparing (a) incumbent 2048 window, (b) ",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "Run three zero-champion-contact offline probes (HiDraft+win256 ceiling, released 27B/Q38FN DMTP premise replay, plasm 2-bit draft-head recall screen) gating any runtime port.",
      "disposition": "actionable",
      "ledger_ids": [
        "D10-03"
      ],
      "basis": "Sliding-window drafters lose acceptance at 32K-128K; we have not tested HiDraft GPU-resident page selection, training-free 256-token window override, released Piggy12 DMTP weights (27B/Q38FN), or uniform 2-bit draft-head screening vs SVD r=128/FlashHead."
    },
    {
      "scan_id": "SCAN-D10-04",
      "source_ref": "research/deep-dives/intake-20261210-dec10/w2c-rift-longspark-dmtp-runtime.md, research/deep-dives/intake-20261210-dec10/w3a-dmtp-drafters-and-longspark.md",
      "implementation_ref": "epyc-llama@fdfabc802 DFlash2/DSpark loader and 2048-window drafter GGUFs; handoffs/active/speculative-decoding.md",
      "mechanism": "Run a zero-Colab-spend offline DMTP premise replay comparing native MTP vs stock DFlash2 vs released DMTP weights (Piggy12/Qwen3.8-27B-DMTP matching 81/83 stock DFlash2 tensors; pl",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "Run three zero-champion-contact offline probes (HiDraft+win256 ceiling, released 27B/Q38FN DMTP premise replay, plasm 2-bit draft-head recall screen) gating any runtime port.",
      "disposition": "actionable",
      "ledger_ids": [
        "D10-04"
      ],
      "basis": "Sliding-window drafters lose acceptance at 32K-128K; we have not tested HiDraft GPU-resident page selection, training-free 256-token window override, released Piggy12 DMTP weights (27B/Q38FN), or uniform 2-bit draft-head screening vs SVD r=128/FlashHead."
    },
    {
      "scan_id": "SCAN-D10-05",
      "source_ref": "research/deep-dives/intake-20261210-dec10/d01-lxe-and-plasm-kernels.md",
      "implementation_ref": "epyc-llama@fdfabc802 DFlash2/DSpark loader and 2048-window drafter GGUFs; handoffs/active/speculative-decoding.md",
      "mechanism": "Run an offline-only draft-head recall screen on captured Qwen4 draft hidden states comparing plasm's uniform 4-level 2-bit per-128-row chunk-winner screen + 256-row exact rescore a",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "Run three zero-champion-contact offline probes (HiDraft+win256 ceiling, released 27B/Q38FN DMTP premise replay, plasm 2-bit draft-head recall screen) gating any runtime port.",
      "disposition": "actionable",
      "ledger_ids": [
        "D10-05"
      ],
      "basis": "Sliding-window drafters lose acceptance at 32K-128K; we have not tested HiDraft GPU-resident page selection, training-free 256-token window override, released Piggy12 DMTP weights (27B/Q38FN), or uniform 2-bit draft-head screening vs SVD r=128/FlashHead."
    },
    {
      "scan_id": "SCAN-D10-06",
      "source_ref": "research/deep-dives/intake-20261210-dec10/d02-nefon-basalt-llamampere.md, research/deep-dives/intake-20261210-dec10/d03-mine-entquant-signround-disagg.md",
      "implementation_ref": "epyc-llama@fdfabc802 ggml-cpu/exl3.cpp, iqk_gemm_ktquants.cpp; handoffs/active/quantization-and-low-bit.md",
      "mechanism": "Run (a) an offline entropy-slack audit of our deployed Q8_0, Q4_K_M, and IQ4_XS GGUFs (dropping MINE/tANS immediately if entropy headroom < 1.5 bpw), (b) an isolated Basalt STQ PAI",
      "consumer": "handoffs/active/quantization-and-low-bit.md",
      "application": "Run offline GGUF entropy-slack audit (drop MINE if <1.5 bpw), isolated PAIR1 21x65536 codeword + Zen 5 AVX-512 single-expert screen, and INF-80 provenance separation.",
      "disposition": "actionable",
      "ledger_ids": [
        "D10-06"
      ],
      "basis": "Deployed GGUF entropy slack is unmeasured (MI210 ALU/BW ratio 0.99 requires >=1.5 bpw slack); Basalt PAIR1 pair-major fractional trellis differs from our mul1/mcg EXL3; multi-variable external packs blur provenance."
    },
    {
      "scan_id": "SCAN-D10-07",
      "source_ref": "research/deep-dives/intake-20261210-dec10/d02-nefon-basalt-llamampere.md, research/deep-dives/intake-20261210-dec10/w2b-nefon-and-llamampere-resume.md, research/deep-dives/intake-20261210-dec10/w3b-dspark-mono-infrarsi-ckpt-abort.md",
      "implementation_ref": "epyc-llama@fdfabc802 and 6d5698f0d tools/server/server-context.cpp:4823-4945, 6196-6305; src/llama-memory-hybrid-idx.cpp:385-419",
      "mechanism": "Before post-v12 cherry-pick of KPF-CKPT-THINNING-25592-RESTORE-1 (6d5698f0d), audit and add regression fixtures for (a) draft-path common_context_seq_rm abort parity and failed in-",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "Add deterministic draft/indexer rollback, >8K ring-wrap, byte-budget pin-preservation, and >512-tok prefix-eligibility fixtures plus a fault-tested staged disk conversation prototype.",
      "disposition": "actionable",
      "ledger_ids": [
        "D10-07"
      ],
      "basis": "Frozen draft-path seq_rm still aborts on refusal, failed in-memory partial-state load still aborts, 6d5698f0d omits >8K rolling-indexer raw-tail checks and soft byte-budget pin guards, and disk slot-save/restore is inline."
    },
    {
      "scan_id": "SCAN-D10-08",
      "source_ref": "research/deep-dives/intake-20261210-dec10/d02-nefon-basalt-llamampere.md",
      "implementation_ref": "epyc-llama@fdfabc802 and 6d5698f0d tools/server/server-context.cpp:4823-4945, 6196-6305; src/llama-memory-hybrid-idx.cpp:385-419",
      "mechanism": "Prototype bounded staged disk conversation save/restore reusing existing EPYC full-state/host-mirror serialization and explicit session ownership (Basalt v0.7.2 cooperative staging",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "Add deterministic draft/indexer rollback, >8K ring-wrap, byte-budget pin-preservation, and >512-tok prefix-eligibility fixtures plus a fault-tested staged disk conversation prototype.",
      "disposition": "actionable",
      "ledger_ids": [
        "D10-08"
      ],
      "basis": "Frozen draft-path seq_rm still aborts on refusal, failed in-memory partial-state load still aborts, 6d5698f0d omits >8K rolling-indexer raw-tail checks and soft byte-budget pin guards, and disk slot-save/restore is inline."
    },
    {
      "scan_id": "SCAN-D10-09",
      "source_ref": "research/deep-dives/intake-20261210-dec10/d06-video-kv-context-sparsity-socket-hysparse2.md, research/deep-dives/intake-20261210-dec10/d07-authoritykv-and-anchorkv.md, research/deep-dives/intake-20261210-dec10/w2d-kvtc-authoritykv-infrarsi-mcodestack.md",
      "implementation_ref": "epyc-inference-research INF-59 KV-compaction evaluator and 27B offline frontier harness; handoffs/active/long-context-program.md",
      "mechanism": "Port AuthorityKV's Apache-2.0 training-free protected/eligible/demoted tier-then-score ordering rule into the INF-59 KV-compaction evaluator (failing closed on out-of-range/missing",
      "consumer": "handoffs/active/long-context-program.md",
      "application": "Port AuthorityKV's standalone tier-then-score rule with fail-closed offset validation and authority-boundary pooling guards, plus add a matched-bytes SOCKET column to the 27B offline frontier harness.",
      "disposition": "actionable",
      "ledger_ids": [
        "D10-09"
      ],
      "basis": "Current INF-59 compaction/pooling has no orchestrator-provenance authority tier (leaving policy spans vulnerable to eviction reversals), AuthorityKV's reference wrapper silently drops out-of-range indices, and SOCKET has not been screened vs QSA/LSA/Lux."
    },
    {
      "scan_id": "SCAN-D10-10",
      "source_ref": "research/deep-dives/intake-20261210-dec10/d08-minimax-code-and-anydev-auto.md, research/deep-dives/intake-20261210-dec10/w2d-kvtc-authoritykv-infrarsi-mcodestack.md",
      "implementation_ref": "epyc-orchestrator src/context/; handoffs/active/context-and-token-economy.md",
      "mechanism": "Run a one-off non-inference audit of epyc-orchestrator request assembly enforcing MiniMax Code's Prefix/Window Freeze invariant (no volatile fields in stable prefix, admitted histo",
      "consumer": "handoffs/active/context-and-token-economy.md",
      "application": "Run a non-inference request-assembly prefix-freeze audit and add authentic untrusted-tool provenance conflict fixtures (without importing any CC-BY 3.0 mcode-stack files).",
      "disposition": "actionable",
      "ledger_ids": [
        "D10-10"
      ],
      "basis": "Our prior in-place compaction arm lost -11.58 pp vs append-only; request assembly has not been audited against MiniMax Code's Prefix/Window Freeze invariant or authentic untrusted-tool role/provenance conflict spans."
    },
    {
      "scan_id": "SCAN-D10-11",
      "source_ref": "research/deep-dives/intake-20261210-dec10/w2d-kvtc-authoritykv-infrarsi-mcodestack.md, research/deep-dives/intake-20261210-dec10/w3b-dspark-mono-infrarsi-ckpt-abort.md",
      "implementation_ref": "epyc-orchestrator@b79e4975 scripts/autopilot/skill_efficacy_paired_ab.py; handoffs/active/eval-tower-program.md",
      "mechanism": "HIGH-PRIORITY BUGFIX: repair the verified EVL-14 EvoSkillQA admission defect in epyc-orchestrator@b79e4975 (which checks delta < -tau only on historical and cluster-adjacent partit",
      "consumer": "handoffs/active/eval-tower-program.md",
      "application": "Require positive target-delta and fail-closed refusal on missing/invalid results, plus layer InfraRSI confirmation re-run, measured A/A noise calibration, Reopen/Protect replay, and device/software-scoped experience provenance.",
      "disposition": "actionable",
      "ledger_ids": [
        "D10-11"
      ],
      "basis": "The newly landed EVL-14 gate checks delta < -tau only on historical and cluster-adjacent partitions — allowing a candidate whose target score drops 1->0 to be admitted! It also lacks independent confirmation re-run, measured A/A noise floor, and Reopen/Protect verifier replay."
    },
    {
      "scan_id": "SCAN-D10-12",
      "source_ref": "research/deep-dives/intake-20261210-dec10/d10-limit-fastsh-monitor-familiar-ideogram.md",
      "implementation_ref": "epyc-orchestrator REPL-EMB eval + scripts/session/broker_v6.py:1197; handoffs/active/memory-program.md and harness-program.md",
      "mechanism": "Add a LIMIT-small (46 documents, all pairs) plus synonym-variant control cell to the REPL-EMB evaluation suite comparing BM25, EG2@256, EG2@768, RRF(BM25+EG2, RRF_K=60), and +reran",
      "consumer": "handoffs/active/memory-program.md",
      "application": "Add LIMIT-small + synonym control cell to REPL-EMB and run a deterministic inherited-FD hang probe/fix on broker_v6.py:1197.",
      "disposition": "actionable",
      "ledger_ids": [
        "D10-12"
      ],
      "basis": "REPL-EMB lacks a combinatorial LIMIT-small control checking EG2@256 vs EG2@768 and whether RRF_K=60 demotes BM25-only hits; broker_v6.py:1197 communicate() may hang when a background child inherits stdout/stderr FDs."
    },
    {
      "scan_id": "SCAN-D10-13",
      "source_ref": "research/deep-dives/intake-20261210-dec10/d10-limit-fastsh-monitor-familiar-ideogram.md",
      "implementation_ref": "epyc-orchestrator REPL-EMB eval + scripts/session/broker_v6.py:1197; handoffs/active/memory-program.md and harness-program.md",
      "mechanism": "Run a deterministic unit probe on broker_v6.py:1197 (communicate()) with a shell command that exits while a background child inherits stdout/stderr FDs (e.g. sleep 30 & echo done),",
      "consumer": "handoffs/active/memory-program.md",
      "application": "Add LIMIT-small + synonym control cell to REPL-EMB and run a deterministic inherited-FD hang probe/fix on broker_v6.py:1197.",
      "disposition": "actionable",
      "ledger_ids": [
        "D10-13"
      ],
      "basis": "REPL-EMB lacks a combinatorial LIMIT-small control checking EG2@256 vs EG2@768 and whether RRF_K=60 demotes BM25-only hits; broker_v6.py:1197 communicate() may hang when a background child inherits stdout/stderr FDs."
    },
    {
      "scan_id": "SCAN-D10-14",
      "source_ref": "research/deep-dives/intake-20261210-dec10/d05-hidraft-dmtp-dfly2.md, research/deep-dives/intake-20261210-dec10/d09-opera1-mimimo-uploop-gtp.md, research/deep-dives/intake-20261210-dec10/w2c-rift-longspark-dmtp-runtime.md",
      "implementation_ref": "handoffs/active/colab-training-program.md",
      "mechanism": "INF-89 Colab governance record: ZERO new Colab training jobs added today. DMTP premise check (P2) reuses released Piggy12 weights at zero training cost; record DMTP dual-anchor as ",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "Monitor-only governance: add zero new Colab jobs today; record DMTP dual-anchor layout dependency on existing DF2/selector rows.",
      "disposition": "context-only",
      "ledger_ids": [
        "D10-14"
      ],
      "basis": "LongSpark requires retraining, Opera-1 discloses no GPU-hours and has same-judge bias, and DMTP can be screened with released weights first."
    },
    {
      "scan_id": "SCAN-D10-15",
      "source_ref": "research/deep-dives/intake-20261210-dec10/d01-lxe-and-plasm-kernels.md, research/deep-dives/intake-20261210-dec10/d05-hidraft-dmtp-dfly2.md, research/deep-dives/intake-20261210-dec10/d09-opera1-mimimo-uploop-gtp.md, research/deep-dives/intake-20261210-dec10/w3b-dspark-mono-infrarsi-ckpt-abort.md",
      "implementation_ref": "handoffs/active/speculative-decoding.md",
      "mechanism": "Monitor-only triggers for INF-50: (a) HiDraft (3825/3826) public code release; (b) post-v12 Wave 40 DSpark layer-launch profile on gfx90a before any vLLM #62131 (3871) BF16/Q8 mono",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "Monitor-only triggers under INF-50.",
      "disposition": "context-only",
      "ledger_ids": [
        "D10-15"
      ],
      "basis": "HiDraft repo has no code, vLLM #62131 diff lacks grid/LDS allocation, MiMiMo/UpLoop lack compatible serving weights, DFly2 needs natively sparse targets, and plasm's 12-CCD L3 conflicts with NPS4."
    },
    {
      "scan_id": "SCAN-D10-16",
      "source_ref": "research/deep-dives/intake-20261210-dec10/d02-nefon-basalt-llamampere.md, research/deep-dives/intake-20261210-dec10/d04-llamacpp-prs-and-nocompiler.md, research/deep-dives/intake-20261210-dec10/w2a-rocm-dpp-and-moe-prs.md",
      "implementation_ref": "handoffs/active/kernel-champion-and-promotion.md",
      "mechanism": "Monitor post-v12 upstream HIP/MoE/PLE items: (a) llama.cpp #33963/#32076 (3820/3855) in-graph MoE cache (currently excludes HIP; requires minimal HIP mapped-host publish/complete l",
      "consumer": "handoffs/active/kernel-champion-and-promotion.md",
      "application": "Monitor-only post-v12 triggers.",
      "disposition": "context-only",
      "ledger_ids": [
        "D10-16"
      ],
      "basis": "#33963/#32076 exclude HIP, #34164 HIP direct conv requires F32, vLLM #60731 relies on gfx942 FP8, and nefon PR #2 is wave32 emulation."
    },
    {
      "scan_id": "SCAN-D10-17",
      "source_ref": "research/deep-dives/intake-20261210-dec10/d06-video-kv-context-sparsity-socket-hysparse2.md, research/deep-dives/intake-20261210-dec10/d07-authoritykv-and-anchorkv.md, research/deep-dives/intake-20261210-dec10/w2d-kvtc-authoritykv-infrarsi-mcodestack.md",
      "implementation_ref": "handoffs/active/long-context-program.md",
      "mechanism": "Monitor-only triggers for INF-59: (a) KVTC (3864) storage-only PCA transform coding (reopen ONLY if KV save/restore/offload bytes become a measured bottleneck; 20x is vs FP16, ~5-6",
      "consumer": "handoffs/active/long-context-program.md",
      "application": "Monitor-only triggers.",
      "disposition": "context-only",
      "ledger_ids": [
        "D10-17"
      ],
      "basis": "KVTC only helps storage/transfer (~5-6x vs q4_0), Context Sparsity batch-1 indexer gain is 1.46x, and AnchorKV is weaker than hard AuthorityKV tiers."
    },
    {
      "scan_id": "SCAN-D10-18",
      "source_ref": "research/deep-dives/intake-20261210-dec10/d02-nefon-basalt-llamampere.md, research/deep-dives/intake-20261210-dec10/w2b-nefon-and-llamampere-resume.md",
      "implementation_ref": "handoffs/active/kv-cache-program.md",
      "mechanism": "Monitor-only triggers for KPF: (a) nefon (3817/3856/3857) --session-resume 134K passkey recall (PR #4 re-enabled PHOTON end-checkpoint without explicit --session-resume proof); (b)",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "Monitor-only triggers while preserving closed KPF-CKPT-THINNING-25592-RESTORE-1.",
      "disposition": "context-only",
      "ledger_ids": [
        "D10-18"
      ],
      "basis": "nefon PR #4 left --session-resume 134K recall unverified; llamAmpere mmproj rotation and spare-plan fallback lack a current EPYC consumer."
    },
    {
      "scan_id": "SCAN-D10-19",
      "source_ref": "research/deep-dives/intake-20261210-dec10/d03-mine-entquant-signround-disagg.md",
      "implementation_ref": "handoffs/active/quantization-and-low-bit.md",
      "mechanism": "Monitor-only for INF-80: SignRoundV2 (3846, pre-tuning re-derives llama.cpp imatrix with no GGUF/KLD proof) and Disaggregated Quantization (intake-2467 re-encounter; FP4 absent on ",
      "consumer": "handoffs/active/quantization-and-low-bit.md",
      "application": "Monitor-only.",
      "disposition": "context-only",
      "ledger_ids": [
        "D10-19"
      ],
      "basis": "SignRoundV2 lacks GGUF/KLD proof over imatrix; Disaggregated Quantization relies on FP4 absent on MI210 and its quality leg was already tested by NEW-13."
    },
    {
      "scan_id": "SCAN-D10-20",
      "source_ref": "research/deep-dives/intake-20261210-dec10/d06-video-kv-context-sparsity-socket-hysparse2.md",
      "implementation_ref": "handoffs/active/long-context-program.md",
      "mechanism": "NO-GO / Declined: video-memory-ctf (3827) ships no codec code and no license, X-thread AV1 12.78x / JPEG 6.80x / 268 ms figures are absent from repo, and Zen 5 4T AV1 decode (~0.24",
      "consumer": "handoffs/active/long-context-program.md",
      "application": "Closed NO-GO.",
      "disposition": "declined",
      "ledger_ids": [
        "D10-20"
      ],
      "basis": "video-memory-ctf has no codec code, no license, unverified X-thread numbers, and Zen 5 AV1 decode (~0.24 GB/s) is ~150x too slow to beat MI210 H2D copy."
    },
    {
      "scan_id": "SCAN-D10-21",
      "source_ref": "research/deep-dives/intake-20261210-dec10/w2c-rift-longspark-dmtp-runtime.md",
      "implementation_ref": "handoffs/active/speculative-decoding.md",
      "mechanism": "Not Applicable: RIFT (3860) explicitly excludes tail-augmented drafters (DFlash2/DSpark); its single MTP probe does not refute HiDraft.",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "Closed not_applicable.",
      "disposition": "declined",
      "ledger_ids": [
        "D10-21"
      ],
      "basis": "RIFT explicitly excludes tail-augmented drafters like DFlash2/DSpark."
    },
    {
      "scan_id": "SCAN-D10-22",
      "source_ref": "research/deep-dives/intake-20261210-dec10/d04-llamacpp-prs-and-nocompiler.md, research/deep-dives/intake-20261210-dec10/d09-opera1-mimimo-uploop-gtp.md",
      "implementation_ref": "handoffs/active/kernel-champion-and-promotion.md",
      "mechanism": "Not Applicable / Declined: llama.cpp #34209 (3822) is RDNA2 gfx1032-only (champion CDNA2 crossovers are already earlier); NoCompiler (3823) targets RV64/AArch64/Thumb-2 with modele",
      "consumer": "handoffs/active/kernel-champion-and-promotion.md",
      "application": "Closed not_applicable / knowledge-only.",
      "disposition": "declined",
      "ledger_ids": [
        "D10-22"
      ],
      "basis": "#34209 is RDNA2-only, NoCompiler excludes x86-64/AMDGCN, and NVIDIA GTP/Megatron-LM targets 12,288-GPU training."
    },
    {
      "scan_id": "SCAN-D10-23",
      "source_ref": "research/deep-dives/intake-20261210-dec10/d01-lxe-and-plasm-kernels.md, research/deep-dives/intake-20261210-dec10/d02-nefon-basalt-llamampere.md, research/deep-dives/intake-20261210-dec10/d03-mine-entquant-signround-disagg.md",
      "implementation_ref": "handoffs/active/quantization-and-low-bit.md",
      "mechanism": "Declined: plasm (3816) lossy Q8_0->Q4_0 dense/LM-head repack and gfx1201-only kernels; Basalt (3818) Blackwell-only MXFP8 block-scaled PTX; EntQuant (3845) FP8 entropy rate (absent",
      "consumer": "handoffs/active/quantization-and-low-bit.md",
      "application": "Closed declined.",
      "disposition": "declined",
      "ledger_ids": [
        "D10-23"
      ],
      "basis": "plasm Q8_0->Q4_0 repack is lossy and kernels are gfx1201-only; Basalt MXFP8 is Blackwell PTX-only; EntQuant requires FP8/nvCOMP and is 1.5-2x slower than BF16."
    },
    {
      "scan_id": "SCAN-D10-24",
      "source_ref": "research/deep-dives/intake-20261210-dec10/d06-video-kv-context-sparsity-socket-hysparse2.md, research/deep-dives/intake-20261210-dec10/d10-limit-fastsh-monitor-familiar-ideogram.md",
      "implementation_ref": "handoffs/active/eval-tower-program.md",
      "mechanism": "Knowledge-only / Declined: HySparse2 (3848) requires pretraining from scratch; @SethBurkart donor weight bank (intake-3841, stage1-unverified) is quarantined inline pretraining mat",
      "consumer": "handoffs/active/eval-tower-program.md",
      "application": "Closed knowledge-only / declined.",
      "disposition": "declined",
      "ledger_ids": [
        "D10-24"
      ],
      "basis": "HySparse2 is pretraining-only; inline @SethBurkart (intake-3841) is stage1-unverified with no artifacts; Antinuous Monitor is a closed product."
    },
    {
      "scan_id": "SCAN-D10-25",
      "source_ref": "research/deep-dives/intake-20261210-dec10/d10-limit-fastsh-monitor-familiar-ideogram.md",
      "implementation_ref": "handoffs/active/speech-and-multimodal.md",
      "mechanism": "Knowledge-only / Not Applicable: Familiar-1 (3837) has unreleased weights and unequal eval time limits (120s vs 750s; speech background only); Ideogram-4.6-dev (3838) is a 9B image",
      "consumer": "handoffs/active/speech-and-multimodal.md",
      "application": "Closed knowledge-only / not_applicable.",
      "disposition": "declined",
      "ledger_ids": [
        "D10-25"
      ],
      "basis": "Familiar-1 has unreleased weights and unequal eval limits; Ideogram-4.6-dev is a 9B image editor."
    }
  ],
  "actionable_additions": [
    {
      "ledger_id": "D10-01",
      "source": "research/deep-dives/intake-20261210-dec10/d01-lxe-and-plasm-kernels.md, research/deep-dives/intake-20261210-dec10/w2a-rocm-dpp-and-moe-prs.md",
      "action": "Post-v12 only (after fdfabc802 v12 promotion): ISA-inspect gfx90a quantize_q8_1, topk-moe, and fattn-vec for ds_bpermute emitted by warp_reduce_max (ggml/src/ggml-cuda/common.cuh:543 @fdfabc802), and port AITER-style guarded width-32/64 DPP warp_reduce_max on an experimental branch with bit-exact max parity and ABBA decode timing.",
      "terminal_mapping": "P1 / MI210-DPP-WARP-REDUCE-MAX-1"
    },
    {
      "ledger_id": "D10-02",
      "source": "research/deep-dives/intake-20261210-dec10/d01-lxe-and-plasm-kernels.md, research/deep-dives/intake-20261210-dec10/w2a-rocm-dpp-and-moe-prs.md",
      "action": "Post-v12 only (after fdfabc802 v12 promotion): run a bounded MI210 Q8_0 bs=1 GEMV microbench testing whole-row wave ownership (YT in {4,8} rows over K, 4x 16B NT loads in flight) against eight_warp_q8_cdna2 across N in {2048,5120,248320}, and forward-port PR #33618 negative expert-ID skip conformance across local HIP MMVQ, ADD_ID, MMVF, and MMQ kernels on an experimental branch.",
      "terminal_mapping": "P1 / MI210-WVSPLITK-WHOLE-ROW-GEMV-1"
    },
    {
      "ledger_id": "D10-03",
      "source": "research/deep-dives/intake-20261210-dec10/d05-hidraft-dmtp-dfly2.md, research/deep-dives/intake-20261210-dec10/w2c-rift-longspark-dmtp-runtime.md, research/deep-dives/intake-20261210-dec10/w3a-dmtp-drafters-and-longspark.md",
      "action": "Run a zero-champion-contact offline long-context acceptance-ceiling probe on existing 2048-window DFlash2/DSpark GGUFs (32K-128K prefixes) comparing (a) incumbent 2048 window, (b) training-free 256-token window metadata override (dflash.attention.sliding_window=256 on a copied GGUF), and (c) HiDraft target-attention page selection (GPU-resident first; defer host-DRAM tier), and annotate INF50-FREELONG-DISTANCE-DIAG-1 that its 4K-32K NO-GO does not bound HiDraft.",
      "terminal_mapping": "P2 / INF50-HIDRAFT-AND-WIN256-PROBE-1"
    },
    {
      "ledger_id": "D10-04",
      "source": "research/deep-dives/intake-20261210-dec10/w2c-rift-longspark-dmtp-runtime.md, research/deep-dives/intake-20261210-dec10/w3a-dmtp-drafters-and-longspark.md",
      "action": "Run a zero-Colab-spend offline DMTP premise replay comparing native MTP vs stock DFlash2 vs released DMTP weights (Piggy12/Qwen3.8-27B-DMTP matching 81/83 stock DFlash2 tensors; plus Piggy12/Qwen3.8-next-120b-dmtp) on frozen shared prefixes, checking sliding-window config parity (unbounded vs 2048) and license provenance, and gating both a llama.cpp DFlash2T1LowRankResidualDraftModel converter/driver port and any heavier Qwen4-35B-A3B-dmtp HC/output-gate/MRoPE graph port.",
      "terminal_mapping": "P2 / INF50-DMTP-27B-AND-Q38FN-REPLAY-1"
    },
    {
      "ledger_id": "D10-05",
      "source": "research/deep-dives/intake-20261210-dec10/d01-lxe-and-plasm-kernels.md",
      "action": "Run an offline-only draft-head recall screen on captured Qwen4 draft hidden states comparing plasm's uniform 4-level 2-bit per-128-row chunk-winner screen + 256-row exact rescore against our SVD r=128 and FlashHead baselines (strictly draft head only; never approximate target LM head; rejects lossy Q8_0->Q4_0 repack).",
      "terminal_mapping": "P2 / INF50-PLASM-2BIT-HEAD-SCREEN-1"
    },
    {
      "ledger_id": "D10-06",
      "source": "research/deep-dives/intake-20261210-dec10/d02-nefon-basalt-llamampere.md, research/deep-dives/intake-20261210-dec10/d03-mine-entquant-signround-disagg.md",
      "action": "Run (a) an offline entropy-slack audit of our deployed Q8_0, Q4_K_M, and IQ4_XS GGUFs (dropping MINE/tANS immediately if entropy headroom < 1.5 bpw), (b) an isolated Basalt STQ PAIR1 trellis parity fixture (21 rates x 65,536 codewords + Zen 5 AVX-512 5120x2304 routed-expert microbench vs IQ2/MXFP4, keeping PAIR1 metadata distinct from EXL3 mul1/mcg), and (c) enforce INF-80 provenance separation across edited vs stock weights, whole-pack precision changes, and exact vs mode-biased drafting.",
      "terminal_mapping": "P3 / IQ-PAIR1-TRELLIS-AND-ENTROPY-AUDIT-1"
    },
    {
      "ledger_id": "D10-07",
      "source": "research/deep-dives/intake-20261210-dec10/d02-nefon-basalt-llamampere.md, research/deep-dives/intake-20261210-dec10/w2b-nefon-and-llamampere-resume.md, research/deep-dives/intake-20261210-dec10/w3b-dspark-mono-infrarsi-ckpt-abort.md",
      "action": "Before post-v12 cherry-pick of KPF-CKPT-THINNING-25592-RESTORE-1 (6d5698f0d), audit and add regression fixtures for (a) draft-path common_context_seq_rm abort parity and failed in-memory partial-state load fallback (fdfabc802 server-context.cpp:6196-6305), (b) Qwen4 >8K rolling-indexer raw-tail round-trip ownership (confirming no silent abort or drift across ring wrap), (c) optional byte-budget accounting including spare/in-flight buffers while strictly preserving pinned KPF/PFXC anchors, and (d) model-free full-system/tools prefix eligibility (>512 tokens, 2048-token boundaries).",
      "terminal_mapping": "P4 / KPF-INDEXER-ROLLBACK-AND-BYTE-BUDGET-1"
    },
    {
      "ledger_id": "D10-08",
      "source": "research/deep-dives/intake-20261210-dec10/d02-nefon-basalt-llamampere.md",
      "action": "Prototype bounded staged disk conversation save/restore reusing existing EPYC full-state/host-mirror serialization and explicit session ownership (Basalt v0.7.2 cooperative staging pattern), gating any adoption on unrelated-slot decode progress during slow writes, corrupt-file/ENOSPC/canceled-write rollback preserving the prior snapshot, and exact target/draft/recurrent round-trip parity.",
      "terminal_mapping": "P4 / KPF-STAGED-DISK-CONVERSATION-1"
    },
    {
      "ledger_id": "D10-09",
      "source": "research/deep-dives/intake-20261210-dec10/d06-video-kv-context-sparsity-socket-hysparse2.md, research/deep-dives/intake-20261210-dec10/d07-authoritykv-and-anchorkv.md, research/deep-dives/intake-20261210-dec10/w2d-kvtc-authoritykv-infrarsi-mcodestack.md",
      "action": "Port AuthorityKV's Apache-2.0 training-free protected/eligible/demoted tier-then-score ordering rule into the INF-59 KV-compaction evaluator (failing closed on out-of-range/missing orchestrator token offsets instead of silently dropping them, sorting kept indices by position, and preventing Lux/PHOTON pooling from mixing protected and untrusted spans), and add a matched-bytes SOCKET data-agnostic selector arm alongside QSA/LSA and Lux in the existing offline 27B KV frontier harness.",
      "terminal_mapping": "P5 / INF59-AUTHORITY-TIER-AND-SOCKET-SCREEN-1"
    },
    {
      "ledger_id": "D10-10",
      "source": "research/deep-dives/intake-20261210-dec10/d08-minimax-code-and-anydev-auto.md, research/deep-dives/intake-20261210-dec10/w2d-kvtc-authoritykv-infrarsi-mcodestack.md",
      "action": "Run a one-off non-inference audit of epyc-orchestrator request assembly enforcing MiniMax Code's Prefix/Window Freeze invariant (no volatile fields in stable prefix, admitted history and declared tool catalogs never rewritten between compactions, extra requests and tool-call errors counted alongside prompt tokens; zero CC-BY 3.0 mcode-stack files imported), and extend pinned-governance compaction evaluation with authentic orchestrator role/provenance untrusted-tool conflict spans.",
      "terminal_mapping": "P6 / CM-PREFIX-FREEZE-AND-AUTHORITY-AUDIT-1"
    },
    {
      "ledger_id": "D10-11",
      "source": "research/deep-dives/intake-20261210-dec10/w2d-kvtc-authoritykv-infrarsi-mcodestack.md, research/deep-dives/intake-20261210-dec10/w3b-dspark-mono-infrarsi-ckpt-abort.md",
      "action": "HIGH-PRIORITY BUGFIX: repair the verified EVL-14 EvoSkillQA admission defect in epyc-orchestrator@b79e4975 (which checks delta < -tau only on historical and cluster-adjacent partitions and admits candidates even when target drops 1->0), requiring a predeclared positive target improvement and fail-closed refusal on missing/invalid results; add InfraRSI-style independent confirmation re-run, measured A/A noise-floor calibration for tau, Reopen+Protect paired verifier replay cases, device/software-scoped experience provenance, and separate rejection classes (integration failure vs measured slowdown).",
      "terminal_mapping": "P7 / EVL14-TARGET-GUARD-AND-INFRARSI-GATE-1"
    },
    {
      "ledger_id": "D10-12",
      "source": "research/deep-dives/intake-20261210-dec10/d10-limit-fastsh-monitor-familiar-ideogram.md",
      "action": "Add a LIMIT-small (46 documents, all pairs) plus synonym-variant control cell to the REPL-EMB evaluation suite comparing BM25, EG2@256, EG2@768, RRF(BM25+EG2, RRF_K=60), and +reranker, verifying that RRF does not demote BM25-only hits relative to BM25 alone and slicing recall by lexical-overlap vs paraphrase.",
      "terminal_mapping": "P8 / REPL-EMB-LIMIT-RRF-CONTROL-1"
    },
    {
      "ledger_id": "D10-13",
      "source": "research/deep-dives/intake-20261210-dec10/d10-limit-fastsh-monitor-familiar-ideogram.md",
      "action": "Run a deterministic unit probe on broker_v6.py:1197 (communicate()) with a shell command that exits while a background child inherits stdout/stderr FDs (e.g. sleep 30 & echo done), and if it hangs until timeout apply bounded pipe-EOF/process-group cleanup without breaking normal streaming commands.",
      "terminal_mapping": "P8 / HARNESS-BROKER-STDOUT-FD-HANG-1"
    },
    {
      "ledger_id": "D10-14",
      "source": "research/deep-dives/intake-20261210-dec10/d05-hidraft-dmtp-dfly2.md, research/deep-dives/intake-20261210-dec10/d09-opera1-mimimo-uploop-gtp.md, research/deep-dives/intake-20261210-dec10/w2c-rift-longspark-dmtp-runtime.md",
      "action": "INF-89 Colab governance record: ZERO new Colab training jobs added today. DMTP premise check (P2) reuses released Piggy12 weights at zero training cost; record DMTP dual-anchor as a layout dependency for COLAB-DF2-BLOCK16-SWEEP-1 and COLAB-SELECTOR-FIT-1; keep LongSpark (3861/3870) and Opera-1 (3829, same-judge bias, no GPU-hours) monitor-only; Qwen4 own-harness RL remains BLOCKED (-8.00 pp NO_GO).",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "D10-15",
      "source": "research/deep-dives/intake-20261210-dec10/d01-lxe-and-plasm-kernels.md, research/deep-dives/intake-20261210-dec10/d05-hidraft-dmtp-dfly2.md, research/deep-dives/intake-20261210-dec10/d09-opera1-mimimo-uploop-gtp.md, research/deep-dives/intake-20261210-dec10/w3b-dspark-mono-infrarsi-ckpt-abort.md",
      "action": "Monitor-only triggers for INF-50: (a) HiDraft (3825/3826) public code release; (b) post-v12 Wave 40 DSpark layer-launch profile on gfx90a before any vLLM #62131 (3871) BF16/Q8 mono-fusion prototype; (c) MiMiMo (3830) and UpLoop (3849) looped-LM weights under existing M1 K0 parity gate; (d) DFly2 (intake-2988/2999 re-encounter) native-sparse drafter design reference; (e) plasm (3816) 12-CCD L3-sharded CPU drafter sizing note (conflicts with NPS4 96 MiB quarter-socket L3).",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "D10-16",
      "source": "research/deep-dives/intake-20261210-dec10/d02-nefon-basalt-llamampere.md, research/deep-dives/intake-20261210-dec10/d04-llamacpp-prs-and-nocompiler.md, research/deep-dives/intake-20261210-dec10/w2a-rocm-dpp-and-moe-prs.md",
      "action": "Monitor post-v12 upstream HIP/MoE/PLE items: (a) llama.cpp #33963/#32076 (3820/3855) in-graph MoE cache (currently excludes HIP; requires minimal HIP mapped-host publish/complete litmus first); (b) llama.cpp #34164 (3821) Qwen4 PLE direct depthwise conv (frozen HIP path requires F32 vs our shifted-sum PLE); (c) vLLM #60731 (3852) gfx942 FP8 mono-layer fallback patterns (CDNA2 has no FP8); (d) nefon PR #2 (3850) wave32 EXL3 shim reference (revisit only if native CDNA2 MFMA EXL3-4 screen is prioritized).",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "D10-17",
      "source": "research/deep-dives/intake-20261210-dec10/d06-video-kv-context-sparsity-socket-hysparse2.md, research/deep-dives/intake-20261210-dec10/d07-authoritykv-and-anchorkv.md, research/deep-dives/intake-20261210-dec10/w2d-kvtc-authoritykv-infrarsi-mcodestack.md",
      "action": "Monitor-only triggers for INF-59: (a) KVTC (3864) storage-only PCA transform coding (reopen ONLY if KV save/restore/offload bytes become a measured bottleneck; 20x is vs FP16, ~5-6x vs q4_0); (b) Context Sparsity (3840, batch-1 indexer gain is 1.46x, not 10x); (c) AnchorKV (3844) harm-anchor soft penalty secondary to AuthorityKV hard tiers.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "D10-18",
      "source": "research/deep-dives/intake-20261210-dec10/d02-nefon-basalt-llamampere.md, research/deep-dives/intake-20261210-dec10/w2b-nefon-and-llamampere-resume.md",
      "action": "Monitor-only triggers for KPF: (a) nefon (3817/3856/3857) --session-resume 134K passkey recall (PR #4 re-enabled PHOTON end-checkpoint without explicit --session-resume proof); (b) llamAmpere (3851) mmproj rotation and spare-plan allocation fallback; (c) preserve completed KPF-CKPT-THINNING-25592-RESTORE-1 (6d5698f0d) without reopening general thinning.",
      "terminal_mapping": "M5"
    },
    {
      "ledger_id": "D10-19",
      "source": "research/deep-dives/intake-20261210-dec10/d03-mine-entquant-signround-disagg.md",
      "action": "Monitor-only for INF-80: SignRoundV2 (3846, pre-tuning re-derives llama.cpp imatrix with no GGUF/KLD proof) and Disaggregated Quantization (intake-2467 re-encounter; FP4 absent on MI210, quality leg already measured by NEW-13).",
      "terminal_mapping": "M6"
    },
    {
      "ledger_id": "D10-20",
      "source": "research/deep-dives/intake-20261210-dec10/d06-video-kv-context-sparsity-socket-hysparse2.md",
      "action": "NO-GO / Declined: video-memory-ctf (3827) ships no codec code and no license, X-thread AV1 12.78x / JPEG 6.80x / 268 ms figures are absent from repo, and Zen 5 4T AV1 decode (~0.24 GB/s) is orders of magnitude below the ~36 GB/s needed to beat MI210 H2D transfer.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D10-21",
      "source": "research/deep-dives/intake-20261210-dec10/w2c-rift-longspark-dmtp-runtime.md",
      "action": "Not Applicable: RIFT (3860) explicitly excludes tail-augmented drafters (DFlash2/DSpark); its single MTP probe does not refute HiDraft.",
      "terminal_mapping": "K2"
    },
    {
      "ledger_id": "D10-22",
      "source": "research/deep-dives/intake-20261210-dec10/d04-llamacpp-prs-and-nocompiler.md, research/deep-dives/intake-20261210-dec10/d09-opera1-mimimo-uploop-gtp.md",
      "action": "Not Applicable / Declined: llama.cpp #34209 (3822) is RDNA2 gfx1032-only (champion CDNA2 crossovers are already earlier); NoCompiler (3823) targets RV64/AArch64/Thumb-2 with modeled llvm-mca cycles (no x86-64/AMDGCN); NVIDIA GTP (3824) + Megatron-LM (intake-112 re-encounter) is 12,288-GPU distributed training.",
      "terminal_mapping": "K3"
    },
    {
      "ledger_id": "D10-23",
      "source": "research/deep-dives/intake-20261210-dec10/d01-lxe-and-plasm-kernels.md, research/deep-dives/intake-20261210-dec10/d02-nefon-basalt-llamampere.md, research/deep-dives/intake-20261210-dec10/d03-mine-entquant-signround-disagg.md",
      "action": "Declined: plasm (3816) lossy Q8_0->Q4_0 dense/LM-head repack and gfx1201-only kernels; Basalt (3818) Blackwell-only MXFP8 block-scaled PTX; EntQuant (3845) FP8 entropy rate (absent on MI210, 1.5-2x slower than BF16, NVIDIA nvCOMP-only).",
      "terminal_mapping": "K4"
    },
    {
      "ledger_id": "D10-24",
      "source": "research/deep-dives/intake-20261210-dec10/d06-video-kv-context-sparsity-socket-hysparse2.md, research/deep-dives/intake-20261210-dec10/d10-limit-fastsh-monitor-familiar-ideogram.md",
      "action": "Knowledge-only / Declined: HySparse2 (3848) requires pretraining from scratch; @SethBurkart donor weight bank (intake-3841, stage1-unverified) is quarantined inline pretraining material with zero verified artifacts (zero metrics cited); Antinuous Monitor (3834) is a closed agent-monitoring product.",
      "terminal_mapping": "K5"
    },
    {
      "ledger_id": "D10-25",
      "source": "research/deep-dives/intake-20261210-dec10/d10-limit-fastsh-monitor-familiar-ideogram.md",
      "action": "Knowledge-only / Not Applicable: Familiar-1 (3837) has unreleased weights and unequal eval time limits (120s vs 750s; speech background only); Ideogram-4.6-dev (3838) is a 9B image-editing model with zero EPYC/MI210 text-serving priority.",
      "terminal_mapping": "K6"
    }
  ],
  "steering_reconciliation": [
    {
      "seq": 1,
      "stage": 1,
      "ts": "2026-12-10T15:00:14Z",
      "verbatim": "Automatically accept every recommended deep dive and literature expansion for up to four Stage 2 sweeps.",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Honored workflow rule: executed 3 Stage-2 waves (59 entries: 36 Wave-1 + 1 inline + 16 Wave-2 + 6 Wave-3) reaching natural saturation below the 4-wave cap; actions mapped across P1..P8."
    },
    {
      "seq": 2,
      "stage": 1,
      "ts": "2026-12-10T15:00:14Z",
      "verbatim": "Extract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules. Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Honored hardware-principle extraction directive across MI210 (gfx90a wave64, 64 KB LDS, no FP8) and Zen 5 (AVX-512, NPS4) for all requested kernel/low-level sources (items 1-5, 7-9 + Wave-2/3 ROCm expansions); outcomes grounded across P1..P4, M2..M4, K1, K4."
    },
    {
      "seq": 3,
      "stage": 1,
      "ts": "2026-12-10T15:00:14Z",
      "verbatim": "Operator steering (context for Stage 1 ranking and Stage 3 grounding, not authorization to write handoffs): items 1-26 covering lxe/inference-optimization, powderluv/plasm, catonooka/nefon v0.1.0, Basalt v0.7.2, MINE (2611.09424), llama.cpp PRs #33963/#34164/#34209, disaggregated-quantization, llamAmpere, Inference Time Context Sparsity (2605.24168), NoCompiler v0.1.5, NVIDIA GTP (2611.32057) + Megatron-LM, HiDraft (2612.14420 + repo), DFly2 (2611.34776 + AngelSpec), video-memory-ctf, MiniMax-AI/minimax-code, Opera-1, MiMiMo (2612.13385), AuthorityKV (2612.14376), @SethBurkart inline donor weight bank, Anydev-Auto (2612.10445 + blog), Antinuous Monitor, fastsh, LIMIT (2508.21038), Familiar-1, Ideogram 4.6 Dev, and INF-89 Colab backlog.",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Honored non-authorizing operator steering context: reconciled all 26 items (plus 4 KB re-encounters) against pinned lane_head 1447dcc2f and frozen champion fdfabc802 across P1..P8, M1..M6, K1..K6; zero handoffs mutated prior to operator approval."
    }
  ],
  "outcome_reviews": {
    "D10-01": {
      "required_outcome": "Post-v12 gfx90a ISA disassembly receipt filed; if ds_bpermute >= 1% of step, experimental DPP warp_reduce_max branch passes bit-exact max TBO/KLD parity, 0-spill/0-hazard checks, and 3-pair ABBA receipt with KEEP/DROP verdict.",
      "review_status": "preserved",
      "review_basis": "Mapped directly to Stage-3 proposed checkbox MI210-DPP-WARP-REDUCE-MAX-1 in handoffs/active/kernel-champion-and-promotion.md (c22-signed-experimental-checks).",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "MI210-DPP-WARP-REDUCE-MAX-1",
          "task_text": "- [ ] **MI210-DPP-WARP-REDUCE-MAX-1** [inference] Post-v12 only (after fdfabc802 v12 promotion): ISA-inspect gfx90a quantize_q8_1, topk-moe, and fattn-vec for ds_bpermute emitted by warp_reduce_max (ggml/src/ggml-cuda/common.cuh:543 @fdfabc802), and port AITER-style guarded width-32/64 DPP warp_reduce_max on an experimental branch with bit-exact max parity and ABBA decode timing.",
          "acceptance": "gfx90a ISA audit + bit-exact max parity TBO + 3-pair ABBA JSON receipt filed with KEEP/DROP verdict."
        }
      ]
    },
    "D10-02": {
      "required_outcome": "Post-v12 isolated MI210 Q8_0 GEMV ABBA HBM-bandwidth receipt filed with KEEP/DROP verdict, and deterministic negative expert-ID skip unit tests pass on CPU and ROCm0.",
      "review_status": "preserved",
      "review_basis": "Mapped directly to Stage-3 proposed checkbox MI210-WVSPLITK-WHOLE-ROW-GEMV-1 in handoffs/active/kernel-champion-and-promotion.md (c22-signed-experimental-checks).",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "MI210-WVSPLITK-WHOLE-ROW-GEMV-1",
          "task_text": "- [ ] **MI210-WVSPLITK-WHOLE-ROW-GEMV-1** [inference] Post-v12 only (after fdfabc802 v12 promotion): run a bounded MI210 Q8_0 bs=1 GEMV microbench testing whole-row wave ownership (YT in {4,8} rows over K, 4x 16B NT loads in flight) against eight_warp_q8_cdna2 across N in {2048,5120,248320}, and forward-port PR #33618 negative expert-ID skip conformance across local HIP MMVQ, ADD_ID, MMVF, and MMQ kernels on an experimental branch.",
          "acceptance": "MI210 Q8_0 GEMV ABBA receipt + deterministic negative expert-ID TBO PASS on CPU/ROCm0."
        }
      ]
    },
    "D10-03": {
      "required_outcome": "Offline acceptance-ceiling JSON receipt in epyc-inference-research reports per-depth mean accepted length and draft-cost delta across 2048-window, 256-window, and HiDraft GPU-resident page selection with GO/DROP verdict, plus INF50-FREELONG-DISTANCE-DIAG-1 boundary note.",
      "review_status": "preserved",
      "review_basis": "Mapped directly to Stage-3 proposed checkbox INF50-HIDRAFT-AND-WIN256-PROBE-1 in handoffs/active/speculative-decoding.md (dflash2-block-drafter-experimental-build).",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "INF50-HIDRAFT-AND-WIN256-PROBE-1",
          "task_text": "- [ ] **INF50-HIDRAFT-AND-WIN256-PROBE-1** [non-inference] Run a zero-champion-contact offline long-context acceptance-ceiling probe on existing 2048-window DFlash2/DSpark GGUFs (32K-128K prefixes) comparing (a) incumbent 2048 window, (b) training-free 256-token window metadata override (dflash.attention.sliding_window=256 on a copied GGUF), and (c) HiDraft target-attention page selection (GPU-resident first; defer host-DRAM tier), and annotate INF50-FREELONG-DISTANCE-DIAG-1 that its 4K-32K NO-GO does not bound HiDraft.",
          "acceptance": "Offline JSON receipt reports acceptance length and draft overhead across all three arms with GO/DROP verdict and FREELONG boundary annotation."
        }
      ]
    },
    "D10-04": {
      "required_outcome": "Offline CPU/torch DMTP replay JSON receipt filed reporting T1 and block acceptance length vs native MTP and stock DFlash2 (plus license/window provenance check) with explicit GO/DROP verdict gating any converter or Qwen4 graph port.",
      "review_status": "preserved",
      "review_basis": "Mapped directly to Stage-3 proposed checkbox INF50-DMTP-27B-AND-Q38FN-REPLAY-1 in handoffs/active/speculative-decoding.md (dflash2-block-drafter-experimental-build).",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "INF50-DMTP-27B-AND-Q38FN-REPLAY-1",
          "task_text": "- [ ] **INF50-DMTP-27B-AND-Q38FN-REPLAY-1** [non-inference] Run a zero-Colab-spend offline DMTP premise replay comparing native MTP vs stock DFlash2 vs released DMTP weights (Piggy12/Qwen3.8-27B-DMTP matching 81/83 stock DFlash2 tensors; plus Piggy12/Qwen3.8-next-120b-dmtp) on frozen shared prefixes, checking sliding-window config parity (unbounded vs 2048) and license provenance, and gating both a llama.cpp DFlash2T1LowRankResidualDraftModel converter/driver port and any heavier Qwen4-35B-A3B-dmtp HC/output-gate/MRoPE graph port.",
          "acceptance": "Offline DMTP premise replay JSON receipt with per-prefix acceptance lengths, window/license check, and GO/DROP gate filed."
        }
      ]
    },
    "D10-05": {
      "required_outcome": "Offline draft-head recall JSON receipt reports top-1/top-8/top-16 recall and byte traffic vs SVD r=128 and FlashHead on captured Qwen4 draft hidden states with GO/DROP verdict.",
      "review_status": "preserved",
      "review_basis": "Mapped directly to Stage-3 proposed checkbox INF50-PLASM-2BIT-HEAD-SCREEN-1 in handoffs/active/speculative-decoding.md (dflash2-block-drafter-experimental-build).",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "INF50-PLASM-2BIT-HEAD-SCREEN-1",
          "task_text": "- [ ] **INF50-PLASM-2BIT-HEAD-SCREEN-1** [non-inference] Run an offline-only draft-head recall screen on captured Qwen4 draft hidden states comparing plasm's uniform 4-level 2-bit per-128-row chunk-winner screen + 256-row exact rescore against our SVD r=128 and FlashHead baselines (strictly draft head only; never approximate target LM head; rejects lossy Q8_0->Q4_0 repack).",
          "acceptance": "Offline JSON receipt with top-k recall and byte-traffic comparison against SVD r=128/FlashHead and GO/DROP verdict."
        }
      ]
    },
    "D10-06": {
      "required_outcome": "Offline GGUF entropy-slack receipt (GO/DROP on MINE), PAIR1 21x65536 codeword parity + Zen 5 single-expert byte/throughput receipt, and INF-80 provenance checklist update are filed.",
      "review_status": "preserved",
      "review_basis": "Mapped directly to Stage-3 proposed checkbox IQ-PAIR1-TRELLIS-AND-ENTROPY-AUDIT-1 in handoffs/active/quantization-and-low-bit.md (iqk-iquant-enablement).",
      "task_refs": [
        {
          "owner": "handoffs/active/quantization-and-low-bit.md",
          "task_id": "IQ-PAIR1-TRELLIS-AND-ENTROPY-AUDIT-1",
          "task_text": "- [ ] **IQ-PAIR1-TRELLIS-AND-ENTROPY-AUDIT-1** [non-inference] Run (a) an offline entropy-slack audit of our deployed Q8_0, Q4_K_M, and IQ4_XS GGUFs (dropping MINE/tANS immediately if entropy headroom < 1.5 bpw), (b) an isolated Basalt STQ PAIR1 trellis parity fixture (21 rates x 65,536 codewords + Zen 5 AVX-512 5120x2304 routed-expert microbench vs IQ2/MXFP4, keeping PAIR1 metadata distinct from EXL3 mul1/mcg), and (c) enforce INF-80 provenance separation across edited vs stock weights, whole-pack precision changes, and exact vs mode-biased drafting.",
          "acceptance": "Entropy-slack JSON receipt + PAIR1 parity/microbench receipt + INF-80 provenance guard filed."
        }
      ]
    },
    "D10-07": {
      "required_outcome": "Deterministic hybrid/indexer rollback, failed-load fallback, >8K ring-wrap, byte-budget pin-preservation, and >512-token prefix-eligibility fixtures pass on the experimental branch without reopening general checkpoint thinning.",
      "review_status": "preserved",
      "review_basis": "Mapped directly to Stage-3 proposed checkbox KPF-INDEXER-ROLLBACK-AND-BYTE-BUDGET-1 in handoffs/active/kv-cache-program.md (kv-prefix-fork-and-paged-attention).",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "KPF-INDEXER-ROLLBACK-AND-BYTE-BUDGET-1",
          "task_text": "- [ ] **KPF-INDEXER-ROLLBACK-AND-BYTE-BUDGET-1** [non-inference] Before post-v12 cherry-pick of KPF-CKPT-THINNING-25592-RESTORE-1 (6d5698f0d), audit and add regression fixtures for (a) draft-path common_context_seq_rm abort parity and failed in-memory partial-state load fallback (fdfabc802 server-context.cpp:6196-6305), (b) Qwen4 >8K rolling-indexer raw-tail round-trip ownership (confirming no silent abort or drift across ring wrap), (c) optional byte-budget accounting including spare/in-flight buffers while strictly preserving pinned KPF/PFXC anchors, and (d) model-free full-system/tools prefix eligibility (>512 tokens, 2048-token boundaries).",
          "acceptance": "Deterministic server/indexer rollback + byte-budget + prefix-eligibility unit/integration tests PASS and audit receipt filed."
        }
      ]
    },
    "D10-08": {
      "required_outcome": "Experimental staged disk persistence prototype passes exact round-trip, unrelated-slot progress under slow write, wrong-identity, corrupt-file, ENOSPC, and cancel-rollback fixtures, with p95/p99 ITL and temp-RSS receipt filed.",
      "review_status": "preserved",
      "review_basis": "Mapped directly to Stage-3 proposed checkbox KPF-STAGED-DISK-CONVERSATION-1 in handoffs/active/kv-cache-program.md (kv-prefix-fork-and-paged-attention).",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "KPF-STAGED-DISK-CONVERSATION-1",
          "task_text": "- [ ] **KPF-STAGED-DISK-CONVERSATION-1** [non-inference] Prototype bounded staged disk conversation save/restore reusing existing EPYC full-state/host-mirror serialization and explicit session ownership (Basalt v0.7.2 cooperative staging pattern), gating any adoption on unrelated-slot decode progress during slow writes, corrupt-file/ENOSPC/canceled-write rollback preserving the prior snapshot, and exact target/draft/recurrent round-trip parity.",
          "acceptance": "Fault-injection + round-trip + unrelated-slot non-stall tests PASS and bounded ITL/RSS receipt filed."
        }
      ]
    },
    "D10-09": {
      "required_outcome": "INF-59 evaluator enforces fail-closed authority-tier keep-set ordering and authority-boundary-safe pooling with unit tests passing, and offline 27B frontier JSON receipt includes matched-bytes SOCKET vs QSA/LSA/Lux comparison.",
      "review_status": "preserved",
      "review_basis": "Mapped directly to Stage-3 proposed checkbox INF59-AUTHORITY-TIER-AND-SOCKET-SCREEN-1 in handoffs/active/long-context-program.md (attention-matching-kv-compaction).",
      "task_refs": [
        {
          "owner": "handoffs/active/long-context-program.md",
          "task_id": "INF59-AUTHORITY-TIER-AND-SOCKET-SCREEN-1",
          "task_text": "- [ ] **INF59-AUTHORITY-TIER-AND-SOCKET-SCREEN-1** [non-inference] Port AuthorityKV's Apache-2.0 training-free protected/eligible/demoted tier-then-score ordering rule into the INF-59 KV-compaction evaluator (failing closed on out-of-range/missing orchestrator token offsets instead of silently dropping them, sorting kept indices by position, and preventing Lux/PHOTON pooling from mixing protected and untrusted spans), and add a matched-bytes SOCKET data-agnostic selector arm alongside QSA/LSA and Lux in the existing offline 27B KV frontier harness.",
          "acceptance": "Fail-closed authority-tier unit tests PASS + offline 27B frontier JSON receipt including SOCKET arm filed."
        }
      ]
    },
    "D10-10": {
      "required_outcome": "Request-assembly prefix-stability audit receipt and deterministic unit tests pass (verifying zero mid-window prefix/tool mutation and authentic untrusted-tool provenance preservation under compaction).",
      "review_status": "preserved",
      "review_basis": "Mapped directly to Stage-3 proposed checkbox CM-PREFIX-FREEZE-AND-AUTHORITY-AUDIT-1 in handoffs/active/context-and-token-economy.md (tool-output-compression).",
      "task_refs": [
        {
          "owner": "handoffs/active/context-and-token-economy.md",
          "task_id": "CM-PREFIX-FREEZE-AND-AUTHORITY-AUDIT-1",
          "task_text": "- [ ] **CM-PREFIX-FREEZE-AND-AUTHORITY-AUDIT-1** [non-inference] Run a one-off non-inference audit of epyc-orchestrator request assembly enforcing MiniMax Code's Prefix/Window Freeze invariant (no volatile fields in stable prefix, admitted history and declared tool catalogs never rewritten between compactions, extra requests and tool-call errors counted alongside prompt tokens; zero CC-BY 3.0 mcode-stack files imported), and extend pinned-governance compaction evaluation with authentic orchestrator role/provenance untrusted-tool conflict spans.",
          "acceptance": "Prefix-stability audit receipt + targeted pytest + ruff PASS with zero mid-window mutation and zero CC-BY imports."
        }
      ]
    },
    "D10-11": {
      "required_outcome": "Target-drop admission bug fixed with failing-before/passing-after unit tests (target 1->0 and missing/invalid results rejected), confirmation-rerun + A/A noise-floor + Reopen/Protect + provenance-scoped experience gate tests PASS and ruff clean.",
      "review_status": "preserved",
      "review_basis": "Mapped directly to Stage-3 proposed checkbox EVL14-TARGET-GUARD-AND-INFRARSI-GATE-1 in handoffs/active/eval-tower-program.md (fable5-window2-findings-01-optimizer-integrity).",
      "task_refs": [
        {
          "owner": "handoffs/active/eval-tower-program.md",
          "task_id": "EVL14-TARGET-GUARD-AND-INFRARSI-GATE-1",
          "task_text": "- [ ] **EVL14-TARGET-GUARD-AND-INFRARSI-GATE-1** [non-inference] HIGH-PRIORITY BUGFIX: repair the verified EVL-14 EvoSkillQA admission defect in epyc-orchestrator@b79e4975 (which checks delta < -tau only on historical and cluster-adjacent partitions and admits candidates even when target drops 1->0), requiring a predeclared positive target improvement and fail-closed refusal on missing/invalid results; add InfraRSI-style independent confirmation re-run, measured A/A noise-floor calibration for tau, Reopen+Protect paired verifier replay cases, device/software-scoped experience provenance, and separate rejection classes (integration failure vs measured slowdown).",
          "acceptance": "Targeted pytest (including target 1->0, missing/invalid, Reopen/Protect, and noise-floor fixtures) + ruff PASS."
        }
      ]
    },
    "D10-12": {
      "required_outcome": "LIMIT-small + synonym control cell runs cleanly in REPL-EMB eval emitting recall@k sliced by lexical-overlap vs paraphrase across BM25, EG2@256, EG2@768, RRF, and +reranker with RRF demotion assertion checked.",
      "review_status": "preserved",
      "review_basis": "Mapped directly to Stage-3 proposed checkbox REPL-EMB-LIMIT-RRF-CONTROL-1 in handoffs/active/memory-program.md (repl-session-memory-maturity).",
      "task_refs": [
        {
          "owner": "handoffs/active/memory-program.md",
          "task_id": "REPL-EMB-LIMIT-RRF-CONTROL-1",
          "task_text": "- [ ] **REPL-EMB-LIMIT-RRF-CONTROL-1** [non-inference] Add a LIMIT-small (46 documents, all pairs) plus synonym-variant control cell to the REPL-EMB evaluation suite comparing BM25, EG2@256, EG2@768, RRF(BM25+EG2, RRF_K=60), and +reranker, verifying that RRF does not demote BM25-only hits relative to BM25 alone and slicing recall by lexical-overlap vs paraphrase.",
          "acceptance": "REPL-EMB LIMIT control eval JSON receipt + targeted pytest + ruff PASS."
        }
      ]
    },
    "D10-13": {
      "required_outcome": "Deterministic background-child FD-inheritance regression test added and passing in bounded time (<< timeout) alongside existing broker_v6 unit tests and ruff clean.",
      "review_status": "preserved",
      "review_basis": "Mapped directly to Stage-3 proposed checkbox HARNESS-BROKER-STDOUT-FD-HANG-1 in handoffs/active/harness-program.md (agentic-serving-harness-fixes).",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-BROKER-STDOUT-FD-HANG-1",
          "task_text": "- [ ] **HARNESS-BROKER-STDOUT-FD-HANG-1** [non-inference] Run a deterministic unit probe on broker_v6.py:1197 (communicate()) with a shell command that exits while a background child inherits stdout/stderr FDs (e.g. sleep 30 & echo done), and if it hangs until timeout apply bounded pipe-EOF/process-group cleanup without breaking normal streaming commands.",
          "acceptance": "Targeted broker_v6 pytest (including inherited-FD background child case) + ruff PASS."
        }
      ]
    },
    "D10-14": {
      "required_outcome": "Maintain explicit trigger-gated monitor M1 in handoffs/active/colab-training-program.md without premature build or training spend.",
      "review_status": "closed-with-basis",
      "review_basis": "INF-89 Colab governance record: ZERO new Colab training jobs added today. DMTP premise check (P2) reuses released Piggy12 weights at zero training cost; record DMTP dual-anchor as a layout dependency for COLAB-DF2-BLOCK16-SWEEP-1 and COLAB-SELECTOR-FIT-1; keep LongSpark (3861/3870) and Opera-1 (3829, same-judge bias, no GPU-hours) monitor-only; Qwen4 own-harness RL remains BLOCKED (-8.00 pp NO_GO).",
      "task_refs": []
    },
    "D10-15": {
      "required_outcome": "Maintain explicit trigger-gated monitor M2 in handoffs/active/speculative-decoding.md without premature build or training spend.",
      "review_status": "closed-with-basis",
      "review_basis": "Monitor-only triggers for INF-50: (a) HiDraft (3825/3826) public code release; (b) post-v12 Wave 40 DSpark layer-launch profile on gfx90a before any vLLM #62131 (3871) BF16/Q8 mono-fusion prototype; (c) MiMiMo (3830) and UpLoop (3849) looped-LM weights under existing M1 K0 parity gate; (d) DFly2 (intake-2988/2999 re-encounter) native-sparse drafter design reference; (e) plasm (3816) 12-CCD L3-sharded CPU drafter sizing note (conflicts with NPS4 96 MiB quarter-socket L3).",
      "task_refs": []
    },
    "D10-16": {
      "required_outcome": "Maintain explicit trigger-gated monitor M3 in handoffs/active/kernel-champion-and-promotion.md without premature build or training spend.",
      "review_status": "closed-with-basis",
      "review_basis": "Monitor post-v12 upstream HIP/MoE/PLE items: (a) llama.cpp #33963/#32076 (3820/3855) in-graph MoE cache (currently excludes HIP; requires minimal HIP mapped-host publish/complete litmus first); (b) llama.cpp #34164 (3821) Qwen4 PLE direct depthwise conv (frozen HIP path requires F32 vs our shifted-sum PLE); (c) vLLM #60731 (3852) gfx942 FP8 mono-layer fallback patterns (CDNA2 has no FP8); (d) nefon PR #2 (3850) wave32 EXL3 shim reference (revisit only if native CDNA2 MFMA EXL3-4 screen is prioritized).",
      "task_refs": []
    },
    "D10-17": {
      "required_outcome": "Maintain explicit trigger-gated monitor M4 in handoffs/active/long-context-program.md without premature build or training spend.",
      "review_status": "closed-with-basis",
      "review_basis": "Monitor-only triggers for INF-59: (a) KVTC (3864) storage-only PCA transform coding (reopen ONLY if KV save/restore/offload bytes become a measured bottleneck; 20x is vs FP16, ~5-6x vs q4_0); (b) Context Sparsity (3840, batch-1 indexer gain is 1.46x, not 10x); (c) AnchorKV (3844) harm-anchor soft penalty secondary to AuthorityKV hard tiers.",
      "task_refs": []
    },
    "D10-18": {
      "required_outcome": "Maintain explicit trigger-gated monitor M5 in handoffs/active/kv-cache-program.md without premature build or training spend.",
      "review_status": "closed-with-basis",
      "review_basis": "Monitor-only triggers for KPF: (a) nefon (3817/3856/3857) --session-resume 134K passkey recall (PR #4 re-enabled PHOTON end-checkpoint without explicit --session-resume proof); (b) llamAmpere (3851) mmproj rotation and spare-plan allocation fallback; (c) preserve completed KPF-CKPT-THINNING-25592-RESTORE-1 (6d5698f0d) without reopening general thinning.",
      "task_refs": []
    },
    "D10-19": {
      "required_outcome": "Maintain explicit trigger-gated monitor M6 in handoffs/active/quantization-and-low-bit.md without premature build or training spend.",
      "review_status": "closed-with-basis",
      "review_basis": "Monitor-only for INF-80: SignRoundV2 (3846, pre-tuning re-derives llama.cpp imatrix with no GGUF/KLD proof) and Disaggregated Quantization (intake-2467 re-encounter; FP4 absent on MI210, quality leg already measured by NEW-13).",
      "task_refs": []
    },
    "D10-20": {
      "required_outcome": "Prevent ungrounded adoption or champion churn via explicit closure K1.",
      "review_status": "closed-with-basis",
      "review_basis": "NO-GO / Declined: video-memory-ctf (3827) ships no codec code and no license, X-thread AV1 12.78x / JPEG 6.80x / 268 ms figures are absent from repo, and Zen 5 4T AV1 decode (~0.24 GB/s) is orders of magnitude below the ~36 GB/s needed to beat MI210 H2D transfer.",
      "task_refs": []
    },
    "D10-21": {
      "required_outcome": "Prevent ungrounded adoption or champion churn via explicit closure K2.",
      "review_status": "closed-with-basis",
      "review_basis": "Not Applicable: RIFT (3860) explicitly excludes tail-augmented drafters (DFlash2/DSpark); its single MTP probe does not refute HiDraft.",
      "task_refs": []
    },
    "D10-22": {
      "required_outcome": "Prevent ungrounded adoption or champion churn via explicit closure K3.",
      "review_status": "closed-with-basis",
      "review_basis": "Not Applicable / Declined: llama.cpp #34209 (3822) is RDNA2 gfx1032-only (champion CDNA2 crossovers are already earlier); NoCompiler (3823) targets RV64/AArch64/Thumb-2 with modeled llvm-mca cycles (no x86-64/AMDGCN); NVIDIA GTP (3824) + Megatron-LM (intake-112 re-encounter) is 12,288-GPU distributed training.",
      "task_refs": []
    },
    "D10-23": {
      "required_outcome": "Prevent ungrounded adoption or champion churn via explicit closure K4.",
      "review_status": "closed-with-basis",
      "review_basis": "Declined: plasm (3816) lossy Q8_0->Q4_0 dense/LM-head repack and gfx1201-only kernels; Basalt (3818) Blackwell-only MXFP8 block-scaled PTX; EntQuant (3845) FP8 entropy rate (absent on MI210, 1.5-2x slower than BF16, NVIDIA nvCOMP-only).",
      "task_refs": []
    },
    "D10-24": {
      "required_outcome": "Prevent ungrounded adoption or champion churn via explicit closure K5.",
      "review_status": "closed-with-basis",
      "review_basis": "Knowledge-only / Declined: HySparse2 (3848) requires pretraining from scratch; @SethBurkart donor weight bank (intake-3841, stage1-unverified) is quarantined inline pretraining material with zero verified artifacts (zero metrics cited); Antinuous Monitor (3834) is a closed agent-monitoring product.",
      "task_refs": []
    },
    "D10-25": {
      "required_outcome": "Prevent ungrounded adoption or champion churn via explicit closure K6.",
      "review_status": "closed-with-basis",
      "review_basis": "Knowledge-only / Not Applicable: Familiar-1 (3837) has unreleased weights and unequal eval time limits (120s vs 750s; speech background only); Ideogram-4.6-dev (3838) is a 9B image-editing model with zero EPYC/MI210 text-serving priority.",
      "task_refs": []
    }
  },
  "proposed_tasks": [
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **MI210-DPP-WARP-REDUCE-MAX-1** [inference] Post-v12 only (after fdfabc802 v12 promotion): ISA-inspect gfx90a quantize_q8_1, topk-moe, and fattn-vec for ds_bpermute emitted by warp_reduce_max (ggml/src/ggml-cuda/common.cuh:543 @fdfabc802), and port AITER-style guarded width-32/64 DPP warp_reduce_max on an experimental branch with bit-exact max parity and ABBA decode timing."
    },
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **MI210-WVSPLITK-WHOLE-ROW-GEMV-1** [inference] Post-v12 only (after fdfabc802 v12 promotion): run a bounded MI210 Q8_0 bs=1 GEMV microbench testing whole-row wave ownership (YT in {4,8} rows over K, 4x 16B NT loads in flight) against eight_warp_q8_cdna2 across N in {2048,5120,248320}, and forward-port PR #33618 negative expert-ID skip conformance across local HIP MMVQ, ADD_ID, MMVF, and MMQ kernels on an experimental branch."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **INF50-HIDRAFT-AND-WIN256-PROBE-1** [non-inference] Run a zero-champion-contact offline long-context acceptance-ceiling probe on existing 2048-window DFlash2/DSpark GGUFs (32K-128K prefixes) comparing (a) incumbent 2048 window, (b) training-free 256-token window metadata override (dflash.attention.sliding_window=256 on a copied GGUF), and (c) HiDraft target-attention page selection (GPU-resident first; defer host-DRAM tier), and annotate INF50-FREELONG-DISTANCE-DIAG-1 that its 4K-32K NO-GO does not bound HiDraft."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **INF50-DMTP-27B-AND-Q38FN-REPLAY-1** [non-inference] Run a zero-Colab-spend offline DMTP premise replay comparing native MTP vs stock DFlash2 vs released DMTP weights (Piggy12/Qwen3.8-27B-DMTP matching 81/83 stock DFlash2 tensors; plus Piggy12/Qwen3.8-next-120b-dmtp) on frozen shared prefixes, checking sliding-window config parity (unbounded vs 2048) and license provenance, and gating both a llama.cpp DFlash2T1LowRankResidualDraftModel converter/driver port and any heavier Qwen4-35B-A3B-dmtp HC/output-gate/MRoPE graph port."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **INF50-PLASM-2BIT-HEAD-SCREEN-1** [non-inference] Run an offline-only draft-head recall screen on captured Qwen4 draft hidden states comparing plasm's uniform 4-level 2-bit per-128-row chunk-winner screen + 256-row exact rescore against our SVD r=128 and FlashHead baselines (strictly draft head only; never approximate target LM head; rejects lossy Q8_0->Q4_0 repack)."
    },
    {
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "task_text": "- [ ] **IQ-PAIR1-TRELLIS-AND-ENTROPY-AUDIT-1** [non-inference] Run (a) an offline entropy-slack audit of our deployed Q8_0, Q4_K_M, and IQ4_XS GGUFs (dropping MINE/tANS immediately if entropy headroom < 1.5 bpw), (b) an isolated Basalt STQ PAIR1 trellis parity fixture (21 rates x 65,536 codewords + Zen 5 AVX-512 5120x2304 routed-expert microbench vs IQ2/MXFP4, keeping PAIR1 metadata distinct from EXL3 mul1/mcg), and (c) enforce INF-80 provenance separation across edited vs stock weights, whole-pack precision changes, and exact vs mode-biased drafting."
    },
    {
      "owner": "handoffs/active/kv-cache-program.md",
      "task_text": "- [ ] **KPF-INDEXER-ROLLBACK-AND-BYTE-BUDGET-1** [non-inference] Before post-v12 cherry-pick of KPF-CKPT-THINNING-25592-RESTORE-1 (6d5698f0d), audit and add regression fixtures for (a) draft-path common_context_seq_rm abort parity and failed in-memory partial-state load fallback (fdfabc802 server-context.cpp:6196-6305), (b) Qwen4 >8K rolling-indexer raw-tail round-trip ownership (confirming no silent abort or drift across ring wrap), (c) optional byte-budget accounting including spare/in-flight buffers while strictly preserving pinned KPF/PFXC anchors, and (d) model-free full-system/tools prefix eligibility (>512 tokens, 2048-token boundaries)."
    },
    {
      "owner": "handoffs/active/kv-cache-program.md",
      "task_text": "- [ ] **KPF-STAGED-DISK-CONVERSATION-1** [non-inference] Prototype bounded staged disk conversation save/restore reusing existing EPYC full-state/host-mirror serialization and explicit session ownership (Basalt v0.7.2 cooperative staging pattern), gating any adoption on unrelated-slot decode progress during slow writes, corrupt-file/ENOSPC/canceled-write rollback preserving the prior snapshot, and exact target/draft/recurrent round-trip parity."
    },
    {
      "owner": "handoffs/active/long-context-program.md",
      "task_text": "- [ ] **INF59-AUTHORITY-TIER-AND-SOCKET-SCREEN-1** [non-inference] Port AuthorityKV's Apache-2.0 training-free protected/eligible/demoted tier-then-score ordering rule into the INF-59 KV-compaction evaluator (failing closed on out-of-range/missing orchestrator token offsets instead of silently dropping them, sorting kept indices by position, and preventing Lux/PHOTON pooling from mixing protected and untrusted spans), and add a matched-bytes SOCKET data-agnostic selector arm alongside QSA/LSA and Lux in the existing offline 27B KV frontier harness."
    },
    {
      "owner": "handoffs/active/context-and-token-economy.md",
      "task_text": "- [ ] **CM-PREFIX-FREEZE-AND-AUTHORITY-AUDIT-1** [non-inference] Run a one-off non-inference audit of epyc-orchestrator request assembly enforcing MiniMax Code's Prefix/Window Freeze invariant (no volatile fields in stable prefix, admitted history and declared tool catalogs never rewritten between compactions, extra requests and tool-call errors counted alongside prompt tokens; zero CC-BY 3.0 mcode-stack files imported), and extend pinned-governance compaction evaluation with authentic orchestrator role/provenance untrusted-tool conflict spans."
    },
    {
      "owner": "handoffs/active/eval-tower-program.md",
      "task_text": "- [ ] **EVL14-TARGET-GUARD-AND-INFRARSI-GATE-1** [non-inference] HIGH-PRIORITY BUGFIX: repair the verified EVL-14 EvoSkillQA admission defect in epyc-orchestrator@b79e4975 (which checks delta < -tau only on historical and cluster-adjacent partitions and admits candidates even when target drops 1->0), requiring a predeclared positive target improvement and fail-closed refusal on missing/invalid results; add InfraRSI-style independent confirmation re-run, measured A/A noise-floor calibration for tau, Reopen+Protect paired verifier replay cases, device/software-scoped experience provenance, and separate rejection classes (integration failure vs measured slowdown)."
    },
    {
      "owner": "handoffs/active/memory-program.md",
      "task_text": "- [ ] **REPL-EMB-LIMIT-RRF-CONTROL-1** [non-inference] Add a LIMIT-small (46 documents, all pairs) plus synonym-variant control cell to the REPL-EMB evaluation suite comparing BM25, EG2@256, EG2@768, RRF(BM25+EG2, RRF_K=60), and +reranker, verifying that RRF does not demote BM25-only hits relative to BM25 alone and slicing recall by lexical-overlap vs paraphrase."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **HARNESS-BROKER-STDOUT-FD-HANG-1** [non-inference] Run a deterministic unit probe on broker_v6.py:1197 (communicate()) with a shell command that exits while a background child inherits stdout/stderr FDs (e.g. sleep 30 & echo done), and if it hangs until timeout apply bounded pipe-EOF/process-group cleanup without breaking normal streaming commands."
    }
  ]
}
```
