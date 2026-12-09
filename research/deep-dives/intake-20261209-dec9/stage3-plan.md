# Research Intake Stage-3 Plan — Dec 9, 2026 Morning Brief (`intake-3757..intake-3814`)

- **Session ID:** `dec09-2026-morning-brief` | **Date:** `2026-12-09` | **Lane HEAD:** `88a8d96e2bfcee3796ed6a4d0a62b6eb9be6c262` | **Frozen Champion Audited:** `fdfabc802` (Wave 40 Final Unified Super-Champion)
- **Corpus processed (3 Stage-2 waves; gate closed):** `29` submitted sources (`28` new `intake-3757..3784` incl. `1` inline `@0xBakeer` + `1` KB re-encounter `intake-1996` Terminal-RSI v3) + `10` Stage-1 Phase-3 expansions (`intake-3785..3794`) + `14` Wave-2 expansions (`intake-3795..3808`) + `6` Wave-3 expansions (`intake-3809..3814`) = **`58` new entries** (`57` `dive-verified`, `1` `stage1-unverified` [`intake-3767` inline]).
- **Raw-anchor verification:** `233/233` (`100%`) new claim anchors verified and stamped (`validate_intake.sh --check-anchors --write-marks` exit `0`; `6,493` global verified).
- **Subagent count by model (Stages 1–2, Waves 1–3 + Audits):** `2 × opus` (`d01`, `d02`), `2 × gpt-6.1-sol` (`d03`, `d04`), `6 × sonnet` (`d05`, `d06`, `d08`, `w2a`, `w2c`, `w3b`), `5 × gpt-6.1-terra` (`d07`, `d09`, `w2b`, `w2d`, `w3a`), `1 × sonnet` (claim-index alignment), `9 × haiku` (`6` Stage-1 extraction batches + `3` second-reader entailment passes) = **25 workers total** (all pinned to `nice -n 19 taskset -c 20-23`, ZERO GPU).
- **Stage-3 guardrail:** ZERO unverified metrics from `intake-3767` (`stage1-unverified` inline `@0xBakeer`) or the 1 second-reader `NO` anchor (`intake-3761` anchor 5) are relied upon as proof. ZERO handoffs have been edited (`git status handoffs/` clean).

## Pre-v12 Operator Squeeze-In Decision (`fdfabc802` Frozen Champion)

**Unanimous Code- & ISA-Pinned Recommendation: DO NOT squeeze any of the three kernel items in before v12 promotion (`K1`). Keep `fdfabc802` frozen for v12 promotion.**

| Candidate | Pre-v12 Verdict | Verified Evidence against Frozen Champion `fdfabc802` | Recommended Path |
|---|---|---|---|
| **LoD Attention** (`intake-3757/3758`, `d01`+`w2a`) | **NO** | 27B decode Amdahl ceiling ≤4–8% at 32–64K; KV-memory claim (-51.9%/-57.3%) is vs BF16 (negative vs our `q4_0` KV); 3-tier loses -13 to -20 pp on RULER MK2/3; A3B `D=256/GQA=8` unsupported by release; touches KV layout & FA dispatch. | Zero-champion-contact offline frontier + semantic page-mean INT4 screen (`P1` `LOD-OFFLINE-FRONTIER-AND-PAGEMEAN-1`) comparing QSA/LSA vs LoD vs Double-P adaptive top-p (`p1=0.95, p2=0.7`). |
| **Kimi Delta Attention** (`intake-3761/3786/3787`, `d02`) | **NO** | Champion `fdfabc802` CPU Wave 13–25 (`ops.cpp:22735`, `23388`) and MI210 `gdn-sublayer.cu:1-16` already fuse almost everything; ~3 remaining CPU decode barriers ≈ `0.26 ms/tok` (~0.3%, below noise); Zen 5 1 MiB L2 cannot hold 2.25 MiB/core/tok across layers (`Q38FN 108 MiB/tok`); FlashKDA chunk-16 BF16 requires KDA's `-5` gate clamp absent in Qwen GDN. | Post-v12 (`P2` `CPU-GDN-OPT229-KLD-AND-PREFILL-PROBE-1`): measure already-written `OPT-229` chunked CPU prefill with KLD gate first. |
| **AITER `6590a4f` LDS Swizzle** (`intake-3765`, `d03`) | **NO** | Wave 39 (`48ed21a46`) already cut MI210 HC `4.35 -> 2.39 ms/step`. Standalone ROCm 6.2/clang 18 gfx90a ISA probe + 32-bank phase math confirmed residual 2-way BF16 read & 4-way gather conflicts, but conditional total bank-service ceiling across 80 HC pairs/step is only **`0.041–0.119 ms/step` (~0.3–0.8%)** with **zero occupancy gain** (removing stage pad saves 2,048 B/block, still >32 KiB). | Post-v12 (`P2` `HC-W39-LDS-STALL-AUDIT-AND-SWIZZLE-1`): `rocprofv3` LDS-stall audit + adapted `logical_chunk XOR (row & 3)` swizzle smoke only if measured stalls exceed `0.15 ms/step`. |

## Executive Summary & Action Architecture (7 Packets, 12 Boxes, 5 Monitors, 6 Closures)

| Packet | Owner Handoff | Boxes | Core Decision / Deliverable |
|---|---|---|---|
| P1 | `long-context-program.md` (`INF-59`) | `LOD-OFFLINE-FRONTIER-AND-PAGEMEAN-1`, `INF59-CALKV-CONST-CONTROL-AND-KEYKLD-1` | Zero-champion-contact offline frontier screen (QSA/LSA vs LoD vs Double-P adaptive top-p + semantic page-mean INT4) and CalKV 94%-retention per-head constant-bias control `C2` + key-token KLD for INF-59 & `COLAB-PHOTON-KV-COMPRESSOR-27B-1` 1–2h smoke. |
| P2 | `kernel-champion-and-promotion.md` (`INF-65`) + `cpu-decode-roofline-program.md` (`INF-70`) | `HC-W39-LDS-STALL-AUDIT-AND-SWIZZLE-1`, `CPU-GDN-OPT229-KLD-AND-PREFILL-PROBE-1`, `CPU-FA-QUANT-ASYM-PREFILL-33664-1` | **Strictly post-v12** experimental kernel checks: MI210 W39 HC `rocprofv3` LDS-stall audit + adapted XOR swizzle, Zen 5 existing `OPT-229` chunked GDN prefill KLD/share probe, and PR `#33664` dense quantized/asymmetric KV CPU FA prefill port. |
| P3 | `quantization-and-low-bit.md` (`INF-80`) | `HIP-IQ-EXACT-AND-SIGNED-Q8-GUARD-1` | Port PR `#34170` `MUL_MAT_IQ_EXACT` regression guard for Wave-38 `9f1f83d38` exact-float IQ2/IQ3 MMVQ + PR `#33585` signed-Q8 `int8_t` portability audit & CI `-fsigned-char` check. |
| P4 | `kv-cache-program.md` (`RTG-58`) | `KPF-CKPT-THINNING-25592-RESTORE-1`, `KPF62-COMPRESSED-ANCHOR-SELECTOR-1` | Adapt PR `#28302/#34101` min-step checkpoint thinning + PR `#25592` exact-position restore (rejecting `#24797` trimming) with controlled Linux `mmap`/`--no-mmap` refault replay; screen QCFuse/ProphetKV chunk selectors offline on attention-only models. |
| P5 | `harness-program.md` (`UFH-01`) | `HARNESS-LOWBIT-TRACE-CENSUS-1` | Zero-decode offline census of archived `Qwen4 Q4_K_M`/`Q38FN IQ4_XS` vs `Q8_0` reasoning traces (non-term, CTIR, `commit_gap`, 20-gram loop rescue) gating any live `CAL48` Think-Budget/s1 A/B. |
| P6 | `context-and-token-economy.md` (`RTG-08`) | `CM-BOOKMARK-RECOVERABLE-POINTER-1` | Offline replay comparing Context Bookmarking typed recoverable pointers + single load-call vs incumbent `CM-COMPACT`/REPL spill with explicit prompt-cache prefix-hit tracking. |
| P7 | `eval-tower-program.md` (`EVL-14`) | `EVL14-SKILL-REGRESSION-GATE-1`, `EVL14-MEMDELTA-CONTROLLED-MATRIX-1` | Extend `skill_efficacy_paired_ab.py` with EvoSkillQA partitioned-replay historical+adjacent regression gate + RLVR infra/schema-drift preflight lint; codify MemDelta/LongMemEval controlled memory-eval baseline validator. |

## Running `INF-89` Colab Ultra 20x Training Backlog Status

- **No new Colab training job added today.** Existing Month-1 queue (`COLAB-DF2-BLOCK16-SWEEP-1`, `COLAB-SELECTOR-FIT-1`, `COLAB-PHOTON-KV-COMPRESSOR-27B-1` `1–2 G4-h` smoke) stays unchanged, except `P1` (`INF59-CALKV-CONST-CONTROL-AND-KEYKLD-1`) adds CalKV's zero-architecture per-head constant-bias control `C2` (`94%` retention) and key-token KLD into the approved `1–2 G4-h` PHOTON smoke before any future full `Qwen4-27B` spend.
- **Qwen4 own-harness RL remains BLOCKED** by `HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO` (`-8.00 pp`); `intake-3772` (2B financial-tool RLVR) is a different regime and does not unblock it (`M5`). Terminal-RSI (`intake-1996`/`3774`/`3775`) is multi-node Ray + Daytona, not Colab-viable (`K4`).

## Per-Claim Second-Reader Entailment Audit (`haiku`, 233 Anchors)

- **Summary:** `total_anchors=233`, `yes=102`, `partial=130`, `no=1` (after mechanical `claim_index` alignment repair across 27 entries; all 233 raw-anchor quotes preserved verbatim).
- **Disagreements surfaced to operator (never auto-overturned; excluded from plan proof):**
  - `intake-3761` anchor `5` (claim `0`): quote is NUMA/core-binding setup; no speedup figures

## Minimum-Rigor Controls, Dependencies & Safe Concurrency

- **Six-control floor:** Every empirical offline screen/probe (`P1`, `P2`, `P4` replay, `P5` census, `P6` replay) pins frozen inputs/manifests, incumbent baselines (`QSA/LSA`, `fdfabc802`, `Q8_0`, `CM-COMPACT`/`KPF-62`), per-item raw outputs, held-out splits/prompts, full invalid/failure/abstention denominators, and predeclared stop/promotion rules. Deterministic infrastructure/hygiene tasks (`P3` `MUL_MAT_IQ_EXACT` + `int8_t`, `P7` validators) replace holdouts with conformance/mutation fixtures and deterministic refusal cases.
- **Dependencies & safe concurrency:** All 9 non-inference boxes (`P1`, `P3`, `P4`, `P5`, `P6`, `P7`) are **zero-champion-contact** and can execute concurrently across S3/S2 spare cores immediately without delaying v12 promotion. All 3 inference kernel boxes in `P2` are strictly **post-v12** (queued after v12 promotion lifts the `fdfabc802` freeze) and run independently on MI210 (`HC-W39`) vs Zen 5 (`OPT-229`, `#33664`).

## Proposed Handoff Boxes & Compiled Brief Specs (Stage 4 applies via `handoff_box.py add --brief`)

### `LOD-OFFLINE-FRONTIER-AND-PAGEMEAN-1` (`P1` -> `handoffs/active/long-context-program.md` :: `attention-matching-kv-compaction`)
```markdown
- [ ] **LOD-OFFLINE-FRONTIER-AND-PAGEMEAN-1** [non-inference] Run a zero-champion-contact Zen 5 offline KV frontier and semantic page-mean INT4 screen on captured Qwen3.8-27B 16 global-attention layers at 32K/64K comparing matched bytes-read budgets across QSA/LSA top-k, LoD 2-tier/3-tier (RetroInfer eq.2 reference), Double-P adaptive top-p (p1=0.95, p2=0.7), Lux chronological pooling, and semantic 16-entry page-mean INT4 residuals.
      · done when: Offline JSON receipt in epyc-inference-research reports per-layer output KL, MK-NIAH needle-position recall, and semantic vs chronological INT4 residual error at matched byte budgets with GO/DROP verdict.
      · gate: none        · inputs: `research/deep-dives/intake-20261209-dec9/d01-lod-attention.md` `research/deep-dives/intake-20261209-dec9/w2a-lod-priors.md`
```
- **Brief `--where`:** `epyc-inference-research:scripts/benchmark/` | **Brief `--approach`:** `Extend existing Lux/SealKV offline 27B KV scripts on Zen 5 without touching frozen fdfabc802; compare QSA/LSA, LoD 2/3-tier, Double-P adaptive top-p, and semantic 16-entry page-mean INT4 at equal bytes-read.` | **Brief `--acceptance`:** `Offline JSON receipt reports KL, MK-NIAH recall, and semantic vs chronological INT4 residual error at equal byte budgets with GO/DROP verdict.`

### `INF59-CALKV-CONST-CONTROL-AND-KEYKLD-1` (`P1` -> `handoffs/active/long-context-program.md` :: `attention-matching-kv-compaction`)
```markdown
- [ ] **INF59-CALKV-CONST-CONTROL-AND-KEYKLD-1** [non-inference] Add a key-token KLD subset (CalKV long-context-dependent tokens) and a 4-rung control ladder (C0 plain pooling, C1 training-free log-count bias, C2 jointly calibrated per-head constant-bias control retaining 94% of CalKV gain, C3 learned rank-22 adapter) to the INF-59 KV-compaction evaluator and scripts/colab_prep/colab_photon_kv_compressor_27b.py.
      · done when: INF-59 offline evaluator and colab_photon_kv_compressor_27b.py emit key-token KLD and enforce C0/C1/C2/C3 comparison with unit tests passing and zero ruff errors.
      · gate: none        · inputs: `research/deep-dives/intake-20261209-dec9/d06-calkv-and-residual-mass.md` `research/deep-dives/intake-20261209-dec9/w2d-kv-recomp-and-memory-bench.md` `handoffs/active/colab-training-program.md`
```
- **Brief `--where`:** `epyc-inference-research:scripts/colab_prep/colab_photon_kv_compressor_27b.py` | **Brief `--approach`:** `Wire key-token KLD stratification and per-head jointly calibrated constant control C2 into the 1-2 G4-h PHOTON Colab smoke script and INF-59 offline screen so any learned adapter must beat C2.` | **Brief `--acceptance`:** `Unit tests + validate_colab_package.py PASS with key-token KLD and C0/C1/C2/C3 control ladder enforced.`

### `HC-W39-LDS-STALL-AUDIT-AND-SWIZZLE-1` (`P2` -> `handoffs/active/kernel-champion-and-promotion.md` :: `c22-signed-experimental-checks`)
```markdown
- [ ] **HC-W39-LDS-STALL-AUDIT-AND-SWIZZLE-1** [inference] Post-v12 only (after fdfabc802 v12 promotion): profile qwen4-hc-mfma-w39.cuh on MI210 with rocprofv3 LDS bank-conflict counters and full-kernel disassembly, and if measured LDS stalls exceed 0.15 ms/step prototype the algebraically verified logical_chunk XOR (row & 3) packed-BF16 swizzle and scalar acc/gl gather layout on an experimental branch.
      · done when: Post-v12 MI210 rocprofv3 LDS-stall receipt filed with per-kernel counter breakdown and GO/DROP decision; if GO, experimental branch passes 0-spill/0-hazard gates, KLD parity, and paired ABBA >= 0.15 ms/step saving.
      · gate: none        · inputs: `research/deep-dives/intake-20261209-dec9/d03-aiter-lds-swizzle-and-hip-prs.md`
      · stop rule: Stop-on-answer immediately after rocprofv3 LDS-stall audit if measured W39 HC bank-conflict cost <= 0.15 ms/step (DROP without kernel edit); otherwise stop after 3 ABBA pairs if step saving < 0.15 ms/step or any KLD/spill regression.
```
- **Brief `--where`:** `epyc-llama:ggml/src/ggml-cuda/qwen4-hc-mfma-w39.cuh` | **Brief `--approach`:** `Run post-v12 rocprofv3 LDS-stall counter read on frozen W39 HC kernels first; only if measured stalls justify >0.15 ms/step, apply adapted gfx90a 32-bank XOR swizzle (not raw CDNA3 AITER mask) to BF16 stage + acc/gl gathers.` | **Brief `--acceptance`:** `MI210 rocprofv3 LDS-stall JSON receipt filed with GO/DROP verdict (and if GO, 0-spill/0-hazard + ABBA receipt).`

### `CPU-GDN-OPT229-KLD-AND-PREFILL-PROBE-1` (`P2` -> `handoffs/active/cpu-decode-roofline-program.md` :: `cpu-prefill-compute-large-models`)
```markdown
- [ ] **CPU-GDN-OPT229-KLD-AND-PREFILL-PROBE-1** [inference] Post-v12 only (after fdfabc802 v12 promotion): benchmark existing OPT-229 (GGML_CPU_GDN_CHUNK_OPT=1, ops.cpp:23388) on Zen 5 48T Q38FN and Qwen4-35B-A3B at 1K/4K/16K prefill with KLD parity and per-op GDN time share, escalating to KDA-style value-split + <=244 KiB L2 prep window only if GDN >= 10% of prefill.
      · done when: Post-v12 Zen 5 48T ABBA prefill tok/s, GDN time-share breakdown, and KLD parity receipt for OPT-229 filed with KEEP/DROP verdict and explicit GO/NO-GO on KDA value-split extension.
      · gate: none        · inputs: `research/deep-dives/intake-20261209-dec9/d02-kda-amx-and-flashkda.md`
      · stop rule: Stop-on-answer after 3 ABBA pairs at 1K/4K/16K prefill with KLD check; stop-on-futility for further KDA CPU prefill work if GDN time share < 10% of prefill or OPT-229 fails KLD <= 0.005.
```
- **Brief `--where`:** `epyc-llama:ggml/src/ggml-cpu/ops.cpp` | **Brief `--approach`:** `Profile existing OPT-229 chunked CPU GDN prefill on Zen 5 48T post-v12 with KLD gate and per-op timing; only extend with KDA value-dim split + L2 window if GDN share >= 10%.` | **Brief `--acceptance`:** `Zen 5 48T OPT-229 ABBA prefill + GDN share + KLD JSON receipt filed with GO/DROP verdict.`

