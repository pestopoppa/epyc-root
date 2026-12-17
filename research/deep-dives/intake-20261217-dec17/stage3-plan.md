# Stage-3 Integration Plan — Dec 17, 2026 Morning Brief (`intake-20261217-dec17`)

> [!IMPORTANT]
> **Pre-approval Stage-3 proposal (`format_version: 2`).** Zero edits have been made to `handoffs/`. Approve this plan to proceed to Stage 4.

## 1. Executive Summary & Verification Receipt

- **Coverage:** `79` submitted sources (`61` new external + `6` inline = `67` primary `intake-4168..4234` + `12` exact KB re-encounters) + `5` Stage-2b Wave-1 expansions (`intake-4235..4239`) = **`84` evaluated sources (`72` new KB entries)**.
- **Anchors & Unverified Quarantine:** `64/72` new entries cryptographically anchored (**`261/261` `found: true`**, `8,216` total verified marks); `8` entries stay honestly `stage1-unverified` (`6` inline `intake-4229..4234` + `2` PDF-only `intake-4182` SentryWard, `intake-4194` Frames). **Zero unverified numbers from `stage1-unverified` entries are quoted as evidence in this plan.**
- **Hard Operator Rule (Note 23):** **Nemotron 3.5 Decision 8B (`intake-4214..4216`) is record-only (`K1`/`decline`) — ZERO test plans or tasks created.**
- **Actionable Output:** **`16` proposed tasks** across `9` packets (`P1..P9`) — **`10` `[non-inference]`** and **`6` `[inference]`** — plus `4` monitor queues (`M1..M4`), `1` knowledge-only bucket (`K1`), and `7` clean codebase/scope declines.
- **Colab INF-89 Budget (`~200 G4-h/mo`, `9-19 G4-h` committed, `0.0 h` burned):**
  - **`+5-15 G4-h` (pending explicit approval):** `COLAB-DSPRUCE-CORRECTION-HEAD-PILOT-1` (`P7`, moving committed ceiling `9-19` -> **`14-34 G4-h`**).
  - **`0 G4-h` (non-inference fix/audit):** `COLAB-GRAD-ACCUM-TOKEN-NORM-AUDIT-1` (`P7`, fixing `memento_sft.py:811` per-micro-batch mean-loss bug + stochastic-rounding site audit).
  - **`0 G4-h` DECLINED:** Voyage AI `ilogs` (`intake-4195`/`4196`, log storage not a bottleneck, no ROCm path, copy-drafting covered by `suffix-v5`).
  - **`0 G4-h` MONITOR:** `SpillKV` (`intake-4193`/`4238`, Wave-1 confirmed `Yingming-Mao/SpillKV` lacks public trainer/weights/data yet; stays strictly behind PHOTON).
  - **`0 G4-h` BLOCKED:** `ArtRL` / Qwen4 own-harness RL stays blocked behind `HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO (-8.00 pp)`.

## 2. Direct Answers to Operator (Daniele) Questions (Grounded in Live `/proc` + `/props`)

- **Observed live baseline (`d06.md`):** `:8070` (`PID 1577138`) runs `Qwen4-35B-A3B Q4_K_M`, `-ngl 99`, `q8_0` KV, `-np 4`, 1M total (256K/slot), **`speculative.types=none`**; `:8074` (`PID 1774741`) runs `AtomicChat DeepSeek-V4.1-Flash-1214 AD-MXFP4` + uncensored LoRA, `q8_0` KV, 48T (`48-95`), `-np 2`, 128K total (64K/slot), **`speculative.types=none`**.
1. **DGX Spark `Qwen4-35B-A3B Lean v3` vs MI210 `:8070` (Note 21):** Not an apples-to-apples speed win for Spark hardware — Lean changes weights (`base + 1.15*(Swift-base)` attention delta + NVFP4 experts) and thinking length (294 -> ~150 on 10 problems; 488-prompt total 315 vs 313 sits inside 305-318 noise), while live `:8070` is currently nonspeculative. The code/prose split alone moves Spark >2x (code 259.5/445.8/694.6 vs prose 112.0/175.6/245.5 at 1/2/4 users). The **three real transferable levers** (no NVFP4/MXFP8 needed) are: (a) compact DFlash2 draft-only vocab head (49,152/248,320 = 19.8% rows — `src/llama-mtp-vocab.cpp:130-143` refuses device heads, `dflash.cpp:1450-1461` projects full head), (b) learned survival cutoff extending `common/speculative.cpp:1738` SpecFit, and (c) auditing existing local `rs_replay` (`src/llama-memory-recurrent.cpp:422/1259`) for chain verify only (`:1248` rejects replay on tree ubatches). -> **`P2`**.
2. **`FactorioBench` — T4 or T5? (Note 22):** **Separate T5 long-horizon lane, NOT a T4 replacement.** Keep the local 60-task T4 baseline (`44/60 = 73.3%`) intact. `FactorioBench` (41 GUI worlds via `xdotool/scrot`, 6h cap, recommends `>=30 t/s` so current 48T `:8074` would time out) scores `Qwen4-Max` and `DS41F-1214` at `2.4% ± 1.2%` (`GPT-6.3 Astra` `79.3%`), giving little open-model ranking signal today. The strongest asset is its freeze-and-hash save verifier + unseen-shift headless replay. -> **`P8` (`EVAL-FACTORIO-T5-VERIFIER-PILOT-1`)**.
3. **`MaxCrush DS41F` 96 GB vs `:8074` (Note 24):** **Not ready to swap; compile offline evidence first.** Running target is `DS41F-1214 AD-MXFP4 + LoRA` (not older `1017`). `MaxCrush` requires closed `invram-run` (NVIDIA-only), takes `91.47 GiB` without MTP / `94.02 GiB` with MTP **plus `24.32 GiB` host Engram RAM** (does **not** fit on one 64 GiB MI210; dual-MI210 has no xGMI), shows needle recall only at 4K-32K (not 1M prefill), and provides **no paired KLD** vs the running `1214` quant. -> **`P6` (`DS41F-1214-GAP-96T-DSPARK-PREP-1`)**.
4. **`EXO 2x M5 Ultra` DS41F gap analysis vs `:8074` (Note 56 / `intake-4230`):** All external EXO inline figures remain **`stage1-unverified` and quarantined** (and contain internal aggregate-vs-per-user rate inconsistencies plus unstated quant). On the **verified local side**, the brief's historical `84-91 t/s` mixed steady HTTP overlap (`84.30 t/s`, vs `26.14 t/s` whole-run wall aggregate) with a batched-bench `90.66` on older **`1017`** (not `1214`), and measured Nov 30 `1017` feasibility receipts were `20.98 t/s` (96T plain) and `25.62 t/s` (MI210+96T+DSpark). The three concrete local levers to measure cleanly on `1214+LoRA` are: (a) `48T -> 96T` (`248.8 -> 485.9-539.3 GB/s` E22 measured) with mandatory **DIMM A-F telemetry** enforcing the stricter `80 C` DS41 stop, (b) binding a compatible **`1214`** DSpark drafter, and (c) matched `np1/2/4/8/16` scaling with fixed KV budgets. -> **`P6`**.
5. **`TableFree Qwen4 GGUF` & graphene carryover (Note 39 / `intake-4201`):** `15.52 GB Q3_K_XL` drops closed-book TriviaQA **`80.2% -> 57.3%` (`-22.9 pp`)**. Scoped inside `P9` with both closed-book trivia and retrieval-grounded checks; **graphene side-quest carryover is retained explicitly** as a separate footprint/ABI/thermal study (no phone fit claimed).

## 3. Key Codebase Overturns & Wave-1 Expansion Findings

| Source | Initial Lead | Codebase / Wave-1 Reality | Disposition |
|---|---|---|---|
| `llama.cpp#34386` (`4168`) | GDN conv-state tiled fusion | Fork already token-tiles `n_t>32` in HIP `w32y` prefill and lacks `#33868` fused conv-state kernel. | **K1** |
| `llama.cpp#32741` (`2792`) | Sparse tile FA | Keep off `:8070`: HIP dispatcher routes `q8_0` KV decode with `gqa_ratio>=12` to sparse tile kernel; `DKQ=576` guard bypass & head-64 defect. | **M1** |
| `vllm#67445` (`4236`, w1a) | `ROCM_RDNA_ATTN` atomic split-KV merge | Contains RDNA WMMA tables and omits the atomic merge; read ROCm `csrc/rocm` directly before clean-room `gfx90a` prototype. | **DECLINE** (PR) / **P4** |
| `Yingming-Mao/SpillKV` (`4238`, w1b) | `<=4 G4-h` Colab dual-mode smoke | Trainer, selector, weights, and data are not yet public in the repo. | **M2** (`0 G4-h`) |
| `llama.cpp#34893` (`4235`, w1a) | NUMA CPU TP first split | Adds virtual CPU devices (`GGML_CPU_DEVICES`) only — no NUMA pinning or speed data yet; wait for per-device thread-control PR. | **M1** |
| `Nanocode 1.0` (`4203`/`4204`) | Code Mode & TB 4.1 rankings | Call cap + middle truncation already exist in `codemode_guards.py` (default-off); TB 4.1 gaps sit inside CI with stitched Pi baseline. | **M3** / **P8** (CI hygiene) |
| `Inline 5` (`4233`) | Grad-accum token weighting explainer | Exposed real local site: `epyc-inference-research/scripts/benchmark/memento_sft.py:811` divides per-micro-batch HF mean loss! | **P7** (`0 G4-h` audit) |

## Work packets

