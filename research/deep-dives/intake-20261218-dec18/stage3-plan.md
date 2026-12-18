# Stage-3 Integration Plan — Dec 18, 2026 Morning Brief (`intake-20261218-dec18`)

> [!IMPORTANT]
> **Operator-approved Stage-3 plan (`format_version: 2`, validated `EXIT=0`, approved 2026-12-18).** Filed in Stage 4 with `QUANT-ATOMICCHAT-AD-V2-KLD-1` in `P1`, Colab INF-89 ceiling held at `14-34 h` (`0 G4-h` added), and `Pluralis` decline rationale tightened to also cover experimental CPU+GPU hybrid configs.

## 1. Executive Summary & Verification Receipt

- **Lane head:** `f87894be7` (`epyc-root`, Wave 37 `T1679` HV `539.84`, `T1681` T2 `102.2m`, Wave BI+BJ live on `orch@84cbc8a8`, `llama.cpp v13.1@b50185a54`).
- **Coverage:** `43` submitted sources (`35` new external + `1` inline = `36` primary `intake-4240..4275` + `7` exact KB re-encounters: `intake-693`, `1260`, `3993`, `4154`, `4155`, `4205`, `4206`) + `3` Stage-2b Wave-1 expansions (`intake-4276..4278`; `1` duplicate `MiniMax-AI/MFlashKV` skipped) = **`46` evaluated sources (`39` new KB entries)**.
- **Anchors & Unverified Quarantine:** `36/39` new entries cryptographically anchored (**`171/171` `found: true`**, `8,387` total verified marks, `validate_intake.sh --check-anchors --write-marks EXIT=0`); `3` entries stay honestly `stage1-unverified` (`intake-4250` `paper.pdf`, `intake-4259` `perplexity-hydra-1.pdf`, `intake-4275` `INLINE-1`). **Zero numbers from `stage1-unverified` entries are quoted as evidence in this plan.**
- **SC76 Independent Entailment Audit:** 4 parallel Claude Haiku second readers audited all `171/171` `(claim, quote)` pairs (`0` `swapped_index`, `0` `truncated_quote`). `3` initial `not_entailed` flags were split-sibling anchors across batches (`intake-4261#c3`, `intake-4243#c2`, `intake-4245#c0`); after tightening quotes on `4261#c3`, `4276#c0`, and `4277#c0` and re-auditing all 5 grouped claims together, **`0` contradictions / `0` `not_entailed`** remain.
- **Actionable Output:** **`47` ledger rows** (`43` primary + `4` Wave-1) mapped to **`16` proposed tasks** across `7` packets (`P1..P7`) — **`13` `[non-inference]`** and **`3` `[inference]`** — plus `4` monitor queues (`M1..M4`), `1` knowledge-only bucket (`K1`), and `4` clean declines.
- **Colab INF-89 Budget (`202.4 G4-h` pool = `2,500 CU @ 12.35/hr`, `4.26 h` burned = `52.64 / 2,499.86 CU`, `~198.2 G4-h` remaining, `14-34 h` committed):**
  - **`0 G4-h` added to headline committed ceiling right now** (stays **`14-34 G4-h`**; conservative uncommitted headroom `~164.2-184.2 h`).
  - **`P4` `Platonic Self-Refinement` (`intake-4254/4255`):** **EPYC CPU SVD fit preferred (`0 G4-h`)**; optional **`<0.5 G4-h`** activation collection ONLY after explicit eligibility review and extraction-cost preflight (note `Tsuki` exemption does not automatically transfer).
  - **`M2` `REINFORCE-K` (`intake-4256`):** **`0 G4-h` reserved** — monitored behind `HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO (-8.00 pp, 95% CI [-14.67, -1.33] pp)` (projected `1-4 G4-h` only if gate lifts; note no numeric arXiv ID — alphaXiv DOI `10.83249/qmm1-w919`, and KL direction is disputed in author comments).
  - **`M2` `CoMO` (`intake-4257`):** **`0 G4-h` reserved** — monitored behind a separate RL eligibility decision (paper's 150-step Qwen3.8-27B run cost **`55-60 B300-h`**; default `delta=1` costs `1.56x` decoded tokens; a future `8-16 G4-h` reduced pilot must start with `delta=0` and preflight single-device fit).
  - **Ledger reconciliation (`P4`):** `colab-training-program.md:85` already marked `Tsuki` `DROP` on Dec 17 (`EIR@4842aca0f`), while headline line 25 still lists the historical `2-3 h` Tsuki smoke; reconcile explicitly without silently releasing budgeted hours.

## 2. Priority Operator Carryovers & Direct Grounding

1. **PRIMARY `graphene-root` `LFM3-1.7B` Upgrade Carryover — `Voltron-1.4-mini` (Note 16, `intake-4264/4265` -> `P5`):**
   - Retained explicitly as the primary objective: compare phone incumbent vs official `LFM3-1.7B` vs `Voltron-1.4-mini` standalone BF16 and Q4_K_M/Q8_0 (frozen tokenizers/templates, equal budgets, untouched later private tasks; no phone-fit claim from the `1.25 GB` Q4_K_M weight size).
   - **Codebase & provenance reality:** Published headlines (`97.0%` HumanEval, `94.4%` MATH-500, `63.6%` GPQA, `61.7%` AIME 2026) belong to **BF16 + external `M8.5` (`2.43 GB`) + `24k` thinking**, NOT standalone GGUF (and quick-start defaults to `8,192` tokens). Bundled `vllm_transmute_plugin.py:230-256` calls `np.array(np.memmap(...))` and copies tensors to `self.device`, contradicting the card's zero-VRAM promise. Local `llama.cpp@b50185a54` has `lfm2`/`lfm2moe` only (`src/llama-arch.cpp:124`) — `lfm3` requires forward-porting (`b12128+`, est. `2-5` eng days). Inherits LFM Open License v1.0 (`\$10M` annual-revenue threshold) with no standalone `LICENSE` file in the Voltron repo. `M8.5` stays a **separate optional arm**.
2. **macOS Voice+Screen Desktop Agents — `Freefall` vs `OpenSkydive` (Note 23, `intake-4273/4274` -> `P7`):**
   - **`Freefall` (MIT, prioritized lower-wiring baseline):** Native Swift client + Python brain. `src/freefall/config.py:46-59,325-336` exposes `FREEFALL_OPENAI_COMPATIBLE_BASE_URL` (default `http://localhost:8000/v1`), and `whisper-local` posts `/v1/audio/transcriptions` to literal loopback port `8178` (refusing redirects/proxies). Wire from Mac via two controlled SSH local forwards to EPYC `:8000` (`openai_compat.py` / `chat_vision.py:408`) and MI210 `whisper.cpp` (verify actual deployed route vs faster-whisper `:9000` cascade).
   - **`OpenSkydive` (Apache 2.0, native comparison):** Native macOS 14+ SwiftUI/AppKit, but `Sources/OpenSkydive/OpenRouter.swift:164` hardcodes `https://openrouter.ai/api/v1/chat/completions` and speech is on-device. Keep as a native interaction/cancellation comparator after extracting a configurable endpoint seam. Both evaluated **dry-run-only** first.
3. **DeepMind Recirculation Re-Check (Note 19, `intake-1260` -> `M4`):**
   - arXiv is now **`2608.17981v3`** (existing KB anchors cite v1; re-read against v3 before citing). Zero references in active handoffs, `llama.cpp`, or orchestrator; adaptive variant requires MLP training on a frozen base, gains are Gemma-specific, prefill is structurally serial, and Qwen3.8/Qwen4 bases are frozen/retired or RL-blocked. Remains unbuilt under `M4`; paired with `P6` (`intake-4271`) so any future evaluation separates refinement-only gains from unseen-depth composition.

## 3. Key Codebase Overturns & Stage-2b Wave-1 Findings

| Source | Initial Lead | Codebase / Wave-1 Reality | Disposition |
|---|---|---|---|
| `openxla/xla#55644` (`4240`) | Eliminate 65% local-mem spills in HIP TopK | `topk-moe.cu:201-204` has no runtime-indexed `tmp[K]` spill; still uses 3 `__shfl_xor_sync` calls (cuttable to 1 64-bit packed shuffle). ROCm tested only `gfx942`/`gfx950`, not `gfx90a`. | **P1** (v14) |
| `FIT17 FTQ GGUF` (`4242`) | `10.01 GiB` Qwen4-35B-A3B+MTP | Base is UkisAI **Swift** fine-tune (not stock Qwen4) and still requires a separate `10.73-19.37 GiB` `--ple` n-gram table -> real footprint `20.74-29.38 GiB` at `87.81%` vs `94.57%` top-1. | **DECLINE** |
| `ftq.cu` (`4276`, w1a) | Audit fused FTQ CUDA kernels for HIP port | CUDA-only glue over external `libftq` (`#include <ftq/ftq_cuda.h>`); no trellis/MMA PTX in file; CMake has no HIP branch; AGPL-3.0. Dispatch: FP16-MMA fused `M<=128`, W8A8 `32<=M<=256`, fused MoE `<=8` tokens. | **M1** |
| `MFlashKV-PLE-RDNA` (`4247`) | GPU-direct raw NVMe cold KV tier | No spare NVMe on host (single RAID0 over both data drives); RDNA wave32-only code; existing slot save/restore covers cold resume. | **DECLINE** |
| `halo` (`4244/4245`) | 342.2x AVX2 Gemma 4 tokenizer | Serving BPE already runs `105k` tokens in `66.5 ms` post-port; 2M-slot whole-word memoization only targets offline corpus prep (not a bottleneck). | **DECLINE** |
| `solo-vs-forum` (`4277`, w1b) | Audit `14,325` trajectories (`github.com/...`) | GitHub URL returned HTTP 404; resolved to HF dataset card reporting **`1,521` runs / `13,081` graded rows** across 12 tasks (`vs 14,325` cited in `4249`). Solo pools mix launch batches/server loads; manager arm has 1 ungraded planner + 9 workers. | **M3** / **P2** |
| `ICSL` (`4205/4206`) | Add offer/pick/reward counters | Already landed Dec 17 (`SKILLBANK-ICSL-PRUNE-COUNTERS-1`), **but** `identify_icsl_prune_candidates` can flag zero-pick under all-in injection (no pick opportunity) and `replay_icsl_prune_ab` filters rows (selection bias). | **P3** |
| `Platonic` (`4254/4255`) | Qwen2.5-7B `16.2% -> 47.4%` | `47.4%` is the **3-shot ceiling**; rotated 0-shot reached **`16.2% -> 36.8%`** (Instruct `39.5% -> 43.5%`, ceiling `55.3%`). `llama-adapter.cpp` `ggml_add` is mean-shift only, not `dxd` rotation. | **P4** |
| `CHORUS` / `8B` (`4266/4267/4278`, w1b) | Zero-HBM prefetch, zero LM-head overhead | `prefetch` is simulated (`nn.Embedding` + `model.to(device)`); 38.6M sparse ablation favors Engram (`3.0143` vs `3.0166`); 1B MoE 8-task mean drops `54.84% -> 54.67%` (BoolQ `60.24% -> 52.63%`); `8B` uses FSDP with estimated `42%` MFU (no CPU offload/measured run); missing `eval_reference` & license. | **P5** / **M2** |
| `Pluralis/lampas` (`4261/4262`) | 13.8x ARC prefill compression for 2x MI210 | Neither 2x MI210 (separate models per GPU) nor experimental CPU+GPU hybrid (`-ncmoe` / `llama-moe-cache` / partial `-ngl`) benefits: PCIe Gen4 x16 (~25 GB/s, ~2,000x faster than 100 Mbit/s WAN) crosses in ~2-14 us (decode) / ~0.07 ms (32-tok prefill) / ~0.3 ms (8 MB) vs ~2-4 ms/hop ARC coding overhead (`0.15 s -> 0.18 s` across 10 hops, plus CPU decode & lossy quant noise in hybrid). Retain slow-round inflation term `tok/s = E[C] / ((1+delta)*T_round)`. | **DECLINE** / **K1** |
| `Hydra` (`4258`) | Rust peer-team harness | Orchestrator already has a shared global-workspace blackboard (`src/graph/state.py:247`); Hydra's gain is in the trained 321B FP8-GPTQ policy (unsupported on `gfx90a`). | **K1** / **M3** |

## Work packets

| Packet | Action | Owner |
|---|---|---|
| P1 | Stage two targeted inference-layer tasks: v14 topk-moe 64-bit bitpacked argmax shuffle (#55644) and a local MTP-capable AtomicChat AD-Q4_K_M-v2 KLD comparator vs live :8070 Q4_K_M. | handoffs/active/kernel-champion-and-promotion.md |
| P2 | Upgrade AutoPilot trial accounting with generated-token work & stall-cause checks, map one AnchorOpt residual boundary guard (plus isolated write-side MemRL eval), and add noisy-incumbent checks to manual AKX receipts. | handoffs/active/autopilot-program.md |
| P3 | Extend the harness failure tagger with AutoFA residual-cohort discovery, add REPL/FINAL-retry conformance & T1676 exposure resolution, harden SkillBank ICSL pruning against all-in-injection false low-pick flags, and run a zero-training evidence-first worker-message audit. | handoffs/active/harness-program.md |
| P4 | Propose a bounded closed-form Platonic Self-Refinement factual-recall screen (EPYC CPU SVD fit preferred; optional <0.5 G4-h activation collection only after explicit eligibility review) and reconcile the stale local epyc-inference-research checkout & Tsuki DROP ledger row. | handoffs/active/colab-training-program.md |
| P5 | Preserve the PRIMARY graphene-root LFM3-1.7B upgrade carryover for Voltron-1.4-mini (with separate M8.5 ablation/provenance/license audit), plan the experimental llama.cpp lfm3 forward-port, and adopt CHORUS conditional-memory audit patterns for DS41F. | handoffs/active/model-evaluation-queue.md |
| P6 | Add a refinement-versus-composition task-type split to the existing TTC adoption receipt so looped-transformer and recirculation claims isolate unseen-depth generalization from refinement-only gains. | handoffs/active/eval-tower-program.md |
| P7 | Run a dry-run-only paired macOS voice+screen desktop-agent probe wiring Freefall (MIT baseline) alongside OpenSkydive (Apache 2.0 comparison) against EPYC :8000 and tunnelled MI210 whisper.cpp. | handoffs/active/speech-and-multimodal.md |
| M1 | Monitor FTQ (AGPL-3.0, no ROCm) and ftq.cu dispatch glue (external libftq) for upstream HIP support or low-bit quality-gap triggers; retain fused-vs-decode+hipBLAS crossover pattern. | handoffs/active/quantization-and-low-bit.md |
| M2 | Monitor blocked/pending training and RL candidates with 0 G4-h reserved now: Invariant-kernel batch-invariance probe, REINFORCE-K (behind own-harness RL NO_GO), CoMO (behind separate RL eligibility; 55-60 B300-h full cost), and CHORUS / chorus-grad-8b retraining. | handoffs/active/colab-training-program.md |
| M3 | Monitor multi-agent topology and serving-architecture leads: autoresearch 10x10 relay / solo-vs-forum dataset (matched-budget trigger only on diagnosed idea floor), TraCT pointer-free KV chunk handoff, and Hydra critical-path latency metric. | handoffs/active/autopilot-program.md |
| M4 | Monitor adjacent representation/recurrence baselines: DeepMind Recirculation (intake-1260, now v3; serial prefill, retired base), Platonic Representation/Reasoning JEPA cluster, and LeWorldModel/LeJEPA. | handoffs/active/context-and-token-economy.md |
| K1 | Record knowledge-only references (Invariant-kernel fixed-order design note, autoresearch PDF-only provenance, fast-rlm closed child-schema baseline, Pluralis slow-round inflation formula, Open-Neon no-weights repo). | handoffs/active/autokernel-akx-program.md |

## Proposed Handoff Boxes (`16` boxes — `13 [non-inference]`, `3 [inference]`)

| # | Packet | Box ID | Tag | Target Handoff |
|---|---|---|---|---|
| 1 | `P1` | **HIP-TOPK-MOE-BITPACK-SHUFFLE-1** | `[inference]` | `handoffs/active/kernel-champion-and-promotion.md` |
| 2 | `P1` | **QUANT-ATOMICCHAT-AD-V2-KLD-1** | `[inference]` | `handoffs/active/quantization-and-low-bit.md` |
| 3 | `P2` | **AUTOPILOT-WORK-UNIT-AND-STALL-AUDIT-1** | `[non-inference]` | `handoffs/active/autopilot-program.md` |
| 4 | `P2` | **AUTOPILOT-ANCHOROPT-BOUNDARY-GUARD-1** | `[non-inference]` | `handoffs/active/autopilot-program.md` |
| 5 | `P2` | **AKX-NOISY-INCUMBENT-RECEIPT-CHECK-1** | `[non-inference]` | `handoffs/active/autokernel-akx-program.md` |
| 6 | `P3` | **HARNESS-AUTOFA-RESIDUAL-TAGGER-1** | `[non-inference]` | `handoffs/active/harness-program.md` |
| 7 | `P3` | **HARNESS-REPL-TOOL-AND-FINAL-RETRY-1** | `[non-inference]` | `handoffs/active/harness-program.md` |
| 8 | `P3` | **SKILLBANK-ICSL-CAUSAL-PRUNE-GATE-1** | `[non-inference]` | `handoffs/active/routing-program.md` |
| 9 | `P3` | **HARNESS-WORKER-MSG-EVIDENCE-AUDIT-1** | `[non-inference]` | `handoffs/active/harness-program.md` |
| 10 | `P4` | **COLAB-PLATONIC-RECALL-SCREEN-1** | `[non-inference]` | `handoffs/active/colab-training-program.md` |
| 11 | `P4` | **COLAB-EIR-CHECKOUT-RECONCILE-1** | `[non-inference]` | `handoffs/active/colab-training-program.md` |
| 12 | `P5` | **MODEL-VOLTRON-LFM3-GRAPHENE-CARRYOVER-1** | `[non-inference]` | `handoffs/active/model-evaluation-queue.md` |
| 13 | `P5` | **LLAMA-LFM3-ARCH-FORWARD-PORT-PLAN-1** | `[inference]` | `handoffs/active/kernel-champion-and-promotion.md` |
| 14 | `P5` | **DS41F-CONDMEM-AUDIT-PATTERNS-1** | `[non-inference]` | `handoffs/active/deepseek-v41-flash-evaluation.md` |
| 15 | `P6` | **EVAL-TTC-REFINEMENT-VS-COMP-SPLIT-1** | `[non-inference]` | `handoffs/active/eval-tower-program.md` |
| 16 | `P7` | **SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1** | `[non-inference]` | `handoffs/active/speech-and-multimodal.md` |

- **handoffs/active/kernel-champion-and-promotion.md**: - [ ] **HIP-TOPK-MOE-BITPACK-SHUFFLE-1** [inference] When next touching `ggml-cuda/topk-moe.cu:201-204` on the experimental v14 branch, pack `(ordered_float_key, ~expert)` into a single 64-bit word (per `openxla/xla#55644`, `intake-4240`) so the wave64 argmax reduction uses one 64-bit shuffle instead of three (`val`, `val_s`, `expert`); gate on bit-exact routing parity on `gfx90a` (`topk-moe.cu` has no runtime-indexed `tmp[K]` spill pathology; leave `argsort.cu` bitonic path untouched; `xla#55644` was only tested on `gfx942`/`gfx950`).
- **handoffs/active/quantization-and-low-bit.md**: - [ ] **QUANT-ATOMICCHAT-AD-V2-KLD-1** [inference] Run our own KLD comparator (vs BF16 with alternating A/A floor) for the **MTP-capable** `AtomicChat` `AD-Q4_K_M-v2` (`38.58 GB`, `intake-4243`) against the live `:8070` `Qwen4-35B-A3B-Q4_K_M` before considering any swap (skip `NoMTP` variants because they drop the live MTP path; do not treat `FIT17` FTQ `10.01 GiB` Swift fine-tune `intake-4242` as a replacement since its separate `10.73-19.37 GiB` `--ple` table makes real footprint `20.74-29.38 GiB` at `87.81%` vs `94.57%` top-1 agreement).
- **handoffs/active/autopilot-program.md**: - [ ] **AUTOPILOT-WORK-UNIT-AND-STALL-AUDIT-1** [non-inference] Extend existing AutoPilot trial/journal analysis (`intake-4249`, `intake-4251`) with generated-token work, attempts, accepted changes, intervention boundary, and observed execution so stalls are classified from evidence before selecting clean refresh, outside review, or richer execution; audit pinned manifests and law-reproduction inputs offline (checking generated-token definitions, corpus counts — noting `intake-4277` dataset card reports `13,081` graded rows vs `14,325` cited in `intake-4249` — and batch-drift controls) before using fitted floors to allocate budgets.
- **handoffs/active/autopilot-program.md**: - [ ] **AUTOPILOT-ANCHOROPT-BOUNDARY-GUARD-1** [non-inference] Map one residual failure onto an existing Wave BI/BJ or `MemRL` boundary (`AnchorOpt`, `intake-4252`) with `eligible`, `fired`, `executed`, and `outcome` counters plus a no-op control (evaluating whole-corpus marginal task value, overhead, and regressions against the incumbent, and re-mining residuals after each accepted change); for write-side controllers (`handoffs/active/memory-program.md`), evaluate on isolated copied stores with matched construction and later held-out queries while keeping episodic live-write isolation and advisory skill pruning intact.
- **handoffs/active/autokernel-akx-program.md**: - [ ] **AKX-NOISY-INCUMBENT-RECEIPT-CHECK-1** [non-inference] Fold the noisy-incumbent warning (`intake-4249`) into bounded manual kernel receipt review, reusing the existing alternating A/A noise-floor harness and frozen gate-parameter snapshots (AutoKernel autonomous search loop stays RETIRED / HARD-HELD).
- **handoffs/active/harness-program.md**: - [ ] **HARNESS-AUTOFA-RESIDUAL-TAGGER-1** [non-inference] Add residual-cohort discovery and cited-event primary model-versus-harness labels to the existing failure tagger (`NVIDIA/AutoFA`, `intake-4253`), retaining secondary multi-label codes; compare fixed-taxonomy-only versus discovery-assisted coverage on a frozen saved-trace set with held-out traces and human adjudication.
- **handoffs/active/harness-program.md**: - [ ] **HARNESS-REPL-TOOL-AND-FINAL-RETRY-1** [non-inference] Reuse existing in-REPL stubs, `CALL`, `search_tools`/`describe_tool`, and `REPL-EMB-A7` controls to resolve `T1676` exposure and denominator evidence first (any targeted tool-placement probe must count actual invocations at equal tasks and budgets; do not rely on unverified `intake-4275` inline claims); add a conformance case to the existing `FINAL` schema path verifying that an invalid `FINAL` followed by a valid `FINAL` retains sentinel objects and does not repeat a counted side-effecting tool (constraining the retry boundary only if broad graph retry repeats work; do not reopen the July-closed `intake-693` child-schema gap).
- **handoffs/active/routing-program.md**: - [ ] **SKILLBANK-ICSL-CAUSAL-PRUNE-GATE-1** [non-inference] Building on landed `SKILLBANK-ICSL-PRUNE-COUNTERS-1` (`intake-4205`, `intake-4206`), preserve the distinction between all-in prompt injection and actual skill pick opportunity: make advisory `identify_icsl_prune_candidates` output explicitly refuse low-pick decisions when no measured pick event exists, mark `replay_icsl_prune_ab` as descriptive cohort filtering (removing pruned-skill records induces selection bias), and gate any live eviction on a matched full-denominator later-window causal test.
- **handoffs/active/harness-program.md**: - [ ] **HARNESS-WORKER-MSG-EVIDENCE-AUDIT-1** [non-inference] Run a zero-training evidence-first worker-message audit reusing existing `worker_task_brief.py` brief and result contracts (`CoMO`, `intake-4257`): count sourced facts, unsupported final guesses, and downstream answer quality at equal message-token budgets; keep raw-message audits strictly separate from causal counterfactual-message-reward (CMR) estimates (existing traces lack repeated independent swarm rollouts).
- **handoffs/active/colab-training-program.md**: - [ ] **COLAB-PLATONIC-RECALL-SCREEN-1** [non-inference] Run a bounded closed-form centered orthogonal Procrustes factual-recall screen (`intake-4254`, `intake-4255`; note blog raw 0-shot rose `16.2% -> 36.8%` vs `47.4%` 3-shot ceiling, Instruct `39.5% -> 43.5%` vs `55.3%`): **EPYC CPU SVD fit preferred** (`0 G4-h`), with optional `<0.5 G4-h` activation collection ONLY after explicit eligibility review and extraction-cost preflight (do not assume Tsuki exemption transfers; `0 G4-h` added to headline ceiling until approved). Freeze `200` calibration + `200` relation/subject-disjoint eval facts and compare chat-correct 0-shot, 3-shot, mean-shift, identity, shuffled pairs, rank-64, and full rotation with paired bootstrap/McNemar CIs; validate residual-layer and final-prompt-token parity in an isolated reference harness, and cost an experimental `llama.cpp` matrix-patch path only if a positive lower paired CI bound passes (`llama-adapter.cpp:22-28` `ggml_add` is mean-shift only, not `dxd` rotation).
- **handoffs/active/colab-training-program.md**: - [ ] **COLAB-EIR-CHECKOUT-RECONCILE-1** [non-inference] Before implementing any RL or distillation comparator (`intake-4256`), reconcile the stale local `/mnt/raid0/llm/epyc-inference-research` checkout (`ed80dce67`, missing `scripts/colab_prep/` and showing pre-fix `memento_sft.py:810-811`) with the handoff-cited `EIR@f405620ae` (token normalization), `EIR@c64789bbb` (DSpruce package), and `EIR@77d393b54` / `f2efe8de4` (pilot receipt) in an up-to-date read-only view, preserving existing token-normalization work; also reconcile `colab-training-program.md:25` headline `14-34 h` commitment against the Dec 17 `Tsuki` `DROP` (`EIR@4842aca0f`, line 85) without silently releasing budgeted hours.
- **handoffs/active/model-evaluation-queue.md**: - [ ] **MODEL-VOLTRON-LFM3-GRAPHENE-CARRYOVER-1** [non-inference] Preserve the **PRIMARY `graphene-root` `LFM3-1.7B` upgrade carryover** (`intake-4264`): prepare an isolated load/conversion and phone footprint/ABI/thermal screen comparing phone incumbent vs official `LFM3-1.7B` vs `Voltron-1.4-mini` standalone BF16 and Q4_K_M/Q8_0 (frozen tokenizers/templates, equal output/wall budgets, untouched later private tasks; do not claim phone fit from the `1.25 GB` Q4_K_M weight size). Keep full `M8.5` (`2.43 GB` table) as a **separate optional ablation arm** with published-score provenance, decontamination/teacher/table & license audit (LFM Open License v1.0 `$10M` threshold, no standalone `LICENSE` file), cold/warm memory accounting (`vllm_transmute_plugin.py:230-256` copies via `np.array(np.memmap(...))` to `self.device`, contradicting zero-VRAM claims), and a CPU reference for hash/gate/KL logic before budgeting any separate 3-7 day ROCm/logits-hook port.
- **handoffs/active/kernel-champion-and-promotion.md**: - [ ] **LLAMA-LFM3-ARCH-FORWARD-PORT-PLAN-1** [inference] Plan an experimental `lfm3` architecture forward-port (required upstream `b12128+`; local `llama.cpp@b50185a54` has `lfm2`/`lfm2moe` only in `src/llama-arch.cpp:124`, no `lfm3.cpp`) and GGUF metadata/token parity smoke on EPYC CPU and MI210 (initial estimate `2-5` engineering days, revised after upstream diff inspection) prior to `Voltron-1.4-mini` / `LFM3-1.7B` (`intake-4265`) quality runs; do not modify production or declare phone fit from weight bytes.
- **handoffs/active/deepseek-v41-flash-evaluation.md**: - [ ] **DS41F-CONDMEM-AUDIT-PATTERNS-1** [non-inference] Adopt conditional-memory audit patterns from `CHORUS` (`intake-4266`, reusing existing `src/llama-dsv41-engram.cpp` gather/parity receipts): verify actual residency and bytes rather than simulated `prefetch` (`nn.Embedding` + `model.to(device)`), preserve folded input/output distribution parity (retaining nonlinear `z + logsigmoid` transformation during serving/rescoring), distinguish one vocabulary projection from total serving cost/stored parameters, and require full aggregate task means (rejecting 7-of-8 subsets when 8-task mean drops); recover missing `eval_reference` assets and clarify the missing repository license before copying any implementation.
- **handoffs/active/eval-tower-program.md**: - [ ] **EVAL-TTC-REFINEMENT-VS-COMP-SPLIT-1** [non-inference] Add a refinement-versus-composition task-type split to the existing TTC adoption receipt (`Looped Transformers`, `intake-4271`) so any looped-transformer or recirculation claim reports generalization to longer-than-trained chains separately from refinement-only gains.
- **handoffs/active/speech-and-multimodal.md**: - [ ] **SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1** [non-inference] Run a dry-run-only paired macOS voice+screen probe wiring **`Freefall`** (MIT, prioritized lower-wiring baseline, `intake-4274`: `FREEFALL_OPENAI_COMPATIBLE_BASE_URL` via SSH local forward to EPYC `:8000/v1`, `whisper-local` literal loopback `:8178` `/v1/audio/transcriptions` via SSH local forward to MI210 `whisper.cpp`, verifying actual deployed route vs faster-whisper `:9000` cascade) alongside **`OpenSkydive`** (Apache 2.0 native interaction/cancellation comparison, `intake-4273`; requires extracting hardcoded `OpenRouter.swift:164` endpoint and remote STT adapter) on a fixed non-sensitive task/audio manifest; verify image, streaming, transcription, cancellation, permissions, and zero unintended actions before enabling actions.

## Complete recommendation mapping

| Ledger row | Source or review | Retained recommendation | Terminal plan mapping |
|---|---|---|---|
| D01-A1 | intake-4240 | When next touching topk-moe.cu, pack (ordered float key, ~expert) into a 64-bit word so the wave64 argmax reduction shuffles one value instead of three; verify bit-exact routing on gfx90a. | P1 / HIP-TOPK-MOE-BITPACK-SHUFFLE-1 |
| D01-A2 | intake-4241 | Monitor FTQ for a HIP backend or upstream llama.cpp type; AVX-512 path could be benchmarked on Zen 5 offline only. Decline integration for now (AGPL fork, no ROCm). | M1 |
| D01-A3 | intake-4243 | Run our own KLD (vs BF16, A/A floor) for AD-Q4_K_M-v2 against the live :8070 Q4_K_M before any swap; keep MTP-capable variant. | P1 / QUANT-ATOMICCHAT-AD-V2-KLD-1 |
| D02-A1 | intake-4246 | Add a batch-invariance probe to the Colab RL/distill design: before any rollout-log-prob reuse, measure llama.cpp logprob drift bs=1 vs -np 4 (MMVQ vs MMQ dispatch) on Qwen4-35B-A3B; treat Invariant-kernel's fixed-order split-KV/GEMM/GDN-C64 rules as the gfx90a blueprint only if drift is material. | M2 |
| D02-A2 | intake-4246 | Record as kernel-design note: a fixed-region split-KV FA merge order and a no-split-K skinny GEMM would make HIP outputs batch-invariant; do not build while AutoKernel stays hard-held and spec decoding is incompatible with the guarantee. | K1 |
| D02-A3 | intake-4247 | Decline GPU-direct raw NVMe KV tier on this host: no spare NVMe (RAID0 over both data drives), RDNA wave32-only code, and existing slot save/restore covers cold resume; revisit only if a dedicated drive is added and GCPU warm-turn instrumentation shows restore I/O dominating. | decline: no spare NVMe drive on this host because both data drives sit in a single array, code is RDNA wave32 only, and existing slot save and restore covers cold resume |
| D02-A4 | intake-4245 | Decline porting the AVX2 Gemma 4 tokenizer: serving BPE already runs 105k tokens in 66.5 ms post-port; whole-word memoization only matters for offline corpus prep, where HF tokenizers on Colab is not the bottleneck. | decline: serving BPE already processes 105k tokens in 66.5 ms after the local port and whole word memoization only targets offline corpus prep which is not a bottleneck |
| D03-A1 | intake-4249 | Extend existing AutoPilot trial analysis with generated-token work, attempts, accepted changes, intervention boundary and observed execution. Classify stalls from evidence before choosing clean refresh, outside review, or richer execution; use the bounded paired screen in the report. | P2 / AUTOPILOT-WORK-UNIT-AND-STALL-AUDIT-1 |
| D03-A2 | intake-4249 | Retain 10x10 code relay versus centralized-manager results as topology evidence. Trigger a small equal-budget local topology probe only after a diagnosed idea-floor case and an owning-session compute allocation; do not activate 100-agent search. | M3 |
| D03-A3 | intake-4250 | Preserve the PDF-only provenance exception, supplied pages 1–18/45 limit, iid/tail assumptions and noise pathology as companion knowledge. Revisit full appendix audit when a complete extract or source artifact is provided. | K1 |
| D03-A4 | intake-4251 | Audit pinned manifests and law-reproduction inputs offline before using fitted floors to allocate AutoPilot budgets; check generated-token definitions, corpus counts and batch-drift controls. Use the existing trial/journal evaluator rather than importing a second controller. | P2 / AUTOPILOT-WORK-UNIT-AND-STALL-AUDIT-1 |
| D03-A5 | intake-4249 | Use the noisy-incumbent warning in bounded manual kernel receipt review, reusing the existing alternating A/A noise-floor harness and gate-parameter snapshots. The held AutoKernel daemon is not required for this work. | P2 / AKX-NOISY-INCUMBENT-RECEIPT-CHECK-1 |
| D03-A6 | intake-4252 | Map one residual failure onto an existing BI/BJ or MemRL boundary, with eligible/fired/executed/outcome counters and a no-op control. Evaluate whole-corpus marginal task value, overhead, and regressions against the current incumbent; re-mine residuals after each accepted change. | P2 / AUTOPILOT-ANCHOROPT-BOUNDARY-GUARD-1 |
| D03-A7 | intake-4252 | Evaluate write-side controllers on isolated copied stores with matched construction and later held-out queries; keep episodic live-write isolation and advisory skill pruning until causal evidence clears. Reuse existing memory gates and reward writeback. | P2 / AUTOPILOT-ANCHOROPT-BOUNDARY-GUARD-1 |
| D03-A8 | intake-4253 | Add residual-cohort discovery and cited-event primary model-versus-harness labels to the existing failure tagger; retain secondary multi-label codes. Compare fixed-taxonomy-only versus discovery-assisted coverage on a frozen saved-trace set with held-out traces and human adjudication. | P3 / HARNESS-AUTOFA-RESIDUAL-TAGGER-1 |
| D03-A9 | intake-4275 | Reuse existing in-REPL stubs, CALL, search_tools/describe_tool and REPL-EMB-A7 controls; first resolve T1676 exposure and denominator evidence. Any targeted tool-placement probe must count actual invocations and compare equal tasks and budgets before asserting cost savings. | P3 / HARNESS-REPL-TOOL-AND-FINAL-RETRY-1 |
| D03-A10 | intake-4275 | Add a conformance case to the existing FINAL schema path: an invalid FINAL followed by a valid one retains sentinel objects and does not repeat a counted side-effecting tool. If broad graph retry repeats work, constrain the retry boundary using existing state and validation machinery. | P3 / HARNESS-REPL-TOOL-AND-FINAL-RETRY-1 |
| D03-A11 | intake-4205 | Record that offer/pick/reward counters and reward writeback are already implemented; preserve the distinction between injection and actual skill selection. Gate any eviction on a matched full-denominator later-window test rather than the current filtered-record statistic. | P3 / SKILLBANK-ICSL-CAUSAL-PRUNE-GATE-1 |
| D03-A12 | intake-4206 | Keep SkillStats thresholds as a reference, but make advisory prune output explicitly refuse low-pick decisions when all-in prompting has no measured pick opportunity. Treat replay_icsl_prune_ab as descriptive cohort filtering and repair the causal evaluation contract before live pruning. | P3 / SKILLBANK-ICSL-CAUSAL-PRUNE-GATE-1 |
| D03-A13 | intake-693 | Retain parent and child schema contracts as already implemented, including child repair and capped retries; bind the strict FINAL-only/no-repeated-effects check to this existing path. Do not reopen the July-closed child-schema gap. | K1 |
| D04-A1 | intake-4254 | Propose a closed-form factual-recall screen, EPYC CPU fit preferred, with optional <0.5 G4-h activation collection only after explicit eligibility review. Freeze relation/subject-disjoint folds and compare chat-correct zero-shot, 3-shot, mean-shift, shuffled pairs, rank-64 and full rotation; stop at cap or held-out futility. | P4 / COLAB-PLATONIC-RECALL-SCREEN-1 |
| D04-A2 | intake-4255 | Before any serving integration, validate residual-layer and final-prompt-token parity in an isolated reference harness, then cost an experimental llama.cpp matrix-patch path with identity and mean-shift controls. Existing additive control vectors do not implement this rotation; no production changes are authorized. | P4 / COLAB-PLATONIC-RECALL-SCREEN-1 |
| D04-A3 | intake-4256 | Monitor REINFORCE-K behind the existing own-harness RL NO_GO; reserve 0 G4-h now. Only after that gate is explicitly lifted, verify KL direction and exact sampled-token log-prob provenance, then consider a 1-4 G4-h matched synchronous-versus-lagged comparator with ratio-tail and held-out gates. | M2 |
| D04-A4 | intake-4257 | Monitor an 8-16 G4-h reduced four-agent communication-policy pilot; reserve 0 G4-h now and require a separate RL eligibility decision, single-device memory/export preflight and measured seconds/step. Start with delta=0 CMR versus token-matched vanilla swarm; 55-60 B300-h full replication remains outside this estimate. | M2 |
| D04-A5 | intake-4257 | Propose a zero-training evidence-first worker-message audit using existing worker brief and result contracts: count sourced facts, unsupported final guesses and downstream answer quality at equal message-token budgets. Keep raw-message audit separate from causal CMR estimates; existing traces lacking repeated independent swarm rollouts cannot estimate those rewards. | P3 / HARNESS-WORKER-MSG-EVIDENCE-AUDIT-1 |
| D04-A6 | intake-4256 | Before implementing a comparator, reconcile the stale research checkout with the handoff-cited pilot and Colab artifacts in an up-to-date read-only view, then re-read the real loss and receipt. Preserve existing token-normalization work rather than treating stale memento_sft.py as a newly discovered unfixed defect. | P4 / COLAB-EIR-CHECKOUT-RECONCILE-1 |
| D05-A1 | intake-4263 | If GPU0<->GPU1 or CPU<->GPU KV handoff via the HSF-5.P pinned host mirror is ever made multi-process, publish chunk-store blobs with offset-addressed (pointer-free) metadata and a release-ordered publish generation, reusing the existing content-hash plus token-equality key; no cross-host lock machinery needed on coherent DDR5. | M3 |
| D05-A2 | intake-4261 | Decline ARC activation compression and ring pipelining for the 2x MI210 box: no model is layer-split across the GPUs, and in-host PCIe Gen4 x16 makes per-hop activation transfer sub-millisecond, so compression only adds encode cost. | decline: neither two MI210 serving nor experimental CPU plus GPU hybrid offload benefits because PCIe Gen4 x16 activation hops take microseconds to 0.3 ms while ARC coding takes roughly 2 to 4 ms per hop |
| D05-A3 | intake-4261 | When projecting spec-decode tok/s from acceptance, include a slow-round inflation term (tok/s = E[C] / ((1+delta) * T_round)) measured from per-round latency tails rather than assuming mean round time. | K1 |
| D05-A4 | intake-4260 | Track Hydra critical-path latency plus tool-cost shaping as an evaluation metric idea for orchestrator multi-peer fan-out; do not pull the 321B FP8-GPTQ weights (no FP8 on gfx90a, local RL blocked). | M3 |
| D06-A1 | intake-4264 | Preserve PRIMARY graphene-root LFM3-1.7B upgrade carryover: prepare an isolated load/conversion and phone footprint/ABI/thermal screen comparing incumbent to official LFM3, Voltron standalone BF16 and Q4_K_M/Q8_0. Freeze tokenizers/templates, equal budgets and later private tasks; keep full M8.5 as a separate optional arm, never inherit its headline scores. | P5 / MODEL-VOLTRON-LFM3-GRAPHENE-CARRYOVER-1 |
| D06-A2 | intake-4265 | Plan experimental lfm3 architecture forward-port and GGUF metadata/token parity before quality runs on CPU and MI210; estimate 2-5 engineering days for architecture/conversion and backend smoke, revised after upstream diff inspection. Do not alter production or declare phone fit from weight bytes. | P5 / LLAMA-LFM3-ARCH-FORWARD-PORT-PLAN-1 |
| D06-A3 | intake-4264 | Prepare a frozen standalone-versus-M8.5 ablation packet with published-score provenance, decontamination/teacher/table audit, cold/warm memory accounting and a CPU reference for hash/gate/KL logic; budget a separate 3-7 day ROCm/logits-hook port after reference parity. Keep independent pass@1, multi-sample metrics, later held-out items and all invalid/truncated denominators. | P5 / MODEL-VOLTRON-LFM3-GRAPHENE-CARRYOVER-1 |
| D06-A4 | intake-4266 | Adopt audit patterns for conditional-memory candidates: verify actual placement and bytes rather than simulated prefetch, preserve folded-input/output distribution parity, and distinguish one vocabulary projection from total serving cost. Recover missing evaluator/reference assets and clarify code license before copying implementation; reuse existing DS41 gather and evaluation receipts. | P5 / DS41F-CONDMEM-AUDIT-PATTERNS-1 |
| D06-A5 | intake-4267 | Monitor full CHORUS retraining behind replicated equal-storage/equal-token held-out gains over a faithful Engram comparator and an identified compact-model training campaign. Retain the 142M Engram win, MoE aggregate loss and Sigsoftmax-only accuracy loss in selection notes; 8B timing projections do not authorize a Colab run. | M2 |
| D07-A1 | intake-4271 | Add a refinement-vs-composition task-type split to the existing TTC adoption receipt so any looped-Qwen3.8 or recirculation claim reports gains on longer-than-trained chains separately from refinement-only gains. | P6 / EVAL-TTC-REFINEMENT-VS-COMP-SPLIT-1 |
| D07-A2 | intake-1260 | Keep Recirculation unbuilt: no handoff or llama.cpp code references it, base models are frozen/retired, prefill is structurally serial, and the paper itself says it is not shovel-ready. Revisit only if the one-afternoon CPU family-transfer screen on Gemma/Qwen4 is ever scheduled. | M4 |
| D07-A3 | intake-4154 | Keep the Platonic Representation JEPA paper as M3 monitor; Platonic Reasoning (intake-4269) is its extension and shares the same trigger (a retrieval or non-text-modality workload). | M4 |
| D07-A4 | intake-4155 | Keep LeWorldModel at K1 background; LeJEPA/SIGReg (intake-4268) adds no serving lever, only a training-stability recipe for vision JEPAs. | M4 |
| D07-A5 | intake-4270 | Decline training or serving a learned tokenizer: GGUF tokenizers are fixed at conversion, Qwen4 own-harness RL is blocked, and the evidence is under 1B tokens. | decline: GGUF tokenizers are fixed at conversion, Qwen4 own harness reinforcement learning is blocked, and published evidence is under 1B tokens |
| D08-A1 | intake-4272 | K1: retain as architecture knowledge; decline a reproduction or performance task until usable weights and evidence exist. | K1 |
| D08-A2 | intake-4273 | Compare an OpenRouter endpoint abstraction and replaceable speech seam with Freefall in a bounded macOS dry run; verify permissions and cancellation. | P7 / SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1 |
| D08-A3 | intake-4274 | Dry-run the client against the orchestrator and tunnelled whisper.cpp; establish image, streaming, transcription and interruption compatibility before enabling actions. | P7 / SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1 |
| W1A-A1 | intake-4276 | Do not port ftq.cu; it is glue over the external libftq. Only if a Q4/Q8-class quality gap on low-bit lanes is shown, request libftq kernel source and gate a gfx90a HIP port on KLD vs A/A floor, since the trellis decoder is ALU-bound and needs wave64 shuffle and 64 KB LDS rework. | M1 |
| W1A-A2 | intake-4276 | Borrow dispatch pattern only: fused decode-GEMM at small M, decode-to-F16 plus hipBLAS above a measured crossover (FTQ uses 128/256), and fused MoE only up to 8 tokens; re-measure crossovers on MI210 MFMA rather than copying numbers. | M1 |
| W1B-A1 | intake-4277 | For a diagnosed idea-floor case, design a matched-budget solo/forum/relay/manager screen with matched caps, simultaneous batches, independent grading and complete failure denominators; run only within an assigned compute slot. | M3 |
| W1B-A2 | intake-4278 | If a compact-model training campaign is established, compare matched-budget conditional-memory baselines and verify actual FSDP residency, peak memory, gradient and export parity before projecting cost. | M2 |

## Stage-3 filing payload

```json
{
  "format_version": 2,
  "entry_updates": [
    {
      "id": "intake-693",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "2026-12-18: Existing record already says the child-schema gap closed in July. Confirmed current llm_batch/delegate schema forwarding, repair and retries plus parent output_schema handling. Parent retries reuse REPL dependencies but reset graph turn count, so strict FINAL-only retry and side-effect preservation require conformance evidence rather than a new schema implementation."
      ]
    },
    {
      "id": "intake-1260",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/context-and-token-economy.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "2026-12-18: Verified arXiv version is now 2608.17981v3 (index anchors cite v1); re-read quotes against v3 before any citation. No active handoff and no llama.cpp or orchestrator code mentions Recirculation. Stays dive-overturned: adaptive variant needs MLP training on a frozen base, Gemma-specific gains, serial prefill. Qwen3.8 is retired/frozen and Qwen4 RL is blocked, so no near-term owner. Looped Transformers survey (intake-4271) caveat: intermediate supervision helps refinement but can hinder longer chains; recirculation targets perplexity/state tracking, so judge it on refinement-only terms. Not re-read from the paper text in this dive."
      ]
    },
    {
      "id": "intake-3993",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P7 / HARNESS-COW-SANDBOX-FORK-1 transfers GCPU CoW fork primitive to Zen 5 Linux userns+overlayfs+memfd; M4 monitors warm KV scheduling.",
        "2026-12-18 re-encounter (Note 7, via @tomshardware): GCPU monitor M4 (stack-lifecycle-program.md) stays unchanged; zero-copy VRAM-resident dispatch requires a CUDA-only runtime and the host has no spare NVMe (see MFlashKV-PLE-RDNA intake-4247), while P7 / HARNESS-COW-SANDBOX-FORK-1 already transfers the Linux CoW fork primitive. Ledger D05-A2 (Dec 13) unchanged, still gated on host scheduling >10% of warm multi-turn latency."
      ]
    },
    {
      "id": "intake-4154",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/speech-and-multimodal.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 monitors Platonic Representation Hypothesis cross-modal retrieval if paired scene views and reproducible checkpoints arrive.",
        "2026-12-18: Verified version 2610.39302v1. Remains M3 monitor in speech-and-multimodal.md. Platonic Reasoning (intake-4269, 2611.41696v1) is a direct follow-on; still no retrieval/non-text modality workload to trigger."
      ]
    },
    {
      "id": "intake-4155",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1 retains LeWorldModel pixel/action world-model training recipe as background (no visual control workload).",
        "2026-12-18: Verified version 2603.19312v3. Remains K1 in routing-program.md (zero serving boxes). LeJEPA/SIGReg (intake-4268) is the likely theory base for its stabilizer; no local action."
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
        "P8 / SKILLBANK-ICSL-PRUNE-COUNTERS-1 adds ICSL offered/picked/reward counters to SkillBank gated on offline A/B replay.",
        "2026-12-18: Re-encountered via INLINE-1. Confirmed live SkillBank offer/pick/reward APIs, offered retrieval wiring, advisory candidate query and Wave BH reward-only writeback. No actual pick event exists in all-in injection; no verified live-eviction benefit follows from these counters.",
        "2026-12-18 Stage-3: bound D03-A11 to P3 / SKILLBANK-ICSL-CAUSAL-PRUNE-GATE-1 (distinguish injection vs pick; require matched full-denominator causal test)."
      ]
    },
    {
      "id": "intake-4206",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/routing-program.md",
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 retains icsl-skill-distill SkillStats as reference for P8 / SKILLBANK-ICSL-PRUNE-COUNTERS-1 (no-harm claim unablated).",
        "2026-12-18: SkillStats-inspired thresholds are already in live SkillBank, but identify_icsl_prune_candidates can flag offered-with-zero-picks under all-in prompting. replay_icsl_prune_ab removes records touching pruned skills, so its changed reward mean is selection, not matched outcomes under pruning; retain offline/advisory status.",
        "2026-12-18 Stage-3: bound D03-A12 to P3 / SKILLBANK-ICSL-CAUSAL-PRUNE-GATE-1 (refuse low-pick without pick opportunity; repair replay_icsl_prune_ab cohort filtering)."
      ]
    },
    {
      "id": "intake-4240",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / HIP-TOPK-MOE-BITPACK-SHUFFLE-1 packs (ordered_float_key, ~expert) into one 64-bit shuffle in ggml-cuda/topk-moe.cu:201-204 (D01-A1)."
      ]
    },
    {
      "id": "intake-4241",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1 monitors FTQ (AGPL-3.0, no ROCm backend, separate llama.cpp fork); revisit if HIP support or upstream type appears (D01-A2)."
      ]
    },
    {
      "id": "intake-4242",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "FIT17 FTQ 10.01 GiB Qwen4-35B-A3B is a Swift fine-tune requiring a separate 10.73-19.37 GiB --ple n-gram table (real footprint 20.74-29.38 GiB) with 87.81% vs 94.57% top-1 agreement; not a :8070 replacement."
      ]
    },
    {
      "id": "intake-4243",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / QUANT-ATOMICCHAT-AD-V2-KLD-1 benchmarks MTP-capable AD-Q4_K_M-v2 (38.58 GB) against live :8070 Q4_K_M via paired KLD vs BF16 + A/A floor (D01-A3)."
      ]
    },
    {
      "id": "intake-4244",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "halo pure-C AVX2 Gemma 4 tokenizer declined alongside intake-4245: serving BPE already runs 105k tokens in 66.5 ms post-port and offline corpus prep is not a bottleneck (D02-A4)."
      ]
    },
    {
      "id": "intake-4245",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "halo-gemma4-tokenization HF Space declined: serving BPE already runs 105k tokens in 66.5 ms post-port; 2M-slot whole-word memoization targets offline corpus prep only (D02-A4)."
      ]
    },
    {
      "id": "intake-4246",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md",
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 monitors batch-invariance probe before any Colab rollout-log-prob reuse (D02-A1); K1 records fixed-order split-KV/no-split-K/GDN-C64 design rules (D02-A2; spec decode incompatible)."
      ]
    },
    {
      "id": "intake-4247",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "MFlashKV-PLE-RDNA declined: no spare NVMe on host (single RAID0 across both data drives), RDNA wave32-only code, and existing slot save/restore covers cold resume (D02-A3)."
      ]
    },
    {
      "id": "intake-4248",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1 background reference: ml-systems-notes educational notes on AMD kernels, quantization, and roofline analysis; no new unaddressed host mechanism."
      ]
    },
    {
      "id": "intake-4249",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autopilot-program.md",
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / AUTOPILOT-WORK-UNIT-AND-STALL-AUDIT-1 (D03-A1) + P2 / AKX-NOISY-INCUMBENT-RECEIPT-CHECK-1 (D03-A5); M3 monitors 10x10 relay topology (D03-A2)."
      ]
    },
    {
      "id": "intake-4250",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1 PDF-only provenance exception (stage1-unverified, empty claim_anchors); companion to anchored intake-4249/4251 with zero PDF numbers relied upon in Stage 3 (D03-A3)."
      ]
    },
    {
      "id": "intake-4251",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autopilot-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / AUTOPILOT-WORK-UNIT-AND-STALL-AUDIT-1 audits pinned manifests, generated-token definitions, corpus counts, and batch-drift controls offline (D03-A4)."
      ]
    },
    {
      "id": "intake-4252",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autopilot-program.md",
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / AUTOPILOT-ANCHOROPT-BOUNDARY-GUARD-1 maps one residual failure to an existing BI/BJ or MemRL boundary with 4 counters + isolated copied-store write-side eval (D03-A6, D03-A7)."
      ]
    },
    {
      "id": "intake-4253",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 / HARNESS-AUTOFA-RESIDUAL-TAGGER-1 adds AutoFA residual-cohort discovery and cited-event primary model-vs-harness labels to the existing failure tagger (D03-A8)."
      ]
    },
    {
      "id": "intake-4254",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / COLAB-PLATONIC-RECALL-SCREEN-1 runs bounded closed-form Procrustes 200/200 factual-recall screen (EPYC CPU fit preferred; optional <0.5 G4-h activation collection only after explicit eligibility review) (D04-A1)."
      ]
    },
    {
      "id": "intake-4255",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / COLAB-PLATONIC-RECALL-SCREEN-1 validates residual-layer/final-prompt-token parity and costs an experimental llama.cpp matrix-patch path only if the screen passes (D04-A2)."
      ]
    },
    {
      "id": "intake-4256",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / COLAB-EIR-CHECKOUT-RECONCILE-1 reconciles stale EIR checkout ed80dce67 (D04-A6); M2 monitors REINFORCE-K at 0 G4-h behind own-harness RL NO_GO -8.00 pp (D04-A3)."
      ]
    },
    {
      "id": "intake-4257",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md",
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 / HARNESS-WORKER-MSG-EVIDENCE-AUDIT-1 runs zero-training evidence-first worker-message audit (D04-A5); M2 monitors 8-16 G4-h reduced CoMO pilot at 0 G4-h behind separate RL eligibility (D04-A4)."
      ]
    },
    {
      "id": "intake-4258",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1 background: perplexityai/hydra Rust peer-team harness overlaps orchestrator existing global-workspace blackboard (src/graph/state.py:247); Hydra's value is in the trained policy, not the harness."
      ]
    },
    {
      "id": "intake-4259",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1 PDF-only provenance exception (stage1-unverified, empty claim_anchors); companion to intake-4258/4260 with zero PDF numbers relied upon in Stage 3."
      ]
    },
    {
      "id": "intake-4260",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/autopilot-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 monitors Hydra critical-path latency + tool-cost shaping as a multi-peer fan-out evaluation metric; 321B FP8-GPTQ weights not pulled (no FP8 on gfx90a, local RL blocked) (D05-A4)."
      ]
    },
    {
      "id": "intake-4261",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Declined ARC activation compression for both 2x MI210 (no inter-GPU layer split) and experimental CPU+GPU hybrid (-ncmoe/llama-moe-cache/partial -ngl): PCIe Gen4 x16 (~25 GB/s) transfers activations in ~2-14 us (decode) / ~0.07 ms (32-tok chunk) / ~0.3 ms (8 MB) vs ~2-4 ms/hop ARC coding overhead (D05-A2); K1 retains slow-round inflation term tok/s = E[C] / ((1+delta)*T_round) (D05-A3)."
      ]
    },
    {
      "id": "intake-4262",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "PluralisResearch/lampas ring-serving repo declined alongside intake-4261: neither 2x MI210 nor experimental CPU+GPU hybrid benefits over ~25 GB/s PCIe Gen4 x16 vs ~2-4 ms/hop ARC coding overhead; only triggers on <=1 Gbit/s inter-host splits (D05-A2)."
      ]
    },
    {
      "id": "intake-4263",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 monitors TraCT offset-addressed pointer-free chunk metadata + release-ordered publish generation if HSF-5.P mirror ever becomes multi-process (D05-A1)."
      ]
    },
    {
      "id": "intake-4264",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / MODEL-VOLTRON-LFM3-GRAPHENE-CARRYOVER-1 preserves PRIMARY graphene-root LFM3-1.7B upgrade carryover plus separate M8.5 ablation/provenance/license/memory audit (D06-A1, D06-A3)."
      ]
    },
    {
      "id": "intake-4265",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / LLAMA-LFM3-ARCH-FORWARD-PORT-PLAN-1 plans experimental lfm3 architecture forward-port (b12128+ vs local lfm2/lfm2moe only) and parity smoke (D06-A2)."
      ]
    },
    {
      "id": "intake-4266",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / DS41F-CONDMEM-AUDIT-PATTERNS-1 adopts CHORUS residency, parity, full-aggregate, and license/reference audit patterns for conditional-memory candidates (D06-A4)."
      ]
    },
    {
      "id": "intake-4267",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 monitors full CHORUS retraining behind replicated equal-storage/equal-token held-out gains over faithful Engram and an identified compact-model campaign (D06-A5)."
      ]
    },
    {
      "id": "intake-4268",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/context-and-token-economy.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M4 tracks LeJEPA/SIGReg as vision-SSL training-stability companion to intake-4155 LeWorldModel; no serving lever (D07-A4)."
      ]
    },
    {
      "id": "intake-4269",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/context-and-token-economy.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M4 tracks Platonic Reasoning as extension of intake-4154 JEPA cluster; no retrieval or non-text modality workload to trigger (D07-A3)."
      ]
    },
    {
      "id": "intake-4270",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Implicit Neural Tokenizers declined: GGUF tokenizers are fixed at conversion, Qwen4 own-harness RL is blocked, and evidence is under 1B tokens (D07-A5)."
      ]
    },
    {
      "id": "intake-4271",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 / EVAL-TTC-REFINEMENT-VS-COMP-SPLIT-1 adds refinement-vs-composition task-type split to the TTC adoption receipt (D07-A1)."
      ]
    },
    {
      "id": "intake-4272",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1 architecture reference only: Open-Neon single-file PyTorch synthesis with undisclosed dimensions, no weights, and no identifiable license (D08-A1)."
      ]
    },
    {
      "id": "intake-4273",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speech-and-multimodal.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P7 / SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1 retains OpenSkydive (Apache 2.0) as native macOS comparison alongside Freefall (hardcoded OpenRouter.swift:164 seam) (D08-A2)."
      ]
    },
    {
      "id": "intake-4274",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speech-and-multimodal.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P7 / SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1 prioritizes Freefall (MIT) as lower-wiring macOS voice+screen baseline via SSH local forwards to EPYC :8000 and MI210 whisper.cpp (D08-A3)."
      ]
    },
    {
      "id": "intake-4275",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 / HARNESS-REPL-TOOL-AND-FINAL-RETRY-1 grounds T1676 exposure/denominator resolution and invalid->valid FINAL sentinel-retention conformance (stage1-unverified inline; zero inline numbers relied upon) (D03-A9, D03-A10)."
      ]
    },
    {
      "id": "intake-4276",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1 Stage-2b Wave-1 expansion of intake-4241: ftq.cu is CUDA-only glue over external libftq (FP16-MMA fused M<=128, W8A8 32<=M<=256, fused MoE <=8 tokens, no HIP CMake branch) (W1A-A1, W1A-A2)."
      ]
    },
    {
      "id": "intake-4277",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/autopilot-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 Stage-2b Wave-1 expansion of intake-4249: resolved to HF dataset card (1,521 runs, 13,081 graded rows across 12 tasks vs 14,325 cited in 4249; solo batch-drift & manager ungraded-planner confounds) (W1B-A1)."
      ]
    },
    {
      "id": "intake-4278",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 Stage-2b Wave-1 expansion of intake-4267: chorus-grad-8b uses FSDP parameter sharding with chunked Sigsoftmax (chunk_size=1024), estimated 42% MFU on 8xH100/B200, no CPU offload or measured cluster run (W1B-A2)."
      ]
    }
  ],
  "opportunity_reviews": {
    "P1": {
      "project_objective": "Stage two targeted inference-layer tasks: v14 topk-moe 64-bit bitpacked argmax shuffle (#55644) and a local MTP-capable AtomicChat AD-Q4_K_M-v2 KLD comparator vs live :8070 Q4_K_M.",
      "implementation_ref": "llama.cpp@b50185a54 ggml/src/ggml-cuda/topk-moe.cu:201-204 & live :8070 Qwen4-35B-A3B-Q4_K_M",
      "gap": "topk-moe.cu executes three __shfl_xor_sync calls per wave64 argmax reduction step (val, val_s, expert); MTP-capable AtomicChat AD-Q4_K_M-v2 lacks a local KLD-vs-BF16 comparison against live :8070 Q4_K_M.",
      "operational_change": "Stage HIP-TOPK-MOE-BITPACK-SHUFFLE-1 (experimental v14) and QUANT-ATOMICCHAT-AD-V2-KLD-1 (offline KLD comparator vs :8070).",
      "benefit_direction": "Cleaner wave64 MoE argmax shuffle efficiency and verified quant quality frontier without dropping MTP.",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "Experimental v14 build with bit-exact gfx90a routing parity; local BF16 reference with alternating A/A floor for KLD.",
      "closure_basis": "FIT17 FTQ Swift fine-tune (intake-4242) declined; FTQ/ftq.cu (4241/4276) monitored under M1."
    },
    "P2": {
      "project_objective": "Upgrade AutoPilot trial accounting with generated-token work & stall-cause checks, map one AnchorOpt residual boundary guard (plus isolated write-side MemRL eval), and add noisy-incumbent checks to manual AKX receipts.",
      "implementation_ref": "epyc-orchestrator@84cbc8a8 AutoPilot Wave BI/BJ journal, MemRL store, and AKX manual receipt harness",
      "gap": "Trial analysis lacks unified generated-token work & stall-cause classification; residual failures lack a 4-counter boundary guard with isolated copied-store write-side eval; manual AKX receipts lack explicit noisy-incumbent guardrails.",
      "operational_change": "Stage AUTOPILOT-WORK-UNIT-AND-STALL-AUDIT-1, AUTOPILOT-ANCHOROPT-BOUNDARY-GUARD-1, and AKX-NOISY-INCUMBENT-RECEIPT-CHECK-1 (zero new controllers; AutoKernel loop stays HARD-HELD).",
      "benefit_direction": "Higher-signal AutoPilot refresh/budget decisions, causal boundary/memory evaluation, and safer manual kernel promotion.",
      "owner": "handoffs/active/autopilot-program.md",
      "execution_conditions": "Offline analysis on existing journals/traces and isolated copied stores; no autonomous-loop activation.",
      "closure_basis": "10x10 relay topology and solo-vs-forum dataset monitored under M3; paper.pdf provenance recorded under K1."
    },
    "P3": {
      "project_objective": "Extend the harness failure tagger with AutoFA residual-cohort discovery, add REPL/FINAL-retry conformance & T1676 exposure resolution, harden SkillBank ICSL pruning against all-in-injection false low-pick flags, and run a zero-training evidence-first worker-message audit.",
      "implementation_ref": "epyc-orchestrator@84cbc8a8 failure tagger, REPL/FINAL schema path, SkillBank ICSL hooks, worker_task_brief.py",
      "gap": "Failure tagger relies on fixed taxonomy without residual-cohort discovery; T1676 exposure/denominators and invalid->valid FINAL sentinel retention lack conformance evidence; SkillBank identify_icsl_prune_candidates can flag zero-pick under all-in injection and replay_icsl_prune_ab filters rows (selection bias); worker briefs lack an evidence-first message audit.",
      "operational_change": "Stage HARNESS-AUTOFA-RESIDUAL-TAGGER-1, HARNESS-REPL-TOOL-AND-FINAL-RETRY-1, SKILLBANK-ICSL-CAUSAL-PRUNE-GATE-1, and HARNESS-WORKER-MSG-EVIDENCE-AUDIT-1.",
      "benefit_direction": "Sharper failure forensics, verified non-repeating FINAL retries, bias-free SkillBank pruning, and zero-training message quality metrics.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Zero-GPU/non-inference code & saved-trace evaluations with full denominators.",
      "closure_basis": "fast-rlm (intake-693) child-schema gap remains closed under K1; zero unverified intake-4275 inline claims relied upon."
    },
    "P4": {
      "project_objective": "Propose a bounded closed-form Platonic Self-Refinement factual-recall screen (EPYC CPU SVD fit preferred; optional <0.5 G4-h activation collection only after explicit eligibility review) and reconcile the stale local epyc-inference-research checkout & Tsuki DROP ledger row.",
      "implementation_ref": "handoffs/active/colab-training-program.md (INF-89), /mnt/raid0/llm/epyc-inference-research (stale ed80dce67), llama.cpp/src/llama-adapter.cpp:22-28",
      "gap": "Closed-form Procrustes factual recall has no disjoint 200/200 local screen (and llama-adapter.cpp only implements additive ggml_add mean-shift, not dxd rotation); local EIR checkout lags handoff-cited commits (f405620ae, c64789bbb, 77d393b54) and line 25 still reflects dropped Tsuki 2-3 h.",
      "operational_change": "Stage COLAB-PLATONIC-RECALL-SCREEN-1 (CPU fit preferred; optional <0.5 G4-h only after explicit eligibility review) and COLAB-EIR-CHECKOUT-RECONCILE-1.",
      "benefit_direction": "Zero-gradient recall evaluation at minimal/zero Colab burn plus clean research-checkout and budget-ledger hygiene.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Headline 14-34 G4-h committed ceiling unchanged (0 G4-h added now); explicit eligibility gate before any <0.5 G4-h activation collection.",
      "closure_basis": "REINFORCE-K and CoMO stay at 0 G4-h in M2 behind own-harness RL NO_GO (-8.00 pp) / separate RL eligibility."
    },
    "P5": {
      "project_objective": "Preserve the PRIMARY graphene-root LFM3-1.7B upgrade carryover for Voltron-1.4-mini (with separate M8.5 ablation/provenance/license audit), plan the experimental llama.cpp lfm3 forward-port, and adopt CHORUS conditional-memory audit patterns for DS41F.",
      "implementation_ref": "llama.cpp@b50185a54 src/llama-arch.cpp:124 & src/llama-dsv41-engram.cpp; handoffs/active/model-evaluation-queue.md",
      "gap": "Local llama.cpp lacks lfm3 architecture (only lfm2/lfm2moe); Voltron headline scores belong to BF16+M8.5+24k think rather than standalone GGUF, vllm_transmute_plugin.py copies mmap to device (contradicting zero-VRAM), and no standalone LICENSE file exists; CHORUS simulates prefetch and misses eval_reference/license.",
      "operational_change": "Stage MODEL-VOLTRON-LFM3-GRAPHENE-CARRYOVER-1, LLAMA-LFM3-ARCH-FORWARD-PORT-PLAN-1, and DS41F-CONDMEM-AUDIT-PATTERNS-1.",
      "benefit_direction": "Protects the PRIMARY graphene-root LFM3-1.7B upgrade objective with rigorous standalone vs M8.5 separation and hardens DS41F conditional-memory audits.",
      "owner": "handoffs/active/model-evaluation-queue.md",
      "execution_conditions": "Isolated experimental prefix; no production changes; no phone-fit claim from weight bytes.",
      "closure_basis": "CHORUS / chorus-grad-8b full retraining monitored under M2; intake-599 Engram cross-checked as context."
    },
    "P6": {
      "project_objective": "Add a refinement-versus-composition task-type split to the existing TTC adoption receipt so looped-transformer and recirculation claims isolate unseen-depth generalization from refinement-only gains.",
      "implementation_ref": "handoffs/active/eval-tower-program.md TTC adoption receipt",
      "gap": "TTC adoption receipt does not yet mandate separating refinement-only gains from unseen-depth composition gains when assessing looped/recurrent architectures.",
      "operational_change": "Stage EVAL-TTC-REFINEMENT-VS-COMP-SPLIT-1.",
      "benefit_direction": "Prevents conflating fixed-depth refinement with length generalization on future looped-model/recirculation reviews.",
      "owner": "handoffs/active/eval-tower-program.md",
      "execution_conditions": "Receipt schema/template update only; zero inference cost.",
      "closure_basis": "Directly satisfies D07-A1 (intake-4271)."
    },
    "P7": {
      "project_objective": "Run a dry-run-only paired macOS voice+screen desktop-agent probe wiring Freefall (MIT baseline) alongside OpenSkydive (Apache 2.0 comparison) against EPYC :8000 and tunnelled MI210 whisper.cpp.",
      "implementation_ref": "epyc-orchestrator openai_compat.py, chat_vision.py:408, MI210 whisper.cpp, handoffs/active/speech-and-multimodal.md",
      "gap": "No live dry-run proof that Freefall or OpenSkydive macOS voice+screen agents interoperate cleanly with EPYC :8000 vision/streaming and tunnelled MI210 whisper.cpp (OpenSkydive hardcodes OpenRouter.swift:164; Freefall restricts whisper-local to literal loopback :8178).",
      "operational_change": "Stage SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1 prioritizing Freefall (MIT) with OpenSkydive (Apache 2.0) as native comparison, dry-run-only.",
      "benefit_direction": "Low-risk desktop voice+screen frontend evaluation reusing existing local inference backends.",
      "owner": "handoffs/active/speech-and-multimodal.md",
      "execution_conditions": "Controlled SSH local forwards on non-sensitive manifest; dry-run-only with zero unintended actions.",
      "closure_basis": "Directly satisfies Daniele request Note 23 (D08-A2, D08-A3)."
    },
    "M1": {
      "project_objective": "Monitor FTQ (AGPL-3.0, no ROCm) and ftq.cu dispatch glue (external libftq) for upstream HIP support or low-bit quality-gap triggers; retain fused-vs-decode+hipBLAS crossover pattern.",
      "implementation_ref": "handoffs/active/quantization-and-low-bit.md; lifeiteng/FTQ & ftq.cu (intake-4241, 4276)",
      "gap": "FTQ is AGPL-3.0 with no HIP/ROCm CMake branch; ftq.cu is CUDA-only glue over external libftq so trellis decode/MMA PTX/LDS cannot be audited from it.",
      "operational_change": "Monitor only; revisit if upstream HIP backend appears or a low-bit quality gap justifies requesting libftq source.",
      "benefit_direction": "Avoids porting an AGPL closed-kernel fork while recording its fused-vs-decode+BLAS crossover pattern.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Trigger on upstream HIP support or explicit low-bit lane quality gap.",
      "closure_basis": "Covers D01-A2, W1A-A1, and W1A-A2."
    },
    "M2": {
      "project_objective": "Monitor blocked/pending training and RL candidates with 0 G4-h reserved now: Invariant-kernel batch-invariance probe, REINFORCE-K (behind own-harness RL NO_GO), CoMO (behind separate RL eligibility; 55-60 B300-h full cost), and CHORUS / chorus-grad-8b retraining.",
      "implementation_ref": "handoffs/active/colab-training-program.md; HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO (-8.00 pp)",
      "gap": "Own-harness RL is blocked (-8.00 pp); CoMO full run costs 55-60 B300-h and delta=1 adds 1.56x decoded tokens; CHORUS has no replicated matched-budget win over faithful Engram; Invariant-kernel drift probe awaits rollout-log-prob reuse.",
      "operational_change": "Monitor only; reserve 0 G4-h now.",
      "benefit_direction": "Protects Colab INF-89 quota (~198.2 G4-h remaining) until gating quality/eligibility decisions clear.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Explicit RL eligibility decision, batch-drift evidence, or replicated matched-budget compact-model gain.",
      "closure_basis": "Covers D02-A1, D04-A3, D04-A4, D06-A5, and W1B-A2."
    },
    "M3": {
      "project_objective": "Monitor multi-agent topology and serving-architecture leads: autoresearch 10x10 relay / solo-vs-forum dataset (matched-budget trigger only on diagnosed idea floor), TraCT pointer-free KV chunk handoff, and Hydra critical-path latency metric.",
      "implementation_ref": "handoffs/active/autopilot-program.md, kv-cache-program.md (HSF-5.P), harness-program.md",
      "gap": "Multi-agent 10x10 relay/forum gains carry batch-drift & ungraded-planner confounds (intake-4277); HSF-5.P mirror is not yet multi-process; Hydra 321B FP8-GPTQ cannot run on gfx90a.",
      "operational_change": "Monitor only; no 100-agent search, no multi-process KV refactor, and no 321B weight pull.",
      "benefit_direction": "Retains validated triggers without premature infrastructure churn.",
      "owner": "handoffs/active/autopilot-program.md",
      "execution_conditions": "Diagnosed idea floor + compute allocation (topology), multi-process HSF-5.P need (TraCT), or multi-peer metric rollout (Hydra).",
      "closure_basis": "Covers D03-A2, W1B-A1, D05-A1, and D05-A4."
    },
    "M4": {
      "project_objective": "Monitor adjacent representation/recurrence baselines: DeepMind Recirculation (intake-1260, now v3; serial prefill, retired base), Platonic Representation/Reasoning JEPA cluster, and LeWorldModel/LeJEPA.",
      "implementation_ref": "handoffs/active/context-and-token-economy.md, speech-and-multimodal.md, routing-program.md",
      "gap": "Recirculation (now 2608.17981v3) has serial prefill and retired/frozen bases with zero local code refs; JEPA cluster lacks a retrieval/non-text modality workload or serving lever.",
      "operational_change": "Monitor only; zero implementation tasks.",
      "benefit_direction": "Keeps prior re-encounters reconciled (incl. v3 version notes) without scope drift.",
      "owner": "handoffs/active/context-and-token-economy.md",
      "execution_conditions": "Explicit CPU family-transfer screen (Recirculation) or retrieval/non-text modality workload (JEPA).",
      "closure_basis": "Covers D07-A2, D07-A3, and D07-A4 (and companion intake-4268/4269)."
    },
    "K1": {
      "project_objective": "Record knowledge-only references (Invariant-kernel fixed-order design note, autoresearch PDF-only provenance, fast-rlm closed child-schema baseline, Pluralis slow-round inflation formula, Open-Neon no-weights repo).",
      "implementation_ref": "research/intake_index.yaml (intake-693, 4246, 4248, 4250, 4258, 4259, 4261, 4272)",
      "gap": "Background design notes, PDF-only provenance exceptions, already-closed child-schema contracts, or no-weights/no-license community reproductions.",
      "operational_change": "None (knowledge-only KB entries).",
      "benefit_direction": "Preserves analytical principles (slow-round inflation formula, fixed-order reduction rules) without inflating the active queue.",
      "owner": "handoffs/active/autokernel-akx-program.md",
      "execution_conditions": "Background reference only.",
      "closure_basis": "Covers D02-A2, D03-A3, D03-A13, D05-A3, and D08-A1."
    }
  },
  "opportunity_scan": [
    {
      "scan_id": "OS-01",
      "source_ref": "intake-4240",
      "implementation_ref": "llama.cpp ggml-cuda/topk-moe.cu:201-204",
      "mechanism": "64-bit bitpacked (ordered float key, ~expert) single-shuffle argmax reduction.",
      "consumer": "v14 MI210 wave64 MoE routing kernel",
      "application": "Stage in P1 / HIP-TOPK-MOE-BITPACK-SHUFFLE-1.",
      "disposition": "actionable",
      "ledger_ids": [
        "D01-A1"
      ],
      "basis": ""
    },
    {
      "scan_id": "OS-02",
      "source_ref": "intake-4243",
      "implementation_ref": "live :8070 Qwen4-35B-A3B-Q4_K_M",
      "mechanism": "Atomic Dynamic 2.0 MTP-capable Q4_K_M quant vs local imatrix quant.",
      "consumer": "MI210 :8070 production quant selection",
      "application": "Stage paired KLD-vs-BF16 + A/A floor in P1 / QUANT-ATOMICCHAT-AD-V2-KLD-1.",
      "disposition": "actionable",
      "ledger_ids": [
        "D01-A3"
      ],
      "basis": ""
    },
    {
      "scan_id": "OS-03",
      "source_ref": "intake-4241, intake-4242, intake-4276",
      "implementation_ref": "quantization-and-low-bit.md / llama.cpp ggml-cuda",
      "mechanism": "0.125 bpw Flexible Trellis Quantization & fused-vs-decode+BLAS dispatch glue (external libftq).",
      "consumer": "Low-bit quantization frontier",
      "application": "Monitor in M1; FIT17 Swift fine-tune declined (real footprint 20.74-29.38 GiB with --ple).",
      "disposition": "context-only",
      "ledger_ids": [
        "D01-A2",
        "W1A-A1",
        "W1A-A2"
      ],
      "basis": "AGPL-3.0 fork with no HIP/ROCm CMake branch and external libftq kernel source."
    },
    {
      "scan_id": "OS-04",
      "source_ref": "intake-4246",
      "implementation_ref": "colab-training-program.md & autokernel-akx-program.md",
      "mechanism": "Fixed-order split-KV/no-split-K/GDN-C64 batch-invariant forward reductions.",
      "consumer": "Colab RL rollout-log-prob reuse & HIP kernel design",
      "application": "Monitor probe in M2; retain design note in K1.",
      "disposition": "context-only",
      "ledger_ids": [
        "D02-A1",
        "D02-A2"
      ],
      "basis": "CUDA/CuTe/Triton only and incompatible with speculative decoding; AutoKernel stays hard-held."
    },
    {
      "scan_id": "OS-05",
      "source_ref": "intake-4244, intake-4245, intake-4247, intake-3993",
      "implementation_ref": "kv-cache-program.md, cpu-decode-roofline-program.md, /mnt/raid0",
      "mechanism": "GPU-initiated raw NVMe KV tiering (MFlashKV-PLE-RDNA) and AVX2 Gemma 4 memoized BPE tokenizer (halo).",
      "consumer": "MI210 cold KV & CPU preprocessing",
      "application": "Decline both; retain GCPU M4 monitor unchanged.",
      "disposition": "declined",
      "ledger_ids": [
        "D02-A3",
        "D02-A4"
      ],
      "basis": "No spare NVMe (single RAID0) + RDNA wave32-only; serving BPE already runs 105k tokens in 66.5 ms."
    },
    {
      "scan_id": "OS-06",
      "source_ref": "intake-4249, intake-4251, intake-4252",
      "implementation_ref": "epyc-orchestrator AutoPilot Wave BI/BJ, MemRL, AKX manual receipts",
      "mechanism": "Generated-token work & stall-cause auditing, AnchorOpt 4-counter boundary guard + isolated write-side eval, noisy-incumbent receipt check.",
      "consumer": "AutoPilot, MemRL, and manual AKX reviews",
      "application": "Stage in P2 (3 boxes).",
      "disposition": "actionable",
      "ledger_ids": [
        "D03-A1",
        "D03-A4",
        "D03-A5",
        "D03-A6",
        "D03-A7"
      ],
      "basis": ""
    },
    {
      "scan_id": "OS-07",
      "source_ref": "intake-4249, intake-4250, intake-4277",
      "implementation_ref": "autopilot-program.md",
      "mechanism": "10x10 code-relay vs manager topology evidence and solo-vs-forum HF dataset (13,081 graded rows).",
      "consumer": "AutoPilot / multi-agent search topology",
      "application": "Monitor topology trigger in M3; retain PDF provenance in K1.",
      "disposition": "context-only",
      "ledger_ids": [
        "D03-A2",
        "D03-A3",
        "W1B-A1"
      ],
      "basis": "Batch-drift and ungraded-planner confounds in dataset; no diagnosed idea-floor trigger yet; paper.pdf is stage1-unverified."
    },
    {
      "scan_id": "OS-08",
      "source_ref": "intake-4253, intake-4275, intake-4205, intake-4206, intake-693",
      "implementation_ref": "epyc-orchestrator failure tagger, REPL/FINAL path, SkillBank ICSL hooks",
      "mechanism": "AutoFA residual-cohort discovery, REPL/FINAL sentinel-retention conformance, ICSL causal prune gate.",
      "consumer": "Harness forensics, REPL runtime, and SkillBank pruning",
      "application": "Stage in P3 (3 boxes); keep intake-693 closed child-schema in K1.",
      "disposition": "actionable",
      "ledger_ids": [
        "D03-A8",
        "D03-A9",
        "D03-A10",
        "D03-A11",
        "D03-A12",
        "D03-A13"
      ],
      "basis": "D03-A13 closed under K1 as already implemented; other 5 actionable."
    },
    {
      "scan_id": "OS-09",
      "source_ref": "intake-4254, intake-4255, intake-4256, intake-4257",
      "implementation_ref": "colab-training-program.md (INF-89), llama-adapter.cpp, worker_task_brief.py, EIR checkout",
      "mechanism": "Closed-form Procrustes 200/200 recall screen, EIR checkout reconciliation, and zero-training evidence-first worker-message audit.",
      "consumer": "Colab INF-89, harness worker briefs, and research-repo hygiene",
      "application": "Stage in P4 (2 boxes) and P3 (1 box).",
      "disposition": "actionable",
      "ledger_ids": [
        "D04-A1",
        "D04-A2",
        "D04-A5",
        "D04-A6"
      ],
      "basis": ""
    },
    {
      "scan_id": "OS-10",
      "source_ref": "intake-4256, intake-4257",
      "implementation_ref": "colab-training-program.md & harness-program.md NO_GO gate",
      "mechanism": "REINFORCE-K unclipped IS + reverse-KL async RL and CoMO counterfactual message optimization.",
      "consumer": "Colab INF-89 off-host RL",
      "application": "Monitor in M2 at 0 G4-h reserved now.",
      "disposition": "context-only",
      "ledger_ids": [
        "D04-A3",
        "D04-A4"
      ],
      "basis": "Blocked by HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO (-8.00 pp) and separate RL eligibility; CoMO full run is 55-60 B300-h."
    },
    {
      "scan_id": "OS-11",
      "source_ref": "intake-4258, intake-4259, intake-4260, intake-4261, intake-4262, intake-4263",
      "implementation_ref": "kv-cache-program.md, speculative-decoding.md, src/graph/state.py:247",
      "mechanism": "Hydra critical-path metric, TraCT pointer-free KV chunk handoff, Pluralis slow-round inflation term & ARC compression.",
      "consumer": "Multi-peer metrics, future multi-process KV, and spec-decode projections",
      "application": "Monitor TraCT/Hydra in M3; K1 slow-round formula; decline ARC compression.",
      "disposition": "context-only",
      "ledger_ids": [
        "D05-A1",
        "D05-A2",
        "D05-A3",
        "D05-A4"
      ],
      "basis": "No layer-split model across 2x MI210 (declines ARC); HSF-5.P single-process; 321B FP8-GPTQ unsupported on gfx90a."
    },
    {
      "scan_id": "OS-12",
      "source_ref": "intake-4264, intake-4265, intake-4266, intake-4267, intake-4278",
      "implementation_ref": "llama.cpp src/llama-arch.cpp:124, src/llama-dsv41-engram.cpp, model-evaluation-queue.md",
      "mechanism": "Voltron/LFM3 graphene-root upgrade carryover + M8.5 ablation, experimental lfm3 forward-port, CHORUS audit patterns.",
      "consumer": "graphene-root LFM3-1.7B lane, experimental llama.cpp, DS41F conditional memory",
      "application": "Stage in P5 (3 boxes); monitor CHORUS/8B retraining in M2.",
      "disposition": "actionable",
      "ledger_ids": [
        "D06-A1",
        "D06-A2",
        "D06-A3",
        "D06-A4",
        "D06-A5",
        "W1B-A2"
      ],
      "basis": "D06-A5 and W1B-A2 monitored under M2; D06-A1..A4 actionable."
    },
    {
      "scan_id": "OS-13",
      "source_ref": "intake-4268, intake-4269, intake-4270, intake-4271, intake-1260, intake-4154, intake-4155",
      "implementation_ref": "eval-tower-program.md TTC receipt & context-and-token-economy.md",
      "mechanism": "Looped-transformer refinement-vs-composition split; Recirculation v3 & JEPA cluster; Implicit Neural Tokenizers.",
      "consumer": "TTC evaluation receipts & long-horizon architecture monitoring",
      "application": "Stage P6 / EVAL-TTC-REFINEMENT-VS-COMP-SPLIT-1; monitor in M4; decline INT.",
      "disposition": "actionable",
      "ledger_ids": [
        "D07-A1",
        "D07-A2",
        "D07-A3",
        "D07-A4",
        "D07-A5"
      ],
      "basis": "D07-A1 actionable; D07-A2..A4 monitored in M4; D07-A5 declined (fixed GGUF tokenizers, RL blocked)."
    },
    {
      "scan_id": "OS-14",
      "source_ref": "intake-4272, intake-4273, intake-4274",
      "implementation_ref": "epyc-orchestrator :8000 openai_compat.py & MI210 whisper.cpp",
      "mechanism": "Freefall & OpenSkydive macOS voice+screen desktop agents; Open-Neon PyTorch synthesis.",
      "consumer": "Desktop user-facing frontend over local EPYC/MI210 backends",
      "application": "Stage P7 / SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1; retain Open-Neon in K1.",
      "disposition": "actionable",
      "ledger_ids": [
        "D08-A1",
        "D08-A2",
        "D08-A3"
      ],
      "basis": "D08-A1 retained in K1 (no weights/license); D08-A2..A3 actionable."
    }
  ],
  "actionable_additions": [
    {
      "ledger_id": "D01-A1",
      "source": "intake-4240",
      "action": "When next touching topk-moe.cu, pack (ordered float key, ~expert) into a 64-bit word so the wave64 argmax reduction shuffles one value instead of three; verify bit-exact routing on gfx90a.",
      "terminal_mapping": "P1 / HIP-TOPK-MOE-BITPACK-SHUFFLE-1"
    },
    {
      "ledger_id": "D01-A2",
      "source": "intake-4241",
      "action": "Monitor FTQ for a HIP backend or upstream llama.cpp type; AVX-512 path could be benchmarked on Zen 5 offline only. Decline integration for now (AGPL fork, no ROCm).",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "D01-A3",
      "source": "intake-4243",
      "action": "Run our own KLD (vs BF16, A/A floor) for AD-Q4_K_M-v2 against the live :8070 Q4_K_M before any swap; keep MTP-capable variant.",
      "terminal_mapping": "P1 / QUANT-ATOMICCHAT-AD-V2-KLD-1"
    },
    {
      "ledger_id": "D02-A1",
      "source": "intake-4246",
      "action": "Add a batch-invariance probe to the Colab RL/distill design: before any rollout-log-prob reuse, measure llama.cpp logprob drift bs=1 vs -np 4 (MMVQ vs MMQ dispatch) on Qwen4-35B-A3B; treat Invariant-kernel's fixed-order split-KV/GEMM/GDN-C64 rules as the gfx90a blueprint only if drift is material.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "D02-A2",
      "source": "intake-4246",
      "action": "Record as kernel-design note: a fixed-region split-KV FA merge order and a no-split-K skinny GEMM would make HIP outputs batch-invariant; do not build while AutoKernel stays hard-held and spec decoding is incompatible with the guarantee.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D02-A3",
      "source": "intake-4247",
      "action": "Decline GPU-direct raw NVMe KV tier on this host: no spare NVMe (RAID0 over both data drives), RDNA wave32-only code, and existing slot save/restore covers cold resume; revisit only if a dedicated drive is added and GCPU warm-turn instrumentation shows restore I/O dominating.",
      "terminal_mapping": "decline: no spare NVMe drive on this host because both data drives sit in a single array, code is RDNA wave32 only, and existing slot save and restore covers cold resume"
    },
    {
      "ledger_id": "D02-A4",
      "source": "intake-4245",
      "action": "Decline porting the AVX2 Gemma 4 tokenizer: serving BPE already runs 105k tokens in 66.5 ms post-port; whole-word memoization only matters for offline corpus prep, where HF tokenizers on Colab is not the bottleneck.",
      "terminal_mapping": "decline: serving BPE already processes 105k tokens in 66.5 ms after the local port and whole word memoization only targets offline corpus prep which is not a bottleneck"
    },
    {
      "ledger_id": "D03-A1",
      "source": "intake-4249",
      "action": "Extend existing AutoPilot trial analysis with generated-token work, attempts, accepted changes, intervention boundary and observed execution. Classify stalls from evidence before choosing clean refresh, outside review, or richer execution; use the bounded paired screen in the report.",
      "terminal_mapping": "P2 / AUTOPILOT-WORK-UNIT-AND-STALL-AUDIT-1"
    },
    {
      "ledger_id": "D03-A2",
      "source": "intake-4249",
      "action": "Retain 10x10 code relay versus centralized-manager results as topology evidence. Trigger a small equal-budget local topology probe only after a diagnosed idea-floor case and an owning-session compute allocation; do not activate 100-agent search.",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "D03-A3",
      "source": "intake-4250",
      "action": "Preserve the PDF-only provenance exception, supplied pages 1\u201318/45 limit, iid/tail assumptions and noise pathology as companion knowledge. Revisit full appendix audit when a complete extract or source artifact is provided.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D03-A4",
      "source": "intake-4251",
      "action": "Audit pinned manifests and law-reproduction inputs offline before using fitted floors to allocate AutoPilot budgets; check generated-token definitions, corpus counts and batch-drift controls. Use the existing trial/journal evaluator rather than importing a second controller.",
      "terminal_mapping": "P2 / AUTOPILOT-WORK-UNIT-AND-STALL-AUDIT-1"
    },
    {
      "ledger_id": "D03-A5",
      "source": "intake-4249",
      "action": "Use the noisy-incumbent warning in bounded manual kernel receipt review, reusing the existing alternating A/A noise-floor harness and gate-parameter snapshots. The held AutoKernel daemon is not required for this work.",
      "terminal_mapping": "P2 / AKX-NOISY-INCUMBENT-RECEIPT-CHECK-1"
    },
    {
      "ledger_id": "D03-A6",
      "source": "intake-4252",
      "action": "Map one residual failure onto an existing BI/BJ or MemRL boundary, with eligible/fired/executed/outcome counters and a no-op control. Evaluate whole-corpus marginal task value, overhead, and regressions against the current incumbent; re-mine residuals after each accepted change.",
      "terminal_mapping": "P2 / AUTOPILOT-ANCHOROPT-BOUNDARY-GUARD-1"
    },
    {
      "ledger_id": "D03-A7",
      "source": "intake-4252",
      "action": "Evaluate write-side controllers on isolated copied stores with matched construction and later held-out queries; keep episodic live-write isolation and advisory skill pruning until causal evidence clears. Reuse existing memory gates and reward writeback.",
      "terminal_mapping": "P2 / AUTOPILOT-ANCHOROPT-BOUNDARY-GUARD-1"
    },
    {
      "ledger_id": "D03-A8",
      "source": "intake-4253",
      "action": "Add residual-cohort discovery and cited-event primary model-versus-harness labels to the existing failure tagger; retain secondary multi-label codes. Compare fixed-taxonomy-only versus discovery-assisted coverage on a frozen saved-trace set with held-out traces and human adjudication.",
      "terminal_mapping": "P3 / HARNESS-AUTOFA-RESIDUAL-TAGGER-1"
    },
    {
      "ledger_id": "D03-A9",
      "source": "intake-4275",
      "action": "Reuse existing in-REPL stubs, CALL, search_tools/describe_tool and REPL-EMB-A7 controls; first resolve T1676 exposure and denominator evidence. Any targeted tool-placement probe must count actual invocations and compare equal tasks and budgets before asserting cost savings.",
      "terminal_mapping": "P3 / HARNESS-REPL-TOOL-AND-FINAL-RETRY-1"
    },
    {
      "ledger_id": "D03-A10",
      "source": "intake-4275",
      "action": "Add a conformance case to the existing FINAL schema path: an invalid FINAL followed by a valid one retains sentinel objects and does not repeat a counted side-effecting tool. If broad graph retry repeats work, constrain the retry boundary using existing state and validation machinery.",
      "terminal_mapping": "P3 / HARNESS-REPL-TOOL-AND-FINAL-RETRY-1"
    },
    {
      "ledger_id": "D03-A11",
      "source": "intake-4205",
      "action": "Record that offer/pick/reward counters and reward writeback are already implemented; preserve the distinction between injection and actual skill selection. Gate any eviction on a matched full-denominator later-window test rather than the current filtered-record statistic.",
      "terminal_mapping": "P3 / SKILLBANK-ICSL-CAUSAL-PRUNE-GATE-1"
    },
    {
      "ledger_id": "D03-A12",
      "source": "intake-4206",
      "action": "Keep SkillStats thresholds as a reference, but make advisory prune output explicitly refuse low-pick decisions when all-in prompting has no measured pick opportunity. Treat replay_icsl_prune_ab as descriptive cohort filtering and repair the causal evaluation contract before live pruning.",
      "terminal_mapping": "P3 / SKILLBANK-ICSL-CAUSAL-PRUNE-GATE-1"
    },
    {
      "ledger_id": "D03-A13",
      "source": "intake-693",
      "action": "Retain parent and child schema contracts as already implemented, including child repair and capped retries; bind the strict FINAL-only/no-repeated-effects check to this existing path. Do not reopen the July-closed child-schema gap.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D04-A1",
      "source": "intake-4254",
      "action": "Propose a closed-form factual-recall screen, EPYC CPU fit preferred, with optional <0.5 G4-h activation collection only after explicit eligibility review. Freeze relation/subject-disjoint folds and compare chat-correct zero-shot, 3-shot, mean-shift, shuffled pairs, rank-64 and full rotation; stop at cap or held-out futility.",
      "terminal_mapping": "P4 / COLAB-PLATONIC-RECALL-SCREEN-1"
    },
    {
      "ledger_id": "D04-A2",
      "source": "intake-4255",
      "action": "Before any serving integration, validate residual-layer and final-prompt-token parity in an isolated reference harness, then cost an experimental llama.cpp matrix-patch path with identity and mean-shift controls. Existing additive control vectors do not implement this rotation; no production changes are authorized.",
      "terminal_mapping": "P4 / COLAB-PLATONIC-RECALL-SCREEN-1"
    },
    {
      "ledger_id": "D04-A3",
      "source": "intake-4256",
      "action": "Monitor REINFORCE-K behind the existing own-harness RL NO_GO; reserve 0 G4-h now. Only after that gate is explicitly lifted, verify KL direction and exact sampled-token log-prob provenance, then consider a 1-4 G4-h matched synchronous-versus-lagged comparator with ratio-tail and held-out gates.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "D04-A4",
      "source": "intake-4257",
      "action": "Monitor an 8-16 G4-h reduced four-agent communication-policy pilot; reserve 0 G4-h now and require a separate RL eligibility decision, single-device memory/export preflight and measured seconds/step. Start with delta=0 CMR versus token-matched vanilla swarm; 55-60 B300-h full replication remains outside this estimate.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "D04-A5",
      "source": "intake-4257",
      "action": "Propose a zero-training evidence-first worker-message audit using existing worker brief and result contracts: count sourced facts, unsupported final guesses and downstream answer quality at equal message-token budgets. Keep raw-message audit separate from causal CMR estimates; existing traces lacking repeated independent swarm rollouts cannot estimate those rewards.",
      "terminal_mapping": "P3 / HARNESS-WORKER-MSG-EVIDENCE-AUDIT-1"
    },
    {
      "ledger_id": "D04-A6",
      "source": "intake-4256",
      "action": "Before implementing a comparator, reconcile the stale research checkout with the handoff-cited pilot and Colab artifacts in an up-to-date read-only view, then re-read the real loss and receipt. Preserve existing token-normalization work rather than treating stale memento_sft.py as a newly discovered unfixed defect.",
      "terminal_mapping": "P4 / COLAB-EIR-CHECKOUT-RECONCILE-1"
    },
    {
      "ledger_id": "D05-A1",
      "source": "intake-4263",
      "action": "If GPU0<->GPU1 or CPU<->GPU KV handoff via the HSF-5.P pinned host mirror is ever made multi-process, publish chunk-store blobs with offset-addressed (pointer-free) metadata and a release-ordered publish generation, reusing the existing content-hash plus token-equality key; no cross-host lock machinery needed on coherent DDR5.",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "D05-A2",
      "source": "intake-4261",
      "action": "Decline ARC activation compression and ring pipelining for the 2x MI210 box: no model is layer-split across the GPUs, and in-host PCIe Gen4 x16 makes per-hop activation transfer sub-millisecond, so compression only adds encode cost.",
      "terminal_mapping": "decline: neither two MI210 serving nor experimental CPU plus GPU hybrid offload benefits because PCIe Gen4 x16 activation hops take microseconds to 0.3 ms while ARC coding takes roughly 2 to 4 ms per hop"
    },
    {
      "ledger_id": "D05-A3",
      "source": "intake-4261",
      "action": "When projecting spec-decode tok/s from acceptance, include a slow-round inflation term (tok/s = E[C] / ((1+delta) * T_round)) measured from per-round latency tails rather than assuming mean round time.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D05-A4",
      "source": "intake-4260",
      "action": "Track Hydra critical-path latency plus tool-cost shaping as an evaluation metric idea for orchestrator multi-peer fan-out; do not pull the 321B FP8-GPTQ weights (no FP8 on gfx90a, local RL blocked).",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "D06-A1",
      "source": "intake-4264",
      "action": "Preserve PRIMARY graphene-root LFM3-1.7B upgrade carryover: prepare an isolated load/conversion and phone footprint/ABI/thermal screen comparing incumbent to official LFM3, Voltron standalone BF16 and Q4_K_M/Q8_0. Freeze tokenizers/templates, equal budgets and later private tasks; keep full M8.5 as a separate optional arm, never inherit its headline scores.",
      "terminal_mapping": "P5 / MODEL-VOLTRON-LFM3-GRAPHENE-CARRYOVER-1"
    },
    {
      "ledger_id": "D06-A2",
      "source": "intake-4265",
      "action": "Plan experimental lfm3 architecture forward-port and GGUF metadata/token parity before quality runs on CPU and MI210; estimate 2-5 engineering days for architecture/conversion and backend smoke, revised after upstream diff inspection. Do not alter production or declare phone fit from weight bytes.",
      "terminal_mapping": "P5 / LLAMA-LFM3-ARCH-FORWARD-PORT-PLAN-1"
    },
    {
      "ledger_id": "D06-A3",
      "source": "intake-4264",
      "action": "Prepare a frozen standalone-versus-M8.5 ablation packet with published-score provenance, decontamination/teacher/table audit, cold/warm memory accounting and a CPU reference for hash/gate/KL logic; budget a separate 3-7 day ROCm/logits-hook port after reference parity. Keep independent pass@1, multi-sample metrics, later held-out items and all invalid/truncated denominators.",
      "terminal_mapping": "P5 / MODEL-VOLTRON-LFM3-GRAPHENE-CARRYOVER-1"
    },
    {
      "ledger_id": "D06-A4",
      "source": "intake-4266",
      "action": "Adopt audit patterns for conditional-memory candidates: verify actual placement and bytes rather than simulated prefetch, preserve folded-input/output distribution parity, and distinguish one vocabulary projection from total serving cost. Recover missing evaluator/reference assets and clarify code license before copying implementation; reuse existing DS41 gather and evaluation receipts.",
      "terminal_mapping": "P5 / DS41F-CONDMEM-AUDIT-PATTERNS-1"
    },
    {
      "ledger_id": "D06-A5",
      "source": "intake-4267",
      "action": "Monitor full CHORUS retraining behind replicated equal-storage/equal-token held-out gains over a faithful Engram comparator and an identified compact-model training campaign. Retain the 142M Engram win, MoE aggregate loss and Sigsoftmax-only accuracy loss in selection notes; 8B timing projections do not authorize a Colab run.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "D07-A1",
      "source": "intake-4271",
      "action": "Add a refinement-vs-composition task-type split to the existing TTC adoption receipt so any looped-Qwen3.8 or recirculation claim reports gains on longer-than-trained chains separately from refinement-only gains.",
      "terminal_mapping": "P6 / EVAL-TTC-REFINEMENT-VS-COMP-SPLIT-1"
    },
    {
      "ledger_id": "D07-A2",
      "source": "intake-1260",
      "action": "Keep Recirculation unbuilt: no handoff or llama.cpp code references it, base models are frozen/retired, prefill is structurally serial, and the paper itself says it is not shovel-ready. Revisit only if the one-afternoon CPU family-transfer screen on Gemma/Qwen4 is ever scheduled.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "D07-A3",
      "source": "intake-4154",
      "action": "Keep the Platonic Representation JEPA paper as M3 monitor; Platonic Reasoning (intake-4269) is its extension and shares the same trigger (a retrieval or non-text-modality workload).",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "D07-A4",
      "source": "intake-4155",
      "action": "Keep LeWorldModel at K1 background; LeJEPA/SIGReg (intake-4268) adds no serving lever, only a training-stability recipe for vision JEPAs.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "D07-A5",
      "source": "intake-4270",
      "action": "Decline training or serving a learned tokenizer: GGUF tokenizers are fixed at conversion, Qwen4 own-harness RL is blocked, and the evidence is under 1B tokens.",
      "terminal_mapping": "decline: GGUF tokenizers are fixed at conversion, Qwen4 own harness reinforcement learning is blocked, and published evidence is under 1B tokens"
    },
    {
      "ledger_id": "D08-A1",
      "source": "intake-4272",
      "action": "K1: retain as architecture knowledge; decline a reproduction or performance task until usable weights and evidence exist.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D08-A2",
      "source": "intake-4273",
      "action": "Compare an OpenRouter endpoint abstraction and replaceable speech seam with Freefall in a bounded macOS dry run; verify permissions and cancellation.",
      "terminal_mapping": "P7 / SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1"
    },
    {
      "ledger_id": "D08-A3",
      "source": "intake-4274",
      "action": "Dry-run the client against the orchestrator and tunnelled whisper.cpp; establish image, streaming, transcription and interruption compatibility before enabling actions.",
      "terminal_mapping": "P7 / SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1"
    },
    {
      "ledger_id": "W1A-A1",
      "source": "intake-4276",
      "action": "Do not port ftq.cu; it is glue over the external libftq. Only if a Q4/Q8-class quality gap on low-bit lanes is shown, request libftq kernel source and gate a gfx90a HIP port on KLD vs A/A floor, since the trellis decoder is ALU-bound and needs wave64 shuffle and 64 KB LDS rework.",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "W1A-A2",
      "source": "intake-4276",
      "action": "Borrow dispatch pattern only: fused decode-GEMM at small M, decode-to-F16 plus hipBLAS above a measured crossover (FTQ uses 128/256), and fused MoE only up to 8 tokens; re-measure crossovers on MI210 MFMA rather than copying numbers.",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "W1B-A1",
      "source": "intake-4277",
      "action": "For a diagnosed idea-floor case, design a matched-budget solo/forum/relay/manager screen with matched caps, simultaneous batches, independent grading and complete failure denominators; run only within an assigned compute slot.",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "W1B-A2",
      "source": "intake-4278",
      "action": "If a compact-model training campaign is established, compare matched-budget conditional-memory baselines and verify actual FSDP residency, peak memory, gradient and export parity before projecting cost.",
      "terminal_mapping": "M2"
    }
  ],
  "steering_reconciliation": [
    {
      "seq": 1,
      "stage": 1,
      "verbatim": "Automatically accept every recommended deep dive and literature expansion for up to four Stage 2 sweeps.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Executed all 8 primary Stage-2 deep dives (d01..d08) plus Stage-2b Wave-1 expansion (w1a/w1b, 3 net-new anchored entries intake-4276..4278; 1 dup MiniMax-AI/MFlashKV skipped). Verified 171/171 cryptographic anchors across 36 anchored new entries; zero further high-ROI Wave-2 expansions warranted."
    },
    {
      "seq": 2,
      "stage": 1,
      "verbatim": "Extract performance principles (data layout, tiling, wavefront mapping, LDS, fusion, quant packing, dispatch) and check MI210 gfx90a and Zen 5 EPYC portability across Notes 1-7, 14, and 15.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Completed across d01, d02, d05, and w1a for xla#55644, FTQ/ftq.cu, AtomicChat, halo, Invariant-kernel, MFlashKV-PLE-RDNA, GCPU, Pluralis/lampas, and TraCT; routed to P1, M1, M2, M3, K1, and 3 clean declines."
    },
    {
      "seq": 3,
      "stage": 1,
      "verbatim": "Autoresearch scaling, AnchorOpt, AutoFA, and INLINE-1 + ICSL/fast-rlm re-encounters (Notes 9-12) for AutoPilot Wave BG-BJ, MemRL, T1/T2 forensics, and T1676/REPL-EMB-A7.",
      "disposition": "planned",
      "plan_ref": "P2",
      "reason": "Routed into P2 (3 boxes) and P3 (3 boxes) with Wave-1 audit of autoresearch-solo-vs-forum (intake-4277, 13,081 graded rows vs 14,325 cited) and strict quarantine of intake-4250 PDF and intake-4275 inline claims."
    },
    {
      "seq": 4,
      "stage": 1,
      "verbatim": "Voltron-1.4-mini & GGUF (Note 16) as primary graphene-root LFM3-1.7B upgrade; CHORUS (Note 17); JEPA cluster (Note 18); DeepMind Recirculation re-check (Note 19); INT & Looped Transformers (Notes 20-21); Open-Neon (Note 22).",
      "disposition": "planned",
      "plan_ref": "P5",
      "reason": "Preserved PRIMARY graphene-root LFM3-1.7B carryover + separate M8.5 audit in P5, lfm3 forward-port plan in P5, CHORUS audit patterns in P5 (with Wave-1 chorus-grad-8b in M2), Looped Transformers split in P6, Recirculation v3 & JEPA cluster in M4, INT declined, Open-Neon K1."
    },
    {
      "seq": 5,
      "stage": 1,
      "verbatim": "Daniele-requested macOS voice+screen desktop agents OpenSkydive & Freefall (Note 23) for wiring against local epyc-orchestrator + MI210 whisper.cpp.",
      "disposition": "planned",
      "plan_ref": "P7",
      "reason": "Evaluated in Section 2 and staged as dry-run-only P7 / SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1, prioritizing Freefall (MIT) via SSH local forwards with OpenSkydive (Apache 2.0) as native comparison."
    },
    {
      "seq": 6,
      "stage": 1,
      "verbatim": "Colab INF-89 training candidates (Notes 24-26, ~198.2 G4-h remaining): REINFORCE-K (1-4 G4-h behind blocked HARNESS-ADAPTER-LOCAL-PILOT-1), CoMO (8-16 G4-h), Platonic Self-Refinement (<0.5 G4-h or EPYC CPU).",
      "disposition": "planned",
      "plan_ref": "P4",
      "reason": "Platonic staged in P4 (EPYC CPU SVD fit preferred; optional <0.5 G4-h activation collection only after explicit eligibility review \u2014 0 G4-h added to headline 14-34 h ceiling now); REINFORCE-K and CoMO stay M2 at 0 G4-h; stale EIR checkout & Tsuki DROP ledger reconciliation staged in P4."
    }
  ],
  "outcome_reviews": {
    "D01-A1": {
      "required_outcome": "When next touching topk-moe.cu, pack (ordered float key, ~expert) into a 64-bit word so the wave64 argmax reduction shuffles one value instead of three; verify bit-exact routing on gfx90a.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task [HIP-TOPK-MOE-BITPACK-SHUFFLE-1] (P1) with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "HIP-TOPK-MOE-BITPACK-SHUFFLE-1",
          "task_text": "- [ ] **HIP-TOPK-MOE-BITPACK-SHUFFLE-1** [inference] When next touching `ggml-cuda/topk-moe.cu:201-204` on the experimental v14 branch, pack `(ordered_float_key, ~expert)` into a single 64-bit word (per `openxla/xla#55644`, `intake-4240`) so the wave64 argmax reduction uses one 64-bit shuffle instead of three (`val`, `val_s`, `expert`); gate on bit-exact routing parity on `gfx90a` (`topk-moe.cu` has no runtime-indexed `tmp[K]` spill pathology; leave `argsort.cu` bitonic path untouched; `xla#55644` was only tested on `gfx942`/`gfx950`).",
          "acceptance": "Bit-exact MoE top-k routing parity on gfx90a plus rocprofv3 VGPR/latency receipt on experimental v14 build."
        }
      ]
    },
    "D01-A2": {
      "required_outcome": "Monitor FTQ for a HIP backend or upstream llama.cpp type; AVX-512 path could be benchmarked on Zen 5 offline only. Decline integration for now (AGPL fork, no ROCm).",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M1: grounded against llama.cpp@b50185a54, epyc-orchestrator@84cbc8a8, and active handoffs at lane head f87894be7.",
      "task_refs": []
    },
    "D01-A3": {
      "required_outcome": "Run our own KLD (vs BF16, A/A floor) for AD-Q4_K_M-v2 against the live :8070 Q4_K_M before any swap; keep MTP-capable variant.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task [QUANT-ATOMICCHAT-AD-V2-KLD-1] (P1) with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/quantization-and-low-bit.md",
          "task_id": "QUANT-ATOMICCHAT-AD-V2-KLD-1",
          "task_text": "- [ ] **QUANT-ATOMICCHAT-AD-V2-KLD-1** [inference] Run our own KLD comparator (vs BF16 with alternating A/A floor) for the **MTP-capable** `AtomicChat` `AD-Q4_K_M-v2` (`38.58 GB`, `intake-4243`) against the live `:8070` `Qwen4-35B-A3B-Q4_K_M` before considering any swap (skip `NoMTP` variants because they drop the live MTP path; do not treat `FIT17` FTQ `10.01 GiB` Swift fine-tune `intake-4242` as a replacement since its separate `10.73-19.37 GiB` `--ple` table makes real footprint `20.74-29.38 GiB` at `87.81%` vs `94.57%` top-1 agreement).",
          "acceptance": "Paired KLD-vs-BF16 and A/A noise-floor receipt comparing MTP-capable AD-Q4_K_M-v2 against live :8070 Q4_K_M."
        }
      ]
    },
    "D02-A1": {
      "required_outcome": "Add a batch-invariance probe to the Colab RL/distill design: before any rollout-log-prob reuse, measure llama.cpp logprob drift bs=1 vs -np 4 (MMVQ vs MMQ dispatch) on Qwen4-35B-A3B; treat Invariant-kernel's fixed-order split-KV/GEMM/GDN-C64 rules as the gfx90a blueprint only if drift is material.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M2: grounded against llama.cpp@b50185a54, epyc-orchestrator@84cbc8a8, and active handoffs at lane head f87894be7.",
      "task_refs": []
    },
    "D02-A2": {
      "required_outcome": "Record as kernel-design note: a fixed-region split-KV FA merge order and a no-split-K skinny GEMM would make HIP outputs batch-invariant; do not build while AutoKernel stays hard-held and spec decoding is incompatible with the guarantee.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under K1: grounded against llama.cpp@b50185a54, epyc-orchestrator@84cbc8a8, and active handoffs at lane head f87894be7.",
      "task_refs": []
    },
    "D02-A3": {
      "required_outcome": "Decline GPU-direct raw NVMe KV tier on this host: no spare NVMe (RAID0 over both data drives), RDNA wave32-only code, and existing slot save/restore covers cold resume; revisit only if a dedicated drive is added and GCPU warm-turn instrumentation shows restore I/O dominating.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: no spare NVMe drive on this host because both data drives sit in a single array, code is RDNA wave32 only, and existing slot save and restore covers cold resume: grounded against llama.cpp@b50185a54, epyc-orchestrator@84cbc8a8, and active handoffs at lane head f87894be7.",
      "task_refs": []
    },
    "D02-A4": {
      "required_outcome": "Decline porting the AVX2 Gemma 4 tokenizer: serving BPE already runs 105k tokens in 66.5 ms post-port; whole-word memoization only matters for offline corpus prep, where HF tokenizers on Colab is not the bottleneck.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: serving BPE already processes 105k tokens in 66.5 ms after the local port and whole word memoization only targets offline corpus prep which is not a bottleneck: grounded against llama.cpp@b50185a54, epyc-orchestrator@84cbc8a8, and active handoffs at lane head f87894be7.",
      "task_refs": []
    },
    "D03-A1": {
      "required_outcome": "Extend existing AutoPilot trial analysis with generated-token work, attempts, accepted changes, intervention boundary and observed execution. Classify stalls from evidence before choosing clean refresh, outside review, or richer execution; use the bounded paired screen in the report.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task [AUTOPILOT-WORK-UNIT-AND-STALL-AUDIT-1] (P2) with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/autopilot-program.md",
          "task_id": "AUTOPILOT-WORK-UNIT-AND-STALL-AUDIT-1",
          "task_text": "- [ ] **AUTOPILOT-WORK-UNIT-AND-STALL-AUDIT-1** [non-inference] Extend existing AutoPilot trial/journal analysis (`intake-4249`, `intake-4251`) with generated-token work, attempts, accepted changes, intervention boundary, and observed execution so stalls are classified from evidence before selecting clean refresh, outside review, or richer execution; audit pinned manifests and law-reproduction inputs offline (checking generated-token definitions, corpus counts \u2014 noting `intake-4277` dataset card reports `13,081` graded rows vs `14,325` cited in `intake-4249` \u2014 and batch-drift controls) before using fitted floors to allocate budgets.",
          "acceptance": "Extended trial-analysis fields plus offline manifest/corpus/batch-drift audit receipt with no second controller imported."
        }
      ]
    },
    "D03-A2": {
      "required_outcome": "Retain 10x10 code relay versus centralized-manager results as topology evidence. Trigger a small equal-budget local topology probe only after a diagnosed idea-floor case and an owning-session compute allocation; do not activate 100-agent search.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M3: grounded against llama.cpp@b50185a54, epyc-orchestrator@84cbc8a8, and active handoffs at lane head f87894be7.",
      "task_refs": []
    },
    "D03-A3": {
      "required_outcome": "Preserve the PDF-only provenance exception, supplied pages 1\u201318/45 limit, iid/tail assumptions and noise pathology as companion knowledge. Revisit full appendix audit when a complete extract or source artifact is provided.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under K1: grounded against llama.cpp@b50185a54, epyc-orchestrator@84cbc8a8, and active handoffs at lane head f87894be7.",
      "task_refs": []
    },
    "D03-A4": {
      "required_outcome": "Audit pinned manifests and law-reproduction inputs offline before using fitted floors to allocate AutoPilot budgets; check generated-token definitions, corpus counts and batch-drift controls. Use the existing trial/journal evaluator rather than importing a second controller.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task [AUTOPILOT-WORK-UNIT-AND-STALL-AUDIT-1] (P2) with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/autopilot-program.md",
          "task_id": "AUTOPILOT-WORK-UNIT-AND-STALL-AUDIT-1",
          "task_text": "- [ ] **AUTOPILOT-WORK-UNIT-AND-STALL-AUDIT-1** [non-inference] Extend existing AutoPilot trial/journal analysis (`intake-4249`, `intake-4251`) with generated-token work, attempts, accepted changes, intervention boundary, and observed execution so stalls are classified from evidence before selecting clean refresh, outside review, or richer execution; audit pinned manifests and law-reproduction inputs offline (checking generated-token definitions, corpus counts \u2014 noting `intake-4277` dataset card reports `13,081` graded rows vs `14,325` cited in `intake-4249` \u2014 and batch-drift controls) before using fitted floors to allocate budgets.",
          "acceptance": "Extended trial-analysis fields plus offline manifest/corpus/batch-drift audit receipt with no second controller imported."
        }
      ]
    },
    "D03-A5": {
      "required_outcome": "Use the noisy-incumbent warning in bounded manual kernel receipt review, reusing the existing alternating A/A noise-floor harness and gate-parameter snapshots. The held AutoKernel daemon is not required for this work.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task [AKX-NOISY-INCUMBENT-RECEIPT-CHECK-1] (P2) with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AKX-NOISY-INCUMBENT-RECEIPT-CHECK-1",
          "task_text": "- [ ] **AKX-NOISY-INCUMBENT-RECEIPT-CHECK-1** [non-inference] Fold the noisy-incumbent warning (`intake-4249`) into bounded manual kernel receipt review, reusing the existing alternating A/A noise-floor harness and frozen gate-parameter snapshots (AutoKernel autonomous search loop stays RETIRED / HARD-HELD).",
          "acceptance": "Updated manual kernel receipt checklist referencing alternating A/A noise-floor and frozen gate-parameter snapshots."
        }
      ]
    },
    "D03-A6": {
      "required_outcome": "Map one residual failure onto an existing BI/BJ or MemRL boundary, with eligible/fired/executed/outcome counters and a no-op control. Evaluate whole-corpus marginal task value, overhead, and regressions against the current incumbent; re-mine residuals after each accepted change.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task [AUTOPILOT-ANCHOROPT-BOUNDARY-GUARD-1] (P2) with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/autopilot-program.md",
          "task_id": "AUTOPILOT-ANCHOROPT-BOUNDARY-GUARD-1",
          "task_text": "- [ ] **AUTOPILOT-ANCHOROPT-BOUNDARY-GUARD-1** [non-inference] Map one residual failure onto an existing Wave BI/BJ or `MemRL` boundary (`AnchorOpt`, `intake-4252`) with `eligible`, `fired`, `executed`, and `outcome` counters plus a no-op control (evaluating whole-corpus marginal task value, overhead, and regressions against the incumbent, and re-mining residuals after each accepted change); for write-side controllers (`handoffs/active/memory-program.md`), evaluate on isolated copied stores with matched construction and later held-out queries while keeping episodic live-write isolation and advisory skill pruning intact.",
          "acceptance": "Single boundary guard wired with 4 counters + no-op control, plus isolated copied-store write-side eval receipt on held-out queries."
        }
      ]
    },
    "D03-A7": {
      "required_outcome": "Evaluate write-side controllers on isolated copied stores with matched construction and later held-out queries; keep episodic live-write isolation and advisory skill pruning until causal evidence clears. Reuse existing memory gates and reward writeback.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task [AUTOPILOT-ANCHOROPT-BOUNDARY-GUARD-1] (P2) with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/autopilot-program.md",
          "task_id": "AUTOPILOT-ANCHOROPT-BOUNDARY-GUARD-1",
          "task_text": "- [ ] **AUTOPILOT-ANCHOROPT-BOUNDARY-GUARD-1** [non-inference] Map one residual failure onto an existing Wave BI/BJ or `MemRL` boundary (`AnchorOpt`, `intake-4252`) with `eligible`, `fired`, `executed`, and `outcome` counters plus a no-op control (evaluating whole-corpus marginal task value, overhead, and regressions against the incumbent, and re-mining residuals after each accepted change); for write-side controllers (`handoffs/active/memory-program.md`), evaluate on isolated copied stores with matched construction and later held-out queries while keeping episodic live-write isolation and advisory skill pruning intact.",
          "acceptance": "Single boundary guard wired with 4 counters + no-op control, plus isolated copied-store write-side eval receipt on held-out queries."
        }
      ]
    },
    "D03-A8": {
      "required_outcome": "Add residual-cohort discovery and cited-event primary model-versus-harness labels to the existing failure tagger; retain secondary multi-label codes. Compare fixed-taxonomy-only versus discovery-assisted coverage on a frozen saved-trace set with held-out traces and human adjudication.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task [HARNESS-AUTOFA-RESIDUAL-TAGGER-1] (P3) with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-AUTOFA-RESIDUAL-TAGGER-1",
          "task_text": "- [ ] **HARNESS-AUTOFA-RESIDUAL-TAGGER-1** [non-inference] Add residual-cohort discovery and cited-event primary model-versus-harness labels to the existing failure tagger (`NVIDIA/AutoFA`, `intake-4253`), retaining secondary multi-label codes; compare fixed-taxonomy-only versus discovery-assisted coverage on a frozen saved-trace set with held-out traces and human adjudication.",
          "acceptance": "Paired coverage/adjudication receipt comparing fixed-taxonomy-only vs discovery-assisted failure tagging on frozen + held-out traces."
        }
      ]
    },
    "D03-A9": {
      "required_outcome": "Reuse existing in-REPL stubs, CALL, search_tools/describe_tool and REPL-EMB-A7 controls; first resolve T1676 exposure and denominator evidence. Any targeted tool-placement probe must count actual invocations and compare equal tasks and budgets before asserting cost savings.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task [HARNESS-REPL-TOOL-AND-FINAL-RETRY-1] (P3) with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-REPL-TOOL-AND-FINAL-RETRY-1",
          "task_text": "- [ ] **HARNESS-REPL-TOOL-AND-FINAL-RETRY-1** [non-inference] Reuse existing in-REPL stubs, `CALL`, `search_tools`/`describe_tool`, and `REPL-EMB-A7` controls to resolve `T1676` exposure and denominator evidence first (any targeted tool-placement probe must count actual invocations at equal tasks and budgets; do not rely on unverified `intake-4275` inline claims); add a conformance case to the existing `FINAL` schema path verifying that an invalid `FINAL` followed by a valid `FINAL` retains sentinel objects and does not repeat a counted side-effecting tool (constraining the retry boundary only if broad graph retry repeats work; do not reopen the July-closed `intake-693` child-schema gap).",
          "acceptance": "T1676 denominator/exposure receipt plus passing pytest conformance test for invalid->valid FINAL sentinel retention without repeated side effects."
        }
      ]
    },
    "D03-A10": {
      "required_outcome": "Add a conformance case to the existing FINAL schema path: an invalid FINAL followed by a valid one retains sentinel objects and does not repeat a counted side-effecting tool. If broad graph retry repeats work, constrain the retry boundary using existing state and validation machinery.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task [HARNESS-REPL-TOOL-AND-FINAL-RETRY-1] (P3) with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-REPL-TOOL-AND-FINAL-RETRY-1",
          "task_text": "- [ ] **HARNESS-REPL-TOOL-AND-FINAL-RETRY-1** [non-inference] Reuse existing in-REPL stubs, `CALL`, `search_tools`/`describe_tool`, and `REPL-EMB-A7` controls to resolve `T1676` exposure and denominator evidence first (any targeted tool-placement probe must count actual invocations at equal tasks and budgets; do not rely on unverified `intake-4275` inline claims); add a conformance case to the existing `FINAL` schema path verifying that an invalid `FINAL` followed by a valid `FINAL` retains sentinel objects and does not repeat a counted side-effecting tool (constraining the retry boundary only if broad graph retry repeats work; do not reopen the July-closed `intake-693` child-schema gap).",
          "acceptance": "T1676 denominator/exposure receipt plus passing pytest conformance test for invalid->valid FINAL sentinel retention without repeated side effects."
        }
      ]
    },
    "D03-A11": {
      "required_outcome": "Record that offer/pick/reward counters and reward writeback are already implemented; preserve the distinction between injection and actual skill selection. Gate any eviction on a matched full-denominator later-window test rather than the current filtered-record statistic.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task [SKILLBANK-ICSL-CAUSAL-PRUNE-GATE-1] (P3) with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/routing-program.md",
          "task_id": "SKILLBANK-ICSL-CAUSAL-PRUNE-GATE-1",
          "task_text": "- [ ] **SKILLBANK-ICSL-CAUSAL-PRUNE-GATE-1** [non-inference] Building on landed `SKILLBANK-ICSL-PRUNE-COUNTERS-1` (`intake-4205`, `intake-4206`), preserve the distinction between all-in prompt injection and actual skill pick opportunity: make advisory `identify_icsl_prune_candidates` output explicitly refuse low-pick decisions when no measured pick event exists, mark `replay_icsl_prune_ab` as descriptive cohort filtering (removing pruned-skill records induces selection bias), and gate any live eviction on a matched full-denominator later-window causal test.",
          "acceptance": "Advisory guard refusing low-pick prune without pick opportunity, documented replay_icsl_prune_ab selection caveat, and full-denominator causal gate spec."
        }
      ]
    },
    "D03-A12": {
      "required_outcome": "Keep SkillStats thresholds as a reference, but make advisory prune output explicitly refuse low-pick decisions when all-in prompting has no measured pick opportunity. Treat replay_icsl_prune_ab as descriptive cohort filtering and repair the causal evaluation contract before live pruning.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task [SKILLBANK-ICSL-CAUSAL-PRUNE-GATE-1] (P3) with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/routing-program.md",
          "task_id": "SKILLBANK-ICSL-CAUSAL-PRUNE-GATE-1",
          "task_text": "- [ ] **SKILLBANK-ICSL-CAUSAL-PRUNE-GATE-1** [non-inference] Building on landed `SKILLBANK-ICSL-PRUNE-COUNTERS-1` (`intake-4205`, `intake-4206`), preserve the distinction between all-in prompt injection and actual skill pick opportunity: make advisory `identify_icsl_prune_candidates` output explicitly refuse low-pick decisions when no measured pick event exists, mark `replay_icsl_prune_ab` as descriptive cohort filtering (removing pruned-skill records induces selection bias), and gate any live eviction on a matched full-denominator later-window causal test.",
          "acceptance": "Advisory guard refusing low-pick prune without pick opportunity, documented replay_icsl_prune_ab selection caveat, and full-denominator causal gate spec."
        }
      ]
    },
    "D03-A13": {
      "required_outcome": "Retain parent and child schema contracts as already implemented, including child repair and capped retries; bind the strict FINAL-only/no-repeated-effects check to this existing path. Do not reopen the July-closed child-schema gap.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under K1: grounded against llama.cpp@b50185a54, epyc-orchestrator@84cbc8a8, and active handoffs at lane head f87894be7.",
      "task_refs": []
    },
    "D04-A1": {
      "required_outcome": "Propose a closed-form factual-recall screen, EPYC CPU fit preferred, with optional <0.5 G4-h activation collection only after explicit eligibility review. Freeze relation/subject-disjoint folds and compare chat-correct zero-shot, 3-shot, mean-shift, shuffled pairs, rank-64 and full rotation; stop at cap or held-out futility.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task [COLAB-PLATONIC-RECALL-SCREEN-1] (P4) with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-PLATONIC-RECALL-SCREEN-1",
          "task_text": "- [ ] **COLAB-PLATONIC-RECALL-SCREEN-1** [non-inference] Run a bounded closed-form centered orthogonal Procrustes factual-recall screen (`intake-4254`, `intake-4255`; note blog raw 0-shot rose `16.2% -> 36.8%` vs `47.4%` 3-shot ceiling, Instruct `39.5% -> 43.5%` vs `55.3%`): **EPYC CPU SVD fit preferred** (`0 G4-h`), with optional `<0.5 G4-h` activation collection ONLY after explicit eligibility review and extraction-cost preflight (do not assume Tsuki exemption transfers; `0 G4-h` added to headline ceiling until approved). Freeze `200` calibration + `200` relation/subject-disjoint eval facts and compare chat-correct 0-shot, 3-shot, mean-shift, identity, shuffled pairs, rank-64, and full rotation with paired bootstrap/McNemar CIs; validate residual-layer and final-prompt-token parity in an isolated reference harness, and cost an experimental `llama.cpp` matrix-patch path only if a positive lower paired CI bound passes (`llama-adapter.cpp:22-28` `ggml_add` is mean-shift only, not `dxd` rotation).",
          "acceptance": "Disjoint 200/200 paired screen receipt with all 7 controls + reference-harness parity; experimental matrix-patch costed only on positive lower CI bound."
        }
      ]
    },
    "D04-A2": {
      "required_outcome": "Before any serving integration, validate residual-layer and final-prompt-token parity in an isolated reference harness, then cost an experimental llama.cpp matrix-patch path with identity and mean-shift controls. Existing additive control vectors do not implement this rotation; no production changes are authorized.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task [COLAB-PLATONIC-RECALL-SCREEN-1] (P4) with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-PLATONIC-RECALL-SCREEN-1",
          "task_text": "- [ ] **COLAB-PLATONIC-RECALL-SCREEN-1** [non-inference] Run a bounded closed-form centered orthogonal Procrustes factual-recall screen (`intake-4254`, `intake-4255`; note blog raw 0-shot rose `16.2% -> 36.8%` vs `47.4%` 3-shot ceiling, Instruct `39.5% -> 43.5%` vs `55.3%`): **EPYC CPU SVD fit preferred** (`0 G4-h`), with optional `<0.5 G4-h` activation collection ONLY after explicit eligibility review and extraction-cost preflight (do not assume Tsuki exemption transfers; `0 G4-h` added to headline ceiling until approved). Freeze `200` calibration + `200` relation/subject-disjoint eval facts and compare chat-correct 0-shot, 3-shot, mean-shift, identity, shuffled pairs, rank-64, and full rotation with paired bootstrap/McNemar CIs; validate residual-layer and final-prompt-token parity in an isolated reference harness, and cost an experimental `llama.cpp` matrix-patch path only if a positive lower paired CI bound passes (`llama-adapter.cpp:22-28` `ggml_add` is mean-shift only, not `dxd` rotation).",
          "acceptance": "Disjoint 200/200 paired screen receipt with all 7 controls + reference-harness parity; experimental matrix-patch costed only on positive lower CI bound."
        }
      ]
    },
    "D04-A3": {
      "required_outcome": "Monitor REINFORCE-K behind the existing own-harness RL NO_GO; reserve 0 G4-h now. Only after that gate is explicitly lifted, verify KL direction and exact sampled-token log-prob provenance, then consider a 1-4 G4-h matched synchronous-versus-lagged comparator with ratio-tail and held-out gates.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M2: grounded against llama.cpp@b50185a54, epyc-orchestrator@84cbc8a8, and active handoffs at lane head f87894be7.",
      "task_refs": []
    },
    "D04-A4": {
      "required_outcome": "Monitor an 8-16 G4-h reduced four-agent communication-policy pilot; reserve 0 G4-h now and require a separate RL eligibility decision, single-device memory/export preflight and measured seconds/step. Start with delta=0 CMR versus token-matched vanilla swarm; 55-60 B300-h full replication remains outside this estimate.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M2: grounded against llama.cpp@b50185a54, epyc-orchestrator@84cbc8a8, and active handoffs at lane head f87894be7.",
      "task_refs": []
    },
    "D04-A5": {
      "required_outcome": "Propose a zero-training evidence-first worker-message audit using existing worker brief and result contracts: count sourced facts, unsupported final guesses and downstream answer quality at equal message-token budgets. Keep raw-message audit separate from causal CMR estimates; existing traces lacking repeated independent swarm rollouts cannot estimate those rewards.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task [HARNESS-WORKER-MSG-EVIDENCE-AUDIT-1] (P3) with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-WORKER-MSG-EVIDENCE-AUDIT-1",
          "task_text": "- [ ] **HARNESS-WORKER-MSG-EVIDENCE-AUDIT-1** [non-inference] Run a zero-training evidence-first worker-message audit reusing existing `worker_task_brief.py` brief and result contracts (`CoMO`, `intake-4257`): count sourced facts, unsupported final guesses, and downstream answer quality at equal message-token budgets; keep raw-message audits strictly separate from causal counterfactual-message-reward (CMR) estimates (existing traces lack repeated independent swarm rollouts).",
          "acceptance": "Zero-training message-audit receipt reporting sourced facts, unsupported guesses, and downstream quality at equal message-token budgets."
        }
      ]
    },
    "D04-A6": {
      "required_outcome": "Before implementing a comparator, reconcile the stale research checkout with the handoff-cited pilot and Colab artifacts in an up-to-date read-only view, then re-read the real loss and receipt. Preserve existing token-normalization work rather than treating stale memento_sft.py as a newly discovered unfixed defect.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task [COLAB-EIR-CHECKOUT-RECONCILE-1] (P4) with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-EIR-CHECKOUT-RECONCILE-1",
          "task_text": "- [ ] **COLAB-EIR-CHECKOUT-RECONCILE-1** [non-inference] Before implementing any RL or distillation comparator (`intake-4256`), reconcile the stale local `/mnt/raid0/llm/epyc-inference-research` checkout (`ed80dce67`, missing `scripts/colab_prep/` and showing pre-fix `memento_sft.py:810-811`) with the handoff-cited `EIR@f405620ae` (token normalization), `EIR@c64789bbb` (DSpruce package), and `EIR@77d393b54` / `f2efe8de4` (pilot receipt) in an up-to-date read-only view, preserving existing token-normalization work; also reconcile `colab-training-program.md:25` headline `14-34 h` commitment against the Dec 17 `Tsuki` `DROP` (`EIR@4842aca0f`, line 85) without silently releasing budgeted hours.",
          "acceptance": "Verified checkout/view revision receipt confirming real loss/pilot/DSpruce artifacts plus explicit Tsuki-row budget reconciliation note."
        }
      ]
    },
    "D05-A1": {
      "required_outcome": "If GPU0<->GPU1 or CPU<->GPU KV handoff via the HSF-5.P pinned host mirror is ever made multi-process, publish chunk-store blobs with offset-addressed (pointer-free) metadata and a release-ordered publish generation, reusing the existing content-hash plus token-equality key; no cross-host lock machinery needed on coherent DDR5.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M3: grounded against llama.cpp@b50185a54, epyc-orchestrator@84cbc8a8, and active handoffs at lane head f87894be7.",
      "task_refs": []
    },
    "D05-A2": {
      "required_outcome": "Decline ARC activation compression and ring pipelining for the 2x MI210 box: no model is layer-split across the GPUs, and in-host PCIe Gen4 x16 makes per-hop activation transfer sub-millisecond, so compression only adds encode cost.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: neither two MI210 serving nor experimental CPU plus GPU hybrid offload benefits because PCIe Gen4 x16 activation hops take microseconds to 0.3 ms while ARC coding takes roughly 2 to 4 ms per hop: grounded against llama.cpp@b50185a54, epyc-orchestrator@84cbc8a8, and active handoffs at lane head f87894be7.",
      "task_refs": []
    },
    "D05-A3": {
      "required_outcome": "When projecting spec-decode tok/s from acceptance, include a slow-round inflation term (tok/s = E[C] / ((1+delta) * T_round)) measured from per-round latency tails rather than assuming mean round time.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under K1: grounded against llama.cpp@b50185a54, epyc-orchestrator@84cbc8a8, and active handoffs at lane head f87894be7.",
      "task_refs": []
    },
    "D05-A4": {
      "required_outcome": "Track Hydra critical-path latency plus tool-cost shaping as an evaluation metric idea for orchestrator multi-peer fan-out; do not pull the 321B FP8-GPTQ weights (no FP8 on gfx90a, local RL blocked).",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M3: grounded against llama.cpp@b50185a54, epyc-orchestrator@84cbc8a8, and active handoffs at lane head f87894be7.",
      "task_refs": []
    },
    "D06-A1": {
      "required_outcome": "Preserve PRIMARY graphene-root LFM3-1.7B upgrade carryover: prepare an isolated load/conversion and phone footprint/ABI/thermal screen comparing incumbent to official LFM3, Voltron standalone BF16 and Q4_K_M/Q8_0. Freeze tokenizers/templates, equal budgets and later private tasks; keep full M8.5 as a separate optional arm, never inherit its headline scores.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task [MODEL-VOLTRON-LFM3-GRAPHENE-CARRYOVER-1] (P5) with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/model-evaluation-queue.md",
          "task_id": "MODEL-VOLTRON-LFM3-GRAPHENE-CARRYOVER-1",
          "task_text": "- [ ] **MODEL-VOLTRON-LFM3-GRAPHENE-CARRYOVER-1** [non-inference] Preserve the **PRIMARY `graphene-root` `LFM3-1.7B` upgrade carryover** (`intake-4264`): prepare an isolated load/conversion and phone footprint/ABI/thermal screen comparing phone incumbent vs official `LFM3-1.7B` vs `Voltron-1.4-mini` standalone BF16 and Q4_K_M/Q8_0 (frozen tokenizers/templates, equal output/wall budgets, untouched later private tasks; do not claim phone fit from the `1.25 GB` Q4_K_M weight size). Keep full `M8.5` (`2.43 GB` table) as a **separate optional ablation arm** with published-score provenance, decontamination/teacher/table & license audit (LFM Open License v1.0 `$10M` threshold, no standalone `LICENSE` file), cold/warm memory accounting (`vllm_transmute_plugin.py:230-256` copies via `np.array(np.memmap(...))` to `self.device`, contradicting zero-VRAM claims), and a CPU reference for hash/gate/KL logic before budgeting any separate 3-7 day ROCm/logits-hook port.",
          "acceptance": "Frozen standalone-vs-incumbent graphene carryover packet + separate M8.5 provenance/license/memory/CPU-reference ablation packet (no unverified headline inheritance)."
        }
      ]
    },
    "D06-A2": {
      "required_outcome": "Plan experimental lfm3 architecture forward-port and GGUF metadata/token parity before quality runs on CPU and MI210; estimate 2-5 engineering days for architecture/conversion and backend smoke, revised after upstream diff inspection. Do not alter production or declare phone fit from weight bytes.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task [LLAMA-LFM3-ARCH-FORWARD-PORT-PLAN-1] (P5) with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "LLAMA-LFM3-ARCH-FORWARD-PORT-PLAN-1",
          "task_text": "- [ ] **LLAMA-LFM3-ARCH-FORWARD-PORT-PLAN-1** [inference] Plan an experimental `lfm3` architecture forward-port (required upstream `b12128+`; local `llama.cpp@b50185a54` has `lfm2`/`lfm2moe` only in `src/llama-arch.cpp:124`, no `lfm3.cpp`) and GGUF metadata/token parity smoke on EPYC CPU and MI210 (initial estimate `2-5` engineering days, revised after upstream diff inspection) prior to `Voltron-1.4-mini` / `LFM3-1.7B` (`intake-4265`) quality runs; do not modify production or declare phone fit from weight bytes.",
          "acceptance": "Upstream lfm3 diff/effort inspection plus isolated experimental CPU/MI210 GGUF load and token-parity smoke receipt."
        }
      ]
    },
    "D06-A3": {
      "required_outcome": "Prepare a frozen standalone-versus-M8.5 ablation packet with published-score provenance, decontamination/teacher/table audit, cold/warm memory accounting and a CPU reference for hash/gate/KL logic; budget a separate 3-7 day ROCm/logits-hook port after reference parity. Keep independent pass@1, multi-sample metrics, later held-out items and all invalid/truncated denominators.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task [MODEL-VOLTRON-LFM3-GRAPHENE-CARRYOVER-1] (P5) with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/model-evaluation-queue.md",
          "task_id": "MODEL-VOLTRON-LFM3-GRAPHENE-CARRYOVER-1",
          "task_text": "- [ ] **MODEL-VOLTRON-LFM3-GRAPHENE-CARRYOVER-1** [non-inference] Preserve the **PRIMARY `graphene-root` `LFM3-1.7B` upgrade carryover** (`intake-4264`): prepare an isolated load/conversion and phone footprint/ABI/thermal screen comparing phone incumbent vs official `LFM3-1.7B` vs `Voltron-1.4-mini` standalone BF16 and Q4_K_M/Q8_0 (frozen tokenizers/templates, equal output/wall budgets, untouched later private tasks; do not claim phone fit from the `1.25 GB` Q4_K_M weight size). Keep full `M8.5` (`2.43 GB` table) as a **separate optional ablation arm** with published-score provenance, decontamination/teacher/table & license audit (LFM Open License v1.0 `$10M` threshold, no standalone `LICENSE` file), cold/warm memory accounting (`vllm_transmute_plugin.py:230-256` copies via `np.array(np.memmap(...))` to `self.device`, contradicting zero-VRAM claims), and a CPU reference for hash/gate/KL logic before budgeting any separate 3-7 day ROCm/logits-hook port.",
          "acceptance": "Frozen standalone-vs-incumbent graphene carryover packet + separate M8.5 provenance/license/memory/CPU-reference ablation packet (no unverified headline inheritance)."
        }
      ]
    },
    "D06-A4": {
      "required_outcome": "Adopt audit patterns for conditional-memory candidates: verify actual placement and bytes rather than simulated prefetch, preserve folded-input/output distribution parity, and distinguish one vocabulary projection from total serving cost. Recover missing evaluator/reference assets and clarify code license before copying implementation; reuse existing DS41 gather and evaluation receipts.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task [DS41F-CONDMEM-AUDIT-PATTERNS-1] (P5) with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
          "task_id": "DS41F-CONDMEM-AUDIT-PATTERNS-1",
          "task_text": "- [ ] **DS41F-CONDMEM-AUDIT-PATTERNS-1** [non-inference] Adopt conditional-memory audit patterns from `CHORUS` (`intake-4266`, reusing existing `src/llama-dsv41-engram.cpp` gather/parity receipts): verify actual residency and bytes rather than simulated `prefetch` (`nn.Embedding` + `model.to(device)`), preserve folded input/output distribution parity (retaining nonlinear `z + logsigmoid` transformation during serving/rescoring), distinguish one vocabulary projection from total serving cost/stored parameters, and require full aggregate task means (rejecting 7-of-8 subsets when 8-task mean drops); recover missing `eval_reference` assets and clarify the missing repository license before copying any implementation.",
          "acceptance": "Updated conditional-memory audit checklist covering real residency/bytes, distribution parity, full-aggregate reporting, and license/reference gates."
        }
      ]
    },
    "D06-A5": {
      "required_outcome": "Monitor full CHORUS retraining behind replicated equal-storage/equal-token held-out gains over a faithful Engram comparator and an identified compact-model training campaign. Retain the 142M Engram win, MoE aggregate loss and Sigsoftmax-only accuracy loss in selection notes; 8B timing projections do not authorize a Colab run.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M2: grounded against llama.cpp@b50185a54, epyc-orchestrator@84cbc8a8, and active handoffs at lane head f87894be7.",
      "task_refs": []
    },
    "D07-A1": {
      "required_outcome": "Add a refinement-vs-composition task-type split to the existing TTC adoption receipt so any looped-Qwen3.8 or recirculation claim reports gains on longer-than-trained chains separately from refinement-only gains.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task [EVAL-TTC-REFINEMENT-VS-COMP-SPLIT-1] (P6) with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/eval-tower-program.md",
          "task_id": "EVAL-TTC-REFINEMENT-VS-COMP-SPLIT-1",
          "task_text": "- [ ] **EVAL-TTC-REFINEMENT-VS-COMP-SPLIT-1** [non-inference] Add a refinement-versus-composition task-type split to the existing TTC adoption receipt (`Looped Transformers`, `intake-4271`) so any looped-transformer or recirculation claim reports generalization to longer-than-trained chains separately from refinement-only gains.",
          "acceptance": "Updated TTC adoption receipt schema/template separating refinement-only vs unseen-depth composition task buckets."
        }
      ]
    },
    "D07-A2": {
      "required_outcome": "Keep Recirculation unbuilt: no handoff or llama.cpp code references it, base models are frozen/retired, prefill is structurally serial, and the paper itself says it is not shovel-ready. Revisit only if the one-afternoon CPU family-transfer screen on Gemma/Qwen4 is ever scheduled.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M4: grounded against llama.cpp@b50185a54, epyc-orchestrator@84cbc8a8, and active handoffs at lane head f87894be7.",
      "task_refs": []
    },
    "D07-A3": {
      "required_outcome": "Keep the Platonic Representation JEPA paper as M3 monitor; Platonic Reasoning (intake-4269) is its extension and shares the same trigger (a retrieval or non-text-modality workload).",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M4: grounded against llama.cpp@b50185a54, epyc-orchestrator@84cbc8a8, and active handoffs at lane head f87894be7.",
      "task_refs": []
    },
    "D07-A4": {
      "required_outcome": "Keep LeWorldModel at K1 background; LeJEPA/SIGReg (intake-4268) adds no serving lever, only a training-stability recipe for vision JEPAs.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M4: grounded against llama.cpp@b50185a54, epyc-orchestrator@84cbc8a8, and active handoffs at lane head f87894be7.",
      "task_refs": []
    },
    "D07-A5": {
      "required_outcome": "Decline training or serving a learned tokenizer: GGUF tokenizers are fixed at conversion, Qwen4 own-harness RL is blocked, and the evidence is under 1B tokens.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: GGUF tokenizers are fixed at conversion, Qwen4 own harness reinforcement learning is blocked, and published evidence is under 1B tokens: grounded against llama.cpp@b50185a54, epyc-orchestrator@84cbc8a8, and active handoffs at lane head f87894be7.",
      "task_refs": []
    },
    "D08-A1": {
      "required_outcome": "K1: retain as architecture knowledge; decline a reproduction or performance task until usable weights and evidence exist.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under K1: grounded against llama.cpp@b50185a54, epyc-orchestrator@84cbc8a8, and active handoffs at lane head f87894be7.",
      "task_refs": []
    },
    "D08-A2": {
      "required_outcome": "Compare an OpenRouter endpoint abstraction and replaceable speech seam with Freefall in a bounded macOS dry run; verify permissions and cancellation.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task [SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1] (P7) with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/speech-and-multimodal.md",
          "task_id": "SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1",
          "task_text": "- [ ] **SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1** [non-inference] Run a dry-run-only paired macOS voice+screen probe wiring **`Freefall`** (MIT, prioritized lower-wiring baseline, `intake-4274`: `FREEFALL_OPENAI_COMPATIBLE_BASE_URL` via SSH local forward to EPYC `:8000/v1`, `whisper-local` literal loopback `:8178` `/v1/audio/transcriptions` via SSH local forward to MI210 `whisper.cpp`, verifying actual deployed route vs faster-whisper `:9000` cascade) alongside **`OpenSkydive`** (Apache 2.0 native interaction/cancellation comparison, `intake-4273`; requires extracting hardcoded `OpenRouter.swift:164` endpoint and remote STT adapter) on a fixed non-sensitive task/audio manifest; verify image, streaming, transcription, cancellation, permissions, and zero unintended actions before enabling actions.",
          "acceptance": "Dry-run-only paired screen+speech compatibility receipt covering image/streaming/STT/cancellation/permissions with zero unintended actions."
        }
      ]
    },
    "D08-A3": {
      "required_outcome": "Dry-run the client against the orchestrator and tunnelled whisper.cpp; establish image, streaming, transcription and interruption compatibility before enabling actions.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task [SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1] (P7) with mechanically checkable acceptance criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/speech-and-multimodal.md",
          "task_id": "SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1",
          "task_text": "- [ ] **SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1** [non-inference] Run a dry-run-only paired macOS voice+screen probe wiring **`Freefall`** (MIT, prioritized lower-wiring baseline, `intake-4274`: `FREEFALL_OPENAI_COMPATIBLE_BASE_URL` via SSH local forward to EPYC `:8000/v1`, `whisper-local` literal loopback `:8178` `/v1/audio/transcriptions` via SSH local forward to MI210 `whisper.cpp`, verifying actual deployed route vs faster-whisper `:9000` cascade) alongside **`OpenSkydive`** (Apache 2.0 native interaction/cancellation comparison, `intake-4273`; requires extracting hardcoded `OpenRouter.swift:164` endpoint and remote STT adapter) on a fixed non-sensitive task/audio manifest; verify image, streaming, transcription, cancellation, permissions, and zero unintended actions before enabling actions.",
          "acceptance": "Dry-run-only paired screen+speech compatibility receipt covering image/streaming/STT/cancellation/permissions with zero unintended actions."
        }
      ]
    },
    "W1A-A1": {
      "required_outcome": "Do not port ftq.cu; it is glue over the external libftq. Only if a Q4/Q8-class quality gap on low-bit lanes is shown, request libftq kernel source and gate a gfx90a HIP port on KLD vs A/A floor, since the trellis decoder is ALU-bound and needs wave64 shuffle and 64 KB LDS rework.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M1: grounded against llama.cpp@b50185a54, epyc-orchestrator@84cbc8a8, and active handoffs at lane head f87894be7.",
      "task_refs": []
    },
    "W1A-A2": {
      "required_outcome": "Borrow dispatch pattern only: fused decode-GEMM at small M, decode-to-F16 plus hipBLAS above a measured crossover (FTQ uses 128/256), and fused MoE only up to 8 tokens; re-measure crossovers on MI210 MFMA rather than copying numbers.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M1: grounded against llama.cpp@b50185a54, epyc-orchestrator@84cbc8a8, and active handoffs at lane head f87894be7.",
      "task_refs": []
    },
    "W1B-A1": {
      "required_outcome": "For a diagnosed idea-floor case, design a matched-budget solo/forum/relay/manager screen with matched caps, simultaneous batches, independent grading and complete failure denominators; run only within an assigned compute slot.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M3: grounded against llama.cpp@b50185a54, epyc-orchestrator@84cbc8a8, and active handoffs at lane head f87894be7.",
      "task_refs": []
    },
    "W1B-A2": {
      "required_outcome": "If a compact-model training campaign is established, compare matched-budget conditional-memory baselines and verify actual FSDP residency, peak memory, gradient and export parity before projecting cost.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M2: grounded against llama.cpp@b50185a54, epyc-orchestrator@84cbc8a8, and active handoffs at lane head f87894be7.",
      "task_refs": []
    }
  },
  "proposed_tasks": [
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **HIP-TOPK-MOE-BITPACK-SHUFFLE-1** [inference] When next touching `ggml-cuda/topk-moe.cu:201-204` on the experimental v14 branch, pack `(ordered_float_key, ~expert)` into a single 64-bit word (per `openxla/xla#55644`, `intake-4240`) so the wave64 argmax reduction uses one 64-bit shuffle instead of three (`val`, `val_s`, `expert`); gate on bit-exact routing parity on `gfx90a` (`topk-moe.cu` has no runtime-indexed `tmp[K]` spill pathology; leave `argsort.cu` bitonic path untouched; `xla#55644` was only tested on `gfx942`/`gfx950`)."
    },
    {
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "task_text": "- [ ] **QUANT-ATOMICCHAT-AD-V2-KLD-1** [inference] Run our own KLD comparator (vs BF16 with alternating A/A floor) for the **MTP-capable** `AtomicChat` `AD-Q4_K_M-v2` (`38.58 GB`, `intake-4243`) against the live `:8070` `Qwen4-35B-A3B-Q4_K_M` before considering any swap (skip `NoMTP` variants because they drop the live MTP path; do not treat `FIT17` FTQ `10.01 GiB` Swift fine-tune `intake-4242` as a replacement since its separate `10.73-19.37 GiB` `--ple` table makes real footprint `20.74-29.38 GiB` at `87.81%` vs `94.57%` top-1 agreement)."
    },
    {
      "owner": "handoffs/active/autopilot-program.md",
      "task_text": "- [ ] **AUTOPILOT-WORK-UNIT-AND-STALL-AUDIT-1** [non-inference] Extend existing AutoPilot trial/journal analysis (`intake-4249`, `intake-4251`) with generated-token work, attempts, accepted changes, intervention boundary, and observed execution so stalls are classified from evidence before selecting clean refresh, outside review, or richer execution; audit pinned manifests and law-reproduction inputs offline (checking generated-token definitions, corpus counts \u2014 noting `intake-4277` dataset card reports `13,081` graded rows vs `14,325` cited in `intake-4249` \u2014 and batch-drift controls) before using fitted floors to allocate budgets."
    },
    {
      "owner": "handoffs/active/autopilot-program.md",
      "task_text": "- [ ] **AUTOPILOT-ANCHOROPT-BOUNDARY-GUARD-1** [non-inference] Map one residual failure onto an existing Wave BI/BJ or `MemRL` boundary (`AnchorOpt`, `intake-4252`) with `eligible`, `fired`, `executed`, and `outcome` counters plus a no-op control (evaluating whole-corpus marginal task value, overhead, and regressions against the incumbent, and re-mining residuals after each accepted change); for write-side controllers (`handoffs/active/memory-program.md`), evaluate on isolated copied stores with matched construction and later held-out queries while keeping episodic live-write isolation and advisory skill pruning intact."
    },
    {
      "owner": "handoffs/active/autokernel-akx-program.md",
      "task_text": "- [ ] **AKX-NOISY-INCUMBENT-RECEIPT-CHECK-1** [non-inference] Fold the noisy-incumbent warning (`intake-4249`) into bounded manual kernel receipt review, reusing the existing alternating A/A noise-floor harness and frozen gate-parameter snapshots (AutoKernel autonomous search loop stays RETIRED / HARD-HELD)."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **HARNESS-AUTOFA-RESIDUAL-TAGGER-1** [non-inference] Add residual-cohort discovery and cited-event primary model-versus-harness labels to the existing failure tagger (`NVIDIA/AutoFA`, `intake-4253`), retaining secondary multi-label codes; compare fixed-taxonomy-only versus discovery-assisted coverage on a frozen saved-trace set with held-out traces and human adjudication."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **HARNESS-REPL-TOOL-AND-FINAL-RETRY-1** [non-inference] Reuse existing in-REPL stubs, `CALL`, `search_tools`/`describe_tool`, and `REPL-EMB-A7` controls to resolve `T1676` exposure and denominator evidence first (any targeted tool-placement probe must count actual invocations at equal tasks and budgets; do not rely on unverified `intake-4275` inline claims); add a conformance case to the existing `FINAL` schema path verifying that an invalid `FINAL` followed by a valid `FINAL` retains sentinel objects and does not repeat a counted side-effecting tool (constraining the retry boundary only if broad graph retry repeats work; do not reopen the July-closed `intake-693` child-schema gap)."
    },
    {
      "owner": "handoffs/active/routing-program.md",
      "task_text": "- [ ] **SKILLBANK-ICSL-CAUSAL-PRUNE-GATE-1** [non-inference] Building on landed `SKILLBANK-ICSL-PRUNE-COUNTERS-1` (`intake-4205`, `intake-4206`), preserve the distinction between all-in prompt injection and actual skill pick opportunity: make advisory `identify_icsl_prune_candidates` output explicitly refuse low-pick decisions when no measured pick event exists, mark `replay_icsl_prune_ab` as descriptive cohort filtering (removing pruned-skill records induces selection bias), and gate any live eviction on a matched full-denominator later-window causal test."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **HARNESS-WORKER-MSG-EVIDENCE-AUDIT-1** [non-inference] Run a zero-training evidence-first worker-message audit reusing existing `worker_task_brief.py` brief and result contracts (`CoMO`, `intake-4257`): count sourced facts, unsupported final guesses, and downstream answer quality at equal message-token budgets; keep raw-message audits strictly separate from causal counterfactual-message-reward (CMR) estimates (existing traces lack repeated independent swarm rollouts)."
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-PLATONIC-RECALL-SCREEN-1** [non-inference] Run a bounded closed-form centered orthogonal Procrustes factual-recall screen (`intake-4254`, `intake-4255`; note blog raw 0-shot rose `16.2% -> 36.8%` vs `47.4%` 3-shot ceiling, Instruct `39.5% -> 43.5%` vs `55.3%`): **EPYC CPU SVD fit preferred** (`0 G4-h`), with optional `<0.5 G4-h` activation collection ONLY after explicit eligibility review and extraction-cost preflight (do not assume Tsuki exemption transfers; `0 G4-h` added to headline ceiling until approved). Freeze `200` calibration + `200` relation/subject-disjoint eval facts and compare chat-correct 0-shot, 3-shot, mean-shift, identity, shuffled pairs, rank-64, and full rotation with paired bootstrap/McNemar CIs; validate residual-layer and final-prompt-token parity in an isolated reference harness, and cost an experimental `llama.cpp` matrix-patch path only if a positive lower paired CI bound passes (`llama-adapter.cpp:22-28` `ggml_add` is mean-shift only, not `dxd` rotation)."
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-EIR-CHECKOUT-RECONCILE-1** [non-inference] Before implementing any RL or distillation comparator (`intake-4256`), reconcile the stale local `/mnt/raid0/llm/epyc-inference-research` checkout (`ed80dce67`, missing `scripts/colab_prep/` and showing pre-fix `memento_sft.py:810-811`) with the handoff-cited `EIR@f405620ae` (token normalization), `EIR@c64789bbb` (DSpruce package), and `EIR@77d393b54` / `f2efe8de4` (pilot receipt) in an up-to-date read-only view, preserving existing token-normalization work; also reconcile `colab-training-program.md:25` headline `14-34 h` commitment against the Dec 17 `Tsuki` `DROP` (`EIR@4842aca0f`, line 85) without silently releasing budgeted hours."
    },
    {
      "owner": "handoffs/active/model-evaluation-queue.md",
      "task_text": "- [ ] **MODEL-VOLTRON-LFM3-GRAPHENE-CARRYOVER-1** [non-inference] Preserve the **PRIMARY `graphene-root` `LFM3-1.7B` upgrade carryover** (`intake-4264`): prepare an isolated load/conversion and phone footprint/ABI/thermal screen comparing phone incumbent vs official `LFM3-1.7B` vs `Voltron-1.4-mini` standalone BF16 and Q4_K_M/Q8_0 (frozen tokenizers/templates, equal output/wall budgets, untouched later private tasks; do not claim phone fit from the `1.25 GB` Q4_K_M weight size). Keep full `M8.5` (`2.43 GB` table) as a **separate optional ablation arm** with published-score provenance, decontamination/teacher/table & license audit (LFM Open License v1.0 `$10M` threshold, no standalone `LICENSE` file), cold/warm memory accounting (`vllm_transmute_plugin.py:230-256` copies via `np.array(np.memmap(...))` to `self.device`, contradicting zero-VRAM claims), and a CPU reference for hash/gate/KL logic before budgeting any separate 3-7 day ROCm/logits-hook port."
    },
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **LLAMA-LFM3-ARCH-FORWARD-PORT-PLAN-1** [inference] Plan an experimental `lfm3` architecture forward-port (required upstream `b12128+`; local `llama.cpp@b50185a54` has `lfm2`/`lfm2moe` only in `src/llama-arch.cpp:124`, no `lfm3.cpp`) and GGUF metadata/token parity smoke on EPYC CPU and MI210 (initial estimate `2-5` engineering days, revised after upstream diff inspection) prior to `Voltron-1.4-mini` / `LFM3-1.7B` (`intake-4265`) quality runs; do not modify production or declare phone fit from weight bytes."
    },
    {
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "task_text": "- [ ] **DS41F-CONDMEM-AUDIT-PATTERNS-1** [non-inference] Adopt conditional-memory audit patterns from `CHORUS` (`intake-4266`, reusing existing `src/llama-dsv41-engram.cpp` gather/parity receipts): verify actual residency and bytes rather than simulated `prefetch` (`nn.Embedding` + `model.to(device)`), preserve folded input/output distribution parity (retaining nonlinear `z + logsigmoid` transformation during serving/rescoring), distinguish one vocabulary projection from total serving cost/stored parameters, and require full aggregate task means (rejecting 7-of-8 subsets when 8-task mean drops); recover missing `eval_reference` assets and clarify the missing repository license before copying any implementation."
    },
    {
      "owner": "handoffs/active/eval-tower-program.md",
      "task_text": "- [ ] **EVAL-TTC-REFINEMENT-VS-COMP-SPLIT-1** [non-inference] Add a refinement-versus-composition task-type split to the existing TTC adoption receipt (`Looped Transformers`, `intake-4271`) so any looped-transformer or recirculation claim reports generalization to longer-than-trained chains separately from refinement-only gains."
    },
    {
      "owner": "handoffs/active/speech-and-multimodal.md",
      "task_text": "- [ ] **SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1** [non-inference] Run a dry-run-only paired macOS voice+screen probe wiring **`Freefall`** (MIT, prioritized lower-wiring baseline, `intake-4274`: `FREEFALL_OPENAI_COMPATIBLE_BASE_URL` via SSH local forward to EPYC `:8000/v1`, `whisper-local` literal loopback `:8178` `/v1/audio/transcriptions` via SSH local forward to MI210 `whisper.cpp`, verifying actual deployed route vs faster-whisper `:9000` cascade) alongside **`OpenSkydive`** (Apache 2.0 native interaction/cancellation comparison, `intake-4273`; requires extracting hardcoded `OpenRouter.swift:164` endpoint and remote STT adapter) on a fixed non-sensitive task/audio manifest; verify image, streaming, transcription, cancellation, permissions, and zero unintended actions before enabling actions."
    }
  ]
}
```