### `CPU-FA-QUANT-ASYM-PREFILL-33664-1` (`P2` -> `handoffs/active/cpu-decode-roofline-program.md` :: `cpu-prefill-compute-large-models`)
```markdown
- [ ] **CPU-FA-QUANT-ASYM-PREFILL-33664-1** [inference] Post-v12 only (after fdfabc802 v12 promotion): adapt upstream PR #33664 tiled CPU flash-attention prefill for quantized and asymmetric KV (q8_0, q4_0, q8_0/q4_0; preserving QSA sparse masks and comparing against #26948/#31399) on an experimental branch, and validate with FLASH_ATTN_EXT TBO, KLD, and Zen 5 48T pp512@d4096 ABBA.
      · done when: Experimental branch passes FLASH_ATTN_EXT TBO (incl. q8_0/q4_0 asymmetric + QSA masks), KLD parity, and Zen 5 48T ABBA prefill receipt with KEEP/DROP verdict.
      · gate: none        · inputs: `research/deep-dives/intake-20261209-dec9/d04-spec-sass-and-cpu-fa-ckpt-prs.md` `research/deep-dives/intake-20261209-dec9/w2b-llamacpp-prs-and-issues.md`
      · stop rule: Stop-on-answer after 3 ABBA pairs at pp512@d4096 across q8_0, q4_0, and q8_0/q4_0 KV if speedup >= 1.15x with 0 TBO/KLD regressions; stop-on-futility if gain < 1.05x or decode regresses > 1%.
```
- **Brief `--where`:** `epyc-llama:ggml/src/ggml-cpu/ops.cpp` | **Brief `--approach`:** `Lift the kv_is_f32_or_f16 restriction in tiled CPU FA prefill using PR #33664's to_float path on a post-v12 experimental branch while keeping QSA sparse-mask handling and decode split-KV untouched.` | **Brief `--acceptance`:** `FLASH_ATTN_EXT TBO PASS + Zen 5 48T pp512@d4096 q8_0/q4_0/asym ABBA JSON receipt filed.`

### `HIP-IQ-EXACT-AND-SIGNED-Q8-GUARD-1` (`P3` -> `handoffs/active/quantization-and-low-bit.md` :: `iqk-iquant-enablement`)
```markdown
- [ ] **HIP-IQ-EXACT-AND-SIGNED-Q8-GUARD-1** [non-inference] Port PR #34170's MUL_MAT_IQ_EXACT regression test (adapted to our test-backend-ops API) to permanently guard Wave-38 exact-float IQ2_XXS/XS/S + IQ3_XXS MMVQ (9f1f83d38), and audit PR #33585 signed-Q8 int8_t portability across fattn-common.cuh, q2_k, and HIP CMake flags.
      · done when: MUL_MAT_IQ_EXACT unit test passes on CPU and MI210 experimental branch (failing if fractional sub-block scales are dropped), and signed-Q8 portability audit + CI -fsigned-char check are committed.
      · gate: none        · inputs: `research/deep-dives/intake-20261209-dec9/d03-aiter-lds-swizzle-and-hip-prs.md`
```
- **Brief `--where`:** `epyc-llama:tests/test-backend-ops.cpp, epyc-llama:ggml/src/ggml-cuda/fattn-common.cuh` | **Brief `--approach`:** `Adapt MUL_MAT_IQ_EXACT to our test-backend-ops precision API to lock 9f1f83d38 exactness for ISTA-IQ3_XXS/GSQ-RCO; verify int8_t vs plain char across HIP Q8/Q2_K converters.` | **Brief `--acceptance`:** `MUL_MAT_IQ_EXACT PASS on CPU+ROCm0 (with mutation-fail proof) + signed-Q8 portability audit receipt filed.`

### `KPF-CKPT-THINNING-25592-RESTORE-1` (`P4` -> `handoffs/active/kv-cache-program.md` :: `kv-prefix-fork-and-paged-attention`)
```markdown
- [ ] **KPF-CKPT-THINNING-25592-RESTORE-1** [non-inference] On an experimental branch off fdfabc802 (preserving frozen v12), adapt PR #28302/#34101 min-step context-checkpoint thinning (preserving pinned junctions, KPF-15, PFXC, and KPF-64 snapslot) and PR #25592 exact-position hybrid checkpoint restore (rejecting #24797 state trimming), verified by deterministic unit tests and a controlled Linux mmap/--no-mmap + --cache-ram refault/RSS replay.
      · done when: Deterministic restore/thinning unit tests pass (identical, extended, edited, pinned, snapslot, and spec-rollback cases with 0 logit drift vs fresh prefill) and controlled Linux RSS/refault replay receipt is filed.
      · gate: none        · inputs: `research/deep-dives/intake-20261209-dec9/d04-spec-sass-and-cpu-fa-ckpt-prs.md` `research/deep-dives/intake-20261209-dec9/w2b-llamacpp-prs-and-issues.md` `research/deep-dives/intake-20261209-dec9/w3a-checkpoint-restore-and-mmap.md`
```
- **Brief `--where`:** `epyc-llama:tools/server/server-context.cpp` | **Brief `--approach`:** `Add #28302/#34101 min-step spacing thinning with KPF-15/snapslot pin awareness and #25592 exact-position restore checks; verify Linux RSS and file refaults across mmap vs --no-mmap and bounded --cache-ram.` | **Brief `--acceptance`:** `Deterministic checkpoint thinning/restore tests PASS + Linux mmap/RSS refault replay JSON receipt filed.`

### `KPF62-COMPRESSED-ANCHOR-SELECTOR-1` (`P4` -> `handoffs/active/kv-cache-program.md` :: `kv-prefix-fork-and-paged-attention`)
```markdown
- [ ] **KPF62-COMPRESSED-ANCHOR-SELECTOR-1** [non-inference] Run an offline attention-only (non-GDN) selector comparison inside KPF-62 benchmarking QCFuse compressed-anchor and ProphetKV query-driven chunk selectors against our existing check-layer/head-window selector on frozen chunk manifests (no rotate-only splice on GDN hybrid layers without separate recurrent-state drift validation).
      · done when: Offline attention-only comparison receipt reports selection overhead, recomputed-token fraction, G0 identity, and G3 quality delta vs incumbent KPF-62 selector with GO/DROP verdict.
      · gate: none        · inputs: `research/deep-dives/intake-20261209-dec9/d07-context-bookmarking-flashmem-qcfuse.md` `research/deep-dives/intake-20261209-dec9/w2d-kv-recomp-and-memory-bench.md`
```
- **Brief `--where`:** `epyc-inference-research:scripts/benchmark/` | **Brief `--approach`:** `Evaluate QCFuse compressed-view anchor and ProphetKV query-driven selective recomputation strictly on attention-only models first under KPF-62 G0/G3 gates, keeping GDN hybrid layers explicitly gated.` | **Brief `--acceptance`:** `Offline selector benchmark receipt JSON filed with G0/G3 quality, recomputation fraction, and GO/DROP verdict.`

### `HARNESS-LOWBIT-TRACE-CENSUS-1` (`P5` -> `handoffs/active/harness-program.md` :: `agentic-serving-harness-fixes`)
```markdown
- [ ] **HARNESS-LOWBIT-TRACE-CENSUS-1** [non-inference] Run a zero-decode offline census over archived Qwen4-35B-A3B (Q4_K_M vs Q8_0) and Q38FN (IQ4_XS/IQ3 vs Q8_0) reasoning traces measuring INF-59 non-termination rate, CTIR tokens-to-answer inflation, commit_gap / loop_onset_tokens / first_answer_arrival / verification_spiral columns, and offline replay of Alimaskina's 20-gram-in-1024-token commit-on-loop rescue.
      · done when: Offline census JSON receipt filed with per-quant non-termination rate, CTIR, path-finding vs commitment failure split, and GO/STOP verdict gating any live CAL48 Think-Budget/No-Rep/s1-cap A/B.
      · gate: none        · inputs: `research/deep-dives/intake-20261209-dec9/d05-think-budget-and-lowbit-reasoning.md` `research/deep-dives/intake-20261209-dec9/w2c-lowbit-reasoning-and-budget.md` `research/deep-dives/intake-20261209-dec9/w3b-terminator-and-lowbit-repos.md`
```
- **Brief `--where`:** `epyc-inference-research:scripts/benchmark/` | **Brief `--approach`:** `Analyze archived Qwen4 Q4_K_M/Q8_0 and Q38FN IQ4_XS/Q8_0 reasoning traces offline with zero inference cost; stop if non-termination < 1% and CTIR < +5%; only on GO open live CAL48 A/B using real </think> token ID (never <|im_end|>) and no min-side Wait.` | **Brief `--acceptance`:** `Zero-decode trace census JSON receipt filed with per-quant non-term/CTIR/commit_gap stats and GO/STOP verdict.`

### `CM-BOOKMARK-RECOVERABLE-POINTER-1` (`P6` -> `handoffs/active/context-and-token-economy.md` :: `tool-output-compression`)
```markdown
- [ ] **CM-BOOKMARK-RECOVERABLE-POINTER-1** [non-inference] Prototype and replay Context Bookmarking typed recoverable pointers + single load-call recovery against incumbent CM-COMPACT and REPL spill/peek on frozen long-horizon trajectories, explicitly logging prompt-cache prefix-hit delta, exact recovery accuracy, missing/stale pointer rates, and total tokens/wall time.
      · done when: Offline trajectory replay JSON receipt compares incumbent CM-COMPACT/REPL spill vs typed recoverable bookmarks on accuracy, recovery fidelity, prefix-cache hit delta, and token/wall cost with GO/DROP verdict.
      · gate: none        · inputs: `research/deep-dives/intake-20261209-dec9/d07-context-bookmarking-flashmem-qcfuse.md`
```
- **Brief `--where`:** `epyc-orchestrator:src/context/` | **Brief `--approach`:** `Build a bounded offline replay comparing existing REPL spill/peek and masking against Context Bookmarking typed pointers + one-call load on frozen agent trajectories, explicitly measuring mid-context prefix-cache invalidation cost.` | **Brief `--acceptance`:** `Offline trajectory replay receipt JSON filed with accuracy, recovery rate, prefix-hit delta, and GO/DROP verdict.`

### `EVL14-SKILL-REGRESSION-GATE-1` (`P7` -> `handoffs/active/eval-tower-program.md` :: `fable5-window2-findings-01-optimizer-integrity`)
```markdown
- [ ] **EVL14-SKILL-REGRESSION-GATE-1** [non-inference] Extend scripts/autopilot/skill_efficacy_paired_ab.py with EvoSkillQA's partitioned-replay admission gate (historical + cluster-adjacent regression guards, reject -> retain-original, fixed pre-run thresholds with tau sensitivity report) and add an RLVR-style eval-time environment-error uniformity & injected-skill-doc schema lint.
      · done when: skill_efficacy_paired_ab.py enforces historical + neighbor regression admission gating and eval-tower preflight lints backend-error uniformity and injected skill-doc tag schemas with unit tests passing and 0 ruff errors.
      · gate: none        · inputs: `research/deep-dives/intake-20261209-dec9/d08-rlvr-evoskill-trsi.md`
```
- **Brief `--where`:** `epyc-orchestrator:scripts/autopilot/skill_efficacy_paired_ab.py` | **Brief `--approach`:** `Add historical/adjacent regression arms and retain-original rejection to the Dec 8 4-arm skill validator, plus preflight checks catching non-uniform mid-file backend failures and malformed injected skill tags (e.g., </call:skillname>).` | **Brief `--acceptance`:** `Targeted pytest on skill_efficacy_paired_ab + eval-infra lint PASS and ruff check exits 0.`

### `EVL14-MEMDELTA-CONTROLLED-MATRIX-1` (`P7` -> `handoffs/active/eval-tower-program.md` :: `scoring-infra-standardization`)
```markdown
- [ ] **EVL14-MEMDELTA-CONTROLLED-MATRIX-1** [non-inference] Codify the MemDelta + LongMemEval controlled memory-evaluation baseline matrix validator (requiring no-memory, full-context, matched-embedder verbatim RAG, and single-component swap arms with paired per-type CIs, refusal/failure denominators, and pinned judge protocol) for EVL-14 and memory-program (EVL-10).
      · done when: Controlled memory-eval matrix validator and unit tests pass (rejecting unmatched embedders, omitted verbatim-RAG arms, missing failure denominators, or pooled cross-judge scores) with 0 ruff errors.
      · gate: none        · inputs: `research/deep-dives/intake-20261209-dec9/d07-context-bookmarking-flashmem-qcfuse.md` `research/deep-dives/intake-20261209-dec9/w2d-kv-recomp-and-memory-bench.md`
```
- **Brief `--where`:** `epyc-orchestrator:scripts/autopilot/` | **Brief `--approach`:** `Add a lightweight contract validator for memory benchmarks enforcing MemDelta's matched baseline arms, per-type McNemar/bootstrap CIs, complete failure denominators, and strict judge-model pinning.` | **Brief `--acceptance`:** `Unit tests for MemDelta matrix validator PASS (including negative rejection cases) and ruff check exits 0.`

## Closures & Monitors (`K1`–`K6`, `M1`–`M5`, Zero Active Checkboxes)

| Monitor | Owner Handoff | Triggered Scope & Observable Condition |
|---|---|---|
| M1 | `handoffs/active/long-context-program.md` | Trigger-gated post-v12 graph prototype (LOD-MASK-BIAS-FRONTIER-PROTO-1 & QSA-SUMMARY-AUGMENT-1): fires ONLY if P1 offline frontier screen clears >=30% KL reduction on >=12/16 layers at <= equal byte budget. |
| M2 | `handoffs/active/speculative-decoding.md` | Monitor-only: (a) watch @0xBakeer Looped Qwen4 v4 (intake-3767, stage1-unverified) under existing M1 until public v4 weights and reproducible evals land on HF; (b) revisit position-major KV rollback only if spec-dec reject copy exceeds 2% of step; (c) revisit hardware-isolated judge once 2nd MI210 arrives post-maintenance. |
| M3 | `handoffs/active/kernel-champion-and-promotion.md` | Monitor-only triggers: (a) revisit generic wave64 GDN prolog if a non-gdn_sublayer_cuda GDN shape becomes hot; (b) add KDA per-channel decay only if Kimi Linear/K3 enters stack; (c) open live CAL48 Think-Budget/s1 A/B ONLY if P5 zero-decode census finds non-term >= 1% or CTIR >= +5%; (d) revisit TERMINATOR exit probe only if census shows >=15% salvageable post-answer tail justifying ~1,416 GPU-h labeling. |
| M4 | `handoffs/active/kv-cache-program.md` | Monitor-only: watch https://github.com/kvcache-ai/FlashMEM (HTTP 404 as of 2026-12-09); re-evaluate code and baseline accounting only if public repo releases with pinned configs. |
| M5 | `handoffs/active/colab-training-program.md` | Monitor-only governance record: zero new Colab training jobs added today; existing 1-2 G4-h PHOTON smoke enriched by P1 C2 control ladder; Qwen4 own-harness RL remains BLOCKED by HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO (-8.00 pp) — intake-3772 2B financial-tool RLVR does NOT unblock it. |

| Closure | Owner Handoff | Rationale & Disposition |
|---|---|---|
| K1 | `handoffs/active/kernel-champion-and-promotion.md` | DECLINED pre-v12 squeeze-in for all three items (keep champion fdfabc802 frozen for v12 promotion) and permanently DECLINED FlashKDA chunk-16 BF16 port to Qwen GDN (lacks KDA -5 gate clamp). Post-v12 experimental checks routed separately. |
| K2 | `handoffs/active/long-context-program.md` | Knowledge-only / declined: OVQA requires pretraining (<=480M scale, no efficient serving kernel); RetroInfer PCIe wave buffer solves GPU-CPU offload unneeded while KV sits in MI210 HBM. |
| K3 | `handoffs/active/quantization-and-low-bit.md` | Knowledge-only: RECAP targets W4A4KV4 activation-quantized calibration (non-GGUF) with point-estimate Table 1 gains and non-significant ablations; no immediate GGUF calibration task. |
| K4 | `handoffs/active/colab-training-program.md` | Knowledge-only / declined: requires multi-node Ray + 256k context + Daytona cloud sandboxes (non-Colab); Teriminal-RSI HF typo confirmed authors' own link, no weight download or Colab row. |
| K5 | `handoffs/active/eval-tower-program.md` | Declined: off-target decomposition pilot evaluated only with mock executors (34.2% category recall) and no live tool-execution benchmark. |
| K6 | `handoffs/active/eval-tower-program.md` | Knowledge-only / declined for EPYC server stack: Hy-MT3-1.8B-GGUF noted only as an optional phone-side translation candidate for graphene-root (zero server task); Theta, iKey, and WSL survey retained as knowledge-only references (Awesome-WSL bibliography not_applicable). |

## Complete recommendation mapping