| Packet | Action | Owner |
|---|---|---|
| P1 | Stage two verified llama.cpp v14 rebase PRs: shared draft/target compute buffers (#34202) and MoE-cache host-lookup gate/up/SwiGLU KLD fix (#34973). | handoffs/active/speculative-decoding.md |
| P2 | Extract hardware-independent Qwen4 DFlash2 speculative decoding uplifts from DGX Spark Lean v3, ReTree, Ocyroe, and refreshed SoloSpec LiteTree fixtures. | handoffs/active/speculative-decoding.md |
| P3 | Screen LuckySpec training-free MoE expert pruning (CoPrune / CoPrune-Cost) offline on Qwen4/DS41F router unions while isolating DriftGuard. | handoffs/active/speculative-decoding.md |
| P4 | Evaluate clean-room gfx90a in-kernel split-KV merge, llm.asm Q8_0 SoA QSA KV & fused GDN layout deltas, and Transfer-law shape-metadata discipline. | handoffs/active/kernel-champion-and-promotion.md |
| P5 | Harden AKX manual verification receipts, gfx90a release/acquire & LDS litmus fixtures, and design an advisory SentryWard AMD event adapter. | handoffs/active/autokernel-akx-program.md |
| P6 | Execute concrete local DS41F-1214 (:8074) 48T-vs-96T & DSpark gap prep (with DIMM A-F 80 C guard) and compile an offline MaxCrush codec/KLD evidence packet. | handoffs/active/deepseek-v41-flash-evaluation.md |
| P7 | Fix global supervised-token gradient-accumulation normalization (memento_sft.py:811), inspect stochastic-rounding sites (0 G4-h), and propose the capped 5-15 G4-h DSpruce Colab pilot. | handoffs/active/colab-training-program.md |
| P8 | Add ICSL offered/picked/reward counters to SkillBank, fold RAS diagnostics & CI-denominator/timeout checks into harness tagging, and spec a separate T5 FactorioBench verifier pilot. | handoffs/active/harness-program.md |
| P9 | Screen Verify Before Write prompt_cue under the three-budget rule and prepare an offline parity checklist for optional Qwen4 variants (Lean, HyperAlignment, TableFree + graphene carryover). | handoffs/active/model-evaluation-queue.md |
| M1 | Monitor upstream kernel/PR prerequisites (#32741, #34472, #32461/#34893, #34910, ROCm/plasm, qwen4-hyperopt LM head, EXL3-KFC, buun-llama-cpp, SoloSpec HF, ResearchBoost transfer-law). | handoffs/active/kernel-champion-and-promotion.md |
| M2 | Hold blocked/pending long-context, RL, and unverified sources (SpillKV no public trainer, InferGen, Frames PDF, Ocyroe distillation, ArtRL, BCA, qwen4-hyperopt >1M indexer, Semantic Gravity Fields, EXO quarantine). | handoffs/active/colab-training-program.md |
| M3 | Monitor harness/verification references (SentryWard PDF pending verified HTML, Nanocode Code Mode default-off flag, icsl-skill-distill unablated SkillStats, traj-analyser re-encounter). | handoffs/active/harness-program.md |
| M4 | Monitor non-core/adjacent hardware & architecture leads (LoopMax/Ouro-2.6B/looped pruning, LittleBit 1/2, Basalt v0.8.0 Blackwell, Frame Attention, diffusers.js, VRAMShare, Barrier-free SC'26, Kwipu). | handoffs/active/model-evaluation-queue.md |
| K1 | Record knowledge-only & Note 23 Nemotron record-only entries (zero test plans, zero boxes). | handoffs/active/routing-program.md |

## Proposed Handoff Boxes (`16` boxes — `10 [non-inference]`, `6 [inference]`)

| # | Packet | Box ID | Tag | Target Handoff |
|---|---|---|---|---|
| 1 | `P1` | **DF2-DRAFT-SHARED-COMPUTE-BUF-1** | `[inference]` | `handoffs/active/speculative-decoding.md` |
| 2 | `P1` | **MOE-CACHE-HOST-SWIGLU-KLD-FIX-1** | `[inference]` | `handoffs/active/deepseek-v41-flash-evaluation.md` |
| 3 | `P2` | **DF2-COMPACT-VOCAB-SUBHEAD-1** | `[inference]` | `handoffs/active/speculative-decoding.md` |
| 4 | `P2` | **DF2-SURVIVAL-CUTOFF-AND-REPLAY-1** | `[inference]` | `handoffs/active/speculative-decoding.md` |
| 5 | `P2` | **SPEC-RETREE-AND-OCYROE-PROBE-1** | `[non-inference]` | `handoffs/active/speculative-decoding.md` |
| 6 | `P3` | **SPEC-LUCKYSPEC-COPRUNE-REPLAY-1** | `[non-inference]` | `handoffs/active/speculative-decoding.md` |
| 7 | `P4` | **HIP-FA-SPLITKV-MERGE-AND-LAYOUT-1** | `[inference]` | `handoffs/active/kernel-champion-and-promotion.md` |
| 8 | `P5` | **AKX-LACHESIS-LITMUS-AND-SENTRYWARD-1** | `[non-inference]` | `handoffs/active/autokernel-akx-program.md` |
| 9 | `P6` | **DS41F-1214-GAP-96T-DSPARK-PREP-1** | `[non-inference]` | `handoffs/active/deepseek-v41-flash-evaluation.md` |
| 10 | `P7` | **COLAB-GRAD-ACCUM-TOKEN-NORM-AUDIT-1** | `[non-inference]` | `handoffs/active/colab-training-program.md` |
| 11 | `P7` | **COLAB-DSPRUCE-CORRECTION-HEAD-PILOT-1** | `[non-inference]` | `handoffs/active/colab-training-program.md` |
| 12 | `P8` | **SKILLBANK-ICSL-PRUNE-COUNTERS-1** | `[non-inference]` | `handoffs/active/routing-program.md` |
| 13 | `P8` | **HARNESS-DIAG-RAS-AND-NANOCODE-CI-1** | `[non-inference]` | `handoffs/active/harness-program.md` |
| 14 | `P8` | **EVAL-FACTORIO-T5-VERIFIER-PILOT-1** | `[non-inference]` | `handoffs/active/eval-tower-program.md` |
| 15 | `P9` | **PROMPT-VERIFY-BEFORE-WRITE-AB-1** | `[inference]` | `handoffs/active/context-and-token-economy.md` |
| 16 | `P9` | **MODEL-QWEN4-VARIANT-SCREEN-PREP-1** | `[non-inference]` | `handoffs/active/model-evaluation-queue.md` |

- **handoffs/active/speculative-decoding.md**: - [ ] **DF2-DRAFT-SHARED-COMPUTE-BUF-1** [inference] On the next v14 rebase, adopt upstream llama.cpp PR #34202 (`d316259`) child-scheduler compute-buffer sharing between draft and target contexts; gate on identical greedy output, unchanged acceptance, and VRAM savings for `:8070` MTP and DFlash2.
- **handoffs/active/deepseek-v41-flash-evaluation.md**: - [ ] **MOE-CACHE-HOST-SWIGLU-KLD-FIX-1** [inference] On the next moe-cache rebase, bring in llama.cpp PR #34973 (`ggml_build_forward_order` and gate/up view ordering) and verify HIP gate/up/SwiGLU fusion fires on host-lookup MoE runs (closing the mean KLD 0.014746 -> 0.000000 parity gap vs GPU-resident).
- **handoffs/active/speculative-decoding.md**: - [ ] **DF2-COMPACT-VOCAB-SUBHEAD-1** [inference] Prototype a device-resident compact DFlash2 draft-only vocabulary head (inspired by Lean v3's 49,152/248,320 = 19.8% row subset, using incumbent Q4/Q8/BF16 with NO MXFP8; note `src/llama-mtp-vocab.cpp:130-143` refuses device/repacked heads and `src/models/dflash.cpp:1450-1461` projects full target head) with explicit token-ID remapping and full-vocabulary target verification; benchmark code, prose, rare identifiers, multilingual, and constrained output separately.
- **handoffs/active/speculative-decoding.md**: - [ ] **DF2-SURVIVAL-CUTOFF-AND-REPLAY-1** [inference] Extend `common/speculative.cpp:1738` cost-aware SpecFit stopping (preserving sunk draft cost) to Qwen4 DFlash2 via held-out depth/concurrency survival calibration; audit existing local `rs_replay` (`src/llama-memory-recurrent.cpp:422/443/1259`, `src/models/qwen4exp.cpp:1859`) chain-verify vs snapshots before any ReplaySSM port (keeping tree verify strictly on snapshot slots per `:1248`), and review refreshed SoloSpec `LiteTree` stop/control/seed parity fixtures (`intake-4053`).
- **handoffs/active/speculative-decoding.md**: - [ ] **SPEC-RETREE-AND-OCYROE-PROBE-1** [non-inference] Build an offline evaluation comparing `ReTree` (`Adamlong3/ReTree`, `intake-4187`/`4239`) default-off sibling-branch recovery against exact `AK-DTREE` output (frozen config-keyed history, pre-update frequency snapshots, stop/syntax guards, absolute probability floor, one recovery/round, GDN rollback parity; do not assume target equivalence), and compare `Ocyroe` prefix/suffix LSE decomposition masks vs `AK-DTREE` in a microprobe using verified provenance only.
- **handoffs/active/speculative-decoding.md**: - [ ] **SPEC-LUCKYSPEC-COPRUNE-REPLAY-1** [non-inference] Run an offline Qwen4/DS41F router-union replay (`LuckySpec`, `intake-4184`) comparing unpruned target, core-only `CoPrune`, and residency-aware `CoPrune-Cost` arms (logging per-layer unique experts, actual DDR/HBM bytes, CPU expert execution, PCIe traffic, and full-denominator task changes); keep `DriftGuard` approximate acceptance relaxation strictly separated and default-off behind protected-token, tool-span, JSON, and code controls.
- **handoffs/active/kernel-champion-and-promotion.md**: - [ ] **HIP-FA-SPLITKV-MERGE-AND-LAYOUT-1** [inference] After inspecting ROCm `vllm` `csrc/rocm` RDNA attention source directly (`vllm#67445` declined for direct port), prototype a clean-room `gfx90a` last-work-group atomic piece-counter in-kernel split-KV merge (replacing separate `flash_attn_combine_results`) and review `llm.asm` separate `Q8_0` scale/quants planes + fused GDN epilogue against live MI210 `gdn-sublayer` fusion; record source/target shape, dtype, strides, and dispatch (`Transfer law`, `intake-4210`) with target-shape matched A/B.
- **handoffs/active/autokernel-akx-program.md**: - [ ] **AKX-LACHESIS-LITMUS-AND-SENTRYWARD-1** [non-inference] Upgrade `AKX` manual verification receipts with `Hyperloom` 3-arm stock/final/final-minus-kernel ablation (`intake-4179`) and `Lachesis` metadata (compiled-artifact identity, theorem/model revision, modified-vs-original status, numeric domain, `intake-4180`), add bounded `gfx90a` release/acquire publication and LDS-buffer reuse litmus fixtures with weakened-order failure controls (`intake-4181`), and inspect `gpu-verifier/sentryward` (`intake-4237`) PTX event/witness architecture to design an advisory AMD completion/issue-spacing adapter with explicit unsupported outcomes (AutoKernel autonomous loop stays HARD-HELD).
- **handoffs/active/deepseek-v41-flash-evaluation.md**: - [ ] **DS41F-1214-GAP-96T-DSPARK-PREP-1** [non-inference] Prepare matched local `DS41F-1214 AD-MXFP4+LoRA` benchmark inputs and scripts for `48T` vs `96T` (mandatory DIMM A-F thermal logging enforcing the stricter 80 C DS41 stop), plain vs compatible `1214` DSpark drafter (retaining older Nov 30 `1017` receipts as feasibility evidence only, never `1214` performance), and matched `np1/2/4/8/16` latency + steady-vs-whole-run aggregate accounting; separately compile an offline `MaxCrush` (`intake-4199`) compression-evidence packet requesting codec/codebook spec and paired reference logits for exact `DS41F-1214` (accounting for 91.47-94.02 GiB VRAM + 24.32 GiB host Engram RAM; does not fit on one 64 GiB MI210). Keep all `intake-4230` EXO inline claims strictly quarantined.
- **handoffs/active/colab-training-program.md**: - [ ] **COLAB-GRAD-ACCUM-TOKEN-NORM-AUDIT-1** [non-inference] Audit SFT and distillation scripts for global supervised-token loss normalization across gradient accumulation (starting with `epyc-inference-research/scripts/benchmark/memento_sft.py:811`, which divides a per-micro-batch HF mean loss; verify or fix to divide summed token loss by total accumulated supervised tokens), and inspect `scripts/colab_prep/` quantized-base adapter workloads for low-precision rounding sites to prepare a seeded stochastic-rounding vs RTN parity comparator (`intake-4209`) at `0` added Colab G4-h.
- **handoffs/active/colab-training-program.md**: - [ ] **COLAB-DSPRUCE-CORRECTION-HEAD-PILOT-1** [non-inference] Capped `5-15 G4-h` Colab Qwen4-35B-A3B `DSpruce` shortlist-restricted serial correction-head pilot (`intake-4185`) vs current DFlash2: fixed backbone first, recurrent shortlist plus tail mass, then a small joint-fit arm only if useful; package in `scripts/colab_prep/` with 24h Drive checkpointing and gate continuation on export/load/row parity plus local MI210 held-out mean acceptance length, acceptance rate, and tok/s (requires explicit operator approval; moves committed Colab INF-89 ceiling from `9-19` to `14-34 G4-h`).
- **handoffs/active/routing-program.md**: - [ ] **SKILLBANK-ICSL-PRUNE-COUNTERS-1** [non-inference] Add `ICSL`-style (`intake-4205`) `offered`, `picked`, and `reward` counters to `SkillBank` (which currently has `deprecated` and `effectiveness` score but no offered/picked eviction rule), referencing `icsl-skill-distill` `SkillStats` without assuming unablated no-harm; gate any actual pruning threshold on an offline A/B replay over saved orchestrator traces.
- **handoffs/active/harness-program.md**: - [ ] **HARNESS-DIAG-RAS-AND-NANOCODE-CI-1** [non-inference] Fold `2612.26833` routing/adherence/scope (RAS) conditions into the zero-GPU `HARNESS-FAILURE-CODE-TAGGER-1` pass and skill-trigger regression brief over saved traces, plus reuse `nanocode-eval-results` (`intake-4204`) raw-attempt CI/denominator reporting and `harness-leaderboard` (`intake-3599`) command-timeout / context-overflow / re-read-before-done audit checks (do NOT cite Nanocode TB 4.1 pass rates as harness rankings: gaps sit inside CI with a stitched Pi baseline).
- **handoffs/active/eval-tower-program.md**: - [ ] **EVAL-FACTORIO-T5-VERIFIER-PILOT-1** [non-inference] Keep the local 60-task T4 baseline (44/60 = 73.3%) intact and prepare a bounded **separate T5** two-world FactorioBench (`intake-4202`) verifier/adapter pilot spec (one circuits + one repair world, frozen world manifest/save hash, deterministic no-change/failure controls, isolated headless unseen-shift replay, missing-as-failure strict export); resolve `tier_specs.py:679-690` T5 registration and local 60-task T4 manifest provenance without provisioning Factorio licenses or running 6h rollouts until pilot passes.
- **handoffs/active/context-and-token-economy.md**: - [ ] **PROMPT-VERIFY-BEFORE-WRITE-AB-1** [inference] Evaluate `Verify Before Write` vs concise `don't overthink` vs baseline as `prompt_cue` arms under the three-budget rule on Qwen4-35B-A3B (`:8070`) and DS41F-1214 (`:8074`), reporting full-denominator accuracy, thinking tokens, wall time, and timeout rate (treating `intake-4229` solely as an unverified prompt template with zero inline benchmark claims relied upon).
- **handoffs/active/model-evaluation-queue.md**: - [ ] **MODEL-QWEN4-VARIANT-SCREEN-PREP-1** [non-inference] Prepare an offline conversion/load/metadata parity checklist for three optional Qwen4 variant candidates without triggering training: (a) `Lean v3` attention-delta (`base + 1.15*(Swift-base)`, `intake-4197`) isolated from expert quant changes, (b) `Qwen4-HyperAlignment` scale-1.0 LoRA (`intake-4200`) with base-vs-adapter DFlash2 interactive/MTP batch check and refusal recheck, and (c) `TableFree` Q3/Q4 GGUF (`intake-4201`, -22.9 pp TriviaQA drop) evaluated on both closed-book trivia and retrieval-grounded tasks, explicitly retaining the separate **graphene side-quest** footprint/ABI/thermal carryover (do not claim phone fit).

## Complete recommendation mapping

| Ledger row | Source or review | Retained recommendation | Terminal plan mapping |
|---|---|---|---|
| D01-A1 | intake-4172 | On the v14 rebase, take upstream d316259 child-scheduler compute-buffer sharing; gate it on identical greedy output plus unchanged acceptance for :8070 MTP and 27B DFlash2 on MI210, report the VRAM delta, and keep LLAMA_SHARE_COMPUTE_BUFFERS=0 as the kill switch where fork workspace/ubatch_auto paths replace the scheduler. | P1 / DF2-DRAFT-SHARED-COMPUTE-BUF-1 |
| D01-A2 | intake-4170 | Track the #34893 split series; once NUMA-bound devices and the CPU all-reduce land, run one 4-node NPS4 TP screen on Zen 5 against the current 96T interleave and 48T Nodes 2+3 recipes, with an explicit core mask (the PR ignores taskset) and repack-loss accounted for. | M1 |
| D01-A3 | intake-4169 | When the moe-cache stack is next rebased, bring in ggml_build_forward_order and the gate/up view ordering, then check that the HIP gate/up/SwiGLU fusion fires on the host-lookup path, with KLD measured against GPU-resident runs on Q38FN/DS41 hybrid arms. | P1 / MOE-CACHE-HOST-SWIGLU-KLD-FIX-1 |
| D01-A4 | intake-4173 | Audit fork callers of llama_memory_seq_add/seq_div (server context shift, KPF fork paths) under --kv-unified for seq_cp-shared cells; port the CoW split only if a live path is hit, after upstream merges the dst-dedup fix. | M1 |
| D01-A5 | intake-4168 | Record only: the fork lacks the #33868 fused conv-state kernel and already token-tiles n_t>32 in its HIP w32y prefill path; do not port the #33868 prologue fusion without a gfx90a A/B, given the RDNA3 pp regression report. | K1 |
| D01-A6 | intake-4171 | Record the union-of-picks waste principle; if the fork's QSA direct-sparse prefill ever groups queries per index list, sweep group sizes 1/2/4/8 at 32k and 64k on MI210 before choosing. | K1 |
| D01-A7 | intake-2792 | Keep PR 32741 off :8070: its HIP dispatcher sends q8_0 KV decode with gqa_ratio>=12 to the sparse tile kernel, which converts all of K/V to f16 using thresholds tuned on gfx908. Any port must route through tile_kernel or exclude DKQ 576, require DKQ>64 on the RDNA branches, and pass a gfx90a q8_0 decode depth sweep. | M1 |
| D01-A8 | intake-3982 | No new evidence; PR 34472 is still open and the fork still has no tiled-kernel.cpp. Keep the existing Zen 5 codegen screen box as scoped, and close it as DROP if GCC/Clang disassembly already shows memory-source broadcasts. | M1 |
| D02-A1 | intake-4174 | Prototype a last-work-group in-kernel merge (atomic piece counter) for the gfx90a split-KV FA decode/verify path, replacing the separate flash_attn_combine_results launch. Gate it with test-backend-ops parity and an A/A-floored served d8k/d32k A/B. Keep it only if it beats launch noise. | P4 / HIP-FA-SPLITKV-MERGE-AND-LAYOUT-1 |
| D02-A2 | intake-4174 | Record the measured GQA-sharing law (1-10% at 8K chunks, 1.37-3.14x at 16 tokens) as external confirmation of the fattn-gqa-verify design for short DFlash2/MTP verify chunks. No new work. | K1 |
| D02-A3 | intake-4175 | Note that plasm (intake-3816) moved to the ROCm org with unchanged numbers and no gfx90a target. Two caveats: INT8 MFMA has the same peak as fp16 MFMA on gfx90a, and a 272 MiB CPU drafter does not fit the 192 MiB of per-CCD L3 on the 48T :8074 NPS4 slice. | M1 |
| D02-A4 | intake-4176 | Keep the two-stage bit-plane Q8_0 LM head as the reopen candidate for the dropped LM-head screen probe. It differs by needing no proxy copy. Reopen only if a profile shows the Qwen4 head above ~15% of a verify step on MI210. | M1 |
| D02-A5 | intake-4176 | Track the compacted pooled-only indexer ring plus mmap cold-KV LRU slab as a pattern for any future >1M QSA context work on MI210. No current lane needs it. | M2 |
| D02-A6 | intake-4177 | Decline amda: no live gfx90a run, a self-reported regression on Qwen4-35B-A3B Q8_0, and xGMI collectives our PCIe-only MI210 pair cannot use. | decline: amda has no live gfx90a run, self-reported regression on Qwen4 35B Q8_0, and relies on xGMI collectives unavailable on PCIe MI210 |
| D02-A7 | intake-4178 | Record EXL3-KFC as format-compatible in principle with our gfx90a mixed-K/half-bit EXL3 dispatch. Do not schedule a Qwen4-35B EXL3 KLD replication, because low-bit work is limited to the current lanes, unless the operator re-scopes. | M1 |
| D03-A1 | intake-4179 | For the next bounded manual candidate evaluation, compare stock/current champion, final configuration, and final configuration with candidate kernels removed in fresh processes and rotated order. Include concurrency 1, the selected production load, and 64 as a held-out load; record quality failures and abstentions, with no autonomous-loop restart. | P5 / AKX-LACHESIS-LITMUS-AND-SENTRYWARD-1 |
| D03-A2 | intake-4180 | Extend the manual verification receipt contract with exact compiled-artifact identity, theorem/model revision, modified-versus-original status, numeric domain and occupancy/fairness assumptions. Reuse existing receipt and MegaVerify-HIP consumers; do not mark the closed hazard gate as a formal proof. | P5 / AKX-LACHESIS-LITMUS-AND-SENTRYWARD-1 |
| D03-A3 | intake-4181 | Add bounded gfx90a litmus fixtures for release/acquire publication and LDS-buffer reuse to the existing HIP contract corpus, with a weakened-order failure control and matched-delay control when empirically exercised. Freeze expected model outcomes before the held-out hardware window. | P5 / AKX-LACHESIS-LITMUS-AND-SENTRYWARD-1 |
| D03-A4 | intake-4182 | Retain the schedule-independent phase/completion analysis as a design lead; reconsider concrete adapter scope when a machine-anchorable primary source and complete sections/appendices are retained. Preserve strong-memory and real-arithmetic exclusions, and keep paper performance numbers out of activation criteria. | M3 |
| D03-A5 | intake-4183 | Prepare a gfx90a experimental design for llm.asm-style separate Q8_0 scale/quants cache planes plus single-split attention and wave-private selection, against current qsa-sparse rather than a dense FP16 baseline. Require write/read/copy/state-parity accounting and wave64/store-completion review before a bounded v14 smoke; no serving-format change in this dive. | P4 / HIP-FA-SPLITKV-MERGE-AND-LAYOUT-1 |
| D03-A6 | intake-4183 | Review llm.asm fused GDN epilogue and state-column layout against existing MI210 gdn-sublayer fusion; retain only a demonstrable layout or traffic delta. Preserve state rollback, verify/tree dispatch and byte/numeric parity; fusion already present is not a new speedup. | P4 / HIP-FA-SPLITKV-MERGE-AND-LAYOUT-1 |
| D03-A7 | intake-4183 | Keep CPU 4 KiB page-permutation adapters and bit-sliced truth-table classifiers as candidate mechanisms: quantify model-specific training, quantized-page validity, NUMA/TLB switching and classifier accuracy before promotion. CPU VPTERNLOGD and GPU Boolean decomposition have different costs; no current LLM throughput gain is established. | K1 |
| D03-A8 | intake-4183 | Preserve codec arithmetic, checksum-constrained candidate recovery and the texture experiment negative result as knowledge. No current decode operator or recovery incident establishes an immediate deployment consumer; the transferable fused-baseline and futility rules are covered by D03-A1. | K1 |
| D04-A1 | intake-4184 | Prepare an experimental Qwen4/DS41F router-union replay with unpruned target, core-only CoPrune and residency-aware CoPrune-Cost arms; log per-layer unique experts, actual DDR/HBM bytes, CPU expert execution, PCIe traffic and full-denominator task changes before any end-to-end claim. | P3 / SPEC-LUCKYSPEC-COPRUNE-REPLAY-1 |
| D04-A2 | intake-4184 | Prototype DriftGuard separately from pruning with protected-token and tool-span controls plus exact-verifier baseline; retain default-off approximate mode and require independent held-out correctness/JSON/code gates before activation. | P3 / SPEC-LUCKYSPEC-COPRUNE-REPLAY-1 |
| D04-A3 | intake-4185 | Propose a capped 5–15 G4-h Colab Qwen4 DSpruce correction-head pilot against current DFlash2: fixed backbone first, recurrent shortlist plus tail mass, then a small joint-fit arm only if useful; export/load/row parity and held-out throughput decide continuation. | P7 / COLAB-DSPRUCE-CORRECTION-HEAD-PILOT-1 |
| D04-A4 | intake-4186 | Compare existing AK-DTREE attention cost and masks with PDF-described prefix/suffix LSE decomposition using a fixed drafter and tree; author an experimental equivalent-attention microprobe after provenance repair, without treating PDF speedups as anchored evidence. | P2 / SPEC-RETREE-AND-OCYROE-PROBE-1 |
| D04-A5 | intake-4186 | Retain full-trajectory uniform anchors and fixed base-head auxiliary supervision as candidate distillation arms after a substantive HTML/repo anchor is obtained; no Ocyroe numerical result enters the committed Colab budget. | M2 |
| D04-A6 | intake-4187 | Prepare a default-off ReTree sibling-recovery arm in AK-DTREE with frozen configuration-keyed history, pre-update frequency snapshots, stop/syntax guards, an absolute probability floor and one recovery per round; compare exact, guidance-only, recovery-only and combined policies at equal nodes. | P2 / SPEC-RETREE-AND-OCYROE-PROBE-1 |
| D04-A7 | intake-4188 | Prepare a bounded released-Ouro LoopMax feasibility/quality screen on MI210 BF16 and Zen 5 using the same full-depth target AR, direct verification and shallow-gated extension; include incumbent small-model role baseline and preserve real proposal distributions/rollback before timing. | M4 |
| D04-A8 | intake-4189 | Adopt tier-matched output-length accounting and M=1 versus multirow fixed-reduction parity as experimental kernel evaluation patterns; estimate a gfx90a BF16/INT4 port rather than importing Ada FP8 instructions or assuming its throughput transfers. | M4 |
| D04-A9 | intake-4190 | Include full-depth and whole-loop-reduction controls in any looped-model screen before layer skipping; preserve per-task scores including SciQ/knowledge, perplexity and held-out generation quality, and measure latency instead of equating layer-run savings with speed. | M4 |
| D04-A10 | intake-4052 | Re-encounter only: preserve the existing zero-Colab local released-27B SoloSpec prototype and >=1.15x DFlash2 gate; do not duplicate its box or unblock custom Qwen4 training from a repository listing. | M1 |
| D04-A11 | intake-4053 | Re-encounter only: review the refreshed LiteTree stop/control/seed tests as parity fixtures for the existing prototype; preserve causal read-only GDN scratch and the correction that Model Optimizer PR 3712 is an evaluator, not the trainer. | P2 / DF2-SURVIVAL-CUTOFF-AND-REPLAY-1 |
| D05-A1 | intake-4191 | Record InferGen's joint-recoverability rule (prefix hit only at positions in the intersection of KV-truncatable and GDN-snapshot sets) as the reference statement of our existing hybrid prefix-cache contract and add it as an offline unit-test invariant if one is missing; no port of the compiler (PyTorch/vLLM, NVIDIA-only). | M2 |
| D05-A2 | intake-4193 | Queue a SpillKV dual-mode-awakening smoke (GDN LoRA r16 + decay unfreeze, <=400 steps, <=4 G4-h) strictly behind the PHOTON smoke and only on a Qwen4 hybrid base, after confirming github.com/Yingming-Mao/SpillKV ships the trainer; adds 0 h to the current committed ceiling. | M2 |
| D05-A3 | intake-4195 | Decline the 2-6 G4-h ilogs research item: storage of logs is not a bottleneck, there is no ROCm path, and its copy-drafting idea is already covered by suffix-v5; keep zstd for journals. | decline: log storage is not a bottleneck, ilogs has no ROCm path, and copy drafting is already covered by suffix v5; keep zstd and spend 0 Colab hours |
| D05-A4 | intake-4194 | Monitor Frames: when the orchestrator calls hosted APIs, log cache-write share and reset cause per call instead of hit rate; locally, treat byte-stable system/tool prefixes as a slot-reuse requirement. Cite no Frames numbers (stage1-unverified PDF). | M2 |
| D06-A1 | intake-4198 | On an experimental candidate, reuse local recurrent replay and compare chain verify against snapshots before any new ReplaySSM port. Keep tree verify on snapshot slots and require reject/cache/concurrent parity. | P2 / DF2-SURVIVAL-CUTOFF-AND-REPLAY-1 |
| D06-A2 | intake-4198 | Prototype a compact GPU DFlash2 draft-only vocabulary head with full target verification and explicit token-ID remapping, reusing the MTP subhead contract where compatible. Benchmark code and prose separately without MXFP8. | P2 / DF2-COMPACT-VOCAB-SUBHEAD-1 |
| D06-A3 | intake-4198 | Extend existing cost-aware stopping to Qwen4 DFlash2 using held-out survival calibration by depth and concurrency; include sunk draft cost and full-vocabulary target checks. Compare fixed depth, current stopping and fitted cutoff before considering activation. | P2 / DF2-SURVIVAL-CUTOFF-AND-REPLAY-1 |
| D06-A4 | intake-4197 | Prepare an attention-delta GGUF candidate against the exact local Qwen4 revision, separate from expert quant changes, and evaluate task correctness plus total reasoning tokens and drafter acceptance before any promotion. | P9 / MODEL-QWEN4-VARIANT-SCREEN-PREP-1 |
| D06-A5 | intake-4199 | Prepare an offline compression-evidence comparison: obtain codebook/codec specification and paired reference logits for the exact DS41F-1214 target before a CPU AVX-512 or gfx90a decoder prototype. Record host Engram bytes, true device capacity and KLD; do not equate signatures or benchmark subsets with fidelity. | P6 / DS41F-1214-GAP-96T-DSPARK-PREP-1 |
| D06-A6 | intake-4200 | Prepare a scale-1.0 adapter compatibility screen on the local target with conversion/load parity, capability/JSON/tool controls, and base-versus-adapter DFlash2 interactive/MTP batch acceptance and latency. Higher scales remain unselected absent capability evidence. | P9 / MODEL-QWEN4-VARIANT-SCREEN-PREP-1 |
| D06-A7 | intake-4201 | Prepare TableFree Q3/Q4 comparison against current Q4_K_M with closed-book trivia, retrieval/tool-grounded tasks, vision, and MTP/DFlash2 checks. Retain the graphene side-quest as a separate footprint/ABI/thermal feasibility study, without claiming phone fit. | P9 / MODEL-QWEN4-VARIANT-SCREEN-PREP-1 |
| D06-A8 | intake-4202 | Prepare a bounded Factorio pilot with a frozen world manifest, deterministic no-change/failure controls and isolated verifier, preserving local 60-task T4 scores separately. Borrow missing-as-failure and unseen replay patterns; propose a separate T5 lane rather than replacing T4. | P8 / EVAL-FACTORIO-T5-VERIFIER-PILOT-1 |
| D06-A9 | intake-4230 | Prepare local DS41F-1214 48T-versus-96T and plain-versus-compatible-DSpark comparison inputs, including DIMM A-F telemetry and parallel-slot latency/aggregate controls. Reuse older 1017 receipts only as feasibility evidence, never as current 1214 performance. | P6 / DS41F-1214-GAP-96T-DSPARK-PREP-1 |
| D06-A10 | intake-4230 | Keep EXO performance numbers quarantined until the original post/screenshot and exact quant, prompts, token counts, concurrency accounting, link telemetry and raw outputs are captured; this evidence trigger does not block the independent local gap work. | M2 |
| D07-A1 | intake-4203 | GateLog-style single-row-per-turn session log has no consumer on the single-host stack; record knowledge only and reopen if a multi-host or serverless orchestrator is planned. | K1 |
| D07-A2 | intake-4203 | Code Mode call cap and middle truncation already exist in codemode_guards.py behind a default-off flag; keep it off until a measured improvement on the CODEMODE A/B, and do not adopt Nanocode's JS-cell swarm layer. | M3 |
| D07-A3 | intake-4204 | Do not cite Nanocode TB 4.1 pass rates as harness rankings: gaps are inside the CI, baselines ran on different infrastructure and Pi is stitched. Reuse the pattern of reporting first-attempt versus stitched rates and keeping errors in the denominator. | P8 / HARNESS-DIAG-RAS-AND-NANOCODE-CI-1 |
| D07-A4 | intake-4205 | Prototype ICSL-style offer/pick/reward counters on SkillBank, which has a deprecated flag and effectiveness score but no offered/picked pruning rule; thresholds 5/10% and 3/0.3 are a starting point, validated offline only. | P8 / SKILLBANK-ICSL-PRUNE-COUNTERS-1 |
| D07-A5 | intake-4206 | Use the repo's SkillStats pruning only as a reference; its no-harm pruning claim has no ablation backing, so require an A/B on the live skill-efficacy test before any eviction. | M3 |
| D07-A6 | intake-4207 | Fold the routing/adherence/scope conditions into the zero-GPU HARNESS-FAILURE-CODE-TAGGER-1 pass and the skill-trigger regression brief, computed from saved traces; the tagger test file does not exist yet. | P8 / HARNESS-DIAG-RAS-AND-NANOCODE-CI-1 |
| D07-A7 | intake-4229 | Treat the don't-overthink and Verify Before Write prompts as prompt_cue arms under the three-budget rule on the live Qwen4-35B-A3B, not as a result; six tasks from one author is not evidence. | P9 / PROMPT-VERIFY-BEFORE-WRITE-AB-1 |
| D08-A1 | intake-4209 | On a permitted small quantized-base adapter workload, inspect whether any trained or exported tensor undergoes low-precision rounding. If so, compare seeded stochastic versus nearest sync or export with matched held-out metrics, memory and resume; retain frozen-base control. | P7 / COLAB-GRAD-ACCUM-TOKEN-NORM-AUDIT-1 |
| D08-A2 | intake-4210 | Record source and target shape, dtype, strides and dispatch for experimental kernels; run target-shape correctness and matched A/B before transfer. CPU emulation requires MI210 calibration and coverage reporting. | P4 / HIP-FA-SPLITKV-MERGE-AND-LAYOUT-1 |
| D08-A3 | intake-4208 | Keep task rewrite and independent verifier as an offline design candidate; do not launch Qwen4 own-harness RL while the pilot remains NO_GO. | M2 |
| D08-A4 | intake-4212 | Track BCA-trained model availability and reverse-order retrieval evaluation; require compatible weights, cache accounting and causal parity before an experimental port. | M2 |
| D09-A1 | intake-4214 | Record only per Note 23: no Nemotron test planned. | K1 |
| D09-A2 | intake-4215 | Record only per Note 23; confidence-gated escalation already covered by in-house routing. | K1 |
| D09-A3 | intake-4216 | Record only: ROCm unsupported, no action. | decline: operator decision skips Nemotron 3.5 Decision 8B testing and ROCm is unsupported in SGLang cookbook |
| D09-A4 | intake-4217 | 3D program synthesis outside stack scope. | decline: 3D CAD program synthesis from photos is outside the local serving and coding stack scope |
| D09-A5 | intake-4218 | No action; execution-grounded RL idea already known. | decline: 3D photo to Python synthesis paper is outside stack scope and execution grounded RL is already tracked |
| D09-A6 | intake-4219 | No action. | decline: companion 3D synthesis repository is outside stack scope |
| D09-A7 | intake-4220 | Video-diffusion sparse attention; MONITOR only if template-reconstruction of dropped blocks resurfaces for text sparse attention. | M4 |
| D10-A1 | intake-4221 | Track as a firmware reverse-engineering case study; the ISA and exploit are Transmeta-specific. | K1 |
| D10-A2 | intake-4222 | Reuse phase-separated profiling questions with ROCm; RTX timings cannot be transferred to MI210. | K1 |
| D10-A3 | intake-4223 | Monitor for a browser media use case; WebGPU does not establish HIP or AVX-512 performance. | M4 |
| D10-A4 | intake-4224 | Monitor peer transfers and measure HIP peer accessibility and topology before considering an MI210 port. | M4 |
| D10-A5 | intake-4225 | Obtain the paper before evaluating its synchronization mechanism and suitability for PCIe-connected MI210 GPUs. | M4 |
| D10-A6 | intake-4226 | If developing a gfx90a metric, validate MFMA counters and frequency normalization, and expose missing-sample denominators. | K1 |
| D10-A7 | intake-4227 | Record as a model-editing reference; retain behavioral safety and benign-quality evaluations before model intervention. | K1 |
| D10-A8 | intake-4228 | Monitor explicit source-expansion and model-locality disclosure patterns; existing hybrid retrieval does not prove graph or temporal parity. | M4 |
| D10-A9 | intake-1977 | Monitor factorized low-bit research; revisit with model-specific training budget, compatible runtime and matched quality/latency controls. | M4 |
| D10-A10 | intake-2022 | Monitor factorized low-bit research; revisit with model-specific training budget, compatible runtime and matched quality/latency controls. | M4 |
| D11-A1 | intake-4233 | Audit SFT and distillation recipes for global-token loss normalization across gradient accumulation. Start with memento_sft.py:811, which divides a per-micro-batch HF mean loss. Confirm the denominator is the global supervised-token count, or log per-micro-batch token counts and show they are equal. | P7 / COLAB-GRAD-ACCUM-TOKEN-NORM-AUDIT-1 |
| D11-A2 | intake-4231 | Record the looped-sublayer attribution explainer as background. Inkling 2 Mini is retired, so no interpretability work is planned. | K1 |
| D11-A3 | intake-4232 | Record the gradient-accumulation memory explainer as background. It repeats the standard activation-release model. | K1 |
| D11-A4 | intake-4234 | Record the JEPA explainer as background. It adds nothing beyond the Dec 12 StepJEPA and TransLatent decline. | K1 |
| W1A-A1 | intake-4235 | Monitor the follow-up per-device thread-control PR; only then screen virtual CPU devices as a NUMA node-local tensor split on EPYC NPS4. Current PR gives no NUMA pinning and no speed data. | M1 |
| W1A-A2 | intake-4236 | Do not port anything for gfx90a from this PR: RDNA WMMA tables and the unverified atomic merge are not applicable. If a split-KV merge is wanted, read the ROCm vllm csrc/rocm RDNA attention source directly first. | decline: vllm pull 67445 contains RDNA WMMA tables and omits the atomic merge; read ROCm csrc attention source directly instead |
| W1B-A1 | intake-4237 | Inspect the PTX event and witness architecture against gfx90a completion and issue-spacing fixtures; design an advisory AMD adapter with explicit unsupported outcomes. | P5 / AKX-LACHESIS-LITMUS-AND-SENTRYWARD-1 |
| W1B-A2 | intake-4238 | Monitor the public release; only consider the capped Colab pilot after trainer, selector, weights, data and reproducible commands are public and inspected. | M2 |
| W1B-A3 | intake-4239 | Evaluate recovery offline against exact AK-DTREE output and sampled distributions, including stop tokens and GDN rollback; do not assume target equivalence. | P2 / SPEC-RETREE-AND-OCYROE-PROBE-1 |

## Stage-3 filing payload

```json
{
  "format_version": 2,
  "entry_updates": [
    {
      "id": "intake-194",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "2026-12-17 re-encounter (buun-llama-cpp): wave64 keeps CPU execution + GPU expert cache; standalone HIP EXL3 remains wave32 RDNA4 only (M1)."
      ]
    },
    {
      "id": "intake-1977",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "2026-12-17 re-encounter (LittleBit 2506.13771v5): factorized sub-1-bit background; monitor only (M4)."
      ]
    },
    {
      "id": "intake-2022",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "2026-12-17 re-encounter (LittleBit-2 2603.00042v2): factorized sub-1-bit background; monitor only (M4)."
      ]
    },
    {
      "id": "intake-2789",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "2026-12-17 re-encounter (nanocodexyz/nanocode): Nanocode 1.0 launch; Code Mode guards already exist in codemode_guards.py (M3)."
      ]
    },
    {
      "id": "intake-2792",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "2026-12-17 re-encounter (llama.cpp#32741): keep off :8070 (q8_0 KV decode gqa_ratio>=12 routes to sparse tile kernel; DKQ=576 guard bypass & head-64 heuristic defect) (M1)."
      ]
    },
    {
      "id": "intake-3584",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "2026-12-17 re-encounter (basalt v0.8.0): Blackwell-only DS41F comparator; monitor only (M4)."
      ]
    },
    {
      "id": "intake-3599",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "2026-12-17 re-encounter (harness-leaderboard): P8 / HARNESS-DIAG-RAS-AND-NANOCODE-CI-1 folds command-timeout, context-overflow, and re-read-before-done audit checks."
      ]
    },
    {
      "id": "intake-3982",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/cpu-decode-roofline-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "2026-12-17 re-encounter (llama.cpp#34472): still open, no tiled-kernel.cpp in fork, no Linux GCC gain reported (M1)."
      ]
    },
    {
      "id": "intake-4052",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "2026-12-17 re-encounter (Qwen3.8-27B-SoloSpec): unchanged; preserve existing zero-Colab local prototype and >=1.15x DFlash2 gate (M1)."
      ]
    },
    {
      "id": "intake-4053",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "2026-12-17 re-encounter (NVlabs/SoloSpec): P2 / DF2-SURVIVAL-CUTOFF-AND-REPLAY-1 reviews refreshed LiteTree stop/control/seed parity fixtures."
      ]
    },
    {
      "id": "intake-4063",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "2026-12-17 re-encounter (Semantic Gravity Fields 2612.17084v1): unchanged v1; remains stage1-unverified monitor (M2)."
      ]
    },
    {
      "id": "intake-4072",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "2026-12-17 re-encounter (traj-analyser): already covered Dec 15; telemetry audit pairs with P8 / HARNESS-DIAG-RAS-AND-NANOCODE-CI-1 (M3)."
      ]
    },
    {
      "id": "intake-4168",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1: llama.cpp#34386 overturned \u2014 fork already token-tiles n_t>32 in HIP w32y prefill and lacks #33868 fused conv-state kernel."
      ]
    },
    {
      "id": "intake-4169",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / MOE-CACHE-HOST-SWIGLU-KLD-FIX-1 stages #34973 ggml_build_forward_order & gate/up view ordering for next moe-cache rebase."
      ]
    },
    {
      "id": "intake-4170",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/numa-placement-and-contention.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1 tracks #32461 NUMA CPU TP via split series #34893 (intake-4235)."
      ]
    },
    {
      "id": "intake-4171",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1 retains #34959 QSA union-of-picks row-list grouping principle (2 vs 8 tokens)."
      ]
    },
    {
      "id": "intake-4172",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / DF2-DRAFT-SHARED-COMPUTE-BUF-1 adopts merged #34202 (d316259) child-scheduler compute-buffer sharing on v14 rebase."
      ]
    },
    {
      "id": "intake-4173",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1 monitors #34910 KV-cache CoW split in seq_add/seq_div for future --kv-unified callers."
      ]
    },
    {
      "id": "intake-4174",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / HIP-FA-SPLITKV-MERGE-AND-LAYOUT-1 scopes clean-room gfx90a in-kernel split-KV merge after inspecting ROCm vllm csrc directly; K1 records GQA-sharing law."
      ]
    },
    {
      "id": "intake-4175",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1 records ROCm/plasm org move (from intake-3816) with unchanged numbers and no gfx90a target."
      ]
    },
    {
      "id": "intake-4176",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md",
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1 retains two-stage bit-plane Q8_0 LM head as reopen candidate; M2 tracks compacted pooled QSA indexer ring + mmap cold-KV slab for >1M context."
      ]
    },
    {
      "id": "intake-4177",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Declined: cleett/amda has no live gfx90a run, self-reported regression on Qwen4-35B-A3B Q8_0, and xGMI collectives unavailable on PCIe MI210."
      ]
    },
    {
      "id": "intake-4178",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1 records EXL3-KFC 3.25bpw as format-compatible in principle with mixed-K/half-bit EXL3 dispatch; wave64 standalone HIP EXL3 absent."
      ]
    },
    {
      "id": "intake-4179",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / AKX-LACHESIS-LITMUS-AND-SENTRYWARD-1 adopts Hyperloom 3-arm stock/final/final-minus-kernel ablation policy while keeping AutoKernel loop held."
      ]
    },
    {
      "id": "intake-4180",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / AKX-LACHESIS-LITMUS-AND-SENTRYWARD-1 lifts Lachesis compiled-artifact identity, revision, and numeric-domain fields into AKX receipts."
      ]
    },
    {
      "id": "intake-4181",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / AKX-LACHESIS-LITMUS-AND-SENTRYWARD-1 adds bounded gfx90a release/acquire & LDS-reuse litmus fixtures with weakened-order failure controls."
      ]
    },
    {
      "id": "intake-4182",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 holds SentryWard paper (stage1-unverified PDF-only; zero unverified numbers cited); companion repo intake-4237 drives P5 adapter design."
      ]
    },
    {
      "id": "intake-4183",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / HIP-FA-SPLITKV-MERGE-AND-LAYOUT-1 reviews llm.asm Q8_0 SoA QSA KV planes & fused GDN epilogue; K1 keeps weird-silicon codec/page-swap notes."
      ]
    },
    {
      "id": "intake-4184",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 / SPEC-LUCKYSPEC-COPRUNE-REPLAY-1 runs offline Qwen4/DS41F CoPrune router-union replay with DriftGuard isolated and default-off."
      ]
    },
    {
      "id": "intake-4185",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P7 / COLAB-DSPRUCE-CORRECTION-HEAD-PILOT-1 proposes capped 5-15 G4-h Colab Qwen4 DSpruce pilot pending operator approval (9-19 -> 14-34 G4-h)."
      ]
    },
    {
      "id": "intake-4186",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / SPEC-RETREE-AND-OCYROE-PROBE-1 evaluates Ocyroe prefix/suffix LSE masks in microprobe (verified provenance only; M2 holds distillation arms)."
      ]
    },
    {
      "id": "intake-4187",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / SPEC-RETREE-AND-OCYROE-PROBE-1 evaluates ReTree default-off sibling-branch recovery offline against exact AK-DTREE output."
      ]
    },
    {
      "id": "intake-4188",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M4 tracks LoopMax for looped transformers (Qwen4 is not looped; Inkling 2 Mini is retired)."
      ]
    },
    {
      "id": "intake-4189",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M4 records Ouro-2.6B-LoopMax-Fast Ada FP8 kernel and tier-matched output-length accounting cues."
      ]
    },
    {
      "id": "intake-4190",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M4 retains looped-pruning whole-loop-reduction control rule for any future looped-model screen."
      ]
    },
    {
      "id": "intake-4191",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 records InferGen joint-recoverability rule (KV-truncatable intersect GDN-snapshot) for hybrid prefix cache; no PyTorch/NVIDIA compiler port."
      ]
    },
    {
      "id": "intake-4192",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 pairs InferGen author blog with intake-4191 joint-recoverability rule."
      ]
    },
    {
      "id": "intake-4193",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 holds SpillKV dual-mode-awakening smoke (<=4 G4-h, 0 h added to committed ceiling) because Wave-1 intake-4238 confirmed trainer/weights not yet public."
      ]
    },
    {
      "id": "intake-4194",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/context-and-token-economy.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 monitors Frames (stage1-unverified PDF-only; zero unverified numbers cited) \u2014 log cache-write share & reset cause on hosted API calls."
      ]
    },
    {
      "id": "intake-4195",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Declined: Voyage AI ilogs 2-6 G4-h Colab candidate declined (log storage not a bottleneck, no ROCm path, copy-drafting covered by suffix-v5; keep zstd)."
      ]
    },
    {
      "id": "intake-4196",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Declined alongside intake-4195 (voyage-ai/ilogs repo; 0 Colab G4-h)."
      ]
    },
    {
      "id": "intake-4197",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P9 / MODEL-QWEN4-VARIANT-SCREEN-PREP-1 scopes offline parity checklist for Lean v3 attention-delta isolated from NVFP4 expert quant."
      ]
    },
    {
      "id": "intake-4198",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / DF2-COMPACT-VOCAB-SUBHEAD-1 & DF2-SURVIVAL-CUTOFF-AND-REPLAY-1 extract DGX Spark compact draft vocab head, survival cutoff, and local rs_replay audit."
      ]
    },
    {
      "id": "intake-4199",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 / DS41F-1214-GAP-96T-DSPARK-PREP-1 builds offline MaxCrush codec/KLD evidence packet (closed invram-run, 91.47-94.02 GiB VRAM + 24.32 GiB host Engram RAM)."
      ]
    },
    {
      "id": "intake-4200",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P9 / MODEL-QWEN4-VARIANT-SCREEN-PREP-1 scopes scale-1.0 HyperAlignment LoRA compatibility & interactive-DFlash2/batch-MTP checklist."
      ]
    },
    {
      "id": "intake-4201",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P9 / MODEL-QWEN4-VARIANT-SCREEN-PREP-1 scopes TableFree Q3/Q4 GGUF screen (-22.9 pp TriviaQA) & retains separate graphene side-quest carryover."
      ]
    },
    {
      "id": "intake-4202",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P8 / EVAL-FACTORIO-T5-VERIFIER-PILOT-1 scopes separate T5 two-world verifier/adapter spec leaving local 60-task T4 baseline (44/60) intact."
      ]
    },
    {
      "id": "intake-4203",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1 records GateLog; M3 notes Code Mode call cap & middle truncation already exist in codemode_guards.py behind a default-off flag."
      ]
    },
    {
      "id": "intake-4204",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P8 / HARNESS-DIAG-RAS-AND-NANOCODE-CI-1 reuses raw-attempt CI/denominator reporting (do not cite TB 4.1 pass rates as harness rankings)."
      ]
    },
    {
      "id": "intake-4205",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/routing-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P8 / SKILLBANK-ICSL-PRUNE-COUNTERS-1 adds ICSL offered/picked/reward counters to SkillBank gated on offline A/B replay."
      ]
    },
    {
      "id": "intake-4206",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 retains icsl-skill-distill SkillStats as reference for P8 / SKILLBANK-ICSL-PRUNE-COUNTERS-1 (no-harm claim unablated)."
      ]
    },
    {
      "id": "intake-4207",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P8 / HARNESS-DIAG-RAS-AND-NANOCODE-CI-1 folds routing/adherence/scope conditions into HARNESS-FAILURE-CODE-TAGGER-1 & skill-trigger regression."
      ]
    },
    {
      "id": "intake-4208",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 holds ArtRL task rewrite + verifier behind Qwen4 own-harness RL NO_GO (-8.00 pp); 35B-A3B RL also exceeds one Colab GPU."
      ]
    },
    {
      "id": "intake-4209",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P7 / COLAB-GRAD-ACCUM-TOKEN-NORM-AUDIT-1 inspects Colab quantized-base adapter paths for stochastic-rounding vs RTN parity at 0 G4-h."
      ]
    },
    {
      "id": "intake-4210",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / HIP-FA-SPLITKV-MERGE-AND-LAYOUT-1 enforces Transfer law shape/dtype/stride metadata and target-shape matched A/B."
      ]
    },
    {
      "id": "intake-4211",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1 pairs ResearchBoost-Agent transfer-law branch with intake-4210."
      ]
    },
    {
      "id": "intake-4212",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 tracks BCA-trained model availability & reverse-order retrieval evaluation (requires pretraining)."
      ]
    },
    {
      "id": "intake-4213",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 pairs BCA Part-1 blog with intake-4212."
      ]
    },
    {
      "id": "intake-4214",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1 record only per Note 23 operator decision: skip testing Nemotron 3.5 Decision 8B (zero test plan)."
      ]
    },
    {
      "id": "intake-4215",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1 record only per Note 23 operator decision: zero Nemotron test plan."
      ]
    },
    {
      "id": "intake-4216",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Declined / record only per Note 23: SGLang Nemotron 3.5 Decision cookbook unsupported on ROCm."
      ]
    },
    {
      "id": "intake-4217",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Declined: Code Any Shape 4B 3D program synthesis is outside stack scope."
      ]
    },
    {
      "id": "intake-4218",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Declined: Code Any Shape paper outside stack scope."
      ]
    },
    {
      "id": "intake-4219",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Declined: Code Any Shape repo outside stack scope."
      ]
    },
    {
      "id": "intake-4220",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/speech-and-multimodal.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M4 monitors Frame Attention video-diffusion sparse attention only if template reconstruction resurfaces for text."
      ]
    },
    {
      "id": "intake-4221",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1: brainfuck-inside Transmeta firmware novelty case study; no inference value."
      ]
    },
    {
      "id": "intake-4222",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1: yuro-py/gpu-profiling student Nsight walkthrough; phase-separated profiling method only."
      ]
    },
    {
      "id": "intake-4223",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/speech-and-multimodal.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M4: diffusers.js browser WebGPU media generation; monitor only for browser use case."
      ]
    },
    {
      "id": "intake-4224",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M4: VRAMShare Intel dual-NVIDIA doc; monitor HIP peer topology separately."
      ]
    },
    {
      "id": "intake-4225",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M4: Barrier-free GPU collectives (SC'26) \u2014 no xGMI on MI210; obtain full paper before evaluating."
      ]
    },
    {
      "id": "intake-4226",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1: NVIDIA Tensor-FLOP utilization blog; MFMA counter validation notes only."
      ]
    },
    {
      "id": "intake-4227",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1: obliterate-model refusal ablation reference; out of scope for serving."
      ]
    },
    {
      "id": "intake-4228",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M4: Kwipu local Obsidian Q&A; monitor source-expansion/locality disclosure only."
      ]
    },
    {
      "id": "intake-4229",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/context-and-token-economy.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P9 / PROMPT-VERIFY-BEFORE-WRITE-AB-1 tests Verify Before Write vs concise prompt_cue under three-budget rule (unverified inline claims not relied upon)."
      ]
    },
    {
      "id": "intake-4230",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 / DS41F-1214-GAP-96T-DSPARK-PREP-1 prepares local 1214 48T-vs-96T & DSpark gap work; M2 keeps all EXO inline claims strictly quarantined."
      ]
    },
    {
      "id": "intake-4231",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1: looped-sublayer decomposition explainer (stage1-unverified); Inkling 2 Mini is retired."
      ]
    },
    {
      "id": "intake-4232",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1: gradient-accumulation activation-memory explainer (stage1-unverified)."
      ]
    },
    {
      "id": "intake-4233",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P7 / COLAB-GRAD-ACCUM-TOKEN-NORM-AUDIT-1 audits memento_sft.py:811 and SFT/distillation global supervised-token normalization (stage1-unverified explainer triggered real local check)."
      ]
    },
    {
      "id": "intake-4234",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1: JEPA explainer (stage1-unverified); adds nothing beyond Dec 12/16 JEPA coverage."
      ]
    },
    {
      "id": "intake-4235",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/numa-placement-and-contention.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1 tracks llama.cpp#34893 virtual CPU devices (GGML_CPU_DEVICES); wait for follow-up per-device thread-control PR before NPS4 TP screen."
      ]
    },
    {
      "id": "intake-4236",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Declined: vllm#67445 contains RDNA WMMA tables and omits atomic split-KV merge; read ROCm csrc/rocm directly instead."
      ]
    },
    {
      "id": "intake-4237",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / AKX-LACHESIS-LITMUS-AND-SENTRYWARD-1 inspects gpu-verifier/sentryward PTX event/witness architecture to design an advisory AMD adapter."
      ]
    },
    {
      "id": "intake-4238",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 records Yingming-Mao/SpillKV: trainer/selector/weights/data not yet public; 0 G4-h added to committed Colab ceiling."
      ]
    },
    {
      "id": "intake-4239",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / SPEC-RETREE-AND-OCYROE-PROBE-1 evaluates Adamlong3/ReTree sibling-branch recovery offline against exact AK-DTREE output."
      ]
    }
  ],
  "opportunity_reviews": {
    "P1": {
      "project_objective": "Stage two verified llama.cpp v14 rebase PRs: shared draft/target compute buffers (#34202) and MoE-cache host-lookup gate/up/SwiGLU KLD fix (#34973).",
      "implementation_ref": "llama.cpp@b50185a54 child-scheduler & moe-cache backend",
      "gap": "Fork lacks merged d316259 shared compute buffers and PR #34973 gate/up view ordering that restores host-lookup vs GPU-resident KLD parity (0.014746 -> 0.000000).",
      "operational_change": "Stage DF2-DRAFT-SHARED-COMPUTE-BUF-1 and MOE-CACHE-HOST-SWIGLU-KLD-FIX-1 for experimental v14 rebase.",
      "benefit_direction": "Lower speculative VRAM footprint and restored MoE-cache host-lookup KLD parity.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Experimental v14 rebase; greedy/acceptance parity and KLD <= 1e-4 required.",
      "closure_basis": "PR #34386 overturned (fork already tiles n_t>32 in w32y); #32741/#34472/#32461/#34893/#34910 monitored under M1."
    },
    "P2": {
      "project_objective": "Extract hardware-independent Qwen4 DFlash2 speculative decoding uplifts from DGX Spark Lean v3, ReTree, Ocyroe, and refreshed SoloSpec LiteTree fixtures.",
      "implementation_ref": "llama.cpp src/models/dflash.cpp:1450-1461, src/llama-mtp-vocab.cpp:130-143, common/speculative.cpp:1738, src/llama-memory-recurrent.cpp:422/1248/1259, src/models/qwen4exp.cpp:1859",
      "gap": "No device-resident compact DFlash2 vocab head, no fitted Qwen4 DFlash2 survival cutoff, un-audited chain rs_replay vs snapshots, and no offline ReTree/Ocyroe comparison vs AK-DTREE.",
      "operational_change": "File DF2-COMPACT-VOCAB-SUBHEAD-1, DF2-SURVIVAL-CUTOFF-AND-REPLAY-1, and SPEC-RETREE-AND-OCYROE-PROBE-1.",
      "benefit_direction": "Lower draft-head/verify cost on MI210 and Zen 5 without requiring NVFP4/MXFP8.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Keep tree verify strictly on snapshot slots; verify ReTree offline without assuming target equivalence.",
      "closure_basis": "Captures the real transferable levers behind DGX Spark Lean v3 while respecting gfx90a quantization constraints."
    },
    "P3": {
      "project_objective": "Screen LuckySpec training-free MoE expert pruning (CoPrune / CoPrune-Cost) offline on Qwen4/DS41F router unions while isolating DriftGuard.",
      "implementation_ref": "handoffs/active/speculative-decoding.md, Qwen4/DS41F router-union replay",
      "gap": "Unknown whether pruning draft-verify router unions saves real DDR/HBM/PCIe bytes without hurting full-denominator accuracy.",
      "operational_change": "File SPEC-LUCKYSPEC-COPRUNE-REPLAY-1 (offline, zero GPU contention) keeping DriftGuard isolated and default-off.",
      "benefit_direction": "Quantifies MoE speculative verify traffic reduction before any kernel change.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Zero-GPU offline replay logging full-denominator task changes and byte counts.",
      "closure_basis": "Directly answers Note 33 cleanly before committing S1/S2 kernel work."
    },
    "P4": {
      "project_objective": "Evaluate clean-room gfx90a in-kernel split-KV merge, llm.asm Q8_0 SoA QSA KV & fused GDN layout deltas, and Transfer-law shape-metadata discipline.",
      "implementation_ref": "llama.cpp gfx90a flash-attention & gdn-sublayer kernels, handoffs/active/kernel-champion-and-promotion.md",
      "gap": "Separate flash_attn_combine_results launch overhead, un-audited Q8_0 SoA plane separation vs current QSA, and need for explicit shape/dtype/stride transfer logs.",
      "operational_change": "File HIP-FA-SPLITKV-MERGE-AND-LAYOUT-1 (reading ROCm vllm csrc/rocm directly; vllm#67445 declined).",
      "benefit_direction": "Potential MI210 long-context decode/verify launch & memory reduction with Transfer-law rigor.",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "Stage for next S1 MI210 experimental window; target-shape matched A/B required.",
      "closure_basis": "Wave-1 expansion w1a avoided wasted port of RDNA-WMMA-only vllm#67445."
    },
    "P5": {
      "project_objective": "Harden AKX manual verification receipts, gfx90a release/acquire & LDS litmus fixtures, and design an advisory SentryWard AMD event adapter.",
      "implementation_ref": "handoffs/active/autokernel-akx-program.md (building on AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1 [x])",
      "gap": "Missing Hyperloom 3-arm kernel ablation, Lachesis artifact/theorem metadata, weakened-order release/acquire LDS litmus controls, and SentryWard phase-completion adapter spec.",
      "operational_change": "File AKX-LACHESIS-LITMUS-AND-SENTRYWARD-1 while keeping the retired AutoKernel autonomous loop HARD-HELD.",
      "benefit_direction": "Stronger offline proof & receipt hygiene for future MI210 kernels at zero GPU cost.",
      "owner": "handoffs/active/autokernel-akx-program.md",
      "execution_conditions": "Non-inference offline Python/pytest work.",
      "closure_basis": "Unifies Hyperloom, Lachesis, and Wave-1 SentryWard repo into one cohesive non-inference upgrade."
    },
    "P6": {
      "project_objective": "Execute concrete local DS41F-1214 (:8074) 48T-vs-96T & DSpark gap prep (with DIMM A-F 80 C guard) and compile an offline MaxCrush codec/KLD evidence packet.",
      "implementation_ref": "handoffs/active/deepseek-v41-flash-evaluation.md, live :8074 PID 1774741 (AD-MXFP4+LoRA, speculative=none)",
      "gap": "Live :8074 runs 48T nonspeculative np2; brief's older 1017 receipts & mixed overlap/wall aggregates are not current 1214 measurements; MaxCrush lacks codec spec & paired KLD.",
      "operational_change": "File DS41F-1214-GAP-96T-DSPARK-PREP-1 (non-inference prep; EXO inline claims remain strictly quarantined).",
      "benefit_direction": "Directly answers Daniele Q2 & Q4 with clean, uncontaminated 1214 measurement prep.",
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "execution_conditions": "Non-inference prep; enforce 80 C DIMM A-F thermal stop before any live 96T run.",
      "closure_basis": "Avoids touching live Wave 30 serving while prepping exact 1214 gap execution."
    },
    "P7": {
      "project_objective": "Fix global supervised-token gradient-accumulation normalization (memento_sft.py:811), inspect stochastic-rounding sites (0 G4-h), and propose the capped 5-15 G4-h DSpruce Colab pilot.",
      "implementation_ref": "epyc-inference-research/scripts/benchmark/memento_sft.py:811, scripts/colab_prep/, handoffs/active/colab-training-program.md",
      "gap": "memento_sft.py:811 divides per-micro-batch HF mean loss (overweighting shorter micro-batches); no DSpruce shortlist correction-head pilot packaged.",
      "operational_change": "File COLAB-GRAD-ACCUM-TOKEN-NORM-AUDIT-1 (0 G4-h) and COLAB-DSPRUCE-CORRECTION-HEAD-PILOT-1 (5-15 G4-h pending explicit operator approval -> 14-34 G4-h committed).",
      "benefit_direction": "Eliminates real training-loss weighting bug and evaluates DSpruce acceptance uplift under explicit Colab budget.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "DSpruce requires explicit operator approval; ilogs declined (0 G4-h); SpillKV monitored (0 G4-h, no public trainer); Qwen4 RL stays blocked.",
      "closure_basis": "Complete INF-89 accounting for Notes 60-63 with Wave-1 SpillKV verification."
    },
    "P8": {
      "project_objective": "Add ICSL offered/picked/reward counters to SkillBank, fold RAS diagnostics & CI-denominator/timeout checks into harness tagging, and spec a separate T5 FactorioBench verifier pilot.",
      "implementation_ref": "epyc-orchestrator SkillBank, src/autopilot_core/tier_specs.py:679-690, HARNESS-FAILURE-CODE-TAGGER-1",
      "gap": "SkillBank lacks offered/picked eviction telemetry; tagger lacks RAS conditions; local T5 registration & 60-task T4 manifest provenance need documentation before any Factorio pilot.",
      "operational_change": "File SKILLBANK-ICSL-PRUNE-COUNTERS-1, HARNESS-DIAG-RAS-AND-NANOCODE-CI-1, and EVAL-FACTORIO-T5-VERIFIER-PILOT-1.",
      "benefit_direction": "Higher harness/skill signal-to-noise and clean T5 verifier isolation without disturbing live T4 (44/60).",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "All three are zero-GPU non-inference offline tasks.",
      "closure_basis": "Captures highest-ROI non-inference harness & eval findings while overturning Nanocode TB 4.1 ranking claims."
    },
    "P9": {
      "project_objective": "Screen Verify Before Write prompt_cue under the three-budget rule and prepare an offline parity checklist for optional Qwen4 variants (Lean, HyperAlignment, TableFree + graphene carryover).",
      "implementation_ref": "handoffs/active/context-and-token-economy.md, handoffs/active/model-evaluation-queue.md",
      "gap": "Unmeasured prompt_cue tradeoff on live :8070/:8074 thinking budgets; optional Qwen4 variant weights need metadata/KLD/grounding/graphene screening before any swap.",
      "operational_change": "File PROMPT-VERIFY-BEFORE-WRITE-AB-1 and MODEL-QWEN4-VARIANT-SCREEN-PREP-1.",
      "benefit_direction": "Directly targets thinking-token latency on :8070/:8074 and cleanly gates optional Qwen4 variants.",
      "owner": "handoffs/active/model-evaluation-queue.md",
      "execution_conditions": "Treat intake-4229 solely as a prompt template (zero unverified claims); keep TableFree graphene carryover separate.",
      "closure_basis": "Consolidates all optional Qwen4 variant cards into one tight offline prep box."
    },
    "M1": {
      "project_objective": "Monitor upstream kernel/PR prerequisites (#32741, #34472, #32461/#34893, #34910, ROCm/plasm, qwen4-hyperopt LM head, EXL3-KFC, buun-llama-cpp, SoloSpec HF, ResearchBoost transfer-law).",
      "implementation_ref": "llama.cpp, handoffs/active/kernel-champion-and-promotion.md, numa-placement-and-contention.md",
      "gap": "Missing NUMA pinning (#34893), #32741 q8_0/DKQ=576 defects, no gfx90a target in plasm, no wave64 standalone HIP EXL3 in buun-llama-cpp.",
      "operational_change": "Monitor only; revisit when concrete prerequisite gates clear.",
      "benefit_direction": "Prevents premature ports and preserves clear revisit triggers.",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "Trigger on upstream PR completion or explicit target-hardware support.",
      "closure_basis": "Cleanly monitors 9 kernel/PR leads with verified codebase evidence."
    },
    "M2": {
      "project_objective": "Hold blocked/pending long-context, RL, and unverified sources (SpillKV no public trainer, InferGen, Frames PDF, Ocyroe distillation, ArtRL, BCA, qwen4-hyperopt >1M indexer, Semantic Gravity Fields, EXO quarantine).",
      "implementation_ref": "handoffs/active/colab-training-program.md, long-context-program.md, kv-cache-program.md",
      "gap": "SpillKV repo lacks trainer/weights; Qwen4 own-harness RL blocked (-8.00 pp NO_GO); Frames/EXO lack verified primary anchors.",
      "operational_change": "Monitor only at 0 Colab G4-h and 0 GPU spend.",
      "benefit_direction": "Protects Colab INF-89 quota and avoids speculative RL or unverified benchmark reliance.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Unblock only when public code/weights or verified anchors arrive and RL NO_GO clears.",
      "closure_basis": "Covers all gated long-context/RL/quarantined leads cleanly."
    },
    "M3": {
      "project_objective": "Monitor harness/verification references (SentryWard PDF pending verified HTML, Nanocode Code Mode default-off flag, icsl-skill-distill unablated SkillStats, traj-analyser re-encounter).",
      "implementation_ref": "handoffs/active/harness-program.md, memory-program.md, autokernel-akx-program.md",
      "gap": "Code Mode guards already exist behind default-off flag in codemode_guards.py; SentryWard repo already actioned under P5.",
      "operational_change": "Monitor triggers only; no duplicate boxes.",
      "benefit_direction": "Keeps harness/verification backlog non-redundant.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Activate only on measured trigger.",
      "closure_basis": "Cleanly deduplicated against live orchestrator and P5/P8."
    },
    "M4": {
      "project_objective": "Monitor non-core/adjacent hardware & architecture leads (LoopMax/Ouro-2.6B/looped pruning, LittleBit 1/2, Basalt v0.8.0 Blackwell, Frame Attention, diffusers.js, VRAMShare, Barrier-free SC'26, Kwipu).",
      "implementation_ref": "handoffs/active/model-evaluation-queue.md, speech-and-multimodal.md",
      "gap": "No active looped-transformer, WebGPU, dual-NVIDIA, xGMI, or Obsidian workload in local stack.",
      "operational_change": "Conditional monitor only.",
      "benefit_direction": "Prevents scope creep while retaining structured triggers.",
      "owner": "handoffs/active/model-evaluation-queue.md",
      "execution_conditions": "Revisit only if matching workload/hardware is scoped.",
      "closure_basis": "All entries cleanly verified and deferred."
    },
    "K1": {
      "project_objective": "Record knowledge-only & Note 23 Nemotron record-only entries (zero test plans, zero boxes).",
      "implementation_ref": "research/intake_index.yaml (incl. intake-4214..4215 Nemotron record-only per Note 23, 4168, 4171, 4221/4222/4226/4227, 4231/4232/4234)",
      "gap": "Already covered locally (#34386), explicit operator skip (Nemotron Note 23), or pure educational/novelty background.",
      "operational_change": "None (knowledge-only KB entries).",
      "benefit_direction": "Strict Note 23 compliance and clean backlog hygiene.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "Background reference only.",
      "closure_basis": "Zero Nemotron test plans created; all 15 K1 ledger rows closed with basis."
    }
  },
  "opportunity_scan": [
    {
      "scan_id": "OS-01",
      "source_ref": "intake-4169, intake-4172",
      "implementation_ref": "llama.cpp@b50185a54 child-scheduler & moe-cache",
      "mechanism": "Shared draft/target compute buffers (#34202) and host-lookup MoE gate/up/SwiGLU ordering (#34973).",
      "consumer": "v14 MI210/CPU speculative & hybrid MoE serving",
      "application": "Stage on v14 rebase with parity and KLD <= 1e-4 gates.",
      "disposition": "actionable",
      "ledger_ids": [
        "D01-A1",
        "D01-A3"
      ],
      "basis": "Directly lowers VRAM and fixes host-lookup KLD mismatch."
    },
    {
      "scan_id": "OS-02",
      "source_ref": "intake-4186, intake-4187, intake-4198, intake-4053, intake-4239",
      "implementation_ref": "llama.cpp dflash.cpp, llama-mtp-vocab.cpp, speculative.cpp:1738, llama-memory-recurrent.cpp",
      "mechanism": "Compact DFlash2 draft vocab head, survival-calibrated verify cutoff, chain rs_replay audit, ReTree sibling recovery, Ocyroe LSE masks, SoloSpec LiteTree fixtures.",
      "consumer": "Qwen4 DFlash2 & AK-DTREE speculative decoding",
      "application": "Three targeted tasks in P2 without NVFP4/MXFP8.",
      "disposition": "actionable",
      "ledger_ids": [
        "D04-A4",
        "D04-A6",
        "D04-A11",
        "D06-A1",
        "D06-A2",
        "D06-A3",
        "W1B-A3"
      ],
      "basis": "Verified codebase gaps in dflash.cpp/speculative.cpp/AK-DTREE."
    },
    {
      "scan_id": "OS-03",
      "source_ref": "intake-4184",
      "implementation_ref": "Qwen4/DS41F router-union replay",
      "mechanism": "LuckySpec CoPrune/CoPrune-Cost router-union expert pruning with DriftGuard isolated.",
      "consumer": "MoE speculative verification (INF-50)",
      "application": "Zero-GPU offline router-union byte/accuracy replay.",
      "disposition": "actionable",
      "ledger_ids": [
        "D04-A1",
        "D04-A2"
      ],
      "basis": "Offline replay settles real byte savings before kernel work."
    },
    {
      "scan_id": "OS-04",
      "source_ref": "intake-4174, intake-4183, intake-4210",
      "implementation_ref": "llama.cpp gfx90a FA & gdn-sublayer kernels",
      "mechanism": "Clean-room in-kernel split-KV atomic merge, llm.asm Q8_0 SoA QSA KV & fused GDN layout audit, Transfer-law shape metadata.",
      "consumer": "MI210 gfx90a decode/verify kernels",
      "application": "Single staged S1 prototype/audit task (after reading ROCm vllm csrc directly).",
      "disposition": "actionable",
      "ledger_ids": [
        "D02-A1",
        "D03-A5",
        "D03-A6",
        "D08-A2"
      ],
      "basis": "High-leverage MI210 decode/verify mechanisms with Transfer-law rigor."
    },
    {
      "scan_id": "OS-05",
      "source_ref": "intake-4179, intake-4180, intake-4181, intake-4237",
      "implementation_ref": "handoffs/active/autokernel-akx-program.md",
      "mechanism": "Hyperloom 3-arm ablation, Lachesis receipt metadata & release/acquire LDS litmus fixtures, SentryWard PTX event/witness adapter.",
      "consumer": "AKX offline verification gate (AutoKernel loop held)",
      "application": "Non-inference upgrade to receipts, litmus fixtures, and AMD adapter spec.",
      "disposition": "actionable",
      "ledger_ids": [
        "D03-A1",
        "D03-A2",
        "D03-A3",
        "W1B-A1"
      ],
      "basis": "Zero-GPU formal verification hardening building on Dec 16 gate."
    },
    {
      "scan_id": "OS-06",
      "source_ref": "intake-4199, intake-4230",
      "implementation_ref": "live :8074 DS41F-1214 AD-MXFP4+LoRA, deepseek-v41-flash-evaluation.md",
      "mechanism": "Matched 1214 48T-vs-96T + DIMM A-F 80 C guard + DSpark + np-scaling prep and offline MaxCrush codec/KLD evidence packet.",
      "consumer": "DS41F-1214 :8074 gap analysis (Daniele Q2 & Q4)",
      "application": "Non-inference preparation harness and codec-evidence checklist.",
      "disposition": "actionable",
      "ledger_ids": [
        "D06-A5",
        "D06-A9"
      ],
      "basis": "Directly answers Daniele Q2 & Q4 with grounded local 1214 measurements."
    },
    {
      "scan_id": "OS-07",
      "source_ref": "intake-4185, intake-4209, intake-4233",
      "implementation_ref": "epyc-inference-research/scripts/benchmark/memento_sft.py:811, scripts/colab_prep/",
      "mechanism": "Global supervised-token grad-accum normalization, stochastic-rounding vs RTN site audit, and DSpruce shortlist correction-head pilot.",
      "consumer": "Colab INF-89 training & Qwen4 DFlash2",
      "application": "0 G4-h normalization/rounding audit + capped 5-15 G4-h DSpruce pilot (pending approval).",
      "disposition": "actionable",
      "ledger_ids": [
        "D04-A3",
        "D08-A1",
        "D11-A1"
      ],
      "basis": "Fixes real memento_sft.py:811 bug and scopes approved DSpruce Colab candidate."
    },
    {
      "scan_id": "OS-08",
      "source_ref": "intake-4202, intake-4204, intake-4205, intake-4207",
      "implementation_ref": "epyc-orchestrator SkillBank, tier_specs.py:679-690, HARNESS-FAILURE-CODE-TAGGER-1",
      "mechanism": "ICSL offered/picked/reward counters, RAS diagnostic + CI-denominator/timeout checks, separate T5 two-world FactorioBench verifier spec.",
      "consumer": "AutoPilot harness, SkillBank, and eval tower (T5)",
      "application": "Three zero-GPU non-inference tasks keeping T4 (44/60) intact.",
      "disposition": "actionable",
      "ledger_ids": [
        "D06-A8",
        "D07-A3",
        "D07-A4",
        "D07-A6"
      ],
      "basis": "Answers Daniele Q3 and closes verified SkillBank/harness telemetry gaps."
    },
    {
      "scan_id": "OS-09",
      "source_ref": "intake-4197, intake-4200, intake-4201, intake-4229",
      "implementation_ref": "context-and-token-economy.md, model-evaluation-queue.md",
      "mechanism": "Verify Before Write prompt_cue three-budget A/B and offline Qwen4 variant parity checklist (Lean, HyperAlignment, TableFree + graphene carryover).",
      "consumer": "Live :8070/:8074 thinking-budget & model-evaluation queue",
      "application": "Two tight tasks in P9 without trusting unverified inline claims.",
      "disposition": "actionable",
      "ledger_ids": [
        "D06-A4",
        "D06-A6",
        "D06-A7",
        "D07-A7"
      ],
      "basis": "Directly targets thinking-token latency and cleanly gates optional Qwen4 variants."
    },
    {
      "scan_id": "OS-10",
      "source_ref": "M1 kernel/PR monitors",
      "implementation_ref": "llama.cpp, kernel-champion-and-promotion.md, numa-placement-and-contention.md",
      "mechanism": "Pending upstream PRs (#32461/#34893, #34910, #32741, #34472), ROCm/plasm, qwen4-hyperopt LM head, EXL3-KFC, SoloSpec HF.",
      "consumer": "Future MI210/EPYC kernel & quant lanes",
      "application": "Structured monitor queue M1 with clear unblock triggers.",
      "disposition": "covered",
      "ledger_ids": [
        "D01-A2",
        "D01-A4",
        "D01-A7",
        "D01-A8",
        "D02-A3",
        "D02-A4",
        "D02-A7",
        "D04-A10",
        "W1A-A1"
      ],
      "basis": "Prerequisites/defects prevent direct adoption today."
    },
    {
      "scan_id": "OS-11",
      "source_ref": "M2/M3 gated RL, long-context, and harness monitors",
      "implementation_ref": "colab-training-program.md, long-context-program.md, harness-program.md",
      "mechanism": "SpillKV (no public trainer yet), InferGen, Frames PDF, Ocyroe distillation, ArtRL, BCA, qwen4-hyperopt >1M indexer, EXO quarantine, SentryWard PDF, Code Mode flag, SkillStats.",
      "consumer": "Future post-gate RL/long-context/harness lanes",
      "application": "Structured monitors M2/M3 at 0 Colab G4-h and 0 GPU spend.",
      "disposition": "covered",
      "ledger_ids": [
        "D02-A5",
        "D03-A4",
        "D04-A5",
        "D05-A1",
        "D05-A2",
        "D05-A4",
        "D06-A10",
        "D07-A2",
        "D07-A5",
        "D08-A3",
        "D08-A4",
        "W1B-A2"
      ],
      "basis": "Blocked by missing public trainer, RL NO_GO, or unverified provenance."
    },
    {
      "scan_id": "OS-12",
      "source_ref": "M4 & K1 adjacent monitors, knowledge-only, and Note 23 Nemotron record-only",
      "implementation_ref": "research/intake_index.yaml",
      "mechanism": "Looped models (LoopMax/Ouro/pruning), Frame Attention, diffusers.js, VRAMShare, SC'26 collectives, Kwipu, LittleBit 1/2, Nemotron record-only (Note 23), #34386/#34959, GateLog, novelty/explainers.",
      "consumer": "Background KB coverage only",
      "application": "Retained under M4/K1 with zero speculative boxes and zero Nemotron test plan.",
      "disposition": "context-only",
      "ledger_ids": [
        "D01-A5",
        "D01-A6",
        "D02-A2",
        "D03-A7",
        "D03-A8",
        "D04-A7",
        "D04-A8",
        "D04-A9",
        "D07-A1",
        "D09-A1",
        "D09-A2",
        "D09-A7",
        "D10-A1",
        "D10-A2",
        "D10-A3",
        "D10-A4",
        "D10-A5",
        "D10-A6",
        "D10-A7",
        "D10-A8",
        "D10-A9",
        "D10-A10",
        "D11-A2",
        "D11-A3",
        "D11-A4"
      ],
      "basis": "No active local workload, already covered locally, or explicit Note 23 skip."
    },
    {
      "scan_id": "OS-13",
      "source_ref": "Declined sources (amda, ilogs, Nemotron SGLang cookbook, Code Any Shape, vllm#67445)",
      "implementation_ref": "None (declined)",
      "mechanism": "Non-portable NVIDIA/RDNA-WMMA/xGMI code, log-compression model, Nemotron ROCm-unsupported cookbook, 3D CAD photo synthesis.",
      "consumer": "None",
      "application": "Explicitly declined with verified technical basis.",
      "disposition": "declined",
      "ledger_ids": [
        "D02-A6",
        "D05-A3",
        "D09-A3",
        "D09-A4",
        "D09-A5",
        "D09-A6",
        "W1A-A2"
      ],
      "basis": "Hardware mismatch, out-of-scope domain, or explicit operator skip."
    }
  ],
  "actionable_additions": [
    {
      "ledger_id": "D01-A1",
      "source": "intake-4172",
      "action": "On the v14 rebase, take upstream d316259 child-scheduler compute-buffer sharing; gate it on identical greedy output plus unchanged acceptance for :8070 MTP and 27B DFlash2 on MI210, report the VRAM delta, and keep LLAMA_SHARE_COMPUTE_BUFFERS=0 as the kill switch where fork workspace/ubatch_auto paths replace the scheduler.",
      "terminal_mapping": "P1 / DF2-DRAFT-SHARED-COMPUTE-BUF-1"
    },
    {
      "ledger_id": "D01-A2",
      "source": "intake-4170",
      "action": "Track the #34893 split series; once NUMA-bound devices and the CPU all-reduce land, run one 4-node NPS4 TP screen on Zen 5 against the current 96T interleave and 48T Nodes 2+3 recipes, with an explicit core mask (the PR ignores taskset) and repack-loss accounted for.",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "D01-A3",
      "source": "intake-4169",
      "action": "When the moe-cache stack is next rebased, bring in ggml_build_forward_order and the gate/up view ordering, then check that the HIP gate/up/SwiGLU fusion fires on the host-lookup path, with KLD measured against GPU-resident runs on Q38FN/DS41 hybrid arms.",
      "terminal_mapping": "P1 / MOE-CACHE-HOST-SWIGLU-KLD-FIX-1"
    },
    {
      "ledger_id": "D01-A4",
      "source": "intake-4173",
      "action": "Audit fork callers of llama_memory_seq_add/seq_div (server context shift, KPF fork paths) under --kv-unified for seq_cp-shared cells; port the CoW split only if a live path is hit, after upstream merges the dst-dedup fix.",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "D01-A5",
      "source": "intake-4168",
      "action": "Record only: the fork lacks the #33868 fused conv-state kernel and already token-tiles n_t>32 in its HIP w32y prefill path; do not port the #33868 prologue fusion without a gfx90a A/B, given the RDNA3 pp regression report.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D01-A6",
      "source": "intake-4171",
      "action": "Record the union-of-picks waste principle; if the fork's QSA direct-sparse prefill ever groups queries per index list, sweep group sizes 1/2/4/8 at 32k and 64k on MI210 before choosing.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D01-A7",
      "source": "intake-2792",
      "action": "Keep PR 32741 off :8070: its HIP dispatcher sends q8_0 KV decode with gqa_ratio>=12 to the sparse tile kernel, which converts all of K/V to f16 using thresholds tuned on gfx908. Any port must route through tile_kernel or exclude DKQ 576, require DKQ>64 on the RDNA branches, and pass a gfx90a q8_0 decode depth sweep.",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "D01-A8",
      "source": "intake-3982",
      "action": "No new evidence; PR 34472 is still open and the fork still has no tiled-kernel.cpp. Keep the existing Zen 5 codegen screen box as scoped, and close it as DROP if GCC/Clang disassembly already shows memory-source broadcasts.",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "D02-A1",
      "source": "intake-4174",
      "action": "Prototype a last-work-group in-kernel merge (atomic piece counter) for the gfx90a split-KV FA decode/verify path, replacing the separate flash_attn_combine_results launch. Gate it with test-backend-ops parity and an A/A-floored served d8k/d32k A/B. Keep it only if it beats launch noise.",
      "terminal_mapping": "P4 / HIP-FA-SPLITKV-MERGE-AND-LAYOUT-1"
    },
    {
      "ledger_id": "D02-A2",
      "source": "intake-4174",
      "action": "Record the measured GQA-sharing law (1-10% at 8K chunks, 1.37-3.14x at 16 tokens) as external confirmation of the fattn-gqa-verify design for short DFlash2/MTP verify chunks. No new work.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D02-A3",
      "source": "intake-4175",
      "action": "Note that plasm (intake-3816) moved to the ROCm org with unchanged numbers and no gfx90a target. Two caveats: INT8 MFMA has the same peak as fp16 MFMA on gfx90a, and a 272 MiB CPU drafter does not fit the 192 MiB of per-CCD L3 on the 48T :8074 NPS4 slice.",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "D02-A4",
      "source": "intake-4176",
      "action": "Keep the two-stage bit-plane Q8_0 LM head as the reopen candidate for the dropped LM-head screen probe. It differs by needing no proxy copy. Reopen only if a profile shows the Qwen4 head above ~15% of a verify step on MI210.",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "D02-A5",
      "source": "intake-4176",
      "action": "Track the compacted pooled-only indexer ring plus mmap cold-KV LRU slab as a pattern for any future >1M QSA context work on MI210. No current lane needs it.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "D02-A6",
      "source": "intake-4177",
      "action": "Decline amda: no live gfx90a run, a self-reported regression on Qwen4-35B-A3B Q8_0, and xGMI collectives our PCIe-only MI210 pair cannot use.",
      "terminal_mapping": "decline: amda has no live gfx90a run, self-reported regression on Qwen4 35B Q8_0, and relies on xGMI collectives unavailable on PCIe MI210"
    },
    {
      "ledger_id": "D02-A7",
      "source": "intake-4178",
      "action": "Record EXL3-KFC as format-compatible in principle with our gfx90a mixed-K/half-bit EXL3 dispatch. Do not schedule a Qwen4-35B EXL3 KLD replication, because low-bit work is limited to the current lanes, unless the operator re-scopes.",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "D03-A1",
      "source": "intake-4179",
      "action": "For the next bounded manual candidate evaluation, compare stock/current champion, final configuration, and final configuration with candidate kernels removed in fresh processes and rotated order. Include concurrency 1, the selected production load, and 64 as a held-out load; record quality failures and abstentions, with no autonomous-loop restart.",
      "terminal_mapping": "P5 / AKX-LACHESIS-LITMUS-AND-SENTRYWARD-1"
    },
    {
      "ledger_id": "D03-A2",
      "source": "intake-4180",
      "action": "Extend the manual verification receipt contract with exact compiled-artifact identity, theorem/model revision, modified-versus-original status, numeric domain and occupancy/fairness assumptions. Reuse existing receipt and MegaVerify-HIP consumers; do not mark the closed hazard gate as a formal proof.",
      "terminal_mapping": "P5 / AKX-LACHESIS-LITMUS-AND-SENTRYWARD-1"
    },
    {
      "ledger_id": "D03-A3",
      "source": "intake-4181",
      "action": "Add bounded gfx90a litmus fixtures for release/acquire publication and LDS-buffer reuse to the existing HIP contract corpus, with a weakened-order failure control and matched-delay control when empirically exercised. Freeze expected model outcomes before the held-out hardware window.",
      "terminal_mapping": "P5 / AKX-LACHESIS-LITMUS-AND-SENTRYWARD-1"
    },
    {
      "ledger_id": "D03-A4",
      "source": "intake-4182",
      "action": "Retain the schedule-independent phase/completion analysis as a design lead; reconsider concrete adapter scope when a machine-anchorable primary source and complete sections/appendices are retained. Preserve strong-memory and real-arithmetic exclusions, and keep paper performance numbers out of activation criteria.",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "D03-A5",
      "source": "intake-4183",
      "action": "Prepare a gfx90a experimental design for llm.asm-style separate Q8_0 scale/quants cache planes plus single-split attention and wave-private selection, against current qsa-sparse rather than a dense FP16 baseline. Require write/read/copy/state-parity accounting and wave64/store-completion review before a bounded v14 smoke; no serving-format change in this dive.",
      "terminal_mapping": "P4 / HIP-FA-SPLITKV-MERGE-AND-LAYOUT-1"
    },
    {
      "ledger_id": "D03-A6",
      "source": "intake-4183",
      "action": "Review llm.asm fused GDN epilogue and state-column layout against existing MI210 gdn-sublayer fusion; retain only a demonstrable layout or traffic delta. Preserve state rollback, verify/tree dispatch and byte/numeric parity; fusion already present is not a new speedup.",
      "terminal_mapping": "P4 / HIP-FA-SPLITKV-MERGE-AND-LAYOUT-1"
    },
    {
      "ledger_id": "D03-A7",
      "source": "intake-4183",
      "action": "Keep CPU 4 KiB page-permutation adapters and bit-sliced truth-table classifiers as candidate mechanisms: quantify model-specific training, quantized-page validity, NUMA/TLB switching and classifier accuracy before promotion. CPU VPTERNLOGD and GPU Boolean decomposition have different costs; no current LLM throughput gain is established.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D03-A8",
      "source": "intake-4183",
      "action": "Preserve codec arithmetic, checksum-constrained candidate recovery and the texture experiment negative result as knowledge. No current decode operator or recovery incident establishes an immediate deployment consumer; the transferable fused-baseline and futility rules are covered by D03-A1.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D04-A1",
      "source": "intake-4184",
      "action": "Prepare an experimental Qwen4/DS41F router-union replay with unpruned target, core-only CoPrune and residency-aware CoPrune-Cost arms; log per-layer unique experts, actual DDR/HBM bytes, CPU expert execution, PCIe traffic and full-denominator task changes before any end-to-end claim.",
      "terminal_mapping": "P3 / SPEC-LUCKYSPEC-COPRUNE-REPLAY-1"
    },
    {
      "ledger_id": "D04-A2",
      "source": "intake-4184",
      "action": "Prototype DriftGuard separately from pruning with protected-token and tool-span controls plus exact-verifier baseline; retain default-off approximate mode and require independent held-out correctness/JSON/code gates before activation.",
      "terminal_mapping": "P3 / SPEC-LUCKYSPEC-COPRUNE-REPLAY-1"
    },
    {
      "ledger_id": "D04-A3",
      "source": "intake-4185",
      "action": "Propose a capped 5\u201315 G4-h Colab Qwen4 DSpruce correction-head pilot against current DFlash2: fixed backbone first, recurrent shortlist plus tail mass, then a small joint-fit arm only if useful; export/load/row parity and held-out throughput decide continuation.",
      "terminal_mapping": "P7 / COLAB-DSPRUCE-CORRECTION-HEAD-PILOT-1"
    },
    {
      "ledger_id": "D04-A4",
      "source": "intake-4186",
      "action": "Compare existing AK-DTREE attention cost and masks with PDF-described prefix/suffix LSE decomposition using a fixed drafter and tree; author an experimental equivalent-attention microprobe after provenance repair, without treating PDF speedups as anchored evidence.",
      "terminal_mapping": "P2 / SPEC-RETREE-AND-OCYROE-PROBE-1"
    },
    {
      "ledger_id": "D04-A5",
      "source": "intake-4186",
      "action": "Retain full-trajectory uniform anchors and fixed base-head auxiliary supervision as candidate distillation arms after a substantive HTML/repo anchor is obtained; no Ocyroe numerical result enters the committed Colab budget.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "D04-A6",
      "source": "intake-4187",
      "action": "Prepare a default-off ReTree sibling-recovery arm in AK-DTREE with frozen configuration-keyed history, pre-update frequency snapshots, stop/syntax guards, an absolute probability floor and one recovery per round; compare exact, guidance-only, recovery-only and combined policies at equal nodes.",
      "terminal_mapping": "P2 / SPEC-RETREE-AND-OCYROE-PROBE-1"
    },
    {
      "ledger_id": "D04-A7",
      "source": "intake-4188",
      "action": "Prepare a bounded released-Ouro LoopMax feasibility/quality screen on MI210 BF16 and Zen 5 using the same full-depth target AR, direct verification and shallow-gated extension; include incumbent small-model role baseline and preserve real proposal distributions/rollback before timing.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "D04-A8",
      "source": "intake-4189",
      "action": "Adopt tier-matched output-length accounting and M=1 versus multirow fixed-reduction parity as experimental kernel evaluation patterns; estimate a gfx90a BF16/INT4 port rather than importing Ada FP8 instructions or assuming its throughput transfers.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "D04-A9",
      "source": "intake-4190",
      "action": "Include full-depth and whole-loop-reduction controls in any looped-model screen before layer skipping; preserve per-task scores including SciQ/knowledge, perplexity and held-out generation quality, and measure latency instead of equating layer-run savings with speed.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "D04-A10",
      "source": "intake-4052",
      "action": "Re-encounter only: preserve the existing zero-Colab local released-27B SoloSpec prototype and >=1.15x DFlash2 gate; do not duplicate its box or unblock custom Qwen4 training from a repository listing.",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "D04-A11",
      "source": "intake-4053",
      "action": "Re-encounter only: review the refreshed LiteTree stop/control/seed tests as parity fixtures for the existing prototype; preserve causal read-only GDN scratch and the correction that Model Optimizer PR 3712 is an evaluator, not the trainer.",
      "terminal_mapping": "P2 / DF2-SURVIVAL-CUTOFF-AND-REPLAY-1"
    },
    {
      "ledger_id": "D05-A1",
      "source": "intake-4191",
      "action": "Record InferGen's joint-recoverability rule (prefix hit only at positions in the intersection of KV-truncatable and GDN-snapshot sets) as the reference statement of our existing hybrid prefix-cache contract and add it as an offline unit-test invariant if one is missing; no port of the compiler (PyTorch/vLLM, NVIDIA-only).",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "D05-A2",
      "source": "intake-4193",
      "action": "Queue a SpillKV dual-mode-awakening smoke (GDN LoRA r16 + decay unfreeze, <=400 steps, <=4 G4-h) strictly behind the PHOTON smoke and only on a Qwen4 hybrid base, after confirming github.com/Yingming-Mao/SpillKV ships the trainer; adds 0 h to the current committed ceiling.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "D05-A3",
      "source": "intake-4195",
      "action": "Decline the 2-6 G4-h ilogs research item: storage of logs is not a bottleneck, there is no ROCm path, and its copy-drafting idea is already covered by suffix-v5; keep zstd for journals.",
      "terminal_mapping": "decline: log storage is not a bottleneck, ilogs has no ROCm path, and copy drafting is already covered by suffix v5; keep zstd and spend 0 Colab hours"
    },
    {
      "ledger_id": "D05-A4",
      "source": "intake-4194",
      "action": "Monitor Frames: when the orchestrator calls hosted APIs, log cache-write share and reset cause per call instead of hit rate; locally, treat byte-stable system/tool prefixes as a slot-reuse requirement. Cite no Frames numbers (stage1-unverified PDF).",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "D06-A1",
      "source": "intake-4198",
      "action": "On an experimental candidate, reuse local recurrent replay and compare chain verify against snapshots before any new ReplaySSM port. Keep tree verify on snapshot slots and require reject/cache/concurrent parity.",
      "terminal_mapping": "P2 / DF2-SURVIVAL-CUTOFF-AND-REPLAY-1"
    },
    {
      "ledger_id": "D06-A2",
      "source": "intake-4198",
      "action": "Prototype a compact GPU DFlash2 draft-only vocabulary head with full target verification and explicit token-ID remapping, reusing the MTP subhead contract where compatible. Benchmark code and prose separately without MXFP8.",
      "terminal_mapping": "P2 / DF2-COMPACT-VOCAB-SUBHEAD-1"
    },
    {
      "ledger_id": "D06-A3",
      "source": "intake-4198",
      "action": "Extend existing cost-aware stopping to Qwen4 DFlash2 using held-out survival calibration by depth and concurrency; include sunk draft cost and full-vocabulary target checks. Compare fixed depth, current stopping and fitted cutoff before considering activation.",
      "terminal_mapping": "P2 / DF2-SURVIVAL-CUTOFF-AND-REPLAY-1"
    },
    {
      "ledger_id": "D06-A4",
      "source": "intake-4197",
      "action": "Prepare an attention-delta GGUF candidate against the exact local Qwen4 revision, separate from expert quant changes, and evaluate task correctness plus total reasoning tokens and drafter acceptance before any promotion.",
      "terminal_mapping": "P9 / MODEL-QWEN4-VARIANT-SCREEN-PREP-1"
    },
    {
      "ledger_id": "D06-A5",
      "source": "intake-4199",
      "action": "Prepare an offline compression-evidence comparison: obtain codebook/codec specification and paired reference logits for the exact DS41F-1214 target before a CPU AVX-512 or gfx90a decoder prototype. Record host Engram bytes, true device capacity and KLD; do not equate signatures or benchmark subsets with fidelity.",
      "terminal_mapping": "P6 / DS41F-1214-GAP-96T-DSPARK-PREP-1"
    },
    {
      "ledger_id": "D06-A6",
      "source": "intake-4200",
      "action": "Prepare a scale-1.0 adapter compatibility screen on the local target with conversion/load parity, capability/JSON/tool controls, and base-versus-adapter DFlash2 interactive/MTP batch acceptance and latency. Higher scales remain unselected absent capability evidence.",
      "terminal_mapping": "P9 / MODEL-QWEN4-VARIANT-SCREEN-PREP-1"
    },
    {
      "ledger_id": "D06-A7",
      "source": "intake-4201",
      "action": "Prepare TableFree Q3/Q4 comparison against current Q4_K_M with closed-book trivia, retrieval/tool-grounded tasks, vision, and MTP/DFlash2 checks. Retain the graphene side-quest as a separate footprint/ABI/thermal feasibility study, without claiming phone fit.",
      "terminal_mapping": "P9 / MODEL-QWEN4-VARIANT-SCREEN-PREP-1"
    },
    {
      "ledger_id": "D06-A8",
      "source": "intake-4202",
      "action": "Prepare a bounded Factorio pilot with a frozen world manifest, deterministic no-change/failure controls and isolated verifier, preserving local 60-task T4 scores separately. Borrow missing-as-failure and unseen replay patterns; propose a separate T5 lane rather than replacing T4.",
      "terminal_mapping": "P8 / EVAL-FACTORIO-T5-VERIFIER-PILOT-1"
    },
    {
      "ledger_id": "D06-A9",
      "source": "intake-4230",
      "action": "Prepare local DS41F-1214 48T-versus-96T and plain-versus-compatible-DSpark comparison inputs, including DIMM A-F telemetry and parallel-slot latency/aggregate controls. Reuse older 1017 receipts only as feasibility evidence, never as current 1214 performance.",
      "terminal_mapping": "P6 / DS41F-1214-GAP-96T-DSPARK-PREP-1"
    },
    {
      "ledger_id": "D06-A10",
      "source": "intake-4230",
      "action": "Keep EXO performance numbers quarantined until the original post/screenshot and exact quant, prompts, token counts, concurrency accounting, link telemetry and raw outputs are captured; this evidence trigger does not block the independent local gap work.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "D07-A1",
      "source": "intake-4203",
      "action": "GateLog-style single-row-per-turn session log has no consumer on the single-host stack; record knowledge only and reopen if a multi-host or serverless orchestrator is planned.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D07-A2",
      "source": "intake-4203",
      "action": "Code Mode call cap and middle truncation already exist in codemode_guards.py behind a default-off flag; keep it off until a measured improvement on the CODEMODE A/B, and do not adopt Nanocode's JS-cell swarm layer.",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "D07-A3",
      "source": "intake-4204",
      "action": "Do not cite Nanocode TB 4.1 pass rates as harness rankings: gaps are inside the CI, baselines ran on different infrastructure and Pi is stitched. Reuse the pattern of reporting first-attempt versus stitched rates and keeping errors in the denominator.",
      "terminal_mapping": "P8 / HARNESS-DIAG-RAS-AND-NANOCODE-CI-1"
    },
    {
      "ledger_id": "D07-A4",
      "source": "intake-4205",
      "action": "Prototype ICSL-style offer/pick/reward counters on SkillBank, which has a deprecated flag and effectiveness score but no offered/picked pruning rule; thresholds 5/10% and 3/0.3 are a starting point, validated offline only.",
      "terminal_mapping": "P8 / SKILLBANK-ICSL-PRUNE-COUNTERS-1"
    },
    {
      "ledger_id": "D07-A5",
      "source": "intake-4206",
      "action": "Use the repo's SkillStats pruning only as a reference; its no-harm pruning claim has no ablation backing, so require an A/B on the live skill-efficacy test before any eviction.",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "D07-A6",
      "source": "intake-4207",
      "action": "Fold the routing/adherence/scope conditions into the zero-GPU HARNESS-FAILURE-CODE-TAGGER-1 pass and the skill-trigger regression brief, computed from saved traces; the tagger test file does not exist yet.",
      "terminal_mapping": "P8 / HARNESS-DIAG-RAS-AND-NANOCODE-CI-1"
    },
    {
      "ledger_id": "D07-A7",
      "source": "intake-4229",
      "action": "Treat the don't-overthink and Verify Before Write prompts as prompt_cue arms under the three-budget rule on the live Qwen4-35B-A3B, not as a result; six tasks from one author is not evidence.",
      "terminal_mapping": "P9 / PROMPT-VERIFY-BEFORE-WRITE-AB-1"
    },
    {
      "ledger_id": "D08-A1",
      "source": "intake-4209",
      "action": "On a permitted small quantized-base adapter workload, inspect whether any trained or exported tensor undergoes low-precision rounding. If so, compare seeded stochastic versus nearest sync or export with matched held-out metrics, memory and resume; retain frozen-base control.",
      "terminal_mapping": "P7 / COLAB-GRAD-ACCUM-TOKEN-NORM-AUDIT-1"
    },
    {
      "ledger_id": "D08-A2",
      "source": "intake-4210",
      "action": "Record source and target shape, dtype, strides and dispatch for experimental kernels; run target-shape correctness and matched A/B before transfer. CPU emulation requires MI210 calibration and coverage reporting.",
      "terminal_mapping": "P4 / HIP-FA-SPLITKV-MERGE-AND-LAYOUT-1"
    },
    {
      "ledger_id": "D08-A3",
      "source": "intake-4208",
      "action": "Keep task rewrite and independent verifier as an offline design candidate; do not launch Qwen4 own-harness RL while the pilot remains NO_GO.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "D08-A4",
      "source": "intake-4212",
      "action": "Track BCA-trained model availability and reverse-order retrieval evaluation; require compatible weights, cache accounting and causal parity before an experimental port.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "D09-A1",
      "source": "intake-4214",
      "action": "Record only per Note 23: no Nemotron test planned.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D09-A2",
      "source": "intake-4215",
      "action": "Record only per Note 23; confidence-gated escalation already covered by in-house routing.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D09-A3",
      "source": "intake-4216",
      "action": "Record only: ROCm unsupported, no action.",
      "terminal_mapping": "decline: operator decision skips Nemotron 3.5 Decision 8B testing and ROCm is unsupported in SGLang cookbook"
    },
    {
      "ledger_id": "D09-A4",
      "source": "intake-4217",
      "action": "3D program synthesis outside stack scope.",
      "terminal_mapping": "decline: 3D CAD program synthesis from photos is outside the local serving and coding stack scope"
    },
    {
      "ledger_id": "D09-A5",
      "source": "intake-4218",
      "action": "No action; execution-grounded RL idea already known.",
      "terminal_mapping": "decline: 3D photo to Python synthesis paper is outside stack scope and execution grounded RL is already tracked"
    },
    {
      "ledger_id": "D09-A6",
      "source": "intake-4219",
      "action": "No action.",
      "terminal_mapping": "decline: companion 3D synthesis repository is outside stack scope"
    },
    {
      "ledger_id": "D09-A7",
      "source": "intake-4220",
      "action": "Video-diffusion sparse attention; MONITOR only if template-reconstruction of dropped blocks resurfaces for text sparse attention.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "D10-A1",
      "source": "intake-4221",
      "action": "Track as a firmware reverse-engineering case study; the ISA and exploit are Transmeta-specific.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D10-A2",
      "source": "intake-4222",
      "action": "Reuse phase-separated profiling questions with ROCm; RTX timings cannot be transferred to MI210.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D10-A3",
      "source": "intake-4223",
      "action": "Monitor for a browser media use case; WebGPU does not establish HIP or AVX-512 performance.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "D10-A4",
      "source": "intake-4224",
      "action": "Monitor peer transfers and measure HIP peer accessibility and topology before considering an MI210 port.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "D10-A5",
      "source": "intake-4225",
      "action": "Obtain the paper before evaluating its synchronization mechanism and suitability for PCIe-connected MI210 GPUs.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "D10-A6",
      "source": "intake-4226",
      "action": "If developing a gfx90a metric, validate MFMA counters and frequency normalization, and expose missing-sample denominators.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D10-A7",
      "source": "intake-4227",
      "action": "Record as a model-editing reference; retain behavioral safety and benign-quality evaluations before model intervention.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D10-A8",
      "source": "intake-4228",
      "action": "Monitor explicit source-expansion and model-locality disclosure patterns; existing hybrid retrieval does not prove graph or temporal parity.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "D10-A9",
      "source": "intake-1977",
      "action": "Monitor factorized low-bit research; revisit with model-specific training budget, compatible runtime and matched quality/latency controls.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "D10-A10",
      "source": "intake-2022",
      "action": "Monitor factorized low-bit research; revisit with model-specific training budget, compatible runtime and matched quality/latency controls.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "D11-A1",
      "source": "intake-4233",
      "action": "Audit SFT and distillation recipes for global-token loss normalization across gradient accumulation. Start with memento_sft.py:811, which divides a per-micro-batch HF mean loss. Confirm the denominator is the global supervised-token count, or log per-micro-batch token counts and show they are equal.",
      "terminal_mapping": "P7 / COLAB-GRAD-ACCUM-TOKEN-NORM-AUDIT-1"
    },
    {
      "ledger_id": "D11-A2",
      "source": "intake-4231",
      "action": "Record the looped-sublayer attribution explainer as background. Inkling 2 Mini is retired, so no interpretability work is planned.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D11-A3",
      "source": "intake-4232",
      "action": "Record the gradient-accumulation memory explainer as background. It repeats the standard activation-release model.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D11-A4",
      "source": "intake-4234",
      "action": "Record the JEPA explainer as background. It adds nothing beyond the Dec 12 StepJEPA and TransLatent decline.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "W1A-A1",
      "source": "intake-4235",
      "action": "Monitor the follow-up per-device thread-control PR; only then screen virtual CPU devices as a NUMA node-local tensor split on EPYC NPS4. Current PR gives no NUMA pinning and no speed data.",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "W1A-A2",
      "source": "intake-4236",
      "action": "Do not port anything for gfx90a from this PR: RDNA WMMA tables and the unverified atomic merge are not applicable. If a split-KV merge is wanted, read the ROCm vllm csrc/rocm RDNA attention source directly first.",
      "terminal_mapping": "decline: vllm pull 67445 contains RDNA WMMA tables and omits the atomic merge; read ROCm csrc attention source directly instead"
    },
    {
      "ledger_id": "W1B-A1",
      "source": "intake-4237",
      "action": "Inspect the PTX event and witness architecture against gfx90a completion and issue-spacing fixtures; design an advisory AMD adapter with explicit unsupported outcomes.",
      "terminal_mapping": "P5 / AKX-LACHESIS-LITMUS-AND-SENTRYWARD-1"
    },
    {
      "ledger_id": "W1B-A2",
      "source": "intake-4238",
      "action": "Monitor the public release; only consider the capped Colab pilot after trainer, selector, weights, data and reproducible commands are public and inspected.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "W1B-A3",
      "source": "intake-4239",
      "action": "Evaluate recovery offline against exact AK-DTREE output and sampled distributions, including stop tokens and GDN rollback; do not assume target equivalence.",
      "terminal_mapping": "P2 / SPEC-RETREE-AND-OCYROE-PROBE-1"
    }
  ],
  "steering_reconciliation": [
    {
      "seq": 1,
      "stage": 1,
      "verbatim": "Automatically accept every recommended deep dive and literature expansion for up to four Stage 2 sweeps.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Executed all 11 primary Stage-2 deep dives (d01..d11) plus Stage-2b Wave-1 expansion (w1a/w1b, 5 net-new entries intake-4235..4239), verifying 261/261 anchors across 64 anchored new entries."
    },
    {
      "seq": 2,
      "stage": 1,
      "verbatim": "Operator decision Dec 16 (Note 23): skip testing Nemotron; do not recommend or plan a Nemotron test. Record only.",
      "disposition": "planned",
      "plan_ref": "K1",
      "reason": "Strictly enforced: zero Nemotron test tasks created; intake-4214/4215 recorded K1 and intake-4216 SGLang cookbook declined (ROCm unsupported)."
    },
    {
      "seq": 3,
      "stage": 1,
      "verbatim": "Daniele direct questions (Notes 21, 22, 24, 39, 56): DGX Spark Lean v3 vs :8070, FactorioBench T4 vs T5, MaxCrush DS41F vs :8074, TableFree graphene carryover, EXO 2x M5 Ultra DS41F gap analysis.",
      "disposition": "planned",
      "plan_ref": "P6",
      "reason": "All five items explicitly answered against live /proc + /props (:8070/:8074) in Section 2 and routed cleanly to P2, P6, P8, and P9 (with EXO inline claims quarantined and graphene carryover retained)."
    },
    {
      "seq": 4,
      "stage": 1,
      "verbatim": "Colab INF-89 candidates (Notes 60-63): DSpruce (5-15 G4-h), Voyage lossless compression (2-6 G4-h), SpillKV (<=4 G4-h behind PHOTON); keep Qwen4 own-harness RL blocked.",
      "disposition": "planned",
      "plan_ref": "P7",
      "reason": "DSpruce proposed capped 5-15 G4-h (P7, pending explicit approval -> 14-34 G4-h committed); Voyage ilogs declined (0 G4-h); SpillKV moved to M2 monitor (0 G4-h) after Wave-1 confirmed no public trainer/weights yet; Qwen4 RL stays blocked."
    }
  ],
  "outcome_reviews": {
    "D01-A1": {
      "required_outcome": "On the v14 rebase, take upstream d316259 child-scheduler compute-buffer sharing; gate it on identical greedy output plus unchanged acceptance for :8070 MTP and 27B DFlash2 on MI210, report the VRAM delta, and keep LLAMA_SHARE_COMPUTE_BUFFERS=0 as the kill switch where fork workspace/ubatch_auto paths replace the scheduler.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['DF2-DRAFT-SHARED-COMPUTE-BUF-1'] with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "DF2-DRAFT-SHARED-COMPUTE-BUF-1",
          "task_text": "- [ ] **DF2-DRAFT-SHARED-COMPUTE-BUF-1** [inference] On the next v14 rebase, adopt upstream llama.cpp PR #34202 (`d316259`) child-scheduler compute-buffer sharing between draft and target contexts; gate on identical greedy output, unchanged acceptance, and VRAM savings for `:8070` MTP and DFlash2.",
          "acceptance": "Identical greedy output, unchanged acceptance, and measured VRAM savings receipt on experimental v14 build."
        }
      ]
    },
    "D01-A2": {
      "required_outcome": "Track the #34893 split series; once NUMA-bound devices and the CPU all-reduce land, run one 4-node NPS4 TP screen on Zen 5 against the current 96T interleave and 48T Nodes 2+3 recipes, with an explicit core mask (the PR ignores taskset) and repack-loss accounted for.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M1: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D01-A3": {
      "required_outcome": "When the moe-cache stack is next rebased, bring in ggml_build_forward_order and the gate/up view ordering, then check that the HIP gate/up/SwiGLU fusion fires on the host-lookup path, with KLD measured against GPU-resident runs on Q38FN/DS41 hybrid arms.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['MOE-CACHE-HOST-SWIGLU-KLD-FIX-1'] with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
          "task_id": "MOE-CACHE-HOST-SWIGLU-KLD-FIX-1",
          "task_text": "- [ ] **MOE-CACHE-HOST-SWIGLU-KLD-FIX-1** [inference] On the next moe-cache rebase, bring in llama.cpp PR #34973 (`ggml_build_forward_order` and gate/up view ordering) and verify HIP gate/up/SwiGLU fusion fires on host-lookup MoE runs (closing the mean KLD 0.014746 -> 0.000000 parity gap vs GPU-resident).",
          "acceptance": "Paired KLD gate confirms host-lookup vs GPU-resident mean KLD <= 1e-4 and 100% top-token parity with fusion active."
        }
      ]
    },
    "D01-A4": {
      "required_outcome": "Audit fork callers of llama_memory_seq_add/seq_div (server context shift, KPF fork paths) under --kv-unified for seq_cp-shared cells; port the CoW split only if a live path is hit, after upstream merges the dst-dedup fix.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M1: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D01-A5": {
      "required_outcome": "Record only: the fork lacks the #33868 fused conv-state kernel and already token-tiles n_t>32 in its HIP w32y prefill path; do not port the #33868 prologue fusion without a gfx90a A/B, given the RDNA3 pp regression report.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under K1: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D01-A6": {
      "required_outcome": "Record the union-of-picks waste principle; if the fork's QSA direct-sparse prefill ever groups queries per index list, sweep group sizes 1/2/4/8 at 32k and 64k on MI210 before choosing.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under K1: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D01-A7": {
      "required_outcome": "Keep PR 32741 off :8070: its HIP dispatcher sends q8_0 KV decode with gqa_ratio>=12 to the sparse tile kernel, which converts all of K/V to f16 using thresholds tuned on gfx908. Any port must route through tile_kernel or exclude DKQ 576, require DKQ>64 on the RDNA branches, and pass a gfx90a q8_0 decode depth sweep.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M1: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D01-A8": {
      "required_outcome": "No new evidence; PR 34472 is still open and the fork still has no tiled-kernel.cpp. Keep the existing Zen 5 codegen screen box as scoped, and close it as DROP if GCC/Clang disassembly already shows memory-source broadcasts.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M1: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D02-A1": {
      "required_outcome": "Prototype a last-work-group in-kernel merge (atomic piece counter) for the gfx90a split-KV FA decode/verify path, replacing the separate flash_attn_combine_results launch. Gate it with test-backend-ops parity and an A/A-floored served d8k/d32k A/B. Keep it only if it beats launch noise.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['HIP-FA-SPLITKV-MERGE-AND-LAYOUT-1'] with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "HIP-FA-SPLITKV-MERGE-AND-LAYOUT-1",
          "task_text": "- [ ] **HIP-FA-SPLITKV-MERGE-AND-LAYOUT-1** [inference] After inspecting ROCm `vllm` `csrc/rocm` RDNA attention source directly (`vllm#67445` declined for direct port), prototype a clean-room `gfx90a` last-work-group atomic piece-counter in-kernel split-KV merge (replacing separate `flash_attn_combine_results`) and review `llm.asm` separate `Q8_0` scale/quants planes + fused GDN epilogue against live MI210 `gdn-sublayer` fusion; record source/target shape, dtype, strides, and dispatch (`Transfer law`, `intake-4210`) with target-shape matched A/B.",
          "acceptance": "Clean-room gfx90a prototype or layout audit records exact shape/dtype/stride metadata, bit-exact/tolerance parity, and paired MI210 ABBA latency."
        }
      ]
    },
    "D02-A2": {
      "required_outcome": "Record the measured GQA-sharing law (1-10% at 8K chunks, 1.37-3.14x at 16 tokens) as external confirmation of the fattn-gqa-verify design for short DFlash2/MTP verify chunks. No new work.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under K1: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D02-A3": {
      "required_outcome": "Note that plasm (intake-3816) moved to the ROCm org with unchanged numbers and no gfx90a target. Two caveats: INT8 MFMA has the same peak as fp16 MFMA on gfx90a, and a 272 MiB CPU drafter does not fit the 192 MiB of per-CCD L3 on the 48T :8074 NPS4 slice.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M1: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D02-A4": {
      "required_outcome": "Keep the two-stage bit-plane Q8_0 LM head as the reopen candidate for the dropped LM-head screen probe. It differs by needing no proxy copy. Reopen only if a profile shows the Qwen4 head above ~15% of a verify step on MI210.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M1: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D02-A5": {
      "required_outcome": "Track the compacted pooled-only indexer ring plus mmap cold-KV LRU slab as a pattern for any future >1M QSA context work on MI210. No current lane needs it.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M2: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D02-A6": {
      "required_outcome": "Decline amda: no live gfx90a run, a self-reported regression on Qwen4-35B-A3B Q8_0, and xGMI collectives our PCIe-only MI210 pair cannot use.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: amda has no live gfx90a run, self-reported regression on Qwen4 35B Q8_0, and relies on xGMI collectives unavailable on PCIe MI210: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D02-A7": {
      "required_outcome": "Record EXL3-KFC as format-compatible in principle with our gfx90a mixed-K/half-bit EXL3 dispatch. Do not schedule a Qwen4-35B EXL3 KLD replication, because low-bit work is limited to the current lanes, unless the operator re-scopes.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M1: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D03-A1": {
      "required_outcome": "For the next bounded manual candidate evaluation, compare stock/current champion, final configuration, and final configuration with candidate kernels removed in fresh processes and rotated order. Include concurrency 1, the selected production load, and 64 as a held-out load; record quality failures and abstentions, with no autonomous-loop restart.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['AKX-LACHESIS-LITMUS-AND-SENTRYWARD-1'] with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AKX-LACHESIS-LITMUS-AND-SENTRYWARD-1",
          "task_text": "- [ ] **AKX-LACHESIS-LITMUS-AND-SENTRYWARD-1** [non-inference] Upgrade `AKX` manual verification receipts with `Hyperloom` 3-arm stock/final/final-minus-kernel ablation (`intake-4179`) and `Lachesis` metadata (compiled-artifact identity, theorem/model revision, modified-vs-original status, numeric domain, `intake-4180`), add bounded `gfx90a` release/acquire publication and LDS-buffer reuse litmus fixtures with weakened-order failure controls (`intake-4181`), and inspect `gpu-verifier/sentryward` (`intake-4237`) PTX event/witness architecture to design an advisory AMD completion/issue-spacing adapter with explicit unsupported outcomes (AutoKernel autonomous loop stays HARD-HELD).",
          "acceptance": "Extended AKX receipt schema, gfx90a litmus fixtures (including weakened-order fail test), and SentryWard AMD adapter spec pass targeted pytest."
        }
      ]
    },
    "D03-A2": {
      "required_outcome": "Extend the manual verification receipt contract with exact compiled-artifact identity, theorem/model revision, modified-versus-original status, numeric domain and occupancy/fairness assumptions. Reuse existing receipt and MegaVerify-HIP consumers; do not mark the closed hazard gate as a formal proof.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['AKX-LACHESIS-LITMUS-AND-SENTRYWARD-1'] with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AKX-LACHESIS-LITMUS-AND-SENTRYWARD-1",
          "task_text": "- [ ] **AKX-LACHESIS-LITMUS-AND-SENTRYWARD-1** [non-inference] Upgrade `AKX` manual verification receipts with `Hyperloom` 3-arm stock/final/final-minus-kernel ablation (`intake-4179`) and `Lachesis` metadata (compiled-artifact identity, theorem/model revision, modified-vs-original status, numeric domain, `intake-4180`), add bounded `gfx90a` release/acquire publication and LDS-buffer reuse litmus fixtures with weakened-order failure controls (`intake-4181`), and inspect `gpu-verifier/sentryward` (`intake-4237`) PTX event/witness architecture to design an advisory AMD completion/issue-spacing adapter with explicit unsupported outcomes (AutoKernel autonomous loop stays HARD-HELD).",
          "acceptance": "Extended AKX receipt schema, gfx90a litmus fixtures (including weakened-order fail test), and SentryWard AMD adapter spec pass targeted pytest."
        }
      ]
    },
    "D03-A3": {
      "required_outcome": "Add bounded gfx90a litmus fixtures for release/acquire publication and LDS-buffer reuse to the existing HIP contract corpus, with a weakened-order failure control and matched-delay control when empirically exercised. Freeze expected model outcomes before the held-out hardware window.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['AKX-LACHESIS-LITMUS-AND-SENTRYWARD-1'] with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AKX-LACHESIS-LITMUS-AND-SENTRYWARD-1",
          "task_text": "- [ ] **AKX-LACHESIS-LITMUS-AND-SENTRYWARD-1** [non-inference] Upgrade `AKX` manual verification receipts with `Hyperloom` 3-arm stock/final/final-minus-kernel ablation (`intake-4179`) and `Lachesis` metadata (compiled-artifact identity, theorem/model revision, modified-vs-original status, numeric domain, `intake-4180`), add bounded `gfx90a` release/acquire publication and LDS-buffer reuse litmus fixtures with weakened-order failure controls (`intake-4181`), and inspect `gpu-verifier/sentryward` (`intake-4237`) PTX event/witness architecture to design an advisory AMD completion/issue-spacing adapter with explicit unsupported outcomes (AutoKernel autonomous loop stays HARD-HELD).",
          "acceptance": "Extended AKX receipt schema, gfx90a litmus fixtures (including weakened-order fail test), and SentryWard AMD adapter spec pass targeted pytest."
        }
      ]
    },
    "D03-A4": {
      "required_outcome": "Retain the schedule-independent phase/completion analysis as a design lead; reconsider concrete adapter scope when a machine-anchorable primary source and complete sections/appendices are retained. Preserve strong-memory and real-arithmetic exclusions, and keep paper performance numbers out of activation criteria.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M3: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D03-A5": {
      "required_outcome": "Prepare a gfx90a experimental design for llm.asm-style separate Q8_0 scale/quants cache planes plus single-split attention and wave-private selection, against current qsa-sparse rather than a dense FP16 baseline. Require write/read/copy/state-parity accounting and wave64/store-completion review before a bounded v14 smoke; no serving-format change in this dive.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['HIP-FA-SPLITKV-MERGE-AND-LAYOUT-1'] with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "HIP-FA-SPLITKV-MERGE-AND-LAYOUT-1",
          "task_text": "- [ ] **HIP-FA-SPLITKV-MERGE-AND-LAYOUT-1** [inference] After inspecting ROCm `vllm` `csrc/rocm` RDNA attention source directly (`vllm#67445` declined for direct port), prototype a clean-room `gfx90a` last-work-group atomic piece-counter in-kernel split-KV merge (replacing separate `flash_attn_combine_results`) and review `llm.asm` separate `Q8_0` scale/quants planes + fused GDN epilogue against live MI210 `gdn-sublayer` fusion; record source/target shape, dtype, strides, and dispatch (`Transfer law`, `intake-4210`) with target-shape matched A/B.",
          "acceptance": "Clean-room gfx90a prototype or layout audit records exact shape/dtype/stride metadata, bit-exact/tolerance parity, and paired MI210 ABBA latency."
        }
      ]
    },
    "D03-A6": {
      "required_outcome": "Review llm.asm fused GDN epilogue and state-column layout against existing MI210 gdn-sublayer fusion; retain only a demonstrable layout or traffic delta. Preserve state rollback, verify/tree dispatch and byte/numeric parity; fusion already present is not a new speedup.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['HIP-FA-SPLITKV-MERGE-AND-LAYOUT-1'] with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "HIP-FA-SPLITKV-MERGE-AND-LAYOUT-1",
          "task_text": "- [ ] **HIP-FA-SPLITKV-MERGE-AND-LAYOUT-1** [inference] After inspecting ROCm `vllm` `csrc/rocm` RDNA attention source directly (`vllm#67445` declined for direct port), prototype a clean-room `gfx90a` last-work-group atomic piece-counter in-kernel split-KV merge (replacing separate `flash_attn_combine_results`) and review `llm.asm` separate `Q8_0` scale/quants planes + fused GDN epilogue against live MI210 `gdn-sublayer` fusion; record source/target shape, dtype, strides, and dispatch (`Transfer law`, `intake-4210`) with target-shape matched A/B.",
          "acceptance": "Clean-room gfx90a prototype or layout audit records exact shape/dtype/stride metadata, bit-exact/tolerance parity, and paired MI210 ABBA latency."
        }
      ]
    },
    "D03-A7": {
      "required_outcome": "Keep CPU 4 KiB page-permutation adapters and bit-sliced truth-table classifiers as candidate mechanisms: quantify model-specific training, quantized-page validity, NUMA/TLB switching and classifier accuracy before promotion. CPU VPTERNLOGD and GPU Boolean decomposition have different costs; no current LLM throughput gain is established.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under K1: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D03-A8": {
      "required_outcome": "Preserve codec arithmetic, checksum-constrained candidate recovery and the texture experiment negative result as knowledge. No current decode operator or recovery incident establishes an immediate deployment consumer; the transferable fused-baseline and futility rules are covered by D03-A1.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under K1: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D04-A1": {
      "required_outcome": "Prepare an experimental Qwen4/DS41F router-union replay with unpruned target, core-only CoPrune and residency-aware CoPrune-Cost arms; log per-layer unique experts, actual DDR/HBM bytes, CPU expert execution, PCIe traffic and full-denominator task changes before any end-to-end claim.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['SPEC-LUCKYSPEC-COPRUNE-REPLAY-1'] with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "SPEC-LUCKYSPEC-COPRUNE-REPLAY-1",
          "task_text": "- [ ] **SPEC-LUCKYSPEC-COPRUNE-REPLAY-1** [non-inference] Run an offline Qwen4/DS41F router-union replay (`LuckySpec`, `intake-4184`) comparing unpruned target, core-only `CoPrune`, and residency-aware `CoPrune-Cost` arms (logging per-layer unique experts, actual DDR/HBM bytes, CPU expert execution, PCIe traffic, and full-denominator task changes); keep `DriftGuard` approximate acceptance relaxation strictly separated and default-off behind protected-token, tool-span, JSON, and code controls.",
          "acceptance": "Offline replay receipt reports unique-expert/byte reductions and full-denominator task impact across all three arms with DriftGuard isolated."
        }
      ]
    },
    "D04-A2": {
      "required_outcome": "Prototype DriftGuard separately from pruning with protected-token and tool-span controls plus exact-verifier baseline; retain default-off approximate mode and require independent held-out correctness/JSON/code gates before activation.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['SPEC-LUCKYSPEC-COPRUNE-REPLAY-1'] with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "SPEC-LUCKYSPEC-COPRUNE-REPLAY-1",
          "task_text": "- [ ] **SPEC-LUCKYSPEC-COPRUNE-REPLAY-1** [non-inference] Run an offline Qwen4/DS41F router-union replay (`LuckySpec`, `intake-4184`) comparing unpruned target, core-only `CoPrune`, and residency-aware `CoPrune-Cost` arms (logging per-layer unique experts, actual DDR/HBM bytes, CPU expert execution, PCIe traffic, and full-denominator task changes); keep `DriftGuard` approximate acceptance relaxation strictly separated and default-off behind protected-token, tool-span, JSON, and code controls.",
          "acceptance": "Offline replay receipt reports unique-expert/byte reductions and full-denominator task impact across all three arms with DriftGuard isolated."
        }
      ]
    },
    "D04-A3": {
      "required_outcome": "Propose a capped 5\u201315 G4-h Colab Qwen4 DSpruce correction-head pilot against current DFlash2: fixed backbone first, recurrent shortlist plus tail mass, then a small joint-fit arm only if useful; export/load/row parity and held-out throughput decide continuation.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['COLAB-DSPRUCE-CORRECTION-HEAD-PILOT-1'] with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-DSPRUCE-CORRECTION-HEAD-PILOT-1",
          "task_text": "- [ ] **COLAB-DSPRUCE-CORRECTION-HEAD-PILOT-1** [non-inference] Capped `5-15 G4-h` Colab Qwen4-35B-A3B `DSpruce` shortlist-restricted serial correction-head pilot (`intake-4185`) vs current DFlash2: fixed backbone first, recurrent shortlist plus tail mass, then a small joint-fit arm only if useful; package in `scripts/colab_prep/` with 24h Drive checkpointing and gate continuation on export/load/row parity plus local MI210 held-out mean acceptance length, acceptance rate, and tok/s (requires explicit operator approval; moves committed Colab INF-89 ceiling from `9-19` to `14-34 G4-h`).",
          "acceptance": "Packaged colab_prep manifest passes validate_colab_package.py; after off-host run, local MI210 receipt files parity, acceptance, and tok/s GO/DROP."
        }
      ]
    },
    "D04-A4": {
      "required_outcome": "Compare existing AK-DTREE attention cost and masks with PDF-described prefix/suffix LSE decomposition using a fixed drafter and tree; author an experimental equivalent-attention microprobe after provenance repair, without treating PDF speedups as anchored evidence.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['SPEC-RETREE-AND-OCYROE-PROBE-1'] with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "SPEC-RETREE-AND-OCYROE-PROBE-1",
          "task_text": "- [ ] **SPEC-RETREE-AND-OCYROE-PROBE-1** [non-inference] Build an offline evaluation comparing `ReTree` (`Adamlong3/ReTree`, `intake-4187`/`4239`) default-off sibling-branch recovery against exact `AK-DTREE` output (frozen config-keyed history, pre-update frequency snapshots, stop/syntax guards, absolute probability floor, one recovery/round, GDN rollback parity; do not assume target equivalence), and compare `Ocyroe` prefix/suffix LSE decomposition masks vs `AK-DTREE` in a microprobe using verified provenance only.",
          "acceptance": "Offline replay + parity tests report exact vs guidance-only vs recovery-only vs combined acceptance at equal nodes and verify stop/GDN rollback safety."
        }
      ]
    },
    "D04-A5": {
      "required_outcome": "Retain full-trajectory uniform anchors and fixed base-head auxiliary supervision as candidate distillation arms after a substantive HTML/repo anchor is obtained; no Ocyroe numerical result enters the committed Colab budget.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M2: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D04-A6": {
      "required_outcome": "Prepare a default-off ReTree sibling-recovery arm in AK-DTREE with frozen configuration-keyed history, pre-update frequency snapshots, stop/syntax guards, an absolute probability floor and one recovery per round; compare exact, guidance-only, recovery-only and combined policies at equal nodes.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['SPEC-RETREE-AND-OCYROE-PROBE-1'] with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "SPEC-RETREE-AND-OCYROE-PROBE-1",
          "task_text": "- [ ] **SPEC-RETREE-AND-OCYROE-PROBE-1** [non-inference] Build an offline evaluation comparing `ReTree` (`Adamlong3/ReTree`, `intake-4187`/`4239`) default-off sibling-branch recovery against exact `AK-DTREE` output (frozen config-keyed history, pre-update frequency snapshots, stop/syntax guards, absolute probability floor, one recovery/round, GDN rollback parity; do not assume target equivalence), and compare `Ocyroe` prefix/suffix LSE decomposition masks vs `AK-DTREE` in a microprobe using verified provenance only.",
          "acceptance": "Offline replay + parity tests report exact vs guidance-only vs recovery-only vs combined acceptance at equal nodes and verify stop/GDN rollback safety."
        }
      ]
    },
    "D04-A7": {
      "required_outcome": "Prepare a bounded released-Ouro LoopMax feasibility/quality screen on MI210 BF16 and Zen 5 using the same full-depth target AR, direct verification and shallow-gated extension; include incumbent small-model role baseline and preserve real proposal distributions/rollback before timing.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M4: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D04-A8": {
      "required_outcome": "Adopt tier-matched output-length accounting and M=1 versus multirow fixed-reduction parity as experimental kernel evaluation patterns; estimate a gfx90a BF16/INT4 port rather than importing Ada FP8 instructions or assuming its throughput transfers.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M4: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D04-A9": {
      "required_outcome": "Include full-depth and whole-loop-reduction controls in any looped-model screen before layer skipping; preserve per-task scores including SciQ/knowledge, perplexity and held-out generation quality, and measure latency instead of equating layer-run savings with speed.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M4: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D04-A10": {
      "required_outcome": "Re-encounter only: preserve the existing zero-Colab local released-27B SoloSpec prototype and >=1.15x DFlash2 gate; do not duplicate its box or unblock custom Qwen4 training from a repository listing.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M1: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D04-A11": {
      "required_outcome": "Re-encounter only: review the refreshed LiteTree stop/control/seed tests as parity fixtures for the existing prototype; preserve causal read-only GDN scratch and the correction that Model Optimizer PR 3712 is an evaluator, not the trainer.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['DF2-SURVIVAL-CUTOFF-AND-REPLAY-1'] with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "DF2-SURVIVAL-CUTOFF-AND-REPLAY-1",
          "task_text": "- [ ] **DF2-SURVIVAL-CUTOFF-AND-REPLAY-1** [inference] Extend `common/speculative.cpp:1738` cost-aware SpecFit stopping (preserving sunk draft cost) to Qwen4 DFlash2 via held-out depth/concurrency survival calibration; audit existing local `rs_replay` (`src/llama-memory-recurrent.cpp:422/443/1259`, `src/models/qwen4exp.cpp:1859`) chain-verify vs snapshots before any ReplaySSM port (keeping tree verify strictly on snapshot slots per `:1248`), and review refreshed SoloSpec `LiteTree` stop/control/seed parity fixtures (`intake-4053`).",
          "acceptance": "Held-out survival calibration beats fixed depth on committed tok/cycle, chain-replay parity passes (tree snapshots untouched), and LiteTree fixtures pass."
        }
      ]
    },
    "D05-A1": {
      "required_outcome": "Record InferGen's joint-recoverability rule (prefix hit only at positions in the intersection of KV-truncatable and GDN-snapshot sets) as the reference statement of our existing hybrid prefix-cache contract and add it as an offline unit-test invariant if one is missing; no port of the compiler (PyTorch/vLLM, NVIDIA-only).",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M2: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D05-A2": {
      "required_outcome": "Queue a SpillKV dual-mode-awakening smoke (GDN LoRA r16 + decay unfreeze, <=400 steps, <=4 G4-h) strictly behind the PHOTON smoke and only on a Qwen4 hybrid base, after confirming github.com/Yingming-Mao/SpillKV ships the trainer; adds 0 h to the current committed ceiling.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M2: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D05-A3": {
      "required_outcome": "Decline the 2-6 G4-h ilogs research item: storage of logs is not a bottleneck, there is no ROCm path, and its copy-drafting idea is already covered by suffix-v5; keep zstd for journals.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: log storage is not a bottleneck, ilogs has no ROCm path, and copy drafting is already covered by suffix v5; keep zstd and spend 0 Colab hours: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D05-A4": {
      "required_outcome": "Monitor Frames: when the orchestrator calls hosted APIs, log cache-write share and reset cause per call instead of hit rate; locally, treat byte-stable system/tool prefixes as a slot-reuse requirement. Cite no Frames numbers (stage1-unverified PDF).",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M2: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D06-A1": {
      "required_outcome": "On an experimental candidate, reuse local recurrent replay and compare chain verify against snapshots before any new ReplaySSM port. Keep tree verify on snapshot slots and require reject/cache/concurrent parity.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['DF2-SURVIVAL-CUTOFF-AND-REPLAY-1'] with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "DF2-SURVIVAL-CUTOFF-AND-REPLAY-1",
          "task_text": "- [ ] **DF2-SURVIVAL-CUTOFF-AND-REPLAY-1** [inference] Extend `common/speculative.cpp:1738` cost-aware SpecFit stopping (preserving sunk draft cost) to Qwen4 DFlash2 via held-out depth/concurrency survival calibration; audit existing local `rs_replay` (`src/llama-memory-recurrent.cpp:422/443/1259`, `src/models/qwen4exp.cpp:1859`) chain-verify vs snapshots before any ReplaySSM port (keeping tree verify strictly on snapshot slots per `:1248`), and review refreshed SoloSpec `LiteTree` stop/control/seed parity fixtures (`intake-4053`).",
          "acceptance": "Held-out survival calibration beats fixed depth on committed tok/cycle, chain-replay parity passes (tree snapshots untouched), and LiteTree fixtures pass."
        }
      ]
    },
    "D06-A2": {
      "required_outcome": "Prototype a compact GPU DFlash2 draft-only vocabulary head with full target verification and explicit token-ID remapping, reusing the MTP subhead contract where compatible. Benchmark code and prose separately without MXFP8.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['DF2-COMPACT-VOCAB-SUBHEAD-1'] with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "DF2-COMPACT-VOCAB-SUBHEAD-1",
          "task_text": "- [ ] **DF2-COMPACT-VOCAB-SUBHEAD-1** [inference] Prototype a device-resident compact DFlash2 draft-only vocabulary head (inspired by Lean v3's 49,152/248,320 = 19.8% row subset, using incumbent Q4/Q8/BF16 with NO MXFP8; note `src/llama-mtp-vocab.cpp:130-143` refuses device/repacked heads and `src/models/dflash.cpp:1450-1461` projects full target head) with explicit token-ID remapping and full-vocabulary target verification; benchmark code, prose, rare identifiers, multilingual, and constrained output separately.",
          "acceptance": "Lossless full-vocabulary target verification passes and paired MI210 receipt reports code/prose/rare-ID acceptance and head latency."
        }
      ]
    },
    "D06-A3": {
      "required_outcome": "Extend existing cost-aware stopping to Qwen4 DFlash2 using held-out survival calibration by depth and concurrency; include sunk draft cost and full-vocabulary target checks. Compare fixed depth, current stopping and fitted cutoff before considering activation.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['DF2-SURVIVAL-CUTOFF-AND-REPLAY-1'] with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "DF2-SURVIVAL-CUTOFF-AND-REPLAY-1",
          "task_text": "- [ ] **DF2-SURVIVAL-CUTOFF-AND-REPLAY-1** [inference] Extend `common/speculative.cpp:1738` cost-aware SpecFit stopping (preserving sunk draft cost) to Qwen4 DFlash2 via held-out depth/concurrency survival calibration; audit existing local `rs_replay` (`src/llama-memory-recurrent.cpp:422/443/1259`, `src/models/qwen4exp.cpp:1859`) chain-verify vs snapshots before any ReplaySSM port (keeping tree verify strictly on snapshot slots per `:1248`), and review refreshed SoloSpec `LiteTree` stop/control/seed parity fixtures (`intake-4053`).",
          "acceptance": "Held-out survival calibration beats fixed depth on committed tok/cycle, chain-replay parity passes (tree snapshots untouched), and LiteTree fixtures pass."
        }
      ]
    },
    "D06-A4": {
      "required_outcome": "Prepare an attention-delta GGUF candidate against the exact local Qwen4 revision, separate from expert quant changes, and evaluate task correctness plus total reasoning tokens and drafter acceptance before any promotion.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['MODEL-QWEN4-VARIANT-SCREEN-PREP-1'] with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/model-evaluation-queue.md",
          "task_id": "MODEL-QWEN4-VARIANT-SCREEN-PREP-1",
          "task_text": "- [ ] **MODEL-QWEN4-VARIANT-SCREEN-PREP-1** [non-inference] Prepare an offline conversion/load/metadata parity checklist for three optional Qwen4 variant candidates without triggering training: (a) `Lean v3` attention-delta (`base + 1.15*(Swift-base)`, `intake-4197`) isolated from expert quant changes, (b) `Qwen4-HyperAlignment` scale-1.0 LoRA (`intake-4200`) with base-vs-adapter DFlash2 interactive/MTP batch check and refusal recheck, and (c) `TableFree` Q3/Q4 GGUF (`intake-4201`, -22.9 pp TriviaQA drop) evaluated on both closed-book trivia and retrieval-grounded tasks, explicitly retaining the separate **graphene side-quest** footprint/ABI/thermal carryover (do not claim phone fit).",
          "acceptance": "Offline screening spec + metadata checklist cover all three variants with parity/KLD/grounding gates and separate graphene carryover record."
        }
      ]
    },
    "D06-A5": {
      "required_outcome": "Prepare an offline compression-evidence comparison: obtain codebook/codec specification and paired reference logits for the exact DS41F-1214 target before a CPU AVX-512 or gfx90a decoder prototype. Record host Engram bytes, true device capacity and KLD; do not equate signatures or benchmark subsets with fidelity.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['DS41F-1214-GAP-96T-DSPARK-PREP-1'] with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
          "task_id": "DS41F-1214-GAP-96T-DSPARK-PREP-1",
          "task_text": "- [ ] **DS41F-1214-GAP-96T-DSPARK-PREP-1** [non-inference] Prepare matched local `DS41F-1214 AD-MXFP4+LoRA` benchmark inputs and scripts for `48T` vs `96T` (mandatory DIMM A-F thermal logging enforcing the stricter 80 C DS41 stop), plain vs compatible `1214` DSpark drafter (retaining older Nov 30 `1017` receipts as feasibility evidence only, never `1214` performance), and matched `np1/2/4/8/16` latency + steady-vs-whole-run aggregate accounting; separately compile an offline `MaxCrush` (`intake-4199`) compression-evidence packet requesting codec/codebook spec and paired reference logits for exact `DS41F-1214` (accounting for 91.47-94.02 GiB VRAM + 24.32 GiB host Engram RAM; does not fit on one 64 GiB MI210). Keep all `intake-4230` EXO inline claims strictly quarantined.",
          "acceptance": "Offline 1214 comparison harness + DIMM A-F 80 C guard + MaxCrush codec-evidence checklist pass dry-run tests with zero live stack impact."
        }
      ]
    },
    "D06-A6": {
      "required_outcome": "Prepare a scale-1.0 adapter compatibility screen on the local target with conversion/load parity, capability/JSON/tool controls, and base-versus-adapter DFlash2 interactive/MTP batch acceptance and latency. Higher scales remain unselected absent capability evidence.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['MODEL-QWEN4-VARIANT-SCREEN-PREP-1'] with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/model-evaluation-queue.md",
          "task_id": "MODEL-QWEN4-VARIANT-SCREEN-PREP-1",
          "task_text": "- [ ] **MODEL-QWEN4-VARIANT-SCREEN-PREP-1** [non-inference] Prepare an offline conversion/load/metadata parity checklist for three optional Qwen4 variant candidates without triggering training: (a) `Lean v3` attention-delta (`base + 1.15*(Swift-base)`, `intake-4197`) isolated from expert quant changes, (b) `Qwen4-HyperAlignment` scale-1.0 LoRA (`intake-4200`) with base-vs-adapter DFlash2 interactive/MTP batch check and refusal recheck, and (c) `TableFree` Q3/Q4 GGUF (`intake-4201`, -22.9 pp TriviaQA drop) evaluated on both closed-book trivia and retrieval-grounded tasks, explicitly retaining the separate **graphene side-quest** footprint/ABI/thermal carryover (do not claim phone fit).",
          "acceptance": "Offline screening spec + metadata checklist cover all three variants with parity/KLD/grounding gates and separate graphene carryover record."
        }
      ]
    },
    "D06-A7": {
      "required_outcome": "Prepare TableFree Q3/Q4 comparison against current Q4_K_M with closed-book trivia, retrieval/tool-grounded tasks, vision, and MTP/DFlash2 checks. Retain the graphene side-quest as a separate footprint/ABI/thermal feasibility study, without claiming phone fit.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['MODEL-QWEN4-VARIANT-SCREEN-PREP-1'] with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/model-evaluation-queue.md",
          "task_id": "MODEL-QWEN4-VARIANT-SCREEN-PREP-1",
          "task_text": "- [ ] **MODEL-QWEN4-VARIANT-SCREEN-PREP-1** [non-inference] Prepare an offline conversion/load/metadata parity checklist for three optional Qwen4 variant candidates without triggering training: (a) `Lean v3` attention-delta (`base + 1.15*(Swift-base)`, `intake-4197`) isolated from expert quant changes, (b) `Qwen4-HyperAlignment` scale-1.0 LoRA (`intake-4200`) with base-vs-adapter DFlash2 interactive/MTP batch check and refusal recheck, and (c) `TableFree` Q3/Q4 GGUF (`intake-4201`, -22.9 pp TriviaQA drop) evaluated on both closed-book trivia and retrieval-grounded tasks, explicitly retaining the separate **graphene side-quest** footprint/ABI/thermal carryover (do not claim phone fit).",
          "acceptance": "Offline screening spec + metadata checklist cover all three variants with parity/KLD/grounding gates and separate graphene carryover record."
        }
      ]
    },
    "D06-A8": {
      "required_outcome": "Prepare a bounded Factorio pilot with a frozen world manifest, deterministic no-change/failure controls and isolated verifier, preserving local 60-task T4 scores separately. Borrow missing-as-failure and unseen replay patterns; propose a separate T5 lane rather than replacing T4.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['EVAL-FACTORIO-T5-VERIFIER-PILOT-1'] with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/eval-tower-program.md",
          "task_id": "EVAL-FACTORIO-T5-VERIFIER-PILOT-1",
          "task_text": "- [ ] **EVAL-FACTORIO-T5-VERIFIER-PILOT-1** [non-inference] Keep the local 60-task T4 baseline (44/60 = 73.3%) intact and prepare a bounded **separate T5** two-world FactorioBench (`intake-4202`) verifier/adapter pilot spec (one circuits + one repair world, frozen world manifest/save hash, deterministic no-change/failure controls, isolated headless unseen-shift replay, missing-as-failure strict export); resolve `tier_specs.py:679-690` T5 registration and local 60-task T4 manifest provenance without provisioning Factorio licenses or running 6h rollouts until pilot passes.",
          "acceptance": "Two-world T5 verifier/adapter spec + deterministic no-change control test pass offline with local T4 baseline provenance documented."
        }
      ]
    },
    "D06-A9": {
      "required_outcome": "Prepare local DS41F-1214 48T-versus-96T and plain-versus-compatible-DSpark comparison inputs, including DIMM A-F telemetry and parallel-slot latency/aggregate controls. Reuse older 1017 receipts only as feasibility evidence, never as current 1214 performance.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['DS41F-1214-GAP-96T-DSPARK-PREP-1'] with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
          "task_id": "DS41F-1214-GAP-96T-DSPARK-PREP-1",
          "task_text": "- [ ] **DS41F-1214-GAP-96T-DSPARK-PREP-1** [non-inference] Prepare matched local `DS41F-1214 AD-MXFP4+LoRA` benchmark inputs and scripts for `48T` vs `96T` (mandatory DIMM A-F thermal logging enforcing the stricter 80 C DS41 stop), plain vs compatible `1214` DSpark drafter (retaining older Nov 30 `1017` receipts as feasibility evidence only, never `1214` performance), and matched `np1/2/4/8/16` latency + steady-vs-whole-run aggregate accounting; separately compile an offline `MaxCrush` (`intake-4199`) compression-evidence packet requesting codec/codebook spec and paired reference logits for exact `DS41F-1214` (accounting for 91.47-94.02 GiB VRAM + 24.32 GiB host Engram RAM; does not fit on one 64 GiB MI210). Keep all `intake-4230` EXO inline claims strictly quarantined.",
          "acceptance": "Offline 1214 comparison harness + DIMM A-F 80 C guard + MaxCrush codec-evidence checklist pass dry-run tests with zero live stack impact."
        }
      ]
    },
    "D06-A10": {
      "required_outcome": "Keep EXO performance numbers quarantined until the original post/screenshot and exact quant, prompts, token counts, concurrency accounting, link telemetry and raw outputs are captured; this evidence trigger does not block the independent local gap work.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M2: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D07-A1": {
      "required_outcome": "GateLog-style single-row-per-turn session log has no consumer on the single-host stack; record knowledge only and reopen if a multi-host or serverless orchestrator is planned.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under K1: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D07-A2": {
      "required_outcome": "Code Mode call cap and middle truncation already exist in codemode_guards.py behind a default-off flag; keep it off until a measured improvement on the CODEMODE A/B, and do not adopt Nanocode's JS-cell swarm layer.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M3: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D07-A3": {
      "required_outcome": "Do not cite Nanocode TB 4.1 pass rates as harness rankings: gaps are inside the CI, baselines ran on different infrastructure and Pi is stitched. Reuse the pattern of reporting first-attempt versus stitched rates and keeping errors in the denominator.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['HARNESS-DIAG-RAS-AND-NANOCODE-CI-1'] with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-DIAG-RAS-AND-NANOCODE-CI-1",
          "task_text": "- [ ] **HARNESS-DIAG-RAS-AND-NANOCODE-CI-1** [non-inference] Fold `2612.26833` routing/adherence/scope (RAS) conditions into the zero-GPU `HARNESS-FAILURE-CODE-TAGGER-1` pass and skill-trigger regression brief over saved traces, plus reuse `nanocode-eval-results` (`intake-4204`) raw-attempt CI/denominator reporting and `harness-leaderboard` (`intake-3599`) command-timeout / context-overflow / re-read-before-done audit checks (do NOT cite Nanocode TB 4.1 pass rates as harness rankings: gaps sit inside CI with a stitched Pi baseline).",
          "acceptance": "Extended offline tagger + CI-denominator audit script pass targeted pytest on saved traces with ruff clean."
        }
      ]
    },
    "D07-A4": {
      "required_outcome": "Prototype ICSL-style offer/pick/reward counters on SkillBank, which has a deprecated flag and effectiveness score but no offered/picked pruning rule; thresholds 5/10% and 3/0.3 are a starting point, validated offline only.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['SKILLBANK-ICSL-PRUNE-COUNTERS-1'] with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/routing-program.md",
          "task_id": "SKILLBANK-ICSL-PRUNE-COUNTERS-1",
          "task_text": "- [ ] **SKILLBANK-ICSL-PRUNE-COUNTERS-1** [non-inference] Add `ICSL`-style (`intake-4205`) `offered`, `picked`, and `reward` counters to `SkillBank` (which currently has `deprecated` and `effectiveness` score but no offered/picked eviction rule), referencing `icsl-skill-distill` `SkillStats` without assuming unablated no-harm; gate any actual pruning threshold on an offline A/B replay over saved orchestrator traces.",
          "acceptance": "Counter schema + offline replay A/B script pass targeted pytest with zero mutation to live SkillBank eviction until replay clears."
        }
      ]
    },
    "D07-A5": {
      "required_outcome": "Use the repo's SkillStats pruning only as a reference; its no-harm pruning claim has no ablation backing, so require an A/B on the live skill-efficacy test before any eviction.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M3: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D07-A6": {
      "required_outcome": "Fold the routing/adherence/scope conditions into the zero-GPU HARNESS-FAILURE-CODE-TAGGER-1 pass and the skill-trigger regression brief, computed from saved traces; the tagger test file does not exist yet.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['HARNESS-DIAG-RAS-AND-NANOCODE-CI-1'] with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-DIAG-RAS-AND-NANOCODE-CI-1",
          "task_text": "- [ ] **HARNESS-DIAG-RAS-AND-NANOCODE-CI-1** [non-inference] Fold `2612.26833` routing/adherence/scope (RAS) conditions into the zero-GPU `HARNESS-FAILURE-CODE-TAGGER-1` pass and skill-trigger regression brief over saved traces, plus reuse `nanocode-eval-results` (`intake-4204`) raw-attempt CI/denominator reporting and `harness-leaderboard` (`intake-3599`) command-timeout / context-overflow / re-read-before-done audit checks (do NOT cite Nanocode TB 4.1 pass rates as harness rankings: gaps sit inside CI with a stitched Pi baseline).",
          "acceptance": "Extended offline tagger + CI-denominator audit script pass targeted pytest on saved traces with ruff clean."
        }
      ]
    },
    "D07-A7": {
      "required_outcome": "Treat the don't-overthink and Verify Before Write prompts as prompt_cue arms under the three-budget rule on the live Qwen4-35B-A3B, not as a result; six tasks from one author is not evidence.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['PROMPT-VERIFY-BEFORE-WRITE-AB-1'] with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/context-and-token-economy.md",
          "task_id": "PROMPT-VERIFY-BEFORE-WRITE-AB-1",
          "task_text": "- [ ] **PROMPT-VERIFY-BEFORE-WRITE-AB-1** [inference] Evaluate `Verify Before Write` vs concise `don't overthink` vs baseline as `prompt_cue` arms under the three-budget rule on Qwen4-35B-A3B (`:8070`) and DS41F-1214 (`:8074`), reporting full-denominator accuracy, thinking tokens, wall time, and timeout rate (treating `intake-4229` solely as an unverified prompt template with zero inline benchmark claims relied upon).",
          "acceptance": "Paired three-budget A/B receipt reports accuracy, thinking tokens, wall time, and timeout rate on frozen T2/T3 suites with GO/DROP verdict."
        }
      ]
    },
    "D08-A1": {
      "required_outcome": "On a permitted small quantized-base adapter workload, inspect whether any trained or exported tensor undergoes low-precision rounding. If so, compare seeded stochastic versus nearest sync or export with matched held-out metrics, memory and resume; retain frozen-base control.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['COLAB-GRAD-ACCUM-TOKEN-NORM-AUDIT-1'] with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-GRAD-ACCUM-TOKEN-NORM-AUDIT-1",
          "task_text": "- [ ] **COLAB-GRAD-ACCUM-TOKEN-NORM-AUDIT-1** [non-inference] Audit SFT and distillation scripts for global supervised-token loss normalization across gradient accumulation (starting with `epyc-inference-research/scripts/benchmark/memento_sft.py:811`, which divides a per-micro-batch HF mean loss; verify or fix to divide summed token loss by total accumulated supervised tokens), and inspect `scripts/colab_prep/` quantized-base adapter workloads for low-precision rounding sites to prepare a seeded stochastic-rounding vs RTN parity comparator (`intake-4209`) at `0` added Colab G4-h.",
          "acceptance": "Audit receipt + unit test verifying unequal-length micro-batch gradient equivalence and stochastic-rounding site inventory pass with 0 Colab G4-h added."
        }
      ]
    },
    "D08-A2": {
      "required_outcome": "Record source and target shape, dtype, strides and dispatch for experimental kernels; run target-shape correctness and matched A/B before transfer. CPU emulation requires MI210 calibration and coverage reporting.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['HIP-FA-SPLITKV-MERGE-AND-LAYOUT-1'] with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "HIP-FA-SPLITKV-MERGE-AND-LAYOUT-1",
          "task_text": "- [ ] **HIP-FA-SPLITKV-MERGE-AND-LAYOUT-1** [inference] After inspecting ROCm `vllm` `csrc/rocm` RDNA attention source directly (`vllm#67445` declined for direct port), prototype a clean-room `gfx90a` last-work-group atomic piece-counter in-kernel split-KV merge (replacing separate `flash_attn_combine_results`) and review `llm.asm` separate `Q8_0` scale/quants planes + fused GDN epilogue against live MI210 `gdn-sublayer` fusion; record source/target shape, dtype, strides, and dispatch (`Transfer law`, `intake-4210`) with target-shape matched A/B.",
          "acceptance": "Clean-room gfx90a prototype or layout audit records exact shape/dtype/stride metadata, bit-exact/tolerance parity, and paired MI210 ABBA latency."
        }
      ]
    },
    "D08-A3": {
      "required_outcome": "Keep task rewrite and independent verifier as an offline design candidate; do not launch Qwen4 own-harness RL while the pilot remains NO_GO.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M2: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D08-A4": {
      "required_outcome": "Track BCA-trained model availability and reverse-order retrieval evaluation; require compatible weights, cache accounting and causal parity before an experimental port.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M2: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D09-A1": {
      "required_outcome": "Record only per Note 23: no Nemotron test planned.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under K1: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D09-A2": {
      "required_outcome": "Record only per Note 23; confidence-gated escalation already covered by in-house routing.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under K1: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D09-A3": {
      "required_outcome": "Record only: ROCm unsupported, no action.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: operator decision skips Nemotron 3.5 Decision 8B testing and ROCm is unsupported in SGLang cookbook: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D09-A4": {
      "required_outcome": "3D program synthesis outside stack scope.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: 3D CAD program synthesis from photos is outside the local serving and coding stack scope: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D09-A5": {
      "required_outcome": "No action; execution-grounded RL idea already known.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: 3D photo to Python synthesis paper is outside stack scope and execution grounded RL is already tracked: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D09-A6": {
      "required_outcome": "No action.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: companion 3D synthesis repository is outside stack scope: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D09-A7": {
      "required_outcome": "Video-diffusion sparse attention; MONITOR only if template-reconstruction of dropped blocks resurfaces for text sparse attention.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M4: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D10-A1": {
      "required_outcome": "Track as a firmware reverse-engineering case study; the ISA and exploit are Transmeta-specific.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under K1: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D10-A2": {
      "required_outcome": "Reuse phase-separated profiling questions with ROCm; RTX timings cannot be transferred to MI210.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under K1: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D10-A3": {
      "required_outcome": "Monitor for a browser media use case; WebGPU does not establish HIP or AVX-512 performance.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M4: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D10-A4": {
      "required_outcome": "Monitor peer transfers and measure HIP peer accessibility and topology before considering an MI210 port.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M4: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D10-A5": {
      "required_outcome": "Obtain the paper before evaluating its synchronization mechanism and suitability for PCIe-connected MI210 GPUs.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M4: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D10-A6": {
      "required_outcome": "If developing a gfx90a metric, validate MFMA counters and frequency normalization, and expose missing-sample denominators.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under K1: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D10-A7": {
      "required_outcome": "Record as a model-editing reference; retain behavioral safety and benign-quality evaluations before model intervention.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under K1: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D10-A8": {
      "required_outcome": "Monitor explicit source-expansion and model-locality disclosure patterns; existing hybrid retrieval does not prove graph or temporal parity.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M4: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D10-A9": {
      "required_outcome": "Monitor factorized low-bit research; revisit with model-specific training budget, compatible runtime and matched quality/latency controls.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M4: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D10-A10": {
      "required_outcome": "Monitor factorized low-bit research; revisit with model-specific training budget, compatible runtime and matched quality/latency controls.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M4: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D11-A1": {
      "required_outcome": "Audit SFT and distillation recipes for global-token loss normalization across gradient accumulation. Start with memento_sft.py:811, which divides a per-micro-batch HF mean loss. Confirm the denominator is the global supervised-token count, or log per-micro-batch token counts and show they are equal.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['COLAB-GRAD-ACCUM-TOKEN-NORM-AUDIT-1'] with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-GRAD-ACCUM-TOKEN-NORM-AUDIT-1",
          "task_text": "- [ ] **COLAB-GRAD-ACCUM-TOKEN-NORM-AUDIT-1** [non-inference] Audit SFT and distillation scripts for global supervised-token loss normalization across gradient accumulation (starting with `epyc-inference-research/scripts/benchmark/memento_sft.py:811`, which divides a per-micro-batch HF mean loss; verify or fix to divide summed token loss by total accumulated supervised tokens), and inspect `scripts/colab_prep/` quantized-base adapter workloads for low-precision rounding sites to prepare a seeded stochastic-rounding vs RTN parity comparator (`intake-4209`) at `0` added Colab G4-h.",
          "acceptance": "Audit receipt + unit test verifying unequal-length micro-batch gradient equivalence and stochastic-rounding site inventory pass with 0 Colab G4-h added."
        }
      ]
    },
    "D11-A2": {
      "required_outcome": "Record the looped-sublayer attribution explainer as background. Inkling 2 Mini is retired, so no interpretability work is planned.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under K1: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D11-A3": {
      "required_outcome": "Record the gradient-accumulation memory explainer as background. It repeats the standard activation-release model.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under K1: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "D11-A4": {
      "required_outcome": "Record the JEPA explainer as background. It adds nothing beyond the Dec 12 StepJEPA and TransLatent decline.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under K1: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "W1A-A1": {
      "required_outcome": "Monitor the follow-up per-device thread-control PR; only then screen virtual CPU devices as a NUMA node-local tensor split on EPYC NPS4. Current PR gives no NUMA pinning and no speed data.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M1: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "W1A-A2": {
      "required_outcome": "Do not port anything for gfx90a from this PR: RDNA WMMA tables and the unverified atomic merge are not applicable. If a split-KV merge is wanted, read the ROCm vllm csrc/rocm RDNA attention source directly first.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: vllm pull 67445 contains RDNA WMMA tables and omits the atomic merge; read ROCm csrc attention source directly instead: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "W1B-A1": {
      "required_outcome": "Inspect the PTX event and witness architecture against gfx90a completion and issue-spacing fixtures; design an advisory AMD adapter with explicit unsupported outcomes.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['AKX-LACHESIS-LITMUS-AND-SENTRYWARD-1'] with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AKX-LACHESIS-LITMUS-AND-SENTRYWARD-1",
          "task_text": "- [ ] **AKX-LACHESIS-LITMUS-AND-SENTRYWARD-1** [non-inference] Upgrade `AKX` manual verification receipts with `Hyperloom` 3-arm stock/final/final-minus-kernel ablation (`intake-4179`) and `Lachesis` metadata (compiled-artifact identity, theorem/model revision, modified-vs-original status, numeric domain, `intake-4180`), add bounded `gfx90a` release/acquire publication and LDS-buffer reuse litmus fixtures with weakened-order failure controls (`intake-4181`), and inspect `gpu-verifier/sentryward` (`intake-4237`) PTX event/witness architecture to design an advisory AMD completion/issue-spacing adapter with explicit unsupported outcomes (AutoKernel autonomous loop stays HARD-HELD).",
          "acceptance": "Extended AKX receipt schema, gfx90a litmus fixtures (including weakened-order fail test), and SentryWard AMD adapter spec pass targeted pytest."
        }
      ]
    },
    "W1B-A2": {
      "required_outcome": "Monitor the public release; only consider the capped Colab pilot after trainer, selector, weights, data and reproducible commands are public and inspected.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M2: grounded against llama.cpp@b50185a54, live /props (:8070/:8074), epyc-orchestrator@ab2f9aa3, and active handoffs.",
      "task_refs": []
    },
    "W1B-A3": {
      "required_outcome": "Evaluate recovery offline against exact AK-DTREE output and sampled distributions, including stop tokens and GDN rollback; do not assume target equivalence.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['SPEC-RETREE-AND-OCYROE-PROBE-1'] with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "SPEC-RETREE-AND-OCYROE-PROBE-1",
          "task_text": "- [ ] **SPEC-RETREE-AND-OCYROE-PROBE-1** [non-inference] Build an offline evaluation comparing `ReTree` (`Adamlong3/ReTree`, `intake-4187`/`4239`) default-off sibling-branch recovery against exact `AK-DTREE` output (frozen config-keyed history, pre-update frequency snapshots, stop/syntax guards, absolute probability floor, one recovery/round, GDN rollback parity; do not assume target equivalence), and compare `Ocyroe` prefix/suffix LSE decomposition masks vs `AK-DTREE` in a microprobe using verified provenance only.",
          "acceptance": "Offline replay + parity tests report exact vs guidance-only vs recovery-only vs combined acceptance at equal nodes and verify stop/GDN rollback safety."
        }
      ]
    }
  },
  "proposed_tasks": [
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **DF2-DRAFT-SHARED-COMPUTE-BUF-1** [inference] On the next v14 rebase, adopt upstream llama.cpp PR #34202 (`d316259`) child-scheduler compute-buffer sharing between draft and target contexts; gate on identical greedy output, unchanged acceptance, and VRAM savings for `:8070` MTP and DFlash2."
    },
    {
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "task_text": "- [ ] **MOE-CACHE-HOST-SWIGLU-KLD-FIX-1** [inference] On the next moe-cache rebase, bring in llama.cpp PR #34973 (`ggml_build_forward_order` and gate/up view ordering) and verify HIP gate/up/SwiGLU fusion fires on host-lookup MoE runs (closing the mean KLD 0.014746 -> 0.000000 parity gap vs GPU-resident)."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **DF2-COMPACT-VOCAB-SUBHEAD-1** [inference] Prototype a device-resident compact DFlash2 draft-only vocabulary head (inspired by Lean v3's 49,152/248,320 = 19.8% row subset, using incumbent Q4/Q8/BF16 with NO MXFP8; note `src/llama-mtp-vocab.cpp:130-143` refuses device/repacked heads and `src/models/dflash.cpp:1450-1461` projects full target head) with explicit token-ID remapping and full-vocabulary target verification; benchmark code, prose, rare identifiers, multilingual, and constrained output separately."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **DF2-SURVIVAL-CUTOFF-AND-REPLAY-1** [inference] Extend `common/speculative.cpp:1738` cost-aware SpecFit stopping (preserving sunk draft cost) to Qwen4 DFlash2 via held-out depth/concurrency survival calibration; audit existing local `rs_replay` (`src/llama-memory-recurrent.cpp:422/443/1259`, `src/models/qwen4exp.cpp:1859`) chain-verify vs snapshots before any ReplaySSM port (keeping tree verify strictly on snapshot slots per `:1248`), and review refreshed SoloSpec `LiteTree` stop/control/seed parity fixtures (`intake-4053`)."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **SPEC-RETREE-AND-OCYROE-PROBE-1** [non-inference] Build an offline evaluation comparing `ReTree` (`Adamlong3/ReTree`, `intake-4187`/`4239`) default-off sibling-branch recovery against exact `AK-DTREE` output (frozen config-keyed history, pre-update frequency snapshots, stop/syntax guards, absolute probability floor, one recovery/round, GDN rollback parity; do not assume target equivalence), and compare `Ocyroe` prefix/suffix LSE decomposition masks vs `AK-DTREE` in a microprobe using verified provenance only."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **SPEC-LUCKYSPEC-COPRUNE-REPLAY-1** [non-inference] Run an offline Qwen4/DS41F router-union replay (`LuckySpec`, `intake-4184`) comparing unpruned target, core-only `CoPrune`, and residency-aware `CoPrune-Cost` arms (logging per-layer unique experts, actual DDR/HBM bytes, CPU expert execution, PCIe traffic, and full-denominator task changes); keep `DriftGuard` approximate acceptance relaxation strictly separated and default-off behind protected-token, tool-span, JSON, and code controls."
    },
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **HIP-FA-SPLITKV-MERGE-AND-LAYOUT-1** [inference] After inspecting ROCm `vllm` `csrc/rocm` RDNA attention source directly (`vllm#67445` declined for direct port), prototype a clean-room `gfx90a` last-work-group atomic piece-counter in-kernel split-KV merge (replacing separate `flash_attn_combine_results`) and review `llm.asm` separate `Q8_0` scale/quants planes + fused GDN epilogue against live MI210 `gdn-sublayer` fusion; record source/target shape, dtype, strides, and dispatch (`Transfer law`, `intake-4210`) with target-shape matched A/B."
    },
    {
      "owner": "handoffs/active/autokernel-akx-program.md",
      "task_text": "- [ ] **AKX-LACHESIS-LITMUS-AND-SENTRYWARD-1** [non-inference] Upgrade `AKX` manual verification receipts with `Hyperloom` 3-arm stock/final/final-minus-kernel ablation (`intake-4179`) and `Lachesis` metadata (compiled-artifact identity, theorem/model revision, modified-vs-original status, numeric domain, `intake-4180`), add bounded `gfx90a` release/acquire publication and LDS-buffer reuse litmus fixtures with weakened-order failure controls (`intake-4181`), and inspect `gpu-verifier/sentryward` (`intake-4237`) PTX event/witness architecture to design an advisory AMD completion/issue-spacing adapter with explicit unsupported outcomes (AutoKernel autonomous loop stays HARD-HELD)."
    },
    {
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "task_text": "- [ ] **DS41F-1214-GAP-96T-DSPARK-PREP-1** [non-inference] Prepare matched local `DS41F-1214 AD-MXFP4+LoRA` benchmark inputs and scripts for `48T` vs `96T` (mandatory DIMM A-F thermal logging enforcing the stricter 80 C DS41 stop), plain vs compatible `1214` DSpark drafter (retaining older Nov 30 `1017` receipts as feasibility evidence only, never `1214` performance), and matched `np1/2/4/8/16` latency + steady-vs-whole-run aggregate accounting; separately compile an offline `MaxCrush` (`intake-4199`) compression-evidence packet requesting codec/codebook spec and paired reference logits for exact `DS41F-1214` (accounting for 91.47-94.02 GiB VRAM + 24.32 GiB host Engram RAM; does not fit on one 64 GiB MI210). Keep all `intake-4230` EXO inline claims strictly quarantined."
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-GRAD-ACCUM-TOKEN-NORM-AUDIT-1** [non-inference] Audit SFT and distillation scripts for global supervised-token loss normalization across gradient accumulation (starting with `epyc-inference-research/scripts/benchmark/memento_sft.py:811`, which divides a per-micro-batch HF mean loss; verify or fix to divide summed token loss by total accumulated supervised tokens), and inspect `scripts/colab_prep/` quantized-base adapter workloads for low-precision rounding sites to prepare a seeded stochastic-rounding vs RTN parity comparator (`intake-4209`) at `0` added Colab G4-h."
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-DSPRUCE-CORRECTION-HEAD-PILOT-1** [non-inference] Capped `5-15 G4-h` Colab Qwen4-35B-A3B `DSpruce` shortlist-restricted serial correction-head pilot (`intake-4185`) vs current DFlash2: fixed backbone first, recurrent shortlist plus tail mass, then a small joint-fit arm only if useful; package in `scripts/colab_prep/` with 24h Drive checkpointing and gate continuation on export/load/row parity plus local MI210 held-out mean acceptance length, acceptance rate, and tok/s (requires explicit operator approval; moves committed Colab INF-89 ceiling from `9-19` to `14-34 G4-h`)."
    },
    {
      "owner": "handoffs/active/routing-program.md",
      "task_text": "- [ ] **SKILLBANK-ICSL-PRUNE-COUNTERS-1** [non-inference] Add `ICSL`-style (`intake-4205`) `offered`, `picked`, and `reward` counters to `SkillBank` (which currently has `deprecated` and `effectiveness` score but no offered/picked eviction rule), referencing `icsl-skill-distill` `SkillStats` without assuming unablated no-harm; gate any actual pruning threshold on an offline A/B replay over saved orchestrator traces."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **HARNESS-DIAG-RAS-AND-NANOCODE-CI-1** [non-inference] Fold `2612.26833` routing/adherence/scope (RAS) conditions into the zero-GPU `HARNESS-FAILURE-CODE-TAGGER-1` pass and skill-trigger regression brief over saved traces, plus reuse `nanocode-eval-results` (`intake-4204`) raw-attempt CI/denominator reporting and `harness-leaderboard` (`intake-3599`) command-timeout / context-overflow / re-read-before-done audit checks (do NOT cite Nanocode TB 4.1 pass rates as harness rankings: gaps sit inside CI with a stitched Pi baseline)."
    },
    {
      "owner": "handoffs/active/eval-tower-program.md",
      "task_text": "- [ ] **EVAL-FACTORIO-T5-VERIFIER-PILOT-1** [non-inference] Keep the local 60-task T4 baseline (44/60 = 73.3%) intact and prepare a bounded **separate T5** two-world FactorioBench (`intake-4202`) verifier/adapter pilot spec (one circuits + one repair world, frozen world manifest/save hash, deterministic no-change/failure controls, isolated headless unseen-shift replay, missing-as-failure strict export); resolve `tier_specs.py:679-690` T5 registration and local 60-task T4 manifest provenance without provisioning Factorio licenses or running 6h rollouts until pilot passes."
    },
    {
      "owner": "handoffs/active/context-and-token-economy.md",
      "task_text": "- [ ] **PROMPT-VERIFY-BEFORE-WRITE-AB-1** [inference] Evaluate `Verify Before Write` vs concise `don't overthink` vs baseline as `prompt_cue` arms under the three-budget rule on Qwen4-35B-A3B (`:8070`) and DS41F-1214 (`:8074`), reporting full-denominator accuracy, thinking tokens, wall time, and timeout rate (treating `intake-4229` solely as an unverified prompt template with zero inline benchmark claims relied upon)."
    },
    {
      "owner": "handoffs/active/model-evaluation-queue.md",
      "task_text": "- [ ] **MODEL-QWEN4-VARIANT-SCREEN-PREP-1** [non-inference] Prepare an offline conversion/load/metadata parity checklist for three optional Qwen4 variant candidates without triggering training: (a) `Lean v3` attention-delta (`base + 1.15*(Swift-base)`, `intake-4197`) isolated from expert quant changes, (b) `Qwen4-HyperAlignment` scale-1.0 LoRA (`intake-4200`) with base-vs-adapter DFlash2 interactive/MTP batch check and refusal recheck, and (c) `TableFree` Q3/Q4 GGUF (`intake-4201`, -22.9 pp TriviaQA drop) evaluated on both closed-book trivia and retrieval-grounded tasks, explicitly retaining the separate **graphene side-quest** footprint/ABI/thermal carryover (do not claim phone fit)."
    }
  ]
}
```