| Ledger row | Source or review | Retained recommendation | Terminal plan mapping |
|---|---|---|---|
| D9-01 | research/deep-dives/intake-20261209-dec9/d01-lod-attention.md | Run a zero-champion-contact Zen 5 offline KV frontier and semantic page-mean INT4 screen on captured Qwen3.8-27B 16 global-attention layers at 32K/64K comparing matched bytes-read budgets across QSA/LSA top-k, LoD 2-tier/3-tier (RetroInfer eq.2 reference), Double-P adaptive top-p (p1=0.95, p2=0.7), Lux chronological pooling, and semantic 16-entry page-mean INT4 residuals. | P1 / LOD-OFFLINE-FRONTIER-AND-PAGEMEAN-1 |
| D9-02 | research/deep-dives/intake-20261209-dec9/d06-calkv-and-residual-mass.md | Add a key-token KLD subset (CalKV long-context-dependent tokens) and a 4-rung control ladder (C0 plain pooling, C1 training-free log-count bias, C2 jointly calibrated per-head constant-bias control retaining 94% of CalKV gain, C3 learned rank-22 adapter) to the INF-59 KV-compaction evaluator and scripts/colab_prep/colab_photon_kv_compressor_27b.py. | P1 / INF59-CALKV-CONST-CONTROL-AND-KEYKLD-1 |
| D9-03 | research/deep-dives/intake-20261209-dec9/d03-aiter-lds-swizzle-and-hip-prs.md | Post-v12 only (after fdfabc802 v12 promotion): profile qwen4-hc-mfma-w39.cuh on MI210 with rocprofv3 LDS bank-conflict counters and full-kernel disassembly, and if measured LDS stalls exceed 0.15 ms/step prototype the algebraically verified logical_chunk XOR (row & 3) packed-BF16 swizzle and scalar acc/gl gather layout on an experimental branch. | P2 / HC-W39-LDS-STALL-AUDIT-AND-SWIZZLE-1 |
| D9-04 | research/deep-dives/intake-20261209-dec9/d02-kda-amx-and-flashkda.md | Post-v12 only (after fdfabc802 v12 promotion): benchmark existing OPT-229 (GGML_CPU_GDN_CHUNK_OPT=1, ops.cpp:23388) on Zen 5 48T Q38FN and Qwen4-35B-A3B at 1K/4K/16K prefill with KLD parity and per-op GDN time share, escalating to KDA-style value-split + <=244 KiB L2 prep window only if GDN >= 10% of prefill. | P2 / CPU-GDN-OPT229-KLD-AND-PREFILL-PROBE-1 |
| D9-05 | research/deep-dives/intake-20261209-dec9/d04-spec-sass-and-cpu-fa-ckpt-prs.md | Post-v12 only (after fdfabc802 v12 promotion): adapt upstream PR #33664 tiled CPU flash-attention prefill for quantized and asymmetric KV (q8_0, q4_0, q8_0/q4_0; preserving QSA sparse masks and comparing against #26948/#31399) on an experimental branch, and validate with FLASH_ATTN_EXT TBO, KLD, and Zen 5 48T pp512@d4096 ABBA. | P2 / CPU-FA-QUANT-ASYM-PREFILL-33664-1 |
| D9-06 | research/deep-dives/intake-20261209-dec9/d03-aiter-lds-swizzle-and-hip-prs.md | Port PR #34170's MUL_MAT_IQ_EXACT regression test (adapted to our test-backend-ops API) to permanently guard Wave-38 exact-float IQ2_XXS/XS/S + IQ3_XXS MMVQ (9f1f83d38), and audit PR #33585 signed-Q8 int8_t portability across fattn-common.cuh, q2_k, and HIP CMake flags. | P3 / HIP-IQ-EXACT-AND-SIGNED-Q8-GUARD-1 |
| D9-07 | research/deep-dives/intake-20261209-dec9/w3a-checkpoint-restore-and-mmap.md | On an experimental branch off fdfabc802 (preserving frozen v12), adapt PR #28302/#34101 min-step context-checkpoint thinning (preserving pinned junctions, KPF-15, PFXC, and KPF-64 snapslot) and PR #25592 exact-position hybrid checkpoint restore (rejecting #24797 state trimming), verified by deterministic unit tests and a controlled Linux mmap/--no-mmap + --cache-ram refault/RSS replay. | P4 / KPF-CKPT-THINNING-25592-RESTORE-1 |
| D9-08 | research/deep-dives/intake-20261209-dec9/w2d-kv-recomp-and-memory-bench.md | Run an offline attention-only (non-GDN) selector comparison inside KPF-62 benchmarking QCFuse compressed-anchor and ProphetKV query-driven chunk selectors against our existing check-layer/head-window selector on frozen chunk manifests (no rotate-only splice on GDN hybrid layers without separate recurrent-state drift validation). | P4 / KPF62-COMPRESSED-ANCHOR-SELECTOR-1 |
| D9-09 | research/deep-dives/intake-20261209-dec9/d05-think-budget-and-lowbit-reasoning.md | Run a zero-decode offline census over archived Qwen4-35B-A3B (Q4_K_M vs Q8_0) and Q38FN (IQ4_XS/IQ3 vs Q8_0) reasoning traces measuring INF-59 non-termination rate, CTIR tokens-to-answer inflation, commit_gap / loop_onset_tokens / first_answer_arrival / verification_spiral columns, and offline replay of Alimaskina's 20-gram-in-1024-token commit-on-loop rescue. | P5 / HARNESS-LOWBIT-TRACE-CENSUS-1 |
| D9-10 | research/deep-dives/intake-20261209-dec9/d07-context-bookmarking-flashmem-qcfuse.md | Prototype and replay Context Bookmarking typed recoverable pointers + single load-call recovery against incumbent CM-COMPACT and REPL spill/peek on frozen long-horizon trajectories, explicitly logging prompt-cache prefix-hit delta, exact recovery accuracy, missing/stale pointer rates, and total tokens/wall time. | P6 / CM-BOOKMARK-RECOVERABLE-POINTER-1 |
| D9-11 | research/deep-dives/intake-20261209-dec9/d08-rlvr-evoskill-trsi.md | Extend scripts/autopilot/skill_efficacy_paired_ab.py with EvoSkillQA's partitioned-replay admission gate (historical + cluster-adjacent regression guards, reject -> retain-original, fixed pre-run thresholds with tau sensitivity report) and add an RLVR-style eval-time environment-error uniformity & injected-skill-doc schema lint. | P7 / EVL14-SKILL-REGRESSION-GATE-1 |
| D9-12 | research/deep-dives/intake-20261209-dec9/d07-context-bookmarking-flashmem-qcfuse.md | Codify the MemDelta + LongMemEval controlled memory-evaluation baseline matrix validator (requiring no-memory, full-context, matched-embedder verbatim RAG, and single-component swap arms with paired per-type CIs, refusal/failure denominators, and pinned judge protocol) for EVL-14 and memory-program (EVL-10). | P7 / EVL14-MEMDELTA-CONTROLLED-MATRIX-1 |
| D9-13 | research/deep-dives/intake-20261209-dec9/d01-lod-attention.md | Trigger-gated post-v12 graph prototype (LOD-MASK-BIAS-FRONTIER-PROTO-1 & QSA-SUMMARY-AUGMENT-1): fires ONLY if P1 offline frontier screen clears >=30% KL reduction on >=12/16 layers at <= equal byte budget. | M1 |
| D9-14 | research/deep-dives/intake-20261209-dec9/d04-spec-sass-and-cpu-fa-ckpt-prs.md | Monitor-only: (a) watch @0xBakeer Looped Qwen4 v4 (intake-3767, stage1-unverified) under existing M1 until public v4 weights and reproducible evals land on HF; (b) revisit position-major KV rollback only if spec-dec reject copy exceeds 2% of step; (c) revisit hardware-isolated judge once 2nd MI210 arrives post-maintenance. | M2 |
| D9-15 | research/deep-dives/intake-20261209-dec9/d03-aiter-lds-swizzle-and-hip-prs.md | Monitor-only triggers: (a) revisit generic wave64 GDN prolog if a non-gdn_sublayer_cuda GDN shape becomes hot; (b) add KDA per-channel decay only if Kimi Linear/K3 enters stack; (c) open live CAL48 Think-Budget/s1 A/B ONLY if P5 zero-decode census finds non-term >= 1% or CTIR >= +5%; (d) revisit TERMINATOR exit probe only if census shows >=15% salvageable post-answer tail justifying ~1,416 GPU-h labeling. | M3 |
| D9-16 | research/deep-dives/intake-20261209-dec9/d07-context-bookmarking-flashmem-qcfuse.md | Monitor-only: watch https://github.com/kvcache-ai/FlashMEM (HTTP 404 as of 2026-12-09); re-evaluate code and baseline accounting only if public repo releases with pinned configs. | M4 |
| D9-17 | research/deep-dives/intake-20261209-dec9/d08-rlvr-evoskill-trsi.md | Monitor-only governance record: zero new Colab training jobs added today; existing 1-2 G4-h PHOTON smoke enriched by P1 C2 control ladder; Qwen4 own-harness RL remains BLOCKED by HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO (-8.00 pp) — intake-3772 2B financial-tool RLVR does NOT unblock it. | M5 |
| D9-18 | research/deep-dives/intake-20261209-dec9/d01-lod-attention.md, research/deep-dives/intake-20261209-dec9/d02-kda-amx-and-flashkda.md, research/deep-dives/intake-20261209-dec9/d03-aiter-lds-swizzle-and-hip-prs.md | DECLINED pre-v12 squeeze-in for all three items (keep champion fdfabc802 frozen for v12 promotion) and permanently DECLINED FlashKDA chunk-16 BF16 port to Qwen GDN (lacks KDA -5 gate clamp). Post-v12 experimental checks routed separately. | K1 |
| D9-19 | research/deep-dives/intake-20261209-dec9/d01-lod-attention.md, research/deep-dives/intake-20261209-dec9/w2a-lod-priors.md | Knowledge-only / declined: OVQA requires pretraining (<=480M scale, no efficient serving kernel); RetroInfer PCIe wave buffer solves GPU-CPU offload unneeded while KV sits in MI210 HBM. | K2 |
| D9-20 | research/deep-dives/intake-20261209-dec9/d05-think-budget-and-lowbit-reasoning.md | Knowledge-only: RECAP targets W4A4KV4 activation-quantized calibration (non-GGUF) with point-estimate Table 1 gains and non-significant ablations; no immediate GGUF calibration task. | K3 |
| D9-21 | research/deep-dives/intake-20261209-dec9/d08-rlvr-evoskill-trsi.md | Knowledge-only / declined: requires multi-node Ray + 256k context + Daytona cloud sandboxes (non-Colab); Teriminal-RSI HF typo confirmed authors' own link, no weight download or Colab row. | K4 |
| D9-22 | research/deep-dives/intake-20261209-dec9/d08-rlvr-evoskill-trsi.md | Declined: off-target decomposition pilot evaluated only with mock executors (34.2% category recall) and no live tool-execution benchmark. | K5 |
| D9-23 | research/deep-dives/intake-20261209-dec9/d09-hymt3-theta-ikey-wsl.md | Knowledge-only / declined for EPYC server stack: Hy-MT3-1.8B-GGUF noted only as an optional phone-side translation candidate for graphene-root (zero server task); Theta, iKey, and WSL survey retained as knowledge-only references (Awesome-WSL bibliography not_applicable). | K6 |

## Stage-3 filing payload

```json
{
  "format_version": 2,
  "entry_updates": [
    {
      "id": "intake-3757",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / LOD-OFFLINE-FRONTIER-AND-PAGEMEAN-1 screens LoD offline; K1 declines pre-v12 squeeze-in; M1 holds post-v12 graph prototype trigger."
      ]
    },
    {
      "id": "intake-3758",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / LOD-OFFLINE-FRONTIER-AND-PAGEMEAN-1 references LoD-paper@8a47a311 seeding/page-mean code; K1 declines pre-v12 kernel port."
      ]
    },
    {
      "id": "intake-3759",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 monitors upstream wave64 GDN prolog (#34076) until a non-gdn_sublayer_cuda GDN shape enters the active stack."
      ]
    },
    {
      "id": "intake-3760",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/cpu-decode-roofline-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / CPU-FA-QUANT-ASYM-PREFILL-33664-1 adapts PR #33664 tiled quantized/asymmetric KV CPU prefill post-v12."
      ]
    },
    {
      "id": "intake-3761",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/cpu-decode-roofline-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / CPU-GDN-OPT229-KLD-AND-PREFILL-PROBE-1 measures existing OPT-229 prefill post-v12; K1 declines pre-v12 squeeze-in (remaining decode barriers ~0.26 ms/tok)."
      ]
    },
    {
      "id": "intake-3762",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 monitors SPEC-SASS position-major KV rollback (>2% reject copy trigger) and 2nd-MI210 hardware-isolated AutoKernel judge post-maintenance."
      ]
    },
    {
      "id": "intake-3763",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 / HIP-IQ-EXACT-AND-SIGNED-Q8-GUARD-1 ports MUL_MAT_IQ_EXACT to guard Wave-38 9f1f83d38 exact-float IQ2/IQ3 MMVQ."
      ]
    },
    {
      "id": "intake-3764",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 / HIP-IQ-EXACT-AND-SIGNED-Q8-GUARD-1 audits int8_t signed-Q8 portability across fattn-common.cuh, q2_k, and CMake flags."
      ]
    },
    {
      "id": "intake-3765",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / HC-W39-LDS-STALL-AUDIT-AND-SWIZZLE-1 schedules post-v12 rocprofv3 LDS-stall audit + adapted gfx90a swizzle; K1 declines pre-v12 squeeze-in (0.041-0.119 ms/step budget)."
      ]
    },
    {
      "id": "intake-3766",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / KPF-CKPT-THINNING-25592-RESTORE-1 ports PR #34101/#28302 min-step checkpoint thinning with KPF-15/snapslot awareness."
      ]
    },
    {
      "id": "intake-3767",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 records @0xBakeer Looped Qwen4 v4 (stage1-unverified, no public v4 artifact) as watch-only under speculative-decoding.md M1; unverified claims excluded from plan proof."
      ]
    },
    {
      "id": "intake-3768",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / HARNESS-LOWBIT-TRACE-CENSUS-1 runs zero-decode archived trace census before M3 live CAL48 Think-Budget/No-Rep A/B."
      ]
    },
    {
      "id": "intake-3769",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / INF59-CALKV-CONST-CONTROL-AND-KEYKLD-1 adds CalKV's 94%-retention per-head constant-bias control C2 and key-token KLD to INF-59 & PHOTON Colab smoke."
      ]
    },
    {
      "id": "intake-3770",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/context-and-token-economy.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 / CM-BOOKMARK-RECOVERABLE-POINTER-1 replays Context Bookmarking typed pointers vs CM-COMPACT/REPL spill with prefix-hit tracking."
      ]
    },
    {
      "id": "intake-3771",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M4 monitors https://github.com/kvcache-ai/FlashMEM (HTTP 404 as of 2026-12-09); non-prefix KV reuse also gated on GDN continuity."
      ]
    },
    {
      "id": "intake-3772",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P7 / EVL14-SKILL-REGRESSION-GATE-1 adopts RLVR eval-infra/schema-drift preflight lint; M5 confirms Qwen4 own-harness RL remains BLOCKED (-8.00 pp NO_GO)."
      ]
    },
    {
      "id": "intake-3773",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P7 / EVL14-SKILL-REGRESSION-GATE-1 adds EvoSkillQA partitioned-replay historical+adjacent regression gate to skill_efficacy_paired_ab.py."
      ]
    },
    {
      "id": "intake-3774",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K4 declines Terminal-RSI codebase for Colab (multi-node Ray + 256k context + Daytona cloud sandboxes; non-Colab)."
      ]
    },
    {
      "id": "intake-3775",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K4 retains Terminal-RSI-27B HF card as reference only (Teriminal-RSI typo confirmed authors' own link; no weight download)."
      ]
    },
    {
      "id": "intake-3776",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K6 retains Hy-MT3 paper as knowledge-only for EPYC server stack; TransRubric noted only if translation eval commissioned."
      ]
    },
    {
      "id": "intake-3777",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K6 retains Hy-MT3 repo as knowledge-only; zero server task derived."
      ]
    },
    {
      "id": "intake-3778",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K6 notes Hy-MT3-1.8B-GGUF as optional phone-side candidate for graphene-root only; zero EPYC server task."
      ]
    },
    {
      "id": "intake-3779",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K6 retains Theta blog as weight-space research reference; no inference-serving value established."
      ]
    },
    {
      "id": "intake-3780",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K6 retains weightspacelabs/theta repo as reference only; no serving task."
      ]
    },
    {
      "id": "intake-3781",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K6 retains iKey blog as interpretability/alignment reference; no token-distribution or speculative-acceptance proof."
      ]
    },
    {
      "id": "intake-3782",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K6 retains kunwuz/ikey repo as reference only; no serving task."
      ]
    },
    {
      "id": "intake-3783",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K6 retains Weight Space Learning survey as taxonomy reference linked to Theta."
      ]
    },
    {
      "id": "intake-3784",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K6 declines Awesome-Weight-Space-Learning (curated bibliography only; not_applicable)."
      ]
    },
    {
      "id": "intake-3785",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K2 declines OVQA for serving (training-required <=480M scale, no efficient kernel; reference for region seeding only)."
      ]
    },
    {
      "id": "intake-3786",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 monitors Kimi Linear per-channel KDA decay until a KDA-architecture model enters the stack; K1 confirms no pre-v12 kernel squeeze-in."
      ]
    },
    {
      "id": "intake-3787",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1 declines FlashKDA chunk-16 BF16 port to MI210 Qwen GDN (relies on KDA -5 gate clamp absent in Qwen GDN; CUDA/CUTLASS-only)."
      ]
    },
    {
      "id": "intake-3788",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / HARNESS-LOWBIT-TRACE-CENSUS-1 measures CTIR tokens-to-answer inflation on archived Qwen4/Q38FN GGUF traces."
      ]
    },
    {
      "id": "intake-3789",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K3 retains RECAP as knowledge-only (W4A4KV4 activation-quantized calibration; non-GGUF)."
      ]
    },
    {
      "id": "intake-3790",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / INF59-CALKV-CONST-CONTROL-AND-KEYKLD-1 incorporates Residual-Mass / CalKV shared (1-lambda) decomposition and C1 log-count rung."
      ]
    },
    {
      "id": "intake-3791",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / KPF62-COMPRESSED-ANCHOR-SELECTOR-1 screens QCFuse compressed-anchor selector on attention-only models under KPF-62."
      ]
    },
    {
      "id": "intake-3792",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P7 / EVL14-MEMDELTA-CONTROLLED-MATRIX-1 codifies MemDelta controlled baseline matrix for EVL-14 and memory-program."
      ]
    },
    {
      "id": "intake-3793",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K5 declines Compositional Skill Routing (off-target mock-executor decomposition pilot)."
      ]
    },
    {
      "id": "intake-3794",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / KPF-CKPT-THINNING-25592-RESTORE-1 ports missing PR #28302 min-step checkpoint spacing fix onto experimental branch."
      ]
    },
    {
      "id": "intake-3795",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / LOD-OFFLINE-FRONTIER-AND-PAGEMEAN-1 uses RetroInfer eq.2 as estimation-zone reference; K2 declines PCIe wave buffer (KV sits in MI210 HBM)."
      ]
    },
    {
      "id": "intake-3796",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / LOD-OFFLINE-FRONTIER-AND-PAGEMEAN-1 adds Double-P adaptive top-p (p1=0.95, p2=0.7) arm alongside fixed top-8."
      ]
    },
    {
      "id": "intake-3797",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 monitors thelittlefireman/llama.cpp#13 wave64 K/Q split-lane GDN norm alongside #34076 if generic GDN prolog becomes hot."
      ]
    },
    {
      "id": "intake-3798",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / KPF-CKPT-THINNING-25592-RESTORE-1 notes PR #34106 is __APPLE__-only and measures Linux RSS/refaults directly."
      ]
    },
    {
      "id": "intake-3799",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / KPF-CKPT-THINNING-25592-RESTORE-1 includes controlled Linux mmap/--no-mmap refault telemetry motivated by issue #33970."
      ]
    },
    {
      "id": "intake-3800",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/cpu-decode-roofline-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / CPU-FA-QUANT-ASYM-PREFILL-33664-1 compares PR #26948 fixed-stack K temporary design against PR #33664."
      ]
    },
    {
      "id": "intake-3801",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/cpu-decode-roofline-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / CPU-FA-QUANT-ASYM-PREFILL-33664-1 distinguishes PR #31399 equal-type q8_0 path from PR #33664 asymmetric quantized KV."
      ]
    },
    {
      "id": "intake-3802",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / KPF-CKPT-THINNING-25592-RESTORE-1 incorporates issue #24055 checkpoint-restore edge cases into deterministic unit tests."
      ]
    },
    {
      "id": "intake-3803",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / HARNESS-LOWBIT-TRACE-CENSUS-1 replays Alimaskina 20-gram-in-1024-token commit-on-loop rescue and path-finding vs commitment split offline."
      ]
    },
    {
      "id": "intake-3804",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 defines s1 max-cap arm (no min-side Wait on low-bit roles) for live CAL48 A/B only if P5 census clears GO."
      ]
    },
    {
      "id": "intake-3805",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / INF59-CALKV-CONST-CONTROL-AND-KEYKLD-1 notes IndexMem-Qwen3-8B as a trained 7.5M eviction gate distinct from CalKV compensation; knowledge-only."
      ]
    },
    {
      "id": "intake-3806",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P7 / EVL14-MEMDELTA-CONTROLLED-MATRIX-1 pins LongMemEval S/M splits and judge-model isolation (preventing GLM-5.3 vs GPT-4o-mini pooling)."
      ]
    },
    {
      "id": "intake-3807",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / INF59-CALKV-CONST-CONTROL-AND-KEYKLD-1 notes SCBench multi-turn KV degradation and gold-vs-generated context separation as evaluation reference."
      ]
    },
    {
      "id": "intake-3808",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / KPF62-COMPRESSED-ANCHOR-SELECTOR-1 includes ProphetKV query-driven selective recomputation in attention-only KPF-62 comparison."
      ]
    },
    {
      "id": "intake-3809",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / KPF-CKPT-THINNING-25592-RESTORE-1 adapts missing PR #25592 exact-position hybrid checkpoint restore onto experimental branch."
      ]
    },
    {
      "id": "intake-3810",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / KPF-CKPT-THINNING-25592-RESTORE-1 preserves PR #24797's rejected state-trimming approach as a negative correctness constraint."
      ]
    },
    {
      "id": "intake-3811",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / KPF-CKPT-THINNING-25592-RESTORE-1 adapts Linux mmap-eviction repro methodology for controlled mmap/--no-mmap refault telemetry."
      ]
    },
    {
      "id": "intake-3812",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 monitors TERMINATOR trained 1-layer exit probe (~1,416 GPU-h labeling); P5 census reuses its first_answer_arrival column only."
      ]
    },
    {
      "id": "intake-3813",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / HARNESS-LOWBIT-TRACE-CENSUS-1 adopts commit_gap / loop_onset_tokens / verification_spiral column definitions (clean-room; repo license unverified)."
      ]
    },
    {
      "id": "intake-3814",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 references simplescaling/s1 (Apache-2.0) budget-forcing stats/cap template if P5 census opens live CAL48 A/B."
      ]
    }
  ],
  "opportunity_reviews": {
    "P1": {
      "project_objective": "Evaluate summary-augmented KV frontiers (LoD/Double-P), semantic page-mean INT4 residuals, and CalKV's 94%-retention constant-bias control offline without touching frozen fdfabc802.",
      "implementation_ref": "epyc-inference-research:scripts/benchmark/ + scripts/colab_prep/colab_photon_kv_compressor_27b.py",
      "gap": "No matched-byte offline screen comparing QSA/LSA against LoD/Double-P or semantic page-mean INT4, and PHOTON 1-2h Colab smoke lacks CalKV's per-head constant-bias control C2 and key-token KLD.",
      "operational_change": "Run zero-champion-contact offline frontier + semantic page-mean INT4 screen and add C0/C1/C2/C3 + key-token KLD to INF-59 & PHOTON smoke.",
      "benefit_direction": "Higher long-context KV fidelity at equal byte budgets and falsifiable control ladder for Colab KV compressor spend; zero risk to frozen v12.",
      "owner": "handoffs/active/long-context-program.md",
      "execution_conditions": "Implementation: offline Python scripts on Zen 5; Probe: zero GPU/champion contact; Activation: post-v12 graph prototype gated by M1.",
      "closure_basis": "Immediate offline screens retained; kernel work stays gated behind M1."
    },
    "P2": {
      "project_objective": "Queue high-value post-v12 kernel checks (W39 HC LDS stall audit, existing OPT-229 CPU GDN prefill KLD/share, and #33664 asymmetric quantized-KV CPU FA prefill) strictly after v12 promotion.",
      "implementation_ref": "fdfabc802:ggml/src/ggml-cuda/qwen4-hc-mfma-w39.cuh + ggml/src/ggml-cpu/ops.cpp:22735,23388",
      "gap": "W39 HC has unprofiled residual 2-way BF16 / 4-way gather LDS conflicts; OPT-229 CPU GDN chunked prefill is unmeasured with KLD; CPU tiled FA prefill excludes Q4_0/asymmetric KV.",
      "operational_change": "File 3 bounded post-v12 experimental probes gated on rocprofv3 stalls >0.15 ms/step, GDN prefill share >=10%, and #33664 >=1.15x ABBA prefill gain.",
      "benefit_direction": "Potential MI210 HC reduction, Zen 5 GDN prefill lift, and 2-3x quantized/asymmetric KV CPU prefill speedup without disturbing v12 promotion.",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "Implementation: strictly post-v12 experimental branch off fdfabc802; Probe: isolated MI210/Zen 5 ABBA + KLD; Activation: normal champion Gate 1/2.",
      "closure_basis": "Post-v12 experimental queue retained; pre-v12 freeze strictly preserved under K1."
    },
    "P3": {
      "project_objective": "Lock Wave-38 exact-float IQ2/IQ3 MMVQ arithmetic against upstream regressions and close HIP signed-Q8 unsigned-char portability gaps.",
      "implementation_ref": "fdfabc802:ggml/src/ggml-cuda/mmvq.cu + tests/test-backend-ops.cpp + fattn-common.cuh",
      "gap": "Local exact-float IQ2/IQ3 fix (9f1f83d38) lacks PR #34170's MUL_MAT_IQ_EXACT test, and HIP Q8 converters retain plain-char portability risk (#33585).",
      "operational_change": "Port MUL_MAT_IQ_EXACT regression guard and audit/clean int8_t signed-Q8 converters + -fsigned-char CI check.",
      "benefit_direction": "Permanent correctness protection for ISTA-IQ3_XXS/GSQ-RCO and portable HIP builds; zero runtime overhead.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Implementation: non-inference unit test + portability audit on experimental branch; Probe: CPU+ROCm0 test-backend-ops; Activation: standard CI merge.",
      "closure_basis": "Immediate non-inference hygiene retained."
    },
    "P4": {
      "project_objective": "Close verified hybrid server checkpoint gaps (#28302/#34101 min-step thinning + #25592 exact-position restore + Linux mmap refault measurement) and screen QCFuse/ProphetKV attention-only chunk selectors.",
      "implementation_ref": "fdfabc802:tools/server/server-context.cpp + d7f21fbc9 (KPF-62)",
      "gap": "Champion lacks #28302 spacing gate and #25592 general exact-position restore; Linux mmap eviction vs --no-mmap is unmeasured; KPF-62 lacks compressed-anchor selector comparison.",
      "operational_change": "Adapt thinning + exact-position restore with KPF-15/snapslot safety and Linux RSS/refault replay, plus offline attention-only KPF-62 selector screen.",
      "benefit_direction": "Fewer hybrid multi-turn cache restarts and lower TTFT with honest Linux RSS accounting; strict GDN safety preserved.",
      "owner": "handoffs/active/kv-cache-program.md",
      "execution_conditions": "Implementation: experimental branch off fdfabc802 + offline selector script; Probe: deterministic unit tests + controlled replay; Activation: post-v12 server adoption.",
      "closure_basis": "Immediate non-inference port/replay retained; FlashMEM 404 deferred to M4."
    },
    "P5": {
      "project_objective": "Verify at zero decode cost whether local GGUF Q4_K_M/IQ4_XS/IQ3 reasoning traces exhibit terminator delay or repetition loops before any live Think-Budget/s1 A/B.",
      "implementation_ref": "handoffs/active/harness-program.md (HARNESS-PHASE-SAMPLER-SEAM-1) + archived Qwen4/Q38FN traces",
      "gap": "Papers test W4A4/W2A16 in vLLM only; we have zero local measurement of GGUF Q4_K_M/IQ4_XS non-termination rate, CTIR, or 20-gram loop frequency.",
      "operational_change": "Run zero-decode offline archived trace census computing INF-59 non-term, CTIR, commit_gap, and 20-gram commit-on-loop replay.",
      "benefit_direction": "Decides cheaply whether low-bit reasoning token inflation is a real local bottleneck or <1% noise; prevents premature sampler/prompt churn.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Implementation: offline Python census on archived traces; Probe: zero inference; Activation: live CAL48 A/B gated behind M3.",
      "closure_basis": "Zero-decode census retained; live CAL48 A/B and TERMINATOR probe deferred to M3."
    },
    "P6": {
      "project_objective": "Test whether Context Bookmarking typed recoverable pointers beat incumbent CM-COMPACT/REPL spill without breaking server prompt-cache prefix reuse.",
      "implementation_ref": "handoffs/active/context-and-token-economy.md (CM-COMPACT / tool-output-compression)",
      "gap": "Incumbent compaction and REPL spill have not been compared against typed one-call recoverable pointers with explicit prefix-cache hit accounting.",
      "operational_change": "Run offline trajectory replay comparing incumbent REPL spill/peek vs typed recoverable pointers on accuracy, recovery rate, and prefix-hit delta.",
      "benefit_direction": "Potential long-horizon agent accuracy lift at bounded active context while explicitly guarding against mid-context cache invalidation.",
      "owner": "handoffs/active/context-and-token-economy.md",
      "execution_conditions": "Implementation: offline replay script in epyc-orchestrator; Probe: frozen trajectories; Activation: orchestrator flag only after GO.",
      "closure_basis": "Bounded offline replay retained."
    },
    "P7": {
      "project_objective": "Harden EVL-14 skill-bank admission and memory-program evaluation against shared-state regressions, eval-infra drift, and confounded memory baselines.",
      "implementation_ref": "epyc-orchestrator@2b822a7d:scripts/autopilot/skill_efficacy_paired_ab.py + handoffs/active/eval-tower-program.md",
      "gap": "Dec 8 4-arm skill validator lacks historical/adjacent regression arms and eval-infra/skill-tag lint; memory benchmarks lack MemDelta matched-baseline validator.",
      "operational_change": "Add EvoSkillQA partitioned-replay admission gate + RLVR infra/schema lint, and codify MemDelta/LongMemEval controlled baseline validator.",
      "benefit_direction": "Prevents silent skill regressions, 10-14 pp infra masquerades, and confounded memory-eval claims across EVL-14 and EVL-10.",
      "owner": "handoffs/active/eval-tower-program.md",
      "execution_conditions": "Implementation: pure-Python validators + pytest in epyc-orchestrator; Probe: unit + offline log replay; Activation: standard PR merge.",
      "closure_basis": "Immediate non-inference eval-tower hygiene retained."
    },
    "M1": {
      "project_objective": "Track dormant observable trigger for LoD 2-tier mask-bias graph prototype & QSA summary-cell augmentation.",
      "implementation_ref": "fdfabc802:ggml/src/ggml-cuda/fattn.cu + long-context-program.md",
      "gap": "Prerequisite evidence or upstream availability not yet satisfied (No kernel edit justified before P1 offline screen proves summary-augmented selection beats QSA/LSA at equal bytes.).",
      "operational_change": "Record owned durable monitor prose in handoffs/active/long-context-program.md with zero active checkboxes.",
      "benefit_direction": "Prevents premature engineering spend while preserving falsifiable reopen criteria.",
      "owner": "handoffs/active/long-context-program.md",
      "execution_conditions": "Trigger-gated only; materialize a checkbox only after a reviewed session confirms the observable trigger fired.",
      "closure_basis": "No kernel edit justified before P1 offline screen proves summary-augmented selection beats QSA/LSA at equal bytes."
    },
    "M2": {
      "project_objective": "Track dormant observable trigger for SPEC-SASS position-major active-prefix KV rollback / hardware-isolated judge + @0xBakeer inline v4 looped adapter watch.",
      "implementation_ref": "handoffs/active/speculative-decoding.md (M1 looped-LM) + fdfabc802 KV layout",
      "gap": "Prerequisite evidence or upstream availability not yet satisfied (Inline v4 has zero public artifacts (unverified claims excluded); SPEC-SASS timings are SM86-only and judge is sampled/tolerant, not bit-exact.).",
      "operational_change": "Record owned durable monitor prose in handoffs/active/speculative-decoding.md with zero active checkboxes.",
      "benefit_direction": "Prevents premature engineering spend while preserving falsifiable reopen criteria.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Trigger-gated only; materialize a checkbox only after a reviewed session confirms the observable trigger fired.",
      "closure_basis": "Inline v4 has zero public artifacts (unverified claims excluded); SPEC-SASS timings are SM86-only and judge is sampled/tolerant, not bit-exact."
    },
    "M3": {
      "project_objective": "Track dormant observable trigger for Generic wave64 GDN prolog (#34076 / thelittlefireman#13), KDA per-channel decay, live CAL48 Think-Budget A/B, and TERMINATOR exit probe.",
      "implementation_ref": "fdfabc802:ggml/src/ggml-cuda/gdn-sublayer.cu + ops.cpp",
      "gap": "Prerequisite evidence or upstream availability not yet satisfied (Incumbent gdn_sublayer_cuda already covers active Qwen4 decode; no KDA model in stack; live CAL48 and TERMINATOR probe training are premature before P5 zero-decode census.).",
      "operational_change": "Record owned durable monitor prose in handoffs/active/kernel-champion-and-promotion.md with zero active checkboxes.",
      "benefit_direction": "Prevents premature engineering spend while preserving falsifiable reopen criteria.",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "Trigger-gated only; materialize a checkbox only after a reviewed session confirms the observable trigger fired.",
      "closure_basis": "Incumbent gdn_sublayer_cuda already covers active Qwen4 decode; no KDA model in stack; live CAL48 and TERMINATOR probe training are premature before P5 zero-decode census."
    },
    "M4": {
      "project_objective": "Track dormant observable trigger for FlashMEM non-prefix KV reuse repository availability.",
      "implementation_ref": "handoffs/active/kv-cache-program.md (KPF-62)",
      "gap": "Prerequisite evidence or upstream availability not yet satisfied (Promised repository returns 404; paper's non-prefix KV reuse also does not solve GDN recurrent-state continuity.).",
      "operational_change": "Record owned durable monitor prose in handoffs/active/kv-cache-program.md with zero active checkboxes.",
      "benefit_direction": "Prevents premature engineering spend while preserving falsifiable reopen criteria.",
      "owner": "handoffs/active/kv-cache-program.md",
      "execution_conditions": "Trigger-gated only; materialize a checkbox only after a reviewed session confirms the observable trigger fired.",
      "closure_basis": "Promised repository returns 404; paper's non-prefix KV reuse also does not solve GDN recurrent-state continuity."
    },
    "M5": {
      "project_objective": "Track dormant observable trigger for INF-89 Colab Ultra 20x backlog status & Qwen4 own-harness RL block.",
      "implementation_ref": "handoffs/active/colab-training-program.md (INF-89)",
      "gap": "Prerequisite evidence or upstream availability not yet satisfied (No new Colab-viable training paper cleared the bar today; multi-turn RLVR 2B result is a different regime from blocked Qwen4 own-harness RL.).",
      "operational_change": "Record owned durable monitor prose in handoffs/active/colab-training-program.md with zero active checkboxes.",
      "benefit_direction": "Prevents premature engineering spend while preserving falsifiable reopen criteria.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Trigger-gated only; materialize a checkbox only after a reviewed session confirms the observable trigger fired.",
      "closure_basis": "No new Colab-viable training paper cleared the bar today; multi-turn RLVR 2B result is a different regime from blocked Qwen4 own-harness RL."
    },
    "K1": {
      "project_objective": "Explicitly close or retain as knowledge-only: Pre-v12 squeeze-in evaluation of LoD attention, Kimi Delta Attention, AITER 6590a4f LDS swizzle, and FlashKDA chunk-16 BF16.",
      "implementation_ref": "fdfabc802 (Wave 40 Final Unified Super-Champion)",
      "gap": "No immediate positive-ROI operational gap survives primary-source verification (LoD 27B decode ceiling <=4-8% & RULER MK regressions; KDA remaining CPU decode barriers ~0.26 ms/tok (~0.3%) & Zen 5 1 MiB L2 cannot hold 2.25 MiB/core/tok; AITER residual W39 LDS service ceiling 0.041-0.119 ms/step with zero occupancy gain.).",
      "operational_change": "Record explicit closure / knowledge-only disposition in handoffs/active/kernel-champion-and-promotion.md and intake index; zero checkboxes.",
      "benefit_direction": "Protects v12 freeze, Colab budget, and host queue from negative-ROI or out-of-scope work.",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "Closed; reopen only if cited technical constraints or hardware/model lineup materially change.",
      "closure_basis": "LoD 27B decode ceiling <=4-8% & RULER MK regressions; KDA remaining CPU decode barriers ~0.26 ms/tok (~0.3%) & Zen 5 1 MiB L2 cannot hold 2.25 MiB/core/tok; AITER residual W39 LDS service ceiling 0.041-0.119 ms/step with zero occupancy gain."
    },
    "K2": {
      "project_objective": "Explicitly close or retain as knowledge-only: OVQA training-required vector-quantized attention (intake-3785) and RetroInfer PCIe wave buffer (intake-3795).",
      "implementation_ref": "handoffs/active/long-context-program.md",
      "gap": "No immediate positive-ROI operational gap survives primary-source verification (No immediate serving value; RetroInfer eq.2 math retained as offline reference only.).",
      "operational_change": "Record explicit closure / knowledge-only disposition in handoffs/active/long-context-program.md and intake index; zero checkboxes.",
      "benefit_direction": "Protects v12 freeze, Colab budget, and host queue from negative-ROI or out-of-scope work.",
      "owner": "handoffs/active/long-context-program.md",
      "execution_conditions": "Closed; reopen only if cited technical constraints or hardware/model lineup materially change.",
      "closure_basis": "No immediate serving value; RetroInfer eq.2 math retained as offline reference only."
    },
    "K3": {
      "project_objective": "Explicitly close or retain as knowledge-only: RECAP W4A4KV4 activation-quantized reasoning calibration (intake-3789).",
      "implementation_ref": "handoffs/active/quantization-and-low-bit.md",
      "gap": "No immediate positive-ROI operational gap survives primary-source verification (Not applicable to our W4A16/IQ GGUF weight-only serving stack without activation quantization.).",
      "operational_change": "Record explicit closure / knowledge-only disposition in handoffs/active/quantization-and-low-bit.md and intake index; zero checkboxes.",
      "benefit_direction": "Protects v12 freeze, Colab budget, and host queue from negative-ROI or out-of-scope work.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Closed; reopen only if cited technical constraints or hardware/model lineup materially change.",
      "closure_basis": "Not applicable to our W4A16/IQ GGUF weight-only serving stack without activation quantization."
    },
    "K4": {
      "project_objective": "Explicitly close or retain as knowledge-only: Terminal-RSI multi-node slime RL codebase and 27B weights (intake-1996 v3, intake-3774, intake-3775).",
      "implementation_ref": "handoffs/active/colab-training-program.md",
      "gap": "No immediate positive-ROI operational gap survives primary-source verification (Multi-node cluster requirement violates Colab single-GPU envelope; no serving/kernel value.).",
      "operational_change": "Record explicit closure / knowledge-only disposition in handoffs/active/colab-training-program.md and intake index; zero checkboxes.",
      "benefit_direction": "Protects v12 freeze, Colab budget, and host queue from negative-ROI or out-of-scope work.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Closed; reopen only if cited technical constraints or hardware/model lineup materially change.",
      "closure_basis": "Multi-node cluster requirement violates Colab single-GPU envelope; no serving/kernel value."
    },
    "K5": {
      "project_objective": "Explicitly close or retain as knowledge-only: Compositional Skill Routing (intake-3793).",
      "implementation_ref": "handoffs/active/eval-tower-program.md",
      "gap": "No immediate positive-ROI operational gap survives primary-source verification (Mock-executor-only evaluation provides no actionable eval-tower or routing improvement.).",
      "operational_change": "Record explicit closure / knowledge-only disposition in handoffs/active/eval-tower-program.md and intake index; zero checkboxes.",
      "benefit_direction": "Protects v12 freeze, Colab budget, and host queue from negative-ROI or out-of-scope work.",
      "owner": "handoffs/active/eval-tower-program.md",
      "execution_conditions": "Closed; reopen only if cited technical constraints or hardware/model lineup materially change.",
      "closure_basis": "Mock-executor-only evaluation provides no actionable eval-tower or routing improvement."
    },
    "K6": {
      "project_objective": "Explicitly close or retain as knowledge-only: Hy-MT3 translation family + 1.8B GGUF (intake-3776..3778), Theta weight-space model (3779..3780), iKey alignment (3781..3782), and WSL survey/list (3783..3784).",
      "implementation_ref": "handoffs/active/eval-tower-program.md",
      "gap": "No immediate positive-ROI operational gap survives primary-source verification (No direct inference-serving, kernel, or orchestrator benefit established on EPYC CPU or MI210.).",
      "operational_change": "Record explicit closure / knowledge-only disposition in handoffs/active/eval-tower-program.md and intake index; zero checkboxes.",
      "benefit_direction": "Protects v12 freeze, Colab budget, and host queue from negative-ROI or out-of-scope work.",
      "owner": "handoffs/active/eval-tower-program.md",
      "execution_conditions": "Closed; reopen only if cited technical constraints or hardware/model lineup materially change.",
      "closure_basis": "No direct inference-serving, kernel, or orchestrator benefit established on EPYC CPU or MI210."
    }
  },
  "opportunity_scan": [
    {
      "scan_id": "S01",
      "source_ref": "research/deep-dives/intake-20261209-dec9/d01-lod-attention.md",
      "implementation_ref": "epyc-inference-research:scripts/benchmark/ + fdfabc802:ggml/src/ggml-cuda/fattn.cu",
      "mechanism": "LoD count-weighted region summaries + Double-P adaptive top-p + semantic 16-entry page-mean INT4 residuals",
      "consumer": "INF-59 long-context KV compaction and QSA/LSA sparse-attention selection",
      "application": "Run a zero-champion-contact Zen 5 offline KV frontier and semantic page-mean INT4 screen on captured Qwen3.8-27B 16 global-attention layers at 32K/64K comparing matched bytes-read budgets across QSA/LSA top-k, LoD 2-tier/3-tier (RetroInfer eq.2 reference), Double-P adaptive top-p (p1=0.95, p2=0.7), Lux chronological pooling, and semantic 16-entry page-mean INT4 residuals.",
      "disposition": "actionable",
      "ledger_ids": [
        "D9-01"
      ],
      "basis": "Primary-source verified in research/deep-dives/intake-20261209-dec9/d01-lod-attention.md against pinned implementation epyc-inference-research:scripts/benchmark/ + fdfabc802:ggml/src/ggml-cuda/fattn.cu; concrete gap confirmed."
    },
    {
      "scan_id": "S02",
      "source_ref": "research/deep-dives/intake-20261209-dec9/d06-calkv-and-residual-mass.md",
      "implementation_ref": "epyc-inference-research:scripts/colab_prep/colab_photon_kv_compressor_27b.py",
      "mechanism": "CalKV jointly calibrated per-head constant-bias control (94% retention) + key-token NLL/KLD stratification",
      "consumer": "INF-59 KV compaction evaluator and INF-89 COLAB-PHOTON-KV-COMPRESSOR-27B-1 1-2 G4-h smoke",
      "application": "Add a key-token KLD subset (CalKV long-context-dependent tokens) and a 4-rung control ladder (C0 plain pooling, C1 training-free log-count bias, C2 jointly calibrated per-head constant-bias control retaining 94% of CalKV gain, C3 learned rank-22 adapter) to the INF-59 KV-compaction evaluator and scripts/colab_prep/colab_photon_kv_compressor_27b.py.",
      "disposition": "actionable",
      "ledger_ids": [
        "D9-02"
      ],
      "basis": "Primary-source verified in research/deep-dives/intake-20261209-dec9/d06-calkv-and-residual-mass.md against pinned implementation epyc-inference-research:scripts/colab_prep/colab_photon_kv_compressor_27b.py; concrete gap confirmed."
    },
    {
      "scan_id": "S03",
      "source_ref": "research/deep-dives/intake-20261209-dec9/d03-aiter-lds-swizzle-and-hip-prs.md",
      "implementation_ref": "fdfabc802:ggml/src/ggml-cuda/qwen4-hc-mfma-w39.cuh",
      "mechanism": "Involutive GF(2) 16 B chunk XOR swizzle adapted to gfx90a 32-bank ds_read_b128 phases",
      "consumer": "MI210 Wave 39 Qwen4 Hyper-Connection kernels (qwen4-hc-mfma-w39.cuh) post-v12",
      "application": "Post-v12 only (after fdfabc802 v12 promotion): profile qwen4-hc-mfma-w39.cuh on MI210 with rocprofv3 LDS bank-conflict counters and full-kernel disassembly, and if measured LDS stalls exceed 0.15 ms/step prototype the algebraically verified logical_chunk XOR (row & 3) packed-BF16 swizzle and scalar acc/gl gather layout on an experimental branch.",
      "disposition": "actionable",
      "ledger_ids": [
        "D9-03"
      ],
      "basis": "Primary-source verified in research/deep-dives/intake-20261209-dec9/d03-aiter-lds-swizzle-and-hip-prs.md against pinned implementation fdfabc802:ggml/src/ggml-cuda/qwen4-hc-mfma-w39.cuh; concrete gap confirmed."
    },
    {
      "scan_id": "S04",
      "source_ref": "research/deep-dives/intake-20261209-dec9/d02-kda-amx-and-flashkda.md",
      "implementation_ref": "fdfabc802:ggml/src/ggml-cpu/ops.cpp:22735,23388",
      "mechanism": "Head-owned chunk-serial GDN prefill with value-dimension split and L2-resident chunk window (<=244 KiB)",
      "consumer": "Zen 5 CPU GDN prefill on Q38FN and Qwen4-35B-A3B post-v12",
      "application": "Post-v12 only (after fdfabc802 v12 promotion): benchmark existing OPT-229 (GGML_CPU_GDN_CHUNK_OPT=1, ops.cpp:23388) on Zen 5 48T Q38FN and Qwen4-35B-A3B at 1K/4K/16K prefill with KLD parity and per-op GDN time share, escalating to KDA-style value-split + <=244 KiB L2 prep window only if GDN >= 10% of prefill.",
      "disposition": "actionable",
      "ledger_ids": [
        "D9-04"
      ],
      "basis": "Primary-source verified in research/deep-dives/intake-20261209-dec9/d02-kda-amx-and-flashkda.md against pinned implementation fdfabc802:ggml/src/ggml-cpu/ops.cpp:22735,23388; concrete gap confirmed."
    },
    {
      "scan_id": "S05",
      "source_ref": "research/deep-dives/intake-20261209-dec9/d04-spec-sass-and-cpu-fa-ckpt-prs.md",
      "implementation_ref": "fdfabc802:ggml/src/ggml-cpu/ops.cpp (ggml_iqk_fa_kv_types_ok / use_tiled)",
      "mechanism": "Tiled CPU flash-attention prefill over arbitrary quantized/asymmetric K/V via to_float",
      "consumer": "Zen 5 CPU dense prefill on quantized/asymmetric KV (q8_0, q4_0, q8_0/q4_0)",
      "application": "Post-v12 only (after fdfabc802 v12 promotion): adapt upstream PR #33664 tiled CPU flash-attention prefill for quantized and asymmetric KV (q8_0, q4_0, q8_0/q4_0; preserving QSA sparse masks and comparing against #26948/#31399) on an experimental branch, and validate with FLASH_ATTN_EXT TBO, KLD, and Zen 5 48T pp512@d4096 ABBA.",
      "disposition": "actionable",
      "ledger_ids": [
        "D9-05"
      ],
      "basis": "Primary-source verified in research/deep-dives/intake-20261209-dec9/d04-spec-sass-and-cpu-fa-ckpt-prs.md against pinned implementation fdfabc802:ggml/src/ggml-cpu/ops.cpp (ggml_iqk_fa_kv_types_ok / use_tiled); concrete gap confirmed."
    },
    {
      "scan_id": "S06",
      "source_ref": "research/deep-dives/intake-20261209-dec9/d03-aiter-lds-swizzle-and-hip-prs.md",
      "implementation_ref": "fdfabc802:ggml/src/ggml-cuda/mmvq.cu + tests/test-backend-ops.cpp + fattn-common.cuh",
      "mechanism": "Exact-rational IQ2/IQ3 MMVQ regression test + explicit int8_t signed-Q8 portability",
      "consumer": "INF-80 low-bit quantization test suite (ISTA-IQ3_XXS / GSQ-RCO) and HIP backend hygiene",
      "application": "Port PR #34170's MUL_MAT_IQ_EXACT regression test (adapted to our test-backend-ops API) to permanently guard Wave-38 exact-float IQ2_XXS/XS/S + IQ3_XXS MMVQ (9f1f83d38), and audit PR #33585 signed-Q8 int8_t portability across fattn-common.cuh, q2_k, and HIP CMake flags.",
      "disposition": "actionable",
      "ledger_ids": [
        "D9-06"
      ],
      "basis": "Primary-source verified in research/deep-dives/intake-20261209-dec9/d03-aiter-lds-swizzle-and-hip-prs.md against pinned implementation fdfabc802:ggml/src/ggml-cuda/mmvq.cu + tests/test-backend-ops.cpp + fattn-common.cuh; concrete gap confirmed."
    },
    {
      "scan_id": "S07",
      "source_ref": "research/deep-dives/intake-20261209-dec9/w3a-checkpoint-restore-and-mmap.md",
      "implementation_ref": "fdfabc802:tools/server/server-context.cpp (create_checkpoint / create_snapslot_checkpoint)",
      "mechanism": "Min-step checkpoint thinning (#28302/#34101) + exact-position hybrid restore (#25592) + Linux refault telemetry",
      "consumer": "RTG-58 hybrid server prompt-cache checkpoints and KPF-64 snapslot on Qwen4-35B-A3B / Q38FN",
      "application": "On an experimental branch off fdfabc802 (preserving frozen v12), adapt PR #28302/#34101 min-step context-checkpoint thinning (preserving pinned junctions, KPF-15, PFXC, and KPF-64 snapslot) and PR #25592 exact-position hybrid checkpoint restore (rejecting #24797 state trimming), verified by deterministic unit tests and a controlled Linux mmap/--no-mmap + --cache-ram refault/RSS replay.",
      "disposition": "actionable",
      "ledger_ids": [
        "D9-07"
      ],
      "basis": "Primary-source verified in research/deep-dives/intake-20261209-dec9/w3a-checkpoint-restore-and-mmap.md against pinned implementation fdfabc802:tools/server/server-context.cpp (create_checkpoint / create_snapslot_checkpoint); concrete gap confirmed."
    },
    {
      "scan_id": "S08",
      "source_ref": "research/deep-dives/intake-20261209-dec9/w2d-kv-recomp-and-memory-bench.md",
      "implementation_ref": "fdfabc802:d7f21fbc9 (KPF-62 Phase-1 chunk KV selector) + handoffs/active/kv-cache-program.md",
      "mechanism": "QCFuse compressed-view anchor selection + ProphetKV query-driven selective recomputation",
      "consumer": "RTG-58 KPF-62 chunk KV reuse selector (attention-only models)",
      "application": "Run an offline attention-only (non-GDN) selector comparison inside KPF-62 benchmarking QCFuse compressed-anchor and ProphetKV query-driven chunk selectors against our existing check-layer/head-window selector on frozen chunk manifests (no rotate-only splice on GDN hybrid layers without separate recurrent-state drift validation).",
      "disposition": "actionable",
      "ledger_ids": [
        "D9-08"
      ],
      "basis": "Primary-source verified in research/deep-dives/intake-20261209-dec9/w2d-kv-recomp-and-memory-bench.md against pinned implementation fdfabc802:d7f21fbc9 (KPF-62 Phase-1 chunk KV selector) + handoffs/active/kv-cache-program.md; concrete gap confirmed."
    },
    {
      "scan_id": "S09",
      "source_ref": "research/deep-dives/intake-20261209-dec9/d05-think-budget-and-lowbit-reasoning.md",
      "implementation_ref": "handoffs/active/harness-program.md (HARNESS-PHASE-SAMPLER-SEAM-1) + archived traces",
      "mechanism": "Zero-decode low-bit non-termination / CTIR / 20-gram loop-rescue offline trace census",
      "consumer": "UFH-01 reasoning-traffic harness and INF-80 low-bit quant quality evaluation",
      "application": "Run a zero-decode offline census over archived Qwen4-35B-A3B (Q4_K_M vs Q8_0) and Q38FN (IQ4_XS/IQ3 vs Q8_0) reasoning traces measuring INF-59 non-termination rate, CTIR tokens-to-answer inflation, commit_gap / loop_onset_tokens / first_answer_arrival / verification_spiral columns, and offline replay of Alimaskina's 20-gram-in-1024-token commit-on-loop rescue.",
      "disposition": "actionable",
      "ledger_ids": [
        "D9-09"
      ],
      "basis": "Primary-source verified in research/deep-dives/intake-20261209-dec9/d05-think-budget-and-lowbit-reasoning.md against pinned implementation handoffs/active/harness-program.md (HARNESS-PHASE-SAMPLER-SEAM-1) + archived traces; concrete gap confirmed."
    },
    {
      "scan_id": "S10",
      "source_ref": "research/deep-dives/intake-20261209-dec9/d07-context-bookmarking-flashmem-qcfuse.md",
      "implementation_ref": "handoffs/active/context-and-token-economy.md (CM-COMPACT / tool-output-compression)",
      "mechanism": "Training-free typed-pointer recoverable context compression with single load-call resolution",
      "consumer": "RTG-08 context-and-token-economy compaction and REPL spill/peek subsystem",
      "application": "Prototype and replay Context Bookmarking typed recoverable pointers + single load-call recovery against incumbent CM-COMPACT and REPL spill/peek on frozen long-horizon trajectories, explicitly logging prompt-cache prefix-hit delta, exact recovery accuracy, missing/stale pointer rates, and total tokens/wall time.",
      "disposition": "actionable",
      "ledger_ids": [
        "D9-10"
      ],
      "basis": "Primary-source verified in research/deep-dives/intake-20261209-dec9/d07-context-bookmarking-flashmem-qcfuse.md against pinned implementation handoffs/active/context-and-token-economy.md (CM-COMPACT / tool-output-compression); concrete gap confirmed."
    },
    {
      "scan_id": "S11",
      "source_ref": "research/deep-dives/intake-20261209-dec9/d08-rlvr-evoskill-trsi.md",
      "implementation_ref": "epyc-orchestrator@2b822a7d:scripts/autopilot/skill_efficacy_paired_ab.py",
      "mechanism": "EvoSkillQA multi-criterion partitioned-replay admission gate + RLVR infra/schema-drift preflight lint",
      "consumer": "EVL-14 eval-tower skill-bank evolution and agentic eval publication gate",
      "application": "Extend scripts/autopilot/skill_efficacy_paired_ab.py with EvoSkillQA's partitioned-replay admission gate (historical + cluster-adjacent regression guards, reject -> retain-original, fixed pre-run thresholds with tau sensitivity report) and add an RLVR-style eval-time environment-error uniformity & injected-skill-doc schema lint.",
      "disposition": "actionable",
      "ledger_ids": [
        "D9-11"
      ],
      "basis": "Primary-source verified in research/deep-dives/intake-20261209-dec9/d08-rlvr-evoskill-trsi.md against pinned implementation epyc-orchestrator@2b822a7d:scripts/autopilot/skill_efficacy_paired_ab.py; concrete gap confirmed."
    },
    {
      "scan_id": "S12",
      "source_ref": "research/deep-dives/intake-20261209-dec9/d07-context-bookmarking-flashmem-qcfuse.md",
      "implementation_ref": "handoffs/active/eval-tower-program.md + handoffs/active/memory-program.md",
      "mechanism": "MemDelta matched-baseline evaluation matrix + LongMemEval judge/split pinning",
      "consumer": "EVL-14 scoring-infra standardization and EVL-10 memory-program evaluations",
      "application": "Codify the MemDelta + LongMemEval controlled memory-evaluation baseline matrix validator (requiring no-memory, full-context, matched-embedder verbatim RAG, and single-component swap arms with paired per-type CIs, refusal/failure denominators, and pinned judge protocol) for EVL-14 and memory-program (EVL-10).",
      "disposition": "actionable",
      "ledger_ids": [
        "D9-12"
      ],
      "basis": "Primary-source verified in research/deep-dives/intake-20261209-dec9/d07-context-bookmarking-flashmem-qcfuse.md against pinned implementation handoffs/active/eval-tower-program.md + handoffs/active/memory-program.md; concrete gap confirmed."
    },
    {
      "scan_id": "S13",
      "source_ref": "research/deep-dives/intake-20261209-dec9/d01-lod-attention.md",
      "implementation_ref": "fdfabc802:ggml/src/ggml-cuda/fattn.cu + long-context-program.md",
      "mechanism": "LoD 2-tier mask-bias graph prototype & QSA summary-cell augmentation",
      "consumer": "INF-59 / AutoKernel post-v12 sparse attention",
      "application": "Trigger-gated post-v12 graph prototype (LOD-MASK-BIAS-FRONTIER-PROTO-1 & QSA-SUMMARY-AUGMENT-1): fires ONLY if P1 offline frontier screen clears >=30% KL reduction on >=12/16 layers at <= equal byte budget.",
      "disposition": "context-only",
      "ledger_ids": [
        "D9-13"
      ],
      "basis": "No kernel edit justified before P1 offline screen proves summary-augmented selection beats QSA/LSA at equal bytes."
    },
    {
      "scan_id": "S14",
      "source_ref": "research/deep-dives/intake-20261209-dec9/d04-spec-sass-and-cpu-fa-ckpt-prs.md",
      "implementation_ref": "handoffs/active/speculative-decoding.md (M1 looped-LM) + fdfabc802 KV layout",
      "mechanism": "SPEC-SASS position-major active-prefix KV rollback / hardware-isolated judge + @0xBakeer inline v4 looped adapter watch",
      "consumer": "INF-50 speculative-decoding rollback and AutoKernel judge isolation",
      "application": "Monitor-only: (a) watch @0xBakeer Looped Qwen4 v4 (intake-3767, stage1-unverified) under existing M1 until public v4 weights and reproducible evals land on HF; (b) revisit position-major KV rollback only if spec-dec reject copy exceeds 2% of step; (c) revisit hardware-isolated judge once 2nd MI210 arrives post-maintenance.",
      "disposition": "context-only",
      "ledger_ids": [
        "D9-14"
      ],
      "basis": "Inline v4 has zero public artifacts (unverified claims excluded); SPEC-SASS timings are SM86-only and judge is sampled/tolerant, not bit-exact."
    },
    {
      "scan_id": "S15",
      "source_ref": "research/deep-dives/intake-20261209-dec9/d03-aiter-lds-swizzle-and-hip-prs.md",
      "implementation_ref": "fdfabc802:ggml/src/ggml-cuda/gdn-sublayer.cu + ops.cpp",
      "mechanism": "Generic wave64 GDN prolog (#34076 / thelittlefireman#13), KDA per-channel decay, live CAL48 Think-Budget A/B, and TERMINATOR exit probe",
      "consumer": "INF-65 / UFH-01 post-v12 kernel & reasoning-controller triggers",
      "application": "Monitor-only triggers: (a) revisit generic wave64 GDN prolog if a non-gdn_sublayer_cuda GDN shape becomes hot; (b) add KDA per-channel decay only if Kimi Linear/K3 enters stack; (c) open live CAL48 Think-Budget/s1 A/B ONLY if P5 zero-decode census finds non-term >= 1% or CTIR >= +5%; (d) revisit TERMINATOR exit probe only if census shows >=15% salvageable post-answer tail justifying ~1,416 GPU-h labeling.",
      "disposition": "context-only",
      "ledger_ids": [
        "D9-15"
      ],
      "basis": "Incumbent gdn_sublayer_cuda already covers active Qwen4 decode; no KDA model in stack; live CAL48 and TERMINATOR probe training are premature before P5 zero-decode census."
    },
    {
      "scan_id": "S16",
      "source_ref": "research/deep-dives/intake-20261209-dec9/d07-context-bookmarking-flashmem-qcfuse.md",
      "implementation_ref": "handoffs/active/kv-cache-program.md (KPF-62)",
      "mechanism": "FlashMEM non-prefix KV reuse repository availability",
      "consumer": "RTG-58 KPF-62 / EVL-10 agent memory KV reuse",
      "application": "Monitor-only: watch https://github.com/kvcache-ai/FlashMEM (HTTP 404 as of 2026-12-09); re-evaluate code and baseline accounting only if public repo releases with pinned configs.",
      "disposition": "context-only",
      "ledger_ids": [
        "D9-16"
      ],
      "basis": "Promised repository returns 404; paper's non-prefix KV reuse also does not solve GDN recurrent-state continuity."
    },
    {
      "scan_id": "S17",
      "source_ref": "research/deep-dives/intake-20261209-dec9/d08-rlvr-evoskill-trsi.md",
      "implementation_ref": "handoffs/active/colab-training-program.md (INF-89)",
      "mechanism": "INF-89 Colab Ultra 20x backlog status & Qwen4 own-harness RL block",
      "consumer": "INF-89 Colab Ultra 20x training queue",
      "application": "Monitor-only governance record: zero new Colab training jobs added today; existing 1-2 G4-h PHOTON smoke enriched by P1 C2 control ladder; Qwen4 own-harness RL remains BLOCKED by HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO (-8.00 pp) \u2014 intake-3772 2B financial-tool RLVR does NOT unblock it.",
      "disposition": "context-only",
      "ledger_ids": [
        "D9-17"
      ],
      "basis": "No new Colab-viable training paper cleared the bar today; multi-turn RLVR 2B result is a different regime from blocked Qwen4 own-harness RL."
    },
    {
      "scan_id": "S18",
      "source_ref": "research/deep-dives/intake-20261209-dec9/d01-lod-attention.md, research/deep-dives/intake-20261209-dec9/d02-kda-amx-and-flashkda.md, research/deep-dives/intake-20261209-dec9/d03-aiter-lds-swizzle-and-hip-prs.md",
      "implementation_ref": "fdfabc802 (Wave 40 Final Unified Super-Champion)",
      "mechanism": "Pre-v12 squeeze-in evaluation of LoD attention, Kimi Delta Attention, AITER 6590a4f LDS swizzle, and FlashKDA chunk-16 BF16",
      "consumer": "INF-65 v12 promotion freeze gate",
      "application": "DECLINED pre-v12 squeeze-in for all three items (keep champion fdfabc802 frozen for v12 promotion) and permanently DECLINED FlashKDA chunk-16 BF16 port to Qwen GDN (lacks KDA -5 gate clamp). Post-v12 experimental checks routed separately.",
      "disposition": "declined",
      "ledger_ids": [
        "D9-18"
      ],
      "basis": "LoD 27B decode ceiling <=4-8% & RULER MK regressions; KDA remaining CPU decode barriers ~0.26 ms/tok (~0.3%) & Zen 5 1 MiB L2 cannot hold 2.25 MiB/core/tok; AITER residual W39 LDS service ceiling 0.041-0.119 ms/step with zero occupancy gain."
    },
    {
      "scan_id": "S19",
      "source_ref": "research/deep-dives/intake-20261209-dec9/d01-lod-attention.md, research/deep-dives/intake-20261209-dec9/w2a-lod-priors.md",
      "implementation_ref": "handoffs/active/long-context-program.md",
      "mechanism": "OVQA training-required vector-quantized attention (intake-3785) and RetroInfer PCIe wave buffer (intake-3795)",
      "consumer": "INF-59 long-context serving",
      "application": "Knowledge-only / declined: OVQA requires pretraining (<=480M scale, no efficient serving kernel); RetroInfer PCIe wave buffer solves GPU-CPU offload unneeded while KV sits in MI210 HBM.",
      "disposition": "declined",
      "ledger_ids": [
        "D9-19"
      ],
      "basis": "No immediate serving value; RetroInfer eq.2 math retained as offline reference only."
    },
    {
      "scan_id": "S20",
      "source_ref": "research/deep-dives/intake-20261209-dec9/d05-think-budget-and-lowbit-reasoning.md",
      "implementation_ref": "handoffs/active/quantization-and-low-bit.md",
      "mechanism": "RECAP W4A4KV4 activation-quantized reasoning calibration (intake-3789)",
      "consumer": "INF-80 GGUF weight-only low-bit quantization",
      "application": "Knowledge-only: RECAP targets W4A4KV4 activation-quantized calibration (non-GGUF) with point-estimate Table 1 gains and non-significant ablations; no immediate GGUF calibration task.",
      "disposition": "declined",
      "ledger_ids": [
        "D9-20"
      ],
      "basis": "Not applicable to our W4A16/IQ GGUF weight-only serving stack without activation quantization."
    },
    {
      "scan_id": "S21",
      "source_ref": "research/deep-dives/intake-20261209-dec9/d08-rlvr-evoskill-trsi.md",
      "implementation_ref": "handoffs/active/colab-training-program.md",
      "mechanism": "Terminal-RSI multi-node slime RL codebase and 27B weights (intake-1996 v3, intake-3774, intake-3775)",
      "consumer": "INF-89 Colab training / local serving",
      "application": "Knowledge-only / declined: requires multi-node Ray + 256k context + Daytona cloud sandboxes (non-Colab); Teriminal-RSI HF typo confirmed authors' own link, no weight download or Colab row.",
      "disposition": "declined",
      "ledger_ids": [
        "D9-21"
      ],
      "basis": "Multi-node cluster requirement violates Colab single-GPU envelope; no serving/kernel value."
    },
    {
      "scan_id": "S22",
      "source_ref": "research/deep-dives/intake-20261209-dec9/d08-rlvr-evoskill-trsi.md",
      "implementation_ref": "handoffs/active/eval-tower-program.md",
      "mechanism": "Compositional Skill Routing (intake-3793)",
      "consumer": "EVL-14 skill routing",
      "application": "Declined: off-target decomposition pilot evaluated only with mock executors (34.2% category recall) and no live tool-execution benchmark.",
      "disposition": "declined",
      "ledger_ids": [
        "D9-22"
      ],
      "basis": "Mock-executor-only evaluation provides no actionable eval-tower or routing improvement."
    },
    {
      "scan_id": "S23",
      "source_ref": "research/deep-dives/intake-20261209-dec9/d09-hymt3-theta-ikey-wsl.md",
      "implementation_ref": "handoffs/active/eval-tower-program.md",
      "mechanism": "Hy-MT3 translation family + 1.8B GGUF (intake-3776..3778), Theta weight-space model (3779..3780), iKey alignment (3781..3782), and WSL survey/list (3783..3784)",
      "consumer": "EPYC server stack & optional graphene-root side quest",
      "application": "Knowledge-only / declined for EPYC server stack: Hy-MT3-1.8B-GGUF noted only as an optional phone-side translation candidate for graphene-root (zero server task); Theta, iKey, and WSL survey retained as knowledge-only references (Awesome-WSL bibliography not_applicable).",
      "disposition": "declined",
      "ledger_ids": [
        "D9-23"
      ],
      "basis": "No direct inference-serving, kernel, or orchestrator benefit established on EPYC CPU or MI210."
    }
  ],
  "actionable_additions": [
    {
      "ledger_id": "D9-01",
      "source": "research/deep-dives/intake-20261209-dec9/d01-lod-attention.md",
      "action": "Run a zero-champion-contact Zen 5 offline KV frontier and semantic page-mean INT4 screen on captured Qwen3.8-27B 16 global-attention layers at 32K/64K comparing matched bytes-read budgets across QSA/LSA top-k, LoD 2-tier/3-tier (RetroInfer eq.2 reference), Double-P adaptive top-p (p1=0.95, p2=0.7), Lux chronological pooling, and semantic 16-entry page-mean INT4 residuals.",
      "terminal_mapping": "P1 / LOD-OFFLINE-FRONTIER-AND-PAGEMEAN-1"
    },
    {
      "ledger_id": "D9-02",
      "source": "research/deep-dives/intake-20261209-dec9/d06-calkv-and-residual-mass.md",
      "action": "Add a key-token KLD subset (CalKV long-context-dependent tokens) and a 4-rung control ladder (C0 plain pooling, C1 training-free log-count bias, C2 jointly calibrated per-head constant-bias control retaining 94% of CalKV gain, C3 learned rank-22 adapter) to the INF-59 KV-compaction evaluator and scripts/colab_prep/colab_photon_kv_compressor_27b.py.",
      "terminal_mapping": "P1 / INF59-CALKV-CONST-CONTROL-AND-KEYKLD-1"
    },
    {
      "ledger_id": "D9-03",
      "source": "research/deep-dives/intake-20261209-dec9/d03-aiter-lds-swizzle-and-hip-prs.md",
      "action": "Post-v12 only (after fdfabc802 v12 promotion): profile qwen4-hc-mfma-w39.cuh on MI210 with rocprofv3 LDS bank-conflict counters and full-kernel disassembly, and if measured LDS stalls exceed 0.15 ms/step prototype the algebraically verified logical_chunk XOR (row & 3) packed-BF16 swizzle and scalar acc/gl gather layout on an experimental branch.",
      "terminal_mapping": "P2 / HC-W39-LDS-STALL-AUDIT-AND-SWIZZLE-1"
    },
    {
      "ledger_id": "D9-04",
      "source": "research/deep-dives/intake-20261209-dec9/d02-kda-amx-and-flashkda.md",
      "action": "Post-v12 only (after fdfabc802 v12 promotion): benchmark existing OPT-229 (GGML_CPU_GDN_CHUNK_OPT=1, ops.cpp:23388) on Zen 5 48T Q38FN and Qwen4-35B-A3B at 1K/4K/16K prefill with KLD parity and per-op GDN time share, escalating to KDA-style value-split + <=244 KiB L2 prep window only if GDN >= 10% of prefill.",
      "terminal_mapping": "P2 / CPU-GDN-OPT229-KLD-AND-PREFILL-PROBE-1"
    },
    {
      "ledger_id": "D9-05",
      "source": "research/deep-dives/intake-20261209-dec9/d04-spec-sass-and-cpu-fa-ckpt-prs.md",
      "action": "Post-v12 only (after fdfabc802 v12 promotion): adapt upstream PR #33664 tiled CPU flash-attention prefill for quantized and asymmetric KV (q8_0, q4_0, q8_0/q4_0; preserving QSA sparse masks and comparing against #26948/#31399) on an experimental branch, and validate with FLASH_ATTN_EXT TBO, KLD, and Zen 5 48T pp512@d4096 ABBA.",
      "terminal_mapping": "P2 / CPU-FA-QUANT-ASYM-PREFILL-33664-1"
    },
    {
      "ledger_id": "D9-06",
      "source": "research/deep-dives/intake-20261209-dec9/d03-aiter-lds-swizzle-and-hip-prs.md",
      "action": "Port PR #34170's MUL_MAT_IQ_EXACT regression test (adapted to our test-backend-ops API) to permanently guard Wave-38 exact-float IQ2_XXS/XS/S + IQ3_XXS MMVQ (9f1f83d38), and audit PR #33585 signed-Q8 int8_t portability across fattn-common.cuh, q2_k, and HIP CMake flags.",
      "terminal_mapping": "P3 / HIP-IQ-EXACT-AND-SIGNED-Q8-GUARD-1"
    },
    {
      "ledger_id": "D9-07",
      "source": "research/deep-dives/intake-20261209-dec9/w3a-checkpoint-restore-and-mmap.md",
      "action": "On an experimental branch off fdfabc802 (preserving frozen v12), adapt PR #28302/#34101 min-step context-checkpoint thinning (preserving pinned junctions, KPF-15, PFXC, and KPF-64 snapslot) and PR #25592 exact-position hybrid checkpoint restore (rejecting #24797 state trimming), verified by deterministic unit tests and a controlled Linux mmap/--no-mmap + --cache-ram refault/RSS replay.",
      "terminal_mapping": "P4 / KPF-CKPT-THINNING-25592-RESTORE-1"
    },
    {
      "ledger_id": "D9-08",
      "source": "research/deep-dives/intake-20261209-dec9/w2d-kv-recomp-and-memory-bench.md",
      "action": "Run an offline attention-only (non-GDN) selector comparison inside KPF-62 benchmarking QCFuse compressed-anchor and ProphetKV query-driven chunk selectors against our existing check-layer/head-window selector on frozen chunk manifests (no rotate-only splice on GDN hybrid layers without separate recurrent-state drift validation).",
      "terminal_mapping": "P4 / KPF62-COMPRESSED-ANCHOR-SELECTOR-1"
    },
    {
      "ledger_id": "D9-09",
      "source": "research/deep-dives/intake-20261209-dec9/d05-think-budget-and-lowbit-reasoning.md",
      "action": "Run a zero-decode offline census over archived Qwen4-35B-A3B (Q4_K_M vs Q8_0) and Q38FN (IQ4_XS/IQ3 vs Q8_0) reasoning traces measuring INF-59 non-termination rate, CTIR tokens-to-answer inflation, commit_gap / loop_onset_tokens / first_answer_arrival / verification_spiral columns, and offline replay of Alimaskina's 20-gram-in-1024-token commit-on-loop rescue.",
      "terminal_mapping": "P5 / HARNESS-LOWBIT-TRACE-CENSUS-1"
    },
    {
      "ledger_id": "D9-10",
      "source": "research/deep-dives/intake-20261209-dec9/d07-context-bookmarking-flashmem-qcfuse.md",
      "action": "Prototype and replay Context Bookmarking typed recoverable pointers + single load-call recovery against incumbent CM-COMPACT and REPL spill/peek on frozen long-horizon trajectories, explicitly logging prompt-cache prefix-hit delta, exact recovery accuracy, missing/stale pointer rates, and total tokens/wall time.",
      "terminal_mapping": "P6 / CM-BOOKMARK-RECOVERABLE-POINTER-1"
    },
    {
      "ledger_id": "D9-11",
      "source": "research/deep-dives/intake-20261209-dec9/d08-rlvr-evoskill-trsi.md",
      "action": "Extend scripts/autopilot/skill_efficacy_paired_ab.py with EvoSkillQA's partitioned-replay admission gate (historical + cluster-adjacent regression guards, reject -> retain-original, fixed pre-run thresholds with tau sensitivity report) and add an RLVR-style eval-time environment-error uniformity & injected-skill-doc schema lint.",
      "terminal_mapping": "P7 / EVL14-SKILL-REGRESSION-GATE-1"
    },
    {
      "ledger_id": "D9-12",
      "source": "research/deep-dives/intake-20261209-dec9/d07-context-bookmarking-flashmem-qcfuse.md",
      "action": "Codify the MemDelta + LongMemEval controlled memory-evaluation baseline matrix validator (requiring no-memory, full-context, matched-embedder verbatim RAG, and single-component swap arms with paired per-type CIs, refusal/failure denominators, and pinned judge protocol) for EVL-14 and memory-program (EVL-10).",
      "terminal_mapping": "P7 / EVL14-MEMDELTA-CONTROLLED-MATRIX-1"
    },
    {
      "ledger_id": "D9-13",
      "source": "research/deep-dives/intake-20261209-dec9/d01-lod-attention.md",
      "action": "Trigger-gated post-v12 graph prototype (LOD-MASK-BIAS-FRONTIER-PROTO-1 & QSA-SUMMARY-AUGMENT-1): fires ONLY if P1 offline frontier screen clears >=30% KL reduction on >=12/16 layers at <= equal byte budget.",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "D9-14",
      "source": "research/deep-dives/intake-20261209-dec9/d04-spec-sass-and-cpu-fa-ckpt-prs.md",
      "action": "Monitor-only: (a) watch @0xBakeer Looped Qwen4 v4 (intake-3767, stage1-unverified) under existing M1 until public v4 weights and reproducible evals land on HF; (b) revisit position-major KV rollback only if spec-dec reject copy exceeds 2% of step; (c) revisit hardware-isolated judge once 2nd MI210 arrives post-maintenance.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "D9-15",
      "source": "research/deep-dives/intake-20261209-dec9/d03-aiter-lds-swizzle-and-hip-prs.md",
      "action": "Monitor-only triggers: (a) revisit generic wave64 GDN prolog if a non-gdn_sublayer_cuda GDN shape becomes hot; (b) add KDA per-channel decay only if Kimi Linear/K3 enters stack; (c) open live CAL48 Think-Budget/s1 A/B ONLY if P5 zero-decode census finds non-term >= 1% or CTIR >= +5%; (d) revisit TERMINATOR exit probe only if census shows >=15% salvageable post-answer tail justifying ~1,416 GPU-h labeling.",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "D9-16",
      "source": "research/deep-dives/intake-20261209-dec9/d07-context-bookmarking-flashmem-qcfuse.md",
      "action": "Monitor-only: watch https://github.com/kvcache-ai/FlashMEM (HTTP 404 as of 2026-12-09); re-evaluate code and baseline accounting only if public repo releases with pinned configs.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "D9-17",
      "source": "research/deep-dives/intake-20261209-dec9/d08-rlvr-evoskill-trsi.md",
      "action": "Monitor-only governance record: zero new Colab training jobs added today; existing 1-2 G4-h PHOTON smoke enriched by P1 C2 control ladder; Qwen4 own-harness RL remains BLOCKED by HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO (-8.00 pp) \u2014 intake-3772 2B financial-tool RLVR does NOT unblock it.",
      "terminal_mapping": "M5"
    },
    {
      "ledger_id": "D9-18",
      "source": "research/deep-dives/intake-20261209-dec9/d01-lod-attention.md, research/deep-dives/intake-20261209-dec9/d02-kda-amx-and-flashkda.md, research/deep-dives/intake-20261209-dec9/d03-aiter-lds-swizzle-and-hip-prs.md",
      "action": "DECLINED pre-v12 squeeze-in for all three items (keep champion fdfabc802 frozen for v12 promotion) and permanently DECLINED FlashKDA chunk-16 BF16 port to Qwen GDN (lacks KDA -5 gate clamp). Post-v12 experimental checks routed separately.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D9-19",
      "source": "research/deep-dives/intake-20261209-dec9/d01-lod-attention.md, research/deep-dives/intake-20261209-dec9/w2a-lod-priors.md",
      "action": "Knowledge-only / declined: OVQA requires pretraining (<=480M scale, no efficient serving kernel); RetroInfer PCIe wave buffer solves GPU-CPU offload unneeded while KV sits in MI210 HBM.",
      "terminal_mapping": "K2"
    },
    {
      "ledger_id": "D9-20",
      "source": "research/deep-dives/intake-20261209-dec9/d05-think-budget-and-lowbit-reasoning.md",
      "action": "Knowledge-only: RECAP targets W4A4KV4 activation-quantized calibration (non-GGUF) with point-estimate Table 1 gains and non-significant ablations; no immediate GGUF calibration task.",
      "terminal_mapping": "K3"
    },
    {
      "ledger_id": "D9-21",
      "source": "research/deep-dives/intake-20261209-dec9/d08-rlvr-evoskill-trsi.md",
      "action": "Knowledge-only / declined: requires multi-node Ray + 256k context + Daytona cloud sandboxes (non-Colab); Teriminal-RSI HF typo confirmed authors' own link, no weight download or Colab row.",
      "terminal_mapping": "K4"
    },
    {
      "ledger_id": "D9-22",
      "source": "research/deep-dives/intake-20261209-dec9/d08-rlvr-evoskill-trsi.md",
      "action": "Declined: off-target decomposition pilot evaluated only with mock executors (34.2% category recall) and no live tool-execution benchmark.",
      "terminal_mapping": "K5"
    },
    {
      "ledger_id": "D9-23",
      "source": "research/deep-dives/intake-20261209-dec9/d09-hymt3-theta-ikey-wsl.md",
      "action": "Knowledge-only / declined for EPYC server stack: Hy-MT3-1.8B-GGUF noted only as an optional phone-side translation candidate for graphene-root (zero server task); Theta, iKey, and WSL survey retained as knowledge-only references (Awesome-WSL bibliography not_applicable).",
      "terminal_mapping": "K6"
    }
  ],
  "steering_reconciliation": [
    {
      "seq": 1,
      "stage": 1,
      "ts": "2026-12-09T08:54:08Z",
      "verbatim": "Automatically accept every recommended deep dive and literature expansion for up to four Stage 2 sweeps.",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Executed 3 Stage-2 waves (38 Wave 1 + 14 Wave 2 + 6 Wave 3 = 58 new entries, 233 raw-anchored marks; Wave 3 surfaced only superseded/covered leaf PRs declined in dive_corrections)."
    },
    {
      "seq": 2,
      "stage": 1,
      "ts": "2026-12-09T08:54:08Z",
      "verbatim": "Extract: the performance principles themselves \u2014 data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules. Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Extracted hardware performance principles across MI210 gfx90a and Zen 5 AVX-512 NPS4 in d01 (LoD -> P1/M1/K1), d02 (KDA -> P2/K1), d03 (AITER -> P2/K1), and d04 (SPEC-SASS -> M2)."
    },
    {
      "seq": 3,
      "stage": 1,
      "ts": "2026-12-09T08:54:08Z",
      "verbatim": "Operator steering (context for Stage 1 ranking and Stage 3 grounding, not authorization to write handoffs): items 1-21 covering LoD attention, PRs #34076/#33664/#34170/#33585/#34101, KDA AMX, SPEC-SASS, AITER 6590a4f, @0xBakeer inline v4, Think-Budget, CalKV, Context Bookmarking, FlashMEM, RLVR small tool-use, EvoSkillQA, Terminal-RSI, Hy-MT3, Theta, iKey, WSL survey, and INF-89 Colab backlog.",
      "disposition": "planned",
      "plan_ref": "P7",
      "reason": "All 21 steering items grounded across P1-P7, M1-M5, and K1-K6 with zero premature handoff edits before Stage-3 approval."
    },
    {
      "seq": 4,
      "stage": 1,
      "ts": "2026-12-09T08:55:30Z",
      "verbatim": "Even though the champion kernel is frozen waiting for me to trigger v12 promotion, I would be keen to know if the following three items couldbe squeezed in as last kernel research items:\n\nLoD attention\nKimi Delta Attention\nAITER LDS bank-conflict",
      "disposition": "planned",
      "plan_ref": "K1",
      "reason": "Code- and ISA-pinned audits (d01/d02/d03) return unanimous NO to pre-v12 squeeze-in for LoD, KDA, and AITER LDS swizzle (K1 preserves fdfabc802 freeze); offline LoD screen routed to P1 and post-v12 HC/GDN checks routed to P2."
    }
  ],
  "outcome_reviews": {
    "D9-01": {
      "required_outcome": "Decide offline at matched byte budgets whether LoD/Double-P summary-augmented selection or semantic page-mean INT4 beats incumbent QSA/LSA and chronological block-mean offsets before any post-v12 kernel work.",
      "review_status": "preserved",
      "review_basis": "Independent review confirms LOD-OFFLINE-FRONTIER-AND-PAGEMEAN-1 in handoffs/active/long-context-program.md covers the verified operational outcome with explicit stop/acceptance controls and respects the v12 freeze.",
      "task_refs": [
        {
          "owner": "handoffs/active/long-context-program.md",
          "task_id": "LOD-OFFLINE-FRONTIER-AND-PAGEMEAN-1",
          "task_text": "- [ ] **LOD-OFFLINE-FRONTIER-AND-PAGEMEAN-1** [non-inference] Run a zero-champion-contact Zen 5 offline KV frontier and semantic page-mean INT4 screen on captured Qwen3.8-27B 16 global-attention layers at 32K/64K comparing matched bytes-read budgets across QSA/LSA top-k, LoD 2-tier/3-tier (RetroInfer eq.2 reference), Double-P adaptive top-p (p1=0.95, p2=0.7), Lux chronological pooling, and semantic 16-entry page-mean INT4 residuals.",
          "acceptance": "Offline JSON receipt in epyc-inference-research reports per-layer output KL, MK-NIAH needle-position recall, and semantic vs chronological INT4 residual error at matched byte budgets with GO/DROP verdict."
        }
      ]
    },
    "D9-02": {
      "required_outcome": "Ensure the approved 1-2 G4-h PHOTON Colab smoke and INF-59 compaction probes compare learned adapters against the zero-architecture per-head constant-bias control C2 on long-context-dependent key tokens.",
      "review_status": "preserved",
      "review_basis": "Independent review confirms INF59-CALKV-CONST-CONTROL-AND-KEYKLD-1 in handoffs/active/long-context-program.md covers the verified operational outcome with explicit stop/acceptance controls and respects the v12 freeze.",
      "task_refs": [
        {
          "owner": "handoffs/active/long-context-program.md",
          "task_id": "INF59-CALKV-CONST-CONTROL-AND-KEYKLD-1",
          "task_text": "- [ ] **INF59-CALKV-CONST-CONTROL-AND-KEYKLD-1** [non-inference] Add a key-token KLD subset (CalKV long-context-dependent tokens) and a 4-rung control ladder (C0 plain pooling, C1 training-free log-count bias, C2 jointly calibrated per-head constant-bias control retaining 94% of CalKV gain, C3 learned rank-22 adapter) to the INF-59 KV-compaction evaluator and scripts/colab_prep/colab_photon_kv_compressor_27b.py.",
          "acceptance": "INF-59 offline evaluator and colab_photon_kv_compressor_27b.py emit key-token KLD and enforce C0/C1/C2/C3 comparison with unit tests passing and zero ruff errors."
        }
      ]
    },
    "D9-03": {
      "required_outcome": "Measure real MI210 LDS bank-conflict stalls on W39 HC post-v12 without disturbing the frozen v12 promotion binary, and prototype the adapted XOR swizzle only if stalls exceed 0.15 ms/step.",
      "review_status": "preserved",
      "review_basis": "Independent review confirms HC-W39-LDS-STALL-AUDIT-AND-SWIZZLE-1 in handoffs/active/kernel-champion-and-promotion.md covers the verified operational outcome with explicit stop/acceptance controls and respects the v12 freeze.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "HC-W39-LDS-STALL-AUDIT-AND-SWIZZLE-1",
          "task_text": "- [ ] **HC-W39-LDS-STALL-AUDIT-AND-SWIZZLE-1** [inference] Post-v12 only (after fdfabc802 v12 promotion): profile qwen4-hc-mfma-w39.cuh on MI210 with rocprofv3 LDS bank-conflict counters and full-kernel disassembly, and if measured LDS stalls exceed 0.15 ms/step prototype the algebraically verified logical_chunk XOR (row & 3) packed-BF16 swizzle and scalar acc/gl gather layout on an experimental branch.",
          "acceptance": "Post-v12 MI210 rocprofv3 LDS-stall receipt filed with per-kernel counter breakdown and GO/DROP decision; if GO, experimental branch passes 0-spill/0-hazard gates, KLD parity, and paired ABBA >= 0.15 ms/step saving."
        }
      ]
    },
    "D9-04": {
      "required_outcome": "Measure real Zen 5 prefill headroom of existing OPT-229 and GDN share post-v12 without unfreezing v12, gating any KDA-style CPU prefill kernel work on >=10% measured GDN share.",
      "review_status": "preserved",
      "review_basis": "Independent review confirms CPU-GDN-OPT229-KLD-AND-PREFILL-PROBE-1 in handoffs/active/cpu-decode-roofline-program.md covers the verified operational outcome with explicit stop/acceptance controls and respects the v12 freeze.",
      "task_refs": [
        {
          "owner": "handoffs/active/cpu-decode-roofline-program.md",
          "task_id": "CPU-GDN-OPT229-KLD-AND-PREFILL-PROBE-1",
          "task_text": "- [ ] **CPU-GDN-OPT229-KLD-AND-PREFILL-PROBE-1** [inference] Post-v12 only (after fdfabc802 v12 promotion): benchmark existing OPT-229 (GGML_CPU_GDN_CHUNK_OPT=1, ops.cpp:23388) on Zen 5 48T Q38FN and Qwen4-35B-A3B at 1K/4K/16K prefill with KLD parity and per-op GDN time share, escalating to KDA-style value-split + <=244 KiB L2 prep window only if GDN >= 10% of prefill.",
          "acceptance": "Post-v12 Zen 5 48T ABBA prefill tok/s, GDN time-share breakdown, and KLD parity receipt for OPT-229 filed with KEEP/DROP verdict and explicit GO/NO-GO on KDA value-split extension."
        }
      ]
    },
    "D9-05": {
      "required_outcome": "Close the verified fdfabc802 dense quantized/asymmetric KV CPU prefill gap on Zen 5 post-v12 without regressing QSA masks or decode split-KV.",
      "review_status": "preserved",
      "review_basis": "Independent review confirms CPU-FA-QUANT-ASYM-PREFILL-33664-1 in handoffs/active/cpu-decode-roofline-program.md covers the verified operational outcome with explicit stop/acceptance controls and respects the v12 freeze.",
      "task_refs": [
        {
          "owner": "handoffs/active/cpu-decode-roofline-program.md",
          "task_id": "CPU-FA-QUANT-ASYM-PREFILL-33664-1",
          "task_text": "- [ ] **CPU-FA-QUANT-ASYM-PREFILL-33664-1** [inference] Post-v12 only (after fdfabc802 v12 promotion): adapt upstream PR #33664 tiled CPU flash-attention prefill for quantized and asymmetric KV (q8_0, q4_0, q8_0/q4_0; preserving QSA sparse masks and comparing against #26948/#31399) on an experimental branch, and validate with FLASH_ATTN_EXT TBO, KLD, and Zen 5 48T pp512@d4096 ABBA.",
          "acceptance": "Experimental branch passes FLASH_ATTN_EXT TBO (incl. q8_0/q4_0 asymmetric + QSA masks), KLD parity, and Zen 5 48T ABBA prefill receipt with KEEP/DROP verdict."
        }
      ]
    },
    "D9-06": {
      "required_outcome": "Guard exact-float IQ2/IQ3 sub-block arithmetic permanently against future upstream rebase regressions and close the unsigned-char portability gap across HIP Q8 converters.",
      "review_status": "preserved",
      "review_basis": "Independent review confirms HIP-IQ-EXACT-AND-SIGNED-Q8-GUARD-1 in handoffs/active/quantization-and-low-bit.md covers the verified operational outcome with explicit stop/acceptance controls and respects the v12 freeze.",
      "task_refs": [
        {
          "owner": "handoffs/active/quantization-and-low-bit.md",
          "task_id": "HIP-IQ-EXACT-AND-SIGNED-Q8-GUARD-1",
          "task_text": "- [ ] **HIP-IQ-EXACT-AND-SIGNED-Q8-GUARD-1** [non-inference] Port PR #34170's MUL_MAT_IQ_EXACT regression test (adapted to our test-backend-ops API) to permanently guard Wave-38 exact-float IQ2_XXS/XS/S + IQ3_XXS MMVQ (9f1f83d38), and audit PR #33585 signed-Q8 int8_t portability across fattn-common.cuh, q2_k, and HIP CMake flags.",
          "acceptance": "MUL_MAT_IQ_EXACT unit test passes on CPU and MI210 experimental branch (failing if fractional sub-block scales are dropped), and signed-Q8 portability audit + CI -fsigned-char check are committed."
        }
      ]
    },
    "D9-07": {
      "required_outcome": "Eliminate verified missing #28302/#34101 spacing and #25592 exact-position restore gaps on hybrid models while measuring true Linux mmap/RSS behavior separately from logical thinning.",
      "review_status": "preserved",
      "review_basis": "Independent review confirms KPF-CKPT-THINNING-25592-RESTORE-1 in handoffs/active/kv-cache-program.md covers the verified operational outcome with explicit stop/acceptance controls and respects the v12 freeze.",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "KPF-CKPT-THINNING-25592-RESTORE-1",
          "task_text": "- [ ] **KPF-CKPT-THINNING-25592-RESTORE-1** [non-inference] On an experimental branch off fdfabc802 (preserving frozen v12), adapt PR #28302/#34101 min-step context-checkpoint thinning (preserving pinned junctions, KPF-15, PFXC, and KPF-64 snapslot) and PR #25592 exact-position hybrid checkpoint restore (rejecting #24797 state trimming), verified by deterministic unit tests and a controlled Linux mmap/--no-mmap + --cache-ram refault/RSS replay.",
          "acceptance": "Deterministic restore/thinning unit tests pass (identical, extended, edited, pinned, snapslot, and spec-rollback cases with 0 logit drift vs fresh prefill) and controlled Linux RSS/refault replay receipt is filed."
        }
      ]
    },
    "D9-08": {
      "required_outcome": "Determine offline whether query-aware compressed-anchor selection improves KPF-62 chunk KV quality/recompute tradeoff on attention-only models while enforcing strict GDN recurrent-state exclusion.",
      "review_status": "preserved",
      "review_basis": "Independent review confirms KPF62-COMPRESSED-ANCHOR-SELECTOR-1 in handoffs/active/kv-cache-program.md covers the verified operational outcome with explicit stop/acceptance controls and respects the v12 freeze.",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "KPF62-COMPRESSED-ANCHOR-SELECTOR-1",
          "task_text": "- [ ] **KPF62-COMPRESSED-ANCHOR-SELECTOR-1** [non-inference] Run an offline attention-only (non-GDN) selector comparison inside KPF-62 benchmarking QCFuse compressed-anchor and ProphetKV query-driven chunk selectors against our existing check-layer/head-window selector on frozen chunk manifests (no rotate-only splice on GDN hybrid layers without separate recurrent-state drift validation).",
          "acceptance": "Offline attention-only comparison receipt reports selection overhead, recomputed-token fraction, G0 identity, and G3 quality delta vs incumbent KPF-62 selector with GO/DROP verdict."
        }
      ]
    },
    "D9-09": {
      "required_outcome": "Establish empirically at zero inference cost whether our actual GGUF Q4_K_M/IQ4_XS/IQ3 models exhibit W4A4/W2A16-style terminator delay or repetition loops before investing in any live CAL48 Think-Budget A/B or sampler seam extension.",
      "review_status": "preserved",
      "review_basis": "Independent review confirms HARNESS-LOWBIT-TRACE-CENSUS-1 in handoffs/active/harness-program.md covers the verified operational outcome with explicit stop/acceptance controls and respects the v12 freeze.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-LOWBIT-TRACE-CENSUS-1",
          "task_text": "- [ ] **HARNESS-LOWBIT-TRACE-CENSUS-1** [non-inference] Run a zero-decode offline census over archived Qwen4-35B-A3B (Q4_K_M vs Q8_0) and Q38FN (IQ4_XS/IQ3 vs Q8_0) reasoning traces measuring INF-59 non-termination rate, CTIR tokens-to-answer inflation, commit_gap / loop_onset_tokens / first_answer_arrival / verification_spiral columns, and offline replay of Alimaskina's 20-gram-in-1024-token commit-on-loop rescue.",
          "acceptance": "Offline census JSON receipt filed with per-quant non-termination rate, CTIR, path-finding vs commitment failure split, and GO/STOP verdict gating any live CAL48 Think-Budget/No-Rep/s1-cap A/B."
        }
      ]
    },
    "D9-10": {
      "required_outcome": "Measure whether typed recoverable pointers outperform our incumbent REPL spill/peek on long-horizon tasks without silently destroying server prompt-cache prefix reuse.",
      "review_status": "preserved",
      "review_basis": "Independent review confirms CM-BOOKMARK-RECOVERABLE-POINTER-1 in handoffs/active/context-and-token-economy.md covers the verified operational outcome with explicit stop/acceptance controls and respects the v12 freeze.",
      "task_refs": [
        {
          "owner": "handoffs/active/context-and-token-economy.md",
          "task_id": "CM-BOOKMARK-RECOVERABLE-POINTER-1",
          "task_text": "- [ ] **CM-BOOKMARK-RECOVERABLE-POINTER-1** [non-inference] Prototype and replay Context Bookmarking typed recoverable pointers + single load-call recovery against incumbent CM-COMPACT and REPL spill/peek on frozen long-horizon trajectories, explicitly logging prompt-cache prefix-hit delta, exact recovery accuracy, missing/stale pointer rates, and total tokens/wall time.",
          "acceptance": "Offline trajectory replay JSON receipt compares incumbent CM-COMPACT/REPL spill vs typed recoverable bookmarks on accuracy, recovery fidelity, prefix-cache hit delta, and token/wall cost with GO/DROP verdict."
        }
      ]
    },
    "D9-11": {
      "required_outcome": "Prevent shared-state skill regressions and 10-14 pp eval-infrastructure/tag-schema artifacts from contaminating skill-bank promotions or eval-tower publications.",
      "review_status": "preserved",
      "review_basis": "Independent review confirms EVL14-SKILL-REGRESSION-GATE-1 in handoffs/active/eval-tower-program.md covers the verified operational outcome with explicit stop/acceptance controls and respects the v12 freeze.",
      "task_refs": [
        {
          "owner": "handoffs/active/eval-tower-program.md",
          "task_id": "EVL14-SKILL-REGRESSION-GATE-1",
          "task_text": "- [ ] **EVL14-SKILL-REGRESSION-GATE-1** [non-inference] Extend scripts/autopilot/skill_efficacy_paired_ab.py with EvoSkillQA's partitioned-replay admission gate (historical + cluster-adjacent regression guards, reject -> retain-original, fixed pre-run thresholds with tau sensitivity report) and add an RLVR-style eval-time environment-error uniformity & injected-skill-doc schema lint.",
          "acceptance": "skill_efficacy_paired_ab.py enforces historical + neighbor regression admission gating and eval-tower preflight lints backend-error uniformity and injected skill-doc tag schemas with unit tests passing and 0 ruff errors."
        }
      ]
    },
    "D9-12": {
      "required_outcome": "Block confounded agent-memory benchmark claims (unmatched embedders, omitted verbatim RAG, cross-judge score pooling) before any memory-program architecture comparison is published.",
      "review_status": "preserved",
      "review_basis": "Independent review confirms EVL14-MEMDELTA-CONTROLLED-MATRIX-1 in handoffs/active/eval-tower-program.md covers the verified operational outcome with explicit stop/acceptance controls and respects the v12 freeze.",
      "task_refs": [
        {
          "owner": "handoffs/active/eval-tower-program.md",
          "task_id": "EVL14-MEMDELTA-CONTROLLED-MATRIX-1",
          "task_text": "- [ ] **EVL14-MEMDELTA-CONTROLLED-MATRIX-1** [non-inference] Codify the MemDelta + LongMemEval controlled memory-evaluation baseline matrix validator (requiring no-memory, full-context, matched-embedder verbatim RAG, and single-component swap arms with paired per-type CIs, refusal/failure denominators, and pinned judge protocol) for EVL-14 and memory-program (EVL-10).",
          "acceptance": "Controlled memory-eval matrix validator and unit tests pass (rejecting unmatched embedders, omitted verbatim-RAG arms, missing failure denominators, or pooled cross-judge scores) with 0 ruff errors."
        }
      ]
    },
    "D9-13": {
      "required_outcome": "Preserve observable monitor trigger for LoD 2-tier mask-bias graph prototype & QSA summary-cell augmentation without creating premature backlog.",
      "review_status": "closed-with-basis",
      "review_basis": "No kernel edit justified before P1 offline screen proves summary-augmented selection beats QSA/LSA at equal bytes.",
      "task_refs": []
    },
    "D9-14": {
      "required_outcome": "Preserve observable monitor trigger for SPEC-SASS position-major active-prefix KV rollback / hardware-isolated judge + @0xBakeer inline v4 looped adapter watch without creating premature backlog.",
      "review_status": "closed-with-basis",
      "review_basis": "Inline v4 has zero public artifacts (unverified claims excluded); SPEC-SASS timings are SM86-only and judge is sampled/tolerant, not bit-exact.",
      "task_refs": []
    },
    "D9-15": {
      "required_outcome": "Preserve observable monitor trigger for Generic wave64 GDN prolog (#34076 / thelittlefireman#13), KDA per-channel decay, live CAL48 Think-Budget A/B, and TERMINATOR exit probe without creating premature backlog.",
      "review_status": "closed-with-basis",
      "review_basis": "Incumbent gdn_sublayer_cuda already covers active Qwen4 decode; no KDA model in stack; live CAL48 and TERMINATOR probe training are premature before P5 zero-decode census.",
      "task_refs": []
    },
    "D9-16": {
      "required_outcome": "Preserve observable monitor trigger for FlashMEM non-prefix KV reuse repository availability without creating premature backlog.",
      "review_status": "closed-with-basis",
      "review_basis": "Promised repository returns 404; paper's non-prefix KV reuse also does not solve GDN recurrent-state continuity.",
      "task_refs": []
    },
    "D9-17": {
      "required_outcome": "Preserve observable monitor trigger for INF-89 Colab Ultra 20x backlog status & Qwen4 own-harness RL block without creating premature backlog.",
      "review_status": "closed-with-basis",
      "review_basis": "No new Colab-viable training paper cleared the bar today; multi-turn RLVR 2B result is a different regime from blocked Qwen4 own-harness RL.",
      "task_refs": []
    },
    "D9-18": {
      "required_outcome": "Prevent ungrounded adoption or pre-v12 churn for Pre-v12 squeeze-in evaluation of LoD attention, Kimi Delta Attention, AITER 6590a4f LDS swizzle, and FlashKDA chunk-16 BF16.",
      "review_status": "closed-with-basis",
      "review_basis": "LoD 27B decode ceiling <=4-8% & RULER MK regressions; KDA remaining CPU decode barriers ~0.26 ms/tok (~0.3%) & Zen 5 1 MiB L2 cannot hold 2.25 MiB/core/tok; AITER residual W39 LDS service ceiling 0.041-0.119 ms/step with zero occupancy gain.",
      "task_refs": []
    },
    "D9-19": {
      "required_outcome": "Prevent ungrounded adoption or pre-v12 churn for OVQA training-required vector-quantized attention (intake-3785) and RetroInfer PCIe wave buffer (intake-3795).",
      "review_status": "closed-with-basis",
      "review_basis": "No immediate serving value; RetroInfer eq.2 math retained as offline reference only.",
      "task_refs": []
    },
    "D9-20": {
      "required_outcome": "Prevent ungrounded adoption or pre-v12 churn for RECAP W4A4KV4 activation-quantized reasoning calibration (intake-3789).",
      "review_status": "closed-with-basis",
      "review_basis": "Not applicable to our W4A16/IQ GGUF weight-only serving stack without activation quantization.",
      "task_refs": []
    },
    "D9-21": {
      "required_outcome": "Prevent ungrounded adoption or pre-v12 churn for Terminal-RSI multi-node slime RL codebase and 27B weights (intake-1996 v3, intake-3774, intake-3775).",
      "review_status": "closed-with-basis",
      "review_basis": "Multi-node cluster requirement violates Colab single-GPU envelope; no serving/kernel value.",
      "task_refs": []
    },
    "D9-22": {
      "required_outcome": "Prevent ungrounded adoption or pre-v12 churn for Compositional Skill Routing (intake-3793).",
      "review_status": "closed-with-basis",
      "review_basis": "Mock-executor-only evaluation provides no actionable eval-tower or routing improvement.",
      "task_refs": []
    },
    "D9-23": {
      "required_outcome": "Prevent ungrounded adoption or pre-v12 churn for Hy-MT3 translation family + 1.8B GGUF (intake-3776..3778), Theta weight-space model (3779..3780), iKey alignment (3781..3782), and WSL survey/list (3783..3784).",
      "review_status": "closed-with-basis",
      "review_basis": "No direct inference-serving, kernel, or orchestrator benefit established on EPYC CPU or MI210.",
      "task_refs": []
    }
  },
  "proposed_tasks": [
    {
      "owner": "handoffs/active/long-context-program.md",
      "task_text": "- [ ] **LOD-OFFLINE-FRONTIER-AND-PAGEMEAN-1** [non-inference] Run a zero-champion-contact Zen 5 offline KV frontier and semantic page-mean INT4 screen on captured Qwen3.8-27B 16 global-attention layers at 32K/64K comparing matched bytes-read budgets across QSA/LSA top-k, LoD 2-tier/3-tier (RetroInfer eq.2 reference), Double-P adaptive top-p (p1=0.95, p2=0.7), Lux chronological pooling, and semantic 16-entry page-mean INT4 residuals."
    },
    {
      "owner": "handoffs/active/long-context-program.md",
      "task_text": "- [ ] **INF59-CALKV-CONST-CONTROL-AND-KEYKLD-1** [non-inference] Add a key-token KLD subset (CalKV long-context-dependent tokens) and a 4-rung control ladder (C0 plain pooling, C1 training-free log-count bias, C2 jointly calibrated per-head constant-bias control retaining 94% of CalKV gain, C3 learned rank-22 adapter) to the INF-59 KV-compaction evaluator and scripts/colab_prep/colab_photon_kv_compressor_27b.py."
    },
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **HC-W39-LDS-STALL-AUDIT-AND-SWIZZLE-1** [inference] Post-v12 only (after fdfabc802 v12 promotion): profile qwen4-hc-mfma-w39.cuh on MI210 with rocprofv3 LDS bank-conflict counters and full-kernel disassembly, and if measured LDS stalls exceed 0.15 ms/step prototype the algebraically verified logical_chunk XOR (row & 3) packed-BF16 swizzle and scalar acc/gl gather layout on an experimental branch."
    },
    {
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "task_text": "- [ ] **CPU-GDN-OPT229-KLD-AND-PREFILL-PROBE-1** [inference] Post-v12 only (after fdfabc802 v12 promotion): benchmark existing OPT-229 (GGML_CPU_GDN_CHUNK_OPT=1, ops.cpp:23388) on Zen 5 48T Q38FN and Qwen4-35B-A3B at 1K/4K/16K prefill with KLD parity and per-op GDN time share, escalating to KDA-style value-split + <=244 KiB L2 prep window only if GDN >= 10% of prefill."
    },
    {
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "task_text": "- [ ] **CPU-FA-QUANT-ASYM-PREFILL-33664-1** [inference] Post-v12 only (after fdfabc802 v12 promotion): adapt upstream PR #33664 tiled CPU flash-attention prefill for quantized and asymmetric KV (q8_0, q4_0, q8_0/q4_0; preserving QSA sparse masks and comparing against #26948/#31399) on an experimental branch, and validate with FLASH_ATTN_EXT TBO, KLD, and Zen 5 48T pp512@d4096 ABBA."
    },
    {
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "task_text": "- [ ] **HIP-IQ-EXACT-AND-SIGNED-Q8-GUARD-1** [non-inference] Port PR #34170's MUL_MAT_IQ_EXACT regression test (adapted to our test-backend-ops API) to permanently guard Wave-38 exact-float IQ2_XXS/XS/S + IQ3_XXS MMVQ (9f1f83d38), and audit PR #33585 signed-Q8 int8_t portability across fattn-common.cuh, q2_k, and HIP CMake flags."
    },
    {
      "owner": "handoffs/active/kv-cache-program.md",
      "task_text": "- [ ] **KPF-CKPT-THINNING-25592-RESTORE-1** [non-inference] On an experimental branch off fdfabc802 (preserving frozen v12), adapt PR #28302/#34101 min-step context-checkpoint thinning (preserving pinned junctions, KPF-15, PFXC, and KPF-64 snapslot) and PR #25592 exact-position hybrid checkpoint restore (rejecting #24797 state trimming), verified by deterministic unit tests and a controlled Linux mmap/--no-mmap + --cache-ram refault/RSS replay."
    },
    {
      "owner": "handoffs/active/kv-cache-program.md",
      "task_text": "- [ ] **KPF62-COMPRESSED-ANCHOR-SELECTOR-1** [non-inference] Run an offline attention-only (non-GDN) selector comparison inside KPF-62 benchmarking QCFuse compressed-anchor and ProphetKV query-driven chunk selectors against our existing check-layer/head-window selector on frozen chunk manifests (no rotate-only splice on GDN hybrid layers without separate recurrent-state drift validation)."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **HARNESS-LOWBIT-TRACE-CENSUS-1** [non-inference] Run a zero-decode offline census over archived Qwen4-35B-A3B (Q4_K_M vs Q8_0) and Q38FN (IQ4_XS/IQ3 vs Q8_0) reasoning traces measuring INF-59 non-termination rate, CTIR tokens-to-answer inflation, commit_gap / loop_onset_tokens / first_answer_arrival / verification_spiral columns, and offline replay of Alimaskina's 20-gram-in-1024-token commit-on-loop rescue."
    },
    {
      "owner": "handoffs/active/context-and-token-economy.md",
      "task_text": "- [ ] **CM-BOOKMARK-RECOVERABLE-POINTER-1** [non-inference] Prototype and replay Context Bookmarking typed recoverable pointers + single load-call recovery against incumbent CM-COMPACT and REPL spill/peek on frozen long-horizon trajectories, explicitly logging prompt-cache prefix-hit delta, exact recovery accuracy, missing/stale pointer rates, and total tokens/wall time."
    },
    {
      "owner": "handoffs/active/eval-tower-program.md",
      "task_text": "- [ ] **EVL14-SKILL-REGRESSION-GATE-1** [non-inference] Extend scripts/autopilot/skill_efficacy_paired_ab.py with EvoSkillQA's partitioned-replay admission gate (historical + cluster-adjacent regression guards, reject -> retain-original, fixed pre-run thresholds with tau sensitivity report) and add an RLVR-style eval-time environment-error uniformity & injected-skill-doc schema lint."
    },
    {
      "owner": "handoffs/active/eval-tower-program.md",
      "task_text": "- [ ] **EVL14-MEMDELTA-CONTROLLED-MATRIX-1** [non-inference] Codify the MemDelta + LongMemEval controlled memory-evaluation baseline matrix validator (requiring no-memory, full-context, matched-embedder verbatim RAG, and single-component swap arms with paired per-type CIs, refusal/failure denominators, and pinned judge protocol) for EVL-14 and memory-program (EVL-10)."
    }
  ]
}
```
