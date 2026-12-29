# Stage 3 Research-Intake Plan — 2026-12-29 Architecture Review (`intake-20261229-arch-review`)

> [!IMPORTANT]
> **Stage-3 Approval Gate (0 Stage-4 Writes):** No `research/intake_index/` shards, handoffs, briefs, or commits have been written yet. Approving this plan authorizes Stage 4 filing of all **`21` deeply dived, 100% verbatim-anchored entries** (`intake-5052`..`5063`, `5065`..`5073` across Waves `k=0..1`) + **`2` KB cross-checks** (`K1`: `intake-1797` HW-Router & `intake-2229` skill ASSAY) + **`1` custody receipt** (`K2`: unanchored `ARC-Technical-Report.pdf`), and **`14` surgical, non-duplicative tasks** (`10` `[non-inference]` pure-CPU + `4` `[inference]` local MI210/EPYC + **`0.00 CU` premature Colab spend**) across **`10` immediate work packets (`P1`–`P10`)** plus `M1`–`M5`, `K1`–`K2`, and `D1`–`D2`.

## Executive Summary & Audit Receipts

| Metric | Value |
|---|---|
| **Run ID / Live Repo Snapshots** | `intake-20261229-arch-review` · `epyc-root@7e43324f9` · `epyc-orchestrator@6bc3d848d` · `epyc-inference-research@41cc7fed0` |
| **Corpus Scope (`2` Sweeps -> Saturation)** | **`21` deeply dived entries** (`intake-5052`..`5063`, `5065`..`5073`): **Wave `k=0`** (`10` anchored input sources across `5` workers: INFRAMIND, BOute, Dyserve, Assay, Replay Gap paper+repo, ARC-1.0 resolved from 404 to HF, Cascade Routing, Cognify paper+repo) + **Wave `k=1`** (`11` anchored companions across `5` workers: `eth-sri/cascade-routing`, HF `replay-gap-trajectories@3f3e9f54`, `rayline-cli`, `local-mode.md`, `vllm-arc`, `atlasfutures/semantic-router`, `rayline-ai/vllm`, Sherlock `2511.00330`, Aragog `2511.20975`, Kairos `2508.06948`, R2-Router `2602.02823`). Cross-checked without re-ingesting: `intake-1797` (`HW-Router`) & `intake-2229` (skill ASSAY). |
| **Stage-2 Quality Gate (`stage2-quality/v1`)** | **`PASS` (`exit 0`)** — **`0` findings**, `0` capability drift, **`0` waivers**. `report_sha256`: `992be66ed8fb503f90d5cb5b838e813d22a7401f518e560af4867c99b9698150` · file SHA-256: `792ef1ea583dedab69fb0ad4f21f7b2b1c44267077df960b829b458c315b4e83` |
| **SC76 Second-Reader Entailment Audit** | **`PASS` (`exit 0`, Codex `gpt-6.2-sol medium`, `8` shards)** — **`200 / 200` anchored claim groups**: `163` entailed, `37` partial_ok, **`0` not_entailed**, `0` missing, `0` duplicates. `sc76_audit_sha256`: `d7ece01470c76d6e128aeb2c5f9eb5a170d69cdee38861dd6d968719d1e18026` · `inputs_sha256`: `c33d98997c61ca43956aafa398ed66b111cc9320152782f5f83942310d61c0f9` |
| **License Audit (100% Clean)** | **ZERO `MITNC-1.0`, ZERO `AGPL-3.0`.** All repositories verified permissive: `AshrithaG/replay-gap` (MIT); `GenseeAI/cognify`, `rayline-ai/ARC-1.0`, `rayline-ai/rayline-cli`, `rayline-ai/vllm-arc`, `rayline-ai/vllm`, `atlasfutures/semantic-router`, `eth-sri/cascade-routing` (Apache-2.0); HF `ashritha0907/replay-gap-trajectories` (CC-BY-4.0). |
| **Compute & Colab Split (`14` Tasks)** | **`10` Pure-CPU `[non-inference]`** (`0.00 CU` Colab, zero GPU / zero `48-95` — immediately fanout-eligible across `S3`/`S0`!) · **`4` Local MI210/EPYC `[inference]`** (`0.00 CU` Colab, experimental worktree / post-soak probes, sealed `v14.2.3` untouched) · **`0` Premature Colab Training Boxes (`0.00 CU` held in `M1`)** until local OPE, 5-arm ablation, and ARC parity screens clear GO! |
| **Compression Ratio** | `53` raw Stage-2 worker actionables -> **`10` Immediate Work Packets (`P1`–`P10`, `14` paste-ready tasks)** + **`5` Durable Monitors (`M1`–`M5`)** + **`2` Knowledge-Only (`K1`–`K2`)** + **`2` Explicit Declines (`D1`–`D2`)**. |

### Zero-Duplication Delta Against Today's Live Landings (`epyc-root@7e43324f9` · `EO@6bc3d848d` · `EIR@41cc7fed0`)

- **Already Closed `[x]` (Built On, Never Duplicated):** `KRN-ASSAY-6STAGE-PROMOTION-LADDER-1` (`a4f9c68a9`), `TD-33-KVPCSPL2-LIVE-ROUTING-1` (`EO@e41aac9a9`), `RTG-DECOUPLED-UTILITY-SCORER-1` (`EO@6efa9f143`), `RTG-PROPENSITY-IPS-OPE-1` (`EO@d439c6f17`), `RTG-DET-VERIFIER-FIRST-CASCADE-1` (`EO@7214de72e`), `DM-CAPTURE-LEAKAGE-FIX-1` (`EO@fd52dbad8`), and `MOBIUS-FLASH-LLAMACPP-PROMOTE-1` (`7e43324f9`).
- **Already Open `[ ]` (Fed Directly, Zero Duplicate Sibling Boxes):** `DM-REPLAY-GAP-BRANCHING-EVAL-1` (`routing-program.md`, fed by `P2`), `EVAL-FACTORIAL-INTERACTION-STUDY-1` (`thesis-experiment-orchestrator-vs-strongest-model.md`, fed by `P1`), and `INF-THIN-HOTPROXY-WAL-TELEMETRY-1` Phase 2.
- **Critical Fresh Empirical Signal (`EIR@41cc7fed0`) & S4 `v6.1` Window:** Native `v14.2.3@380a549f0` MOBIUS serving PASSED (`0.0` non-interference, `275 ms` BF16 p50), **but `DM-LoRA v6` scored `NO-GO` (`71.02%` T4 / `6.67%` TD-19)** on the 2,354-prompt MI210 paired eval (S4 is currently running `MOBIUS-1 Flash v6.1`). That immediately elevates **`P2`** (Replay Gap trajectory-aware OPE & branched lineage capture before `DM-LoRA v7+`), **`P10`** (Apache-2.0 `ARC-1.0` 0.8B 12-layer encoder + 4-leg usage + float64/float32 head parity vs `MOBIUS-1 Flash`), and **`P5`** (Cascade Routing Theorem-2/3 $\lambda$-aware expected-max stopping) while justifying **`M1` (`0.00 CU`)** holding all new Colab retraining until local gates pass.
- **Pre-AutoPilot Fast-Track (`S0`/`S3` Window While S4 Runs `v6.1`):** All **`10` `[non-inference]` tasks** (`0` GPU / `0` CU) are immediately dispatchable with zero silicon interference. Highest-leverage **before AutoPilot relaunch**: **`P2`** (`EV-TRAJECTORY-REPLAY-VALIDITY-1` stops stale multi-step selective replay; `RTG-TRAJECTORY-OPE-AND-BRANCH-SCHEMA-1`), **`P6`** (`AP-BOUTE-COGNIFY-SEARCH-EFFICIENCY-1` directly accelerates `numeric_swarm`/`prompt_forge`/GEPA), **`P3`** (`RTG-INFRAMIND-DYSERVE-REGIME-GUARDS-1`), **`P4`** (`RTG-ARAGOG-ABLATION-AND-ACCURACY-SET-1`), **`P5`** (`RTG-CASCADE-GAMMA-MIX-AND-LAMBDA-STOP-1`), and **`P10`** (`ARC-4LEG-CONTRACT-AND-SHADOW-CONSUMER-1`), followed by **`P1`**, **`P7`**, and **`P8`**.

## Work Packets (`P1`–`P10` Immediate · `M1`–`M5` Monitors · `K1`–`K2` Knowledge-Only)

| Packet | Lane | Posture | Owner | Summary |
|---|---|---|---|---|
| P1 | S3/S0 + S1 | `primitive-now` | `handoffs/active/kernel-champion-and-promotion.md` | Assay Deep Kernel Gate Hardening (Independent Token Audit, Dependency Revalidation, HIP Graph Replay & Integration-Tax Objective) |
| P2 | S3 [non-inference] | `primitive-now` | `handoffs/active/routing-program.md` | Replay Gap Trajectory-Aware OPE Support, Branched Lineage Capture Schema & Selective Replay Validity Fingerprints |
| P3 | S3 [non-inference] | `primitive-now` | `handoffs/active/routing-program.md` | InfraMind + Dyserve Live KV-Cell Telemetry, Deadline Budget Pressure, Dual-Ascent Lambda & Regime-Switch Guards |
| P4 | S3 [non-inference] | `cheap-screen-now` | `handoffs/active/routing-program.md` | Aragog + HW-Router 5-Arm Load-Aware Evaluation Ladder, Hard Accuracy-Equivalence Rule & Role Upgrade Monotonicity Audit |
| P5 | S3 [non-inference] | `primitive-now` | `handoffs/active/routing-program.md` | Cascade Routing Theorem-1 Gamma-Mixing Tie Adapter & Theorem-2/3 Lambda-Aware Expected-Max Stopping |
| P6 | S3 [non-inference] + S2 [inference] | `primitive-now` | `handoffs/active/autopilot-program.md` | BOute + Cognify AutoPilot Search Efficiency (Load-Fraction CDF, Step-Importance Pruning, Chunked Halving) & Measured P95 Concurrency DB |
| P7 | S3 [non-inference] | `cheap-screen-now` | `handoffs/active/kv-cache-program.md` | Kairos App-Level Remaining-Latency Priority Policies & 0.5 s Time-Slot KV-Growth Admission Replay |
| P8 | S3 [non-inference] | `cheap-screen-now` | `handoffs/active/routing-program.md` | Sherlock Counterfactual Node Vulnerability Profile (vs Algorithm-1 Baseline) & Speculative Verifier Run-Ahead Replay |
| P9 | S2/S3 [inference] | `cheap-screen-now` | `handoffs/active/routing-program.md` | R2-Router Quantized Length-Compliance Empirical Gate & 6-Anchor PCHIP Joint (Role, Output-Budget) Utility Prototype |
| P10 | S3 [non-inference] + S1/S2 [inference] | `primitive-now` | `handoffs/active/routing-program.md` | Rayline ARC-1.0 4-Leg Usage Contract, Production Utility Shadow Consumer & Native GGUF/Float64 Parity Screen |
| M1 | S4 [monitor] | `monitor` | `handoffs/active/colab-training-program.md` | Gated Colab S4 Training Monitor (0.00 CU today): ARC Multi-Head Local Calibration, InfraMind 471K Offline Executor & DM-LoRA v7+ Branched Lineage |
| M2 | S1/S2 [monitor] | `monitor` | `handoffs/active/kv-cache-program.md` | Experimental Incremental Retained Causal Pooling Patch Monitor (rayline-ai/vllm dca0ed16e5) |
| M3 | S3 [monitor] | `monitor` | `handoffs/active/routing-program.md` | Dyserve Per-Request Materialized DAG ILP Monitor (PuLP/CBC) |
| M4 | S3 [monitor] | `monitor` | `handoffs/active/autopilot-program.md` | Cognify Nested Multi-Layer AdaSeek Budget Scaling Monitor (N_cogs^1.1) |
| M5 | S0/S1/S3 [monitor] | `monitor` | `handoffs/active/thesis-experiment-orchestrator-vs-strongest-model.md` | S0 Existing Open Boxes Integration Monitor (DM-REPLAY-GAP-BRANCHING-EVAL-1 & EVAL-FACTORIAL-INTERACTION-STUDY-1) |
| K1 | S5 [knowledge] | `knowledge-only` | `handoffs/active/routing-program.md` | Existing KB Cross-Check Ledger (HW-Router intake-1797 & Skill-Attribution ASSAY intake-2229) |
| K2 | S5 [knowledge] | `knowledge-only` | `handoffs/active/routing-program.md` | Unanchored PDF Custody Receipt (ARC-Technical-Report.pdf / candidate intake-5064) & HTTP 404 Canonical Resolution |

## Detailed Immediate Work Packets (`P1`–`P10`, `14` Tasks)

### P1 — Assay Deep Kernel Gate Hardening (Independent Token Audit, Dependency Revalidation, HIP Graph Replay & Integration-Tax Objective)
- **Primary owner:** `handoffs/active/kernel-champion-and-promotion.md` (`S3/S0 + S1` · posture `primitive-now`)
- **Project decision:** Close the 4 remaining Assay (arXiv:2612.31832) verification & attribution escape hatches beyond S0's closed 6-stage validator KRN-ASSAY-6STAGE-PROMOTION-LADDER-1.
- **Pinned implementation gap:** `epyc-root@7e43324f9 (scripts/champion/assay_promotion_gate.py, docs/policy/kernel-promotion-ladder.md); EIR@41cc7fed0` — assay_promotion_gate.py checks S1-S6 JSON fields + <=256 MiB KV shrink + Delta_5_6/I, but lacks (1) runner-owned wall clocks + original-engine rescoring of actual timed tokens + unseen-prompt throughput, (2) dependency-fingerprinted leave-one-out revalidation after cache/concurrency/graph shifts, (3) cold/warm HIP graph fixed-buffer/alias/fresh-process driver-VRAM probes in G2/G3, and (4) null-site / baseline-wrapper integration-tax weighting in gap_budget.
- **Operational opportunity & benefit:** Land deterministic audit & dependency-revalidation contract + poisoned-fixture tests on CPU (S3/S0), and extend retained G2/G3 + gap_budget HIP probes on experimental branch (S1). Prevents silent benchmark gaming, stale kernel carryovers across stack shifts, HIP graph alias/VRAM leaks, and wasted kernel search on wrapper-tax-dominated sites.
- **Execution & rigor controls:** S3/S0 task is 100% pure-CPU [non-inference] (0 GPU, 0 CU); S1 task runs on experimental worktree only (never mutates sealed v14.2.3) during an isolated MI210 slot.
- **Immediate deliverable (`RI-ARCH-01`, owner `handoffs/active/kernel-champion-and-promotion.md`):**
  - [ ] **AKX-ASSAY-INDEPENDENT-AUDIT-AND-REVALIDATE-1** [non-inference] Extend `scripts/champion/assay_promotion_gate.py` & benchmark harness (`intake-5055`, building on closed `KRN-ASSAY-6STAGE-PROMOTION-LADDER-1`) with (a) runner-owned wall clocks, protected unseen-prompt throughput, and original-engine logit/KLD rescoring of actual timed tokens, plus (b) shape/cache/concurrency/dtype/graph dependency fingerprints triggering selective leave-one-out revalidation across stack shifts — done when: adversarial poisoned fixtures (early timer, cached answer, perturbed token, stale dependency fingerprint) fail deterministically while genuine controls pass under targeted pytest + ruff on CPU.
- **Immediate deliverable (`RI-ARCH-02`, owner `handoffs/active/autokernel-akx-program.md`):**
  - [ ] **AKX-ASSAY-HIP-REPLAY-AND-TAX-OBJECTIVE-1** [inference] Extend retained `G2/G3` & `gap_budget` harness (`intake-5055`) on an experimental branch with (a) cold/warm HIP graph replay over rewritten fixed buffers (aliasing/offset/non-contiguous tensor views, caller-input preservation, fresh-process `rocm-smi`/HIP driver VRAM delta) and (b) production-shape integration-tax weighting (null-site opportunity, baseline-wrapper tax, union-time intervals, dependency-keyed harness-to-engine transfer) — done when: known-good and poisoned replay/alias fixtures separate cleanly on MI210 `gfx90a` and `gap_budget` emits integration-tax-weighted reachable gain on frozen shapes with sealed `v14.2.3` untouched.

### P2 — Replay Gap Trajectory-Aware OPE Support, Branched Lineage Capture Schema & Selective Replay Validity Fingerprints
- **Primary owner:** `handoffs/active/routing-program.md` (`S3 [non-inference]` · posture `primitive-now`)
- **Project decision:** Eliminate open-loop replay blindness (61-94% post-fork action divergence) in both off-policy routing evaluation (RTG-PROPENSITY-IPS-OPE-1) and AutoPilot selective screening (selective_replay.py), while supplying frozen capture schemas to S0's open DM-REPLAY-GAP-BRANCHING-EVAL-1.
- **Pinned implementation gap:** `epyc-orchestrator@6bc3d848d (src/routing/propensity_ope.py, scripts/routing/eval_routing_ope.py, src/autopilot_core/selective_replay.py); epyc-root@7e43324f9 (DM-REPLAY-GAP-BRANCHING-EVAL-1)` — propensity_ope.py performs i.i.d. record bootstrap on binary actions without trajectory support checks, episode-group clustering, or out-of-band unevaluable refusal; selective_replay.py:139-146 keys untouched questions strictly on top-level `route` without descendant/tool-role traces or fork/prefix hashes.
- **Operational opportunity & benefit:** Extend propensity_ope.py with support accounting, unevaluable flagging, episode-group bootstrap, MIT replay-gap metric fixtures (5057/5063), and branch-capture schemas; harden selective_replay.py with tool/descendant role & prefix fingerprints. Guarantees unbiased OPE scope declarations before DM-LoRA v7+ (especially critical after DM-LoRA v6 NO-GO at EIR@41cc7fed0) and stops AutoPilot selective screening from silently reusing diverged multi-step trajectories.
- **Execution & rigor controls:** 100% pure-CPU [non-inference] (0 GPU, 0 CU), fail-closed default behavior, pinned CC-BY-4.0 fixture ashritha0907/replay-gap-trajectories@3f3e9f54 (data-only), targeted pytest + ruff.
- **Immediate deliverable (`RI-ARCH-03`, owner `handoffs/active/routing-program.md`):**
  - [ ] **RTG-TRAJECTORY-OPE-AND-BRANCH-SCHEMA-1** [non-inference] Harden `src/routing/propensity_ope.py` & `scripts/routing/eval_routing_ope.py` (`intake-5056`, `5057`, `5063`, building on closed `RTG-PROPENSITY-IPS-OPE-1` and feeding open `DM-REPLAY-GAP-BRANCHING-EVAL-1`) with explicit target-action trajectory support coverage vs binary route overlap, fail-closed `unevaluable` refusal on deterministic out-of-band disagreements, `episode_id`-grouped block bootstrap CIs, MIT `replay-gap` action-distance/first-divergence/stitch metrics validated on pinned CC-BY-4.0 `ashritha0907/replay-gap-trajectories@3f3e9f54` (data-only fixture), and frozen container/tool-state + message-prefix-hash + rollout-cost branch-capture schema — done when: unit & pinned fixture replay tests pass targeted pytest + ruff + `check_runtime_wiring 4/4` with zero GPU usage.
- **Immediate deliverable (`RI-ARCH-04`, owner `handoffs/active/autopilot-program.md`):**
  - [ ] **EV-TRAJECTORY-REPLAY-VALIDITY-1** [non-inference] Harden `src/autopilot_core/selective_replay.py` (`plan_selective_replay` & `merge_selective_replay_results`, `intake-5056`, `5057`) to record and check descendant/tool-role trace sets, fork-state hashes, and message-prefix hashes alongside top-level `route` so multi-step REPL/tool mutations cannot silently reuse diverged trajectories — done when: synthetic multi-step post-fork divergence fixtures fail closed to full eval while genuinely untouched single-role screening preserves savings under targeted pytest + ruff.

### P3 — InfraMind + Dyserve Live KV-Cell Telemetry, Deadline Budget Pressure, Dual-Ascent Lambda & Regime-Switch Guards
- **Primary owner:** `handoffs/active/routing-program.md` (`S3 [non-inference]` · posture `primitive-now`)
- **Project decision:** Upgrade closed RTG-DECOUPLED-UTILITY-SCORER-1 (EO@6efa9f143) from static slot-count thresholds to full KV-cell occupancy, remaining-budget pressure, dual-ascent cost control, and flap-proof Dyserve transition guards.
- **Pinned implementation gap:** `epyc-orchestrator@6bc3d848d (src/routing/decoupled_utility.py, src/backends/context_limits.py:611 parse_kv_cell_metrics, src/llm_primitives/primitives.py:482 get_request_deadline_s)` — LoadRegimeClassifier ignores parse_kv_cell_metrics KV-cell pressure and lacks minimum dwell-time / quality-drop / undispatched-only switch guards; compute_expected_utility has a static boolean slo_violated rather than critical-path remaining-budget pressure b_k or dual-ascent lambda.
- **Operational opportunity & benefit:** Add all 4 cohesive default-off upgrades inside src/routing/decoupled_utility.py behind ORCHESTRATOR_FEATURE_DECOUPLED_COST_UTILITY=0 (zero live HTTP when off). Catches KV-pool saturation before slot saturation, adapts latency price smoothly to remaining request budget and realized WAL cost, and prevents regime flapping mid-workflow.
- **Execution & rigor controls:** 100% pure-CPU [non-inference] (0 GPU, 0 CU), default-off flag, byte-identical flag-off regression check, targeted pytest + ruff + check_runtime_wiring 4/4.
- **Immediate deliverable (`RI-ARCH-05`, owner `handoffs/active/routing-program.md`):**
  - [ ] **RTG-INFRAMIND-DYSERVE-REGIME-GUARDS-1** [non-inference] Upgrade `src/routing/decoupled_utility.py` (`intake-5052`, `5054`, building on closed `RTG-DECOUPLED-UTILITY-SCORER-1`, default-off behind `ORCHESTRATOR_FEATURE_DECOUPLED_COST_UTILITY=0`) with (1) `parse_kv_cell_metrics` (`kv_cells_used/size`) occupancy input to `_tier_utils`/`LoadRegimeClassifier`, (2) `get_request_deadline_s()` critical-path remaining-budget pressure `b_k = log(max(beta - d_k, 1))/log(beta_max)` in `compute_expected_utility`, (3) optional clipped dual-ascent `lambda <- clip(lambda + eta*(C_bar - 1), 0, lambda_max)` controller on realized WAL cost, and (4) Dyserve minimum dwell-time, quality-drop tolerance, dominant-model annotation, and undispatched-only regime switch guards — done when: flag-off path is byte-identical with zero live HTTP and all 4 upgrades pass targeted pytest + ruff + `check_runtime_wiring 4/4`.

### P4 — Aragog + HW-Router 5-Arm Load-Aware Evaluation Ladder, Hard Accuracy-Equivalence Rule & Role Upgrade Monotonicity Audit
- **Primary owner:** `handoffs/active/routing-program.md` (`S3 [non-inference]` · posture `cheap-screen-now`)
- **Project decision:** Establish the non-negotiable 5-arm load-aware routing comparator (explicitly closing HW-Router intake-1797's missing static-latency-prior gap), evaluate Aragog's hard accuracy-equivalence-then-load rule, and measure upgrade monotonicity across our role ladder.
- **Pinned implementation gap:** `epyc-orchestrator@6bc3d848d (src/routing/decoupled_utility.py, src/routing/cache_affinity.py); KB intake-1797 (HW-Router)` — decoupled_utility.py currently exposes only soft linear utility p_success - lambda*latency and has no standardized 5-arm WAL replay benchmark comparing static-latency prior, JSQ, per-workflow fixed, per-input FLOPs, Per-input+, and Per-input++, nor an empirical upgrade-monotonicity measurement.
- **Operational opportunity & benefit:** Add default-off Aragog accuracy-equivalence-then-load selector, build the 5-arm WAL ablation harness (incl. HW-Router static-prior & JSQ), and run the multi-call role upgrade monotonicity audit over frozen WAL traces. Prevents deploying complex per-call adaptation unless it beats the simple static-latency prior by >= 1 pp, and empirically determines whether monotone pruning is valid on our 5-role stack.
- **Execution & rigor controls:** 100% pure-CPU [non-inference] offline WAL replay (0 GPU, 0 CU); predeclared stop rules (freeze per-call adaptation if within 1 pp of static prior; reject monotone pruning if violations > 5% or mean drop > 2 pp).
- **Immediate deliverable (`RI-ARCH-06`, owner `handoffs/active/routing-program.md`):**
  - [ ] **RTG-ARAGOG-ABLATION-AND-ACCURACY-SET-1** [non-inference] Implement default-off Aragog (`intake-5071`) two-step accuracy-equivalence-set then `TD-33` `/slots` lowest-latency routing in `src/routing/decoupled_utility.py`, build the mandatory 5-arm WAL replay comparator (`HW-Router` `intake-1797` static-latency prior, JSQ, per-workflow fixed, per-input FLOPs, arrival-time `Per-input+`, per-call `Per-input++`) across >=2 synthetic load levels, and run the multi-call role-ladder upgrade monotonicity audit over frozen WAL traces — done when: one JSON receipt reports all 5 arms + monotonicity violation rate (stop/freeze per-call adaptation if within 1 pp of static prior; license monotone pruning iff violations <= 5% and mean drop <= 2 pp) and pytest + ruff pass.

### P5 — Cascade Routing Theorem-1 Gamma-Mixing Tie Adapter & Theorem-2/3 Lambda-Aware Expected-Max Stopping
- **Primary owner:** `handoffs/active/routing-program.md` (`S3 [non-inference]` · posture `primitive-now`)
- **Project decision:** Unify routing and cascading on our live edges (fast_worker_gate, post_specialist) with exact mean-budget control via Theorem-1 gamma-mixing and Theorem-2/3 expected-max supermodel stopping over calibrated MOBIUS/DM-LoRA + DeterministicVerifierCascade signals.
- **Pinned implementation gap:** `epyc-orchestrator@6bc3d848d (src/routing/decoupled_utility.py, src/routing/propensity_ope.py, src/verification/deterministic_cascade.py); intake-5059/5062 (Apache-2.0)` — rank_roles_by_utility picks deterministic argmax without stochastic tie-set mixing for exact mean latency budgets; transition edges use fixed scalar thresholds without combining ex-ante model probabilities and post-hoc deterministic verifier outcomes under an expected-max lambda-stopping rule.
- **Operational opportunity & benefit:** Add default-off Theorem-1 gamma-mixing adapter (lambda in R+, gamma in [0,1], unified polarity, exact marginal propensity logging) and Theorem-2/3 lambda-aware expected-max stopping replay with split estimator/lambda calibration & variance-units fixture. Hits target mean latency budgets within <= 2% with exact OPE propensities and improves quality-latency Pareto frontier on cascaded specialist/verifier transitions.
- **Execution & rigor controls:** 100% pure-CPU [non-inference] (0 GPU, 0 CU), default-off flag, split-fold calibration, targeted pytest + ruff + check_runtime_wiring 4/4.
- **Immediate deliverable (`RI-ARCH-07`, owner `handoffs/active/routing-program.md`):**
  - [ ] **RTG-CASCADE-GAMMA-MIX-AND-LAMBDA-STOP-1** [non-inference] Add default-off Cascade Routing (`intake-5059`, `5062`, Apache-2.0) adapters to `src/routing/`: (a) Theorem-1 `gamma`-mixing between cheapest/most-expensive tie sets in `rank_roles_by_utility` (`lambda in R+`, `gamma in [0,1]`, unified polarity fixing `Router` vs `CascadeRouter` sign convention) with binary-searched `lambda` hitting mean latency budgets within <=2% while logging exact marginal propensities to `PropensityLogger`, and (b) Theorem-2/3 `lambda`-aware expected-max supermodel stopping replay on `post_specialist` and `fast_worker_gate` combining ex-ante `MOBIUS`/`DM-LoRA` probabilities + post-hoc `DeterministicVerifierCascade` verdicts with split estimator/`lambda` calibration and variance-units fixture — done when: offline replay verifies <=2% budget tracking, split-fold Pareto lift, and byte-identical flag-off behavior under pytest + ruff + `check_runtime_wiring 4/4`.

### P6 — BOute + Cognify AutoPilot Search Efficiency (Load-Fraction CDF, Step-Importance Pruning, Chunked Halving) & Measured P95 Concurrency DB
- **Primary owner:** `handoffs/active/autopilot-program.md` (`S3 [non-inference] + S2 [inference]` · posture `primitive-now`)
- **Project decision:** Cut AutoPilot search sample cost across numeric_swarm/prompt_forge/GEPA and replace HardwareCostModel's linear queue-wait heuristic with measured v14.2.3 P95 concurrency latency curves.
- **Pinned implementation gap:** `epyc-orchestrator@6bc3d848d (scripts/autopilot/species/{numeric_swarm.py,prompt_forge.py,gepa_optimizer.py}, src/routing/decoupled_utility.py:130 HardwareCostModel)` — numeric_swarm searches raw threshold floats without load-fraction CDF encoding or log/logit transforms and sweeps all ParamSpecs without single-role importance pruning; prompt_forge/GEPA lack in-chunk successive halving; HardwareCostModel approximates queueing linearly above busy >= total.
- **Operational opportunity & benefit:** Implement default-off load-fraction CDF + log/logit transforms + AdaSeek single-role sensitivity pre-screen + chunked successive halving (eta=2/3) on CPU (S3), and sweep/serialize measured v14.2.3 P95 role x tier x concurrency {1..8} latency DB into HardwareCostModel (S2). Accelerates AutoPilot Pareto convergence on frozen T0/T1 loops and grounds decoupled utility & Aragog/Cascade routing in empirical contention physics.
- **Execution & rigor controls:** S3 search-efficiency task is 100% pure-CPU [non-inference] (0 GPU, 0 CU); S2 P95 DB sweep is a bounded post-soak [inference] probe with static-prior fallback.
- **Immediate deliverable (`RI-ARCH-08`, owner `handoffs/active/autopilot-program.md`):**
  - [ ] **AP-BOUTE-COGNIFY-SEARCH-EFFICIENCY-1** [non-inference] Add three default-off search-efficiency primitives (`intake-5053` BOute, `intake-5060`/`5061` Cognify Apache-2.0) to AutoPilot (`scripts/autopilot/species/{numeric_swarm.py,prompt_forge.py,gepa_optimizer.py}`): (1) per-role load-fraction CDF threshold reparameterization + `log(latency)`/`logit(quality)` outcome transforms, (2) Cognify `AdaSeek` single-role sensitivity pre-screen (freeze other roles at incumbent/cheapest, sweep `ParamSpec` extremes on T0, prune bottom sensitivity spread before Optuna/NSGA-II), and (3) in-chunk successive halving (`eta in {2,3}`) + convergence early-stop inside `prompt_forge`/GEPA candidate batches — done when: deterministic replay & unit tests verify CDF round-trip, sensitivity ranking, halving budget reduction, and unchanged default-off behavior under pytest + ruff.
- **Immediate deliverable (`RI-ARCH-09`, owner `handoffs/active/routing-program.md`):**
  - [ ] **INF-ROLE-TIER-LATENCY-DB-1** [inference] Measure and serialize a BOute-style (`intake-5053`) offline P95 latency lookup DB per `role x tier (gpu0/gpu1/cpu) x concurrency {1..8}` from bounded `v14.2.3` live-lineup sweeps (with static-prior fallback on missing cells), and wire optional table interpolation into `HardwareCostModel.expected_latency_ms` (`src/routing/decoupled_utility.py`) replacing linear `busy >= total` queueing — done when: committed JSON latency table + interpolated `HardwareCostModel` pass unit/replay validation with lower P95 latency prediction MAE than the linear baseline on held-out contention traces.

### P7 — Kairos App-Level Remaining-Latency Priority Policies & 0.5 s Time-Slot KV-Growth Admission Replay
- **Primary owner:** `handoffs/active/kv-cache-program.md` (`S3 [non-inference]` · posture `cheap-screen-now`)
- **Project decision:** Test whether Kairos remaining-latency prioritization (Wasserstein + 1D MDS / SRPT) and 0.5 s time-slot KV-growth projection reduce multi-agent workflow tail latency and KV eviction bursts vs RampMeter/SALT/Tandem.
- **Pinned implementation gap:** `epyc-orchestrator@6bc3d848d (src/scheduling/session_admission_gate.py, src/routing/gpu_concurrency_admission.py)` — SessionAdmissionGate currently compares only none/rampmeter/salt/tandem without app-level remaining-latency priority distributions; GpuConcurrencyAdmissionController lacks 0.5 s time-slot KV growth projection (prompt + decode_tps*t to modal latency).
- **Operational opportunity & benefit:** Add Kairos Wasserstein+MDS and mean-remaining SRPT policies to SessionAdmissionGate burst replay and add optional 0.5 s time-slot KV projection behind default-off flag in GpuConcurrencyAdmissionController. Improves multi-agent p95/p99 workflow latency and prevents concurrent decode KV oversubscription on 2xMI210 + Cool-48T.
- **Execution & rigor controls:** 100% pure-CPU [non-inference] replay + unit tests (0 GPU, 0 CU), default-off flags, frozen WAL traces, predeclared stop rule (>= 10% p95 reduction vs best existing policy or zero regressions).
- **Immediate deliverable (`RI-ARCH-10`, owner `handoffs/active/kv-cache-program.md`):**
  - [ ] **RTG-KAIROS-PRIORITY-AND-TIMESLOT-KV-1** [non-inference] Extend `SessionAdmissionGate` (`src/scheduling/session_admission_gate.py`) and `GpuConcurrencyAdmissionController` (`src/routing/gpu_concurrency_admission.py`) with default-off Kairos (`intake-5072`) primitives: (a) app-level remaining-latency priority policies (`Wasserstein + 1D MDS` with zero anchor and mean-remaining `SRPT`) benchmarked on frozen WAL burst traces against `none`/`rampmeter`/`salt`/`tandem`, and (b) optional `0.5 s` time-slot KV-growth projection (`prompt + decode_tps * t` until modal latency) for admission — done when: deterministic replay receipt compares p50/p95/evictions across all policies (predeclared stop/adopt threshold >= 10% p95 reduction with zero KV-eviction regression) and pytest + ruff pass.

### P8 — Sherlock Counterfactual Node Vulnerability Profile (vs Algorithm-1 Baseline) & Speculative Verifier Run-Ahead Replay
- **Primary owner:** `handoffs/active/routing-program.md` (`S3 [non-inference]` · posture `cheap-screen-now`)
- **Project decision:** Quantify per-node error vulnerability across orchestrator workflows to place fixed verifier budgets optimally and evaluate shadow speculative run-ahead during neural verification.
- **Pinned implementation gap:** `epyc-orchestrator@6bc3d848d (src/verification/deterministic_cascade.py, LangGraph checkpointing); intake-5070/5054` — Verifier placement lacks a quantified node-vulnerability map or zero-training Algorithm-1 topology baseline (terminal > initial > fan-in), and neural verifier latency runs strictly serially before downstream calls.
- **Operational opportunity & benefit:** Run offline WAL replay of Sherlock's T=0 fault mix (52.69% output / 28.63% prompt / 18.68% context drop) vs zero-training Algorithm 1, plus an Eq.-8 speculative run-ahead shadow simulator with rollback accounting. Places limited verifier compute where it yields maximum verified pass-rate lift (shipping zero-training Algorithm 1 if learned profiling cannot beat it by >= +2 pp) and quantifies speculative verification savings before any runtime changes.
- **Execution & rigor controls:** 100% pure-CPU [non-inference] offline WAL replay (0 GPU, 0 CU); stop learned profile if Alg-1 is within 1 pp; stop speculative run-ahead if neural verifier wall time < 10% of request latency or match rate m_i < 0.5.
- **Immediate deliverable (`RI-ARCH-11`, owner `handoffs/active/routing-program.md`):**
  - [ ] **RTG-SHERLOCK-VULNERABILITY-AND-SPEC-VERIFY-1** [non-inference] Build an offline WAL replay & shadow simulator (`intake-5070` Sherlock, `intake-5054` Dyserve) implementing (a) `T=0` counterfactual fault-injection node vulnerability profiling (`52.69%` output / `28.63%` prompt / `18.68%` context drop -> `Psi(role, skill, fanin)`) benchmarked strictly against zero-training Algorithm-1 topology priority (`terminal > initial > fan-in`; ship Algorithm 1 unless learned profile gains >= +2 pp pass rate at fixed verifier budget `k`), and (b) Eq.-8 speculative verifier run-ahead shadow estimator (bounded by execution latency < verifier latency and waste `(1-m_i)*sum(C_exec+C_vrf) <= B` with LangGraph rollback for code/math; stop if neural verifier wall time < 10% of request latency or `m_i < 0.5`) — done when: >=200-workflow WAL replay receipt + unit tests pass pytest + ruff and emit an explicit GO/ALG1/STOP verdict.

### P9 — R2-Router Quantized Length-Compliance Empirical Gate & 6-Anchor PCHIP Joint (Role, Output-Budget) Utility Prototype
- **Primary owner:** `handoffs/active/routing-program.md` (`S2/S3 [inference]` · posture `cheap-screen-now`)
- **Project decision:** Determine empirically whether our quantized local GGUF lineup actually obeys output-token budgets before adding R2-Router's joint (role, budget) utility surface.
- **Pinned implementation gap:** `epyc-orchestrator@6bc3d848d (src/routing/decoupled_utility.py, src/routing/effort_controller.py)` — CapabilityEstimate models a single expected output length per role; R2-Router assumes models comply with explicit token budgets {50..1000}, which is untested on our quantized local GGUF roles.
- **Operational opportunity & benefit:** Run a bounded 200-prompt compliance & quality heatmap across live v14.2.3 roles at budgets {50, 100, 200, 500, 1000} and certified efforts; ONLY if >= 2 roles clear >= 75% compliance (actual <= 1.1x budget), extend CapabilityEstimate & rank_roles_by_utility with 6-anchor sparse PCHIP. Unlocks joint quality-budget routing if quantized models comply, or immediately prevents dead-end PCHIP engineering if they ignore token caps.
- **Execution & rigor controls:** Bounded post-soak [inference] probe on frozen 200-prompt WAL slice (0.00 CU Colab); hard empirical stop gate at < 75% compliance.
- **Immediate deliverable (`RI-ARCH-12`, owner `handoffs/active/routing-program.md`):**
  - [ ] **RTG-R2ROUTER-LENGTH-COMPLIANCE-AND-PCHIP-1** [inference] Run a bounded 200-prompt WAL length-compliance (`actual <= 1.1x budget`) and judge-scored quality probe (`intake-5073` R2-Router) across live `v14.2.3` quantized roles at output budgets `{50, 100, 200, 500, 1000}` and certified effort levels; ONLY if >= 2 roles achieve >= 75% compliance, implement default-off 6-anchor sparse PCHIP joint `(role, budget)` utility ranking inside `src/routing/decoupled_utility.py` — done when: frozen 200-prompt compliance heatmap receipt records per-role compliance/quality and either lands passing PCHIP utility tests or closes cleanly with documented non-compliance stop verdict.

### P10 — Rayline ARC-1.0 4-Leg Usage Contract, Production Utility Shadow Consumer & Native GGUF/Float64 Parity Screen
- **Primary owner:** `handoffs/active/routing-program.md` (`S3 [non-inference] + S1/S2 [inference]` · posture `primitive-now`)
- **Project decision:** Harvest Apache-2.0 Rayline ARC-1.0's architectural primitives (4-leg usage decomposition, retained-encoder-session contract, unified policy receipt, native llama.cpp b11669 GGUF embeddings encoder & float64/float32 head parity) and wire a default-off shadow consumer of rank_roles_by_utility — especially urgent after MOBIUS-1 Flash DM-LoRA v6 scored NO-GO on MI210 (EIR@41cc7fed0).
- **Pinned implementation gap:** `epyc-orchestrator@6bc3d848d (src/routing/decoupled_utility.py, src/routing/cache_affinity.py); EIR@41cc7fed0; intake-5058, 5065-5069 (Apache-2.0)` — decoupled_utility.py has no production shadow consumer at predispatch/transition ingress and no 4-leg usage breakdown (input/cache_read/cache_write/output) or unified lookup/generation provenance receipt; native llama.cpp b11669 GGUF encoder & float64 Stage-1 vs float32 Stage-2 parity on MI210/EPYC is unverified.
- **Operational opportunity & benefit:** Land default-off shadow utility consumer + 4-leg usage / retained-encoder-session / protocol-ownership contract + ARC-vs-MOBIUS paired offline replay on CPU (S3), and run bounded native b11669 GGUF + float64/float32 head parity screen on MI210/EPYC (S1/S2). Connects decoupled utility scoring to real ingress traffic in shadow mode, separates KVPCSPL2 cache-write vs cache-read economics, and tests whether ARC-1.0's 0.8B 12-layer specialized encoder + multi-head calibration outperforms or complements MOBIUS-1 Flash before spending any Colab CUs.
- **Execution & rigor controls:** S3 contract + shadow consumer is 100% pure-CPU [non-inference] (0 GPU, 0 CU); S1/S2 parity screen is bounded [inference] (0.00 CU Colab, experimental worktree, sealed v14.2.3 untouched).
- **Immediate deliverable (`RI-ARCH-13`, owner `handoffs/active/routing-program.md`):**
  - [ ] **ARC-4LEG-CONTRACT-AND-SHADOW-CONSUMER-1** [non-inference] Wire a default-off production shadow consumer of `rank_roles_by_utility` at predispatch/transition ingress implementing Apache-2.0 Rayline ARC (`intake-5058`, `5065`, `5067`, `5068`) contracts: (a) 4-leg usage decomposition (`input`, `cache_read`, `cache_write`, `output` tokens), explicit `requested`/`selected`/`executing` model+effort identity, and one policy receipt across lookup and generation separating metadata signals from routing controls, (b) inverse-permutation offset/refusal/binary-shape normalization + retained-encoder-session state machine (reconstructible history, idempotent retry, rebuild-on-divergence, TTL/LRU limits), and (c) paired offline replay comparing `ARC-1.0` vs `MOBIUS-1 Flash` under identical monetary, static-prior, and live-prefix/load cost views with price-only invariance check — done when: shadow ingress, 4-leg contract, session state machine, and paired replay pass targeted pytest + ruff + `check_runtime_wiring 4/4` with zero live routing mutation.
- **Immediate deliverable (`RI-ARCH-14`, owner `handoffs/active/model-evaluation-queue.md`):**
  - [ ] **ARC-NATIVE-GGUF-FLOAT64-PARITY-1** [inference] Run a bounded native parity screen on pinned Apache-2.0 `rayline-ai/ARC-1.0` (`intake-5058`, `5066`, `5067`: 12-layer `Qwen3.5-0.8B` encoder + separate 24-layer `question_head`): verify native `llama.cpp` `b11669` GGUF embeddings encoder (`8192` chunk budget, output-flag patch, final norm, GDN state reset) on experimental MI210 `gfx90a` HIP & EPYC AVX-512 vs PyTorch reference, and verify Stage-1 `float64` calibrated ensemble vs Stage-2 `float32` quality/4-leg-usage heads separately from `question_head`/PII/domain scope — done when: parity receipt records max abs diff, latency, and VRAM footprint on frozen fixtures with sealed `v14.2.3` untouched and feeds the M1 Colab decision gate.

## Durable Monitors (`M1`–`M5`), Knowledge-Only (`K1`–`K2`) & Explicit Declines (`D1`–`D2`)

- **`M1` (`handoffs/active/colab-training-program.md`, `monitor`):** Gated Colab S4 Training Monitor (0.00 CU today): ARC Multi-Head Local Calibration, InfraMind 471K Offline Executor & DM-LoRA v7+ Branched Lineage — Closed as trigger-gated monitor M1 (0.00 CU). Trigger/condition: Unfreeze ONLY when (a) P2 + DM-REPLAY-GAP-BRANCHING-EVAL-1 certify branched lineage & OPE scope, (b) P10 native parity + shadow replay show ARC 4-leg heads clear >= +2 pp or >= 15% token-cost error reduction over MOBIUS-1 Flash, and (c) P4 confirms per-call adaptation beats HW-Router static-latency prior by >= +1 pp.
- **`M2` (`handoffs/active/kv-cache-program.md`, `monitor`):** Experimental Incremental Retained Causal Pooling Patch Monitor (rayline-ai/vllm dca0ed16e5) — Closed as monitor M2. Trigger/condition: Trigger: P10 shadow telemetry shows multi-turn encoder repeat scoring exceeds 15 ms p50 or 5% of request latency on local MI210/EPYC and names an exact compatible local encoder.
- **`M3` (`handoffs/active/routing-program.md`, `monitor`):** Dyserve Per-Request Materialized DAG ILP Monitor (PuLP/CBC) — Closed as monitor M3. Trigger/condition: Trigger: multi-branch materialized workflows (>= 4 concurrent DAG nodes/request) exceed 10% of live traffic AND P3/P4 per-call utility leaves > 5% makespan gap vs oracle.
- **`M4` (`handoffs/active/autopilot-program.md`, `monitor`):** Cognify Nested Multi-Layer AdaSeek Budget Scaling Monitor (N_cogs^1.1) — Closed as monitor M4. Trigger/condition: Trigger: AutoPilot adopts explicit nested structural -> numeric -> prompt joint rounds across >= 3 simultaneous species.
- **`M5` (`handoffs/active/thesis-experiment-orchestrator-vs-strongest-model.md`, `monitor`):** S0 Existing Open Boxes Integration Monitor (DM-REPLAY-GAP-BRANCHING-EVAL-1 & EVAL-FACTORIAL-INTERACTION-STUDY-1) — Closed as coordination monitor M5 (zero duplicate boxes). Trigger/condition: Trigger: P1/P2 pure-CPU contracts land and S0 opens the post-soak v14.2.3 evaluation window.
- **`K1` (`handoffs/active/routing-program.md`, `knowledge-only`):** Existing KB Cross-Check Ledger (HW-Router intake-1797 & Skill-Attribution ASSAY intake-2229) — Closed as knowledge-only K1. Trigger/condition: Knowledge-only cross-reference.
- **`K2` (`handoffs/active/routing-program.md`, `knowledge-only`):** Unanchored PDF Custody Receipt (ARC-Technical-Report.pdf / candidate intake-5064) & HTTP 404 Canonical Resolution — Closed as knowledge-only K2. Trigger/condition: Knowledge-only custody receipt.
- **Explicit Declines (Zero Build-Cost-Only Declines):**
  - **`D1` (BOute Cloud GPU Rental Market Knapsack & libP2P Coordinator, `intake-5053`):** Inapplicable to our fixed local 2×MI210 + EPYC 9655 single-box topology (no elastic cloud GPU market or WAN P2P nodes); all transferable BOute primitives (CDF threshold encoding, log/logit transforms, measured P95 concurrency DB) are extracted into `P6`.
  - **`D2` (Cognify Autonomous LLM Code-Rewrite Cog, `intake-5060`, `5061`):** Redundant with and less safe than our guarded `prompt_forge` / `structural_lab` mutation surfaces enforced by deterministic `mutation_apply_gate`; transferable Cognify primitives (single-role step-importance pruning, chunked successive halving) are extracted into `P6`.

## Complete recommendation mapping

| Ledger row | Source or review | Retained recommendation | Terminal plan mapping |
|---|---|---|---|
| RI-ARCH-01 | intake-5055 | [non-inference] Extend `scripts/champion/assay_promotion_gate.py` & benchmark harness (`intake-5055`, building on closed `KRN-ASSAY-6STAGE-PROMOTION-LADDER-1`) with (a) runner-owned wall clocks, protected unseen-prompt throughput, and original-engine logit/KLD rescoring of actual timed tokens, plus (b) shape/cache/concurrency/dtype/graph dependency fingerprints triggering selective leave-one-out revalidation across stack shifts | P1 / AKX-ASSAY-INDEPENDENT-AUDIT-AND-REVALIDATE-1 |
| RI-ARCH-02 | intake-5055 | [inference] Extend retained `G2/G3` & `gap_budget` harness (`intake-5055`) on an experimental branch with (a) cold/warm HIP graph replay over rewritten fixed buffers (aliasing/offset/non-contiguous tensor views, caller-input preservation, fresh-process `rocm-smi`/HIP driver VRAM delta) and (b) production-shape integration-tax weighting (null-site opportunity, baseline-wrapper tax, union-time intervals, dependency-keyed harness-to-engine transfer) | P1 / AKX-ASSAY-HIP-REPLAY-AND-TAX-OBJECTIVE-1 |
| RI-ARCH-03 | intake-5056 | [non-inference] Harden `src/routing/propensity_ope.py` & `scripts/routing/eval_routing_ope.py` (`intake-5056`, `5057`, `5063`, building on closed `RTG-PROPENSITY-IPS-OPE-1` and feeding open `DM-REPLAY-GAP-BRANCHING-EVAL-1`) with explicit target-action trajectory support coverage vs binary route overlap, fail-closed `unevaluable` refusal on deterministic out-of-band disagreements, `episode_id`-grouped block bootstrap CIs, MIT `replay-gap` action-distance/first-divergence/stitch metrics validated on pinned CC-BY-4.0 `ashritha0907/replay-gap-trajectories@3f3e9f54` (data-only fixture), and frozen container/tool-state + message-prefix-hash + rollout-cost branch-capture schema | P2 / RTG-TRAJECTORY-OPE-AND-BRANCH-SCHEMA-1 |
| RI-ARCH-04 | intake-5056 | [non-inference] Harden `src/autopilot_core/selective_replay.py` (`plan_selective_replay` & `merge_selective_replay_results`, `intake-5056`, `5057`) to record and check descendant/tool-role trace sets, fork-state hashes, and message-prefix hashes alongside top-level `route` so multi-step REPL/tool mutations cannot silently reuse diverged trajectories | P2 / EV-TRAJECTORY-REPLAY-VALIDITY-1 |
| RI-ARCH-05 | intake-5052 | [non-inference] Upgrade `src/routing/decoupled_utility.py` (`intake-5052`, `5054`, building on closed `RTG-DECOUPLED-UTILITY-SCORER-1`, default-off behind `ORCHESTRATOR_FEATURE_DECOUPLED_COST_UTILITY=0`) with (1) `parse_kv_cell_metrics` (`kv_cells_used/size`) occupancy input to `_tier_utils`/`LoadRegimeClassifier`, (2) `get_request_deadline_s()` critical-path remaining-budget pressure `b_k = log(max(beta - d_k, 1))/log(beta_max)` in `compute_expected_utility`, (3) optional clipped dual-ascent `lambda <- clip(lambda + eta*(C_bar - 1), 0, lambda_max)` controller on realized WAL cost, and (4) Dyserve minimum dwell-time, quality-drop tolerance, dominant-model annotation, and undispatched-only regime switch guards | P3 / RTG-INFRAMIND-DYSERVE-REGIME-GUARDS-1 |
| RI-ARCH-06 | intake-5071 | [non-inference] Implement default-off Aragog (`intake-5071`) two-step accuracy-equivalence-set then `TD-33` `/slots` lowest-latency routing in `src/routing/decoupled_utility.py`, build the mandatory 5-arm WAL replay comparator (`HW-Router` `intake-1797` static-latency prior, JSQ, per-workflow fixed, per-input FLOPs, arrival-time `Per-input+`, per-call `Per-input++`) across >=2 synthetic load levels, and run the multi-call role-ladder upgrade monotonicity audit over frozen WAL traces | P4 / RTG-ARAGOG-ABLATION-AND-ACCURACY-SET-1 |
| RI-ARCH-07 | intake-5059 | [non-inference] Add default-off Cascade Routing (`intake-5059`, `5062`, Apache-2.0) adapters to `src/routing/`: (a) Theorem-1 `gamma`-mixing between cheapest/most-expensive tie sets in `rank_roles_by_utility` (`lambda in R+`, `gamma in [0,1]`, unified polarity fixing `Router` vs `CascadeRouter` sign convention) with binary-searched `lambda` hitting mean latency budgets within <=2% while logging exact marginal propensities to `PropensityLogger`, and (b) Theorem-2/3 `lambda`-aware expected-max supermodel stopping replay on `post_specialist` and `fast_worker_gate` combining ex-ante `MOBIUS`/`DM-LoRA` probabilities + post-hoc `DeterministicVerifierCascade` verdicts with split estimator/`lambda` calibration and variance-units fixture | P5 / RTG-CASCADE-GAMMA-MIX-AND-LAMBDA-STOP-1 |
| RI-ARCH-08 | intake-5053 | [non-inference] Add three default-off search-efficiency primitives (`intake-5053` BOute, `intake-5060`/`5061` Cognify Apache-2.0) to AutoPilot (`scripts/autopilot/species/{numeric_swarm.py,prompt_forge.py,gepa_optimizer.py}`): (1) per-role load-fraction CDF threshold reparameterization + `log(latency)`/`logit(quality)` outcome transforms, (2) Cognify `AdaSeek` single-role sensitivity pre-screen (freeze other roles at incumbent/cheapest, sweep `ParamSpec` extremes on T0, prune bottom sensitivity spread before Optuna/NSGA-II), and (3) in-chunk successive halving (`eta in {2,3}`) + convergence early-stop inside `prompt_forge`/GEPA candidate batches | P6 / AP-BOUTE-COGNIFY-SEARCH-EFFICIENCY-1 |
| RI-ARCH-09 | intake-5053 | [inference] Measure and serialize a BOute-style (`intake-5053`) offline P95 latency lookup DB per `role x tier (gpu0/gpu1/cpu) x concurrency {1..8}` from bounded `v14.2.3` live-lineup sweeps (with static-prior fallback on missing cells), and wire optional table interpolation into `HardwareCostModel.expected_latency_ms` (`src/routing/decoupled_utility.py`) replacing linear `busy >= total` queueing | P6 / INF-ROLE-TIER-LATENCY-DB-1 |
| RI-ARCH-10 | intake-5072 | [non-inference] Extend `SessionAdmissionGate` (`src/scheduling/session_admission_gate.py`) and `GpuConcurrencyAdmissionController` (`src/routing/gpu_concurrency_admission.py`) with default-off Kairos (`intake-5072`) primitives: (a) app-level remaining-latency priority policies (`Wasserstein + 1D MDS` with zero anchor and mean-remaining `SRPT`) benchmarked on frozen WAL burst traces against `none`/`rampmeter`/`salt`/`tandem`, and (b) optional `0.5 s` time-slot KV-growth projection (`prompt + decode_tps * t` until modal latency) for admission | P7 / RTG-KAIROS-PRIORITY-AND-TIMESLOT-KV-1 |
| RI-ARCH-11 | intake-5070 | [non-inference] Build an offline WAL replay & shadow simulator (`intake-5070` Sherlock, `intake-5054` Dyserve) implementing (a) `T=0` counterfactual fault-injection node vulnerability profiling (`52.69%` output / `28.63%` prompt / `18.68%` context drop -> `Psi(role, skill, fanin)`) benchmarked strictly against zero-training Algorithm-1 topology priority (`terminal > initial > fan-in`; ship Algorithm 1 unless learned profile gains >= +2 pp pass rate at fixed verifier budget `k`), and (b) Eq.-8 speculative verifier run-ahead shadow estimator (bounded by execution latency < verifier latency and waste `(1-m_i)*sum(C_exec+C_vrf) <= B` with LangGraph rollback for code/math; stop if neural verifier wall time < 10% of request latency or `m_i < 0.5`) | P8 / RTG-SHERLOCK-VULNERABILITY-AND-SPEC-VERIFY-1 |
| RI-ARCH-12 | intake-5073 | [inference] Run a bounded 200-prompt WAL length-compliance (`actual <= 1.1x budget`) and judge-scored quality probe (`intake-5073` R2-Router) across live `v14.2.3` quantized roles at output budgets `{50, 100, 200, 500, 1000}` and certified effort levels; ONLY if >= 2 roles achieve >= 75% compliance, implement default-off 6-anchor sparse PCHIP joint `(role, budget)` utility ranking inside `src/routing/decoupled_utility.py` | P9 / RTG-R2ROUTER-LENGTH-COMPLIANCE-AND-PCHIP-1 |
| RI-ARCH-13 | intake-5058 | [non-inference] Wire a default-off production shadow consumer of `rank_roles_by_utility` at predispatch/transition ingress implementing Apache-2.0 Rayline ARC (`intake-5058`, `5065`, `5067`, `5068`) contracts: (a) 4-leg usage decomposition (`input`, `cache_read`, `cache_write`, `output` tokens), explicit `requested`/`selected`/`executing` model+effort identity, and one policy receipt across lookup and generation separating metadata signals from routing controls, (b) inverse-permutation offset/refusal/binary-shape normalization + retained-encoder-session state machine (reconstructible history, idempotent retry, rebuild-on-divergence, TTL/LRU limits), and (c) paired offline replay comparing `ARC-1.0` vs `MOBIUS-1 Flash` under identical monetary, static-prior, and live-prefix/load cost views with price-only invariance check | P10 / ARC-4LEG-CONTRACT-AND-SHADOW-CONSUMER-1 |
| RI-ARCH-14 | intake-5066 | [inference] Run a bounded native parity screen on pinned Apache-2.0 `rayline-ai/ARC-1.0` (`intake-5058`, `5066`, `5067`: 12-layer `Qwen3.5-0.8B` encoder + separate 24-layer `question_head`): verify native `llama.cpp` `b11669` GGUF embeddings encoder (`8192` chunk budget, output-flag patch, final norm, GDN state reset) on experimental MI210 `gfx90a` HIP & EPYC AVX-512 vs PyTorch reference, and verify Stage-1 `float64` calibrated ensemble vs Stage-2 `float32` quality/4-leg-usage heads separately from `question_head`/PII/domain scope | P10 / ARC-NATIVE-GGUF-FLOAT64-PARITY-1 |
| RI-ARCH-15 | intake-5058 | Monitor trigger-gated Colab S4 training at 0.00 CU: ARC local multi-head calibration (5058/5067), InfraMind ~471K joint (model, effort) offline executor (5052), and DM-LoRA v7+ branched counterfactual lineage refresh (5056/5063). | M1 |
| RI-ARCH-16 | intake-5069 | Monitor rayline-ai/vllm incremental retained causal pooling patch (dca0ed16e5, 5069) with explicit per-input gather and reconstruction fallback. | M2 |
| RI-ARCH-17 | intake-5054 | Monitor Dyserve per-request materialized DAG ILP solver (PuLP/CBC) over (role, verifier) assignments with precedence and makespan constraints. | M3 |
| RI-ARCH-18 | intake-5060 | Monitor Cognify nested multi-layer AdaSeek round-budget scaling (N_cogs^1.1 across 1->2->3 layers, 5060/5061). | M4 |
| RI-ARCH-19 | intake-5055 | Coordinate P1 Assay hardening and P2 Replay Gap schemas directly into S0's existing open boxes EVAL-FACTORIAL-INTERACTION-STUDY-1 and DM-REPLAY-GAP-BRANCHING-EVAL-1 without filing duplicate checkboxes. | M5 |
| RI-ARCH-20 | intake-5052 | Record cross-checks on existing KB entries HW-Router (intake-1797, not re-ingested; static-latency prior wired into P4) and skill-attribution ASSAY (intake-2229, strictly distinct from Dec 2026 inference Assay intake-5055). | K1 |
| RI-ARCH-21 | intake-5058 | Record HTTP 404 resolution of github.com/rayline-ai/ARC-1.0 -> huggingface.co/rayline-ai/ARC-1.0 (intake-5058) and omission of unanchored binary PDF ARC-Technical-Report.pdf (candidate intake-5064) whose specs are covered verbatim by anchored 5058 & 5065-5069. | K2 |
| RI-ARCH-22 | intake-5053 | Decline BOute cloud GPU rental-market knapsack allocator and libP2P decentralized routing coordinator (intake-5053). | decline: inapplicable to fixed local 2xmi210 plus epyc 9655 single-box topology with zero elastic cloud gpu rental market or wan p2p fleet |
| RI-ARCH-23 | intake-5060 | Decline Cognify autonomous LLM code-rewrite cog for mutating orchestrator source code (intake-5060, 5061). | decline: redundant with and less safe than guarded prompt_forge and structural_lab surfaces enforced by deterministic mutation_apply_gate |

## Operator Decisions to Confirm Before Stage 4

1. **Stage-4 Filing & Dispatch Scope (`21` deeply dived entries `intake-5052`..`5063`, `5065`..`5073` + `14` surgical tasks across `P1`–`P10`):** Confirm filing all `21` entries into `research/intake_index/part-5001-5500.yaml`, archiving `10` Stage-2 dives + `stage3-plan.md`, generating wiki digests + `14` fresh `epyc.brief.v1` sidecars, refreshing `:8100`, and immediately coordinating with `S0` to fan out the **`10` pure-CPU `[non-inference]` boxes** (`P1`–`P8`, `P10`) while queueing the **`4` bounded local `[inference]` probes** (`P1`, `P6`, `P9`, `P10`) cleanly around live GPU/48T windows.
2. **Colab S4 Spend Discipline (`0.00 CU` Held in `M1` Today):** Confirm holding all 3 candidate Colab training items (`ARC-LOCAL-MULTIHEAD-COLAB-1`, `COLAB-INFRAMIND-EXECUTOR-OFFLINE-1`, `COLAB-DMLORA-V7-BRANCHED-LINEAGE-1`) strictly at **`0.00 CU` in `M1`** until `P2` + S0's `DM-REPLAY-GAP-BRANCHING-EVAL-1`, `P4` 5-arm ablation, and `P10` native parity/shadow replay clear their empirical GO gates (especially given `DM-LoRA v6`'s `NO-GO` at `EIR@41cc7fed0`).
3. **Clean-Room & Non-Duplication Boundaries (`M5`, `K1`–`K2`, `D1`–`D2`):** Confirm feeding S0's open `DM-REPLAY-GAP-BRANCHING-EVAL-1` & `EVAL-FACTORIAL-INTERACTION-STUDY-1` without duplicate boxes (`M5`), omitting unanchored binary PDF `ARC-Technical-Report.pdf` (`K2`), and declining BOute cloud-rental/libP2P (`D1`) and Cognify code-rewrite cog (`D2`).

## Stage-3 filing payload

```json
{
  "format_version": 2,
  "entry_updates": [],
  "opportunity_reviews": {
    "P1": {
      "project_objective": "Close the 4 remaining Assay (arXiv:2612.31832) verification & attribution escape hatches beyond S0's closed 6-stage validator KRN-ASSAY-6STAGE-PROMOTION-LADDER-1.",
      "implementation_ref": "epyc-root@7e43324f9 (scripts/champion/assay_promotion_gate.py, docs/policy/kernel-promotion-ladder.md); EIR@41cc7fed0",
      "gap": "assay_promotion_gate.py checks S1-S6 JSON fields + <=256 MiB KV shrink + Delta_5_6/I, but lacks (1) runner-owned wall clocks + original-engine rescoring of actual timed tokens + unseen-prompt throughput, (2) dependency-fingerprinted leave-one-out revalidation after cache/concurrency/graph shifts, (3) cold/warm HIP graph fixed-buffer/alias/fresh-process driver-VRAM probes in G2/G3, and (4) null-site / baseline-wrapper integration-tax weighting in gap_budget.",
      "operational_change": "Land deterministic audit & dependency-revalidation contract + poisoned-fixture tests on CPU (S3/S0), and extend retained G2/G3 + gap_budget HIP probes on experimental branch (S1).",
      "benefit_direction": "Prevents silent benchmark gaming, stale kernel carryovers across stack shifts, HIP graph alias/VRAM leaks, and wasted kernel search on wrapper-tax-dominated sites.",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "S3/S0 task is 100% pure-CPU [non-inference] (0 GPU, 0 CU); S1 task runs on experimental worktree only (never mutates sealed v14.2.3) during an isolated MI210 slot.",
      "closure_basis": "Immediate P1 packet (2 tasks); feeds open EVAL-FACTORIAL-INTERACTION-STUDY-1 (M5)."
    },
    "P2": {
      "project_objective": "Eliminate open-loop replay blindness (61-94% post-fork action divergence) in both off-policy routing evaluation (RTG-PROPENSITY-IPS-OPE-1) and AutoPilot selective screening (selective_replay.py), while supplying frozen capture schemas to S0's open DM-REPLAY-GAP-BRANCHING-EVAL-1.",
      "implementation_ref": "epyc-orchestrator@6bc3d848d (src/routing/propensity_ope.py, scripts/routing/eval_routing_ope.py, src/autopilot_core/selective_replay.py); epyc-root@7e43324f9 (DM-REPLAY-GAP-BRANCHING-EVAL-1)",
      "gap": "propensity_ope.py performs i.i.d. record bootstrap on binary actions without trajectory support checks, episode-group clustering, or out-of-band unevaluable refusal; selective_replay.py:139-146 keys untouched questions strictly on top-level `route` without descendant/tool-role traces or fork/prefix hashes.",
      "operational_change": "Extend propensity_ope.py with support accounting, unevaluable flagging, episode-group bootstrap, MIT replay-gap metric fixtures (5057/5063), and branch-capture schemas; harden selective_replay.py with tool/descendant role & prefix fingerprints.",
      "benefit_direction": "Guarantees unbiased OPE scope declarations before DM-LoRA v7+ (especially critical after DM-LoRA v6 NO-GO at EIR@41cc7fed0) and stops AutoPilot selective screening from silently reusing diverged multi-step trajectories.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "100% pure-CPU [non-inference] (0 GPU, 0 CU), fail-closed default behavior, pinned CC-BY-4.0 fixture ashritha0907/replay-gap-trajectories@3f3e9f54 (data-only), targeted pytest + ruff.",
      "closure_basis": "Immediate P2 packet (2 pure-CPU tasks); feeds S0's existing open DM-REPLAY-GAP-BRANCHING-EVAL-1 without duplicating it."
    },
    "P3": {
      "project_objective": "Upgrade closed RTG-DECOUPLED-UTILITY-SCORER-1 (EO@6efa9f143) from static slot-count thresholds to full KV-cell occupancy, remaining-budget pressure, dual-ascent cost control, and flap-proof Dyserve transition guards.",
      "implementation_ref": "epyc-orchestrator@6bc3d848d (src/routing/decoupled_utility.py, src/backends/context_limits.py:611 parse_kv_cell_metrics, src/llm_primitives/primitives.py:482 get_request_deadline_s)",
      "gap": "LoadRegimeClassifier ignores parse_kv_cell_metrics KV-cell pressure and lacks minimum dwell-time / quality-drop / undispatched-only switch guards; compute_expected_utility has a static boolean slo_violated rather than critical-path remaining-budget pressure b_k or dual-ascent lambda.",
      "operational_change": "Add all 4 cohesive default-off upgrades inside src/routing/decoupled_utility.py behind ORCHESTRATOR_FEATURE_DECOUPLED_COST_UTILITY=0 (zero live HTTP when off).",
      "benefit_direction": "Catches KV-pool saturation before slot saturation, adapts latency price smoothly to remaining request budget and realized WAL cost, and prevents regime flapping mid-workflow.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "100% pure-CPU [non-inference] (0 GPU, 0 CU), default-off flag, byte-identical flag-off regression check, targeted pytest + ruff + check_runtime_wiring 4/4.",
      "closure_basis": "Immediate P3 packet (1 pure-CPU task)."
    },
    "P4": {
      "project_objective": "Establish the non-negotiable 5-arm load-aware routing comparator (explicitly closing HW-Router intake-1797's missing static-latency-prior gap), evaluate Aragog's hard accuracy-equivalence-then-load rule, and measure upgrade monotonicity across our role ladder.",
      "implementation_ref": "epyc-orchestrator@6bc3d848d (src/routing/decoupled_utility.py, src/routing/cache_affinity.py); KB intake-1797 (HW-Router)",
      "gap": "decoupled_utility.py currently exposes only soft linear utility p_success - lambda*latency and has no standardized 5-arm WAL replay benchmark comparing static-latency prior, JSQ, per-workflow fixed, per-input FLOPs, Per-input+, and Per-input++, nor an empirical upgrade-monotonicity measurement.",
      "operational_change": "Add default-off Aragog accuracy-equivalence-then-load selector, build the 5-arm WAL ablation harness (incl. HW-Router static-prior & JSQ), and run the multi-call role upgrade monotonicity audit over frozen WAL traces.",
      "benefit_direction": "Prevents deploying complex per-call adaptation unless it beats the simple static-latency prior by >= 1 pp, and empirically determines whether monotone pruning is valid on our 5-role stack.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "100% pure-CPU [non-inference] offline WAL replay (0 GPU, 0 CU); predeclared stop rules (freeze per-call adaptation if within 1 pp of static prior; reject monotone pruning if violations > 5% or mean drop > 2 pp).",
      "closure_basis": "Immediate P4 packet (1 pure-CPU task); directly gates M1/M3."
    },
    "P5": {
      "project_objective": "Unify routing and cascading on our live edges (fast_worker_gate, post_specialist) with exact mean-budget control via Theorem-1 gamma-mixing and Theorem-2/3 expected-max supermodel stopping over calibrated MOBIUS/DM-LoRA + DeterministicVerifierCascade signals.",
      "implementation_ref": "epyc-orchestrator@6bc3d848d (src/routing/decoupled_utility.py, src/routing/propensity_ope.py, src/verification/deterministic_cascade.py); intake-5059/5062 (Apache-2.0)",
      "gap": "rank_roles_by_utility picks deterministic argmax without stochastic tie-set mixing for exact mean latency budgets; transition edges use fixed scalar thresholds without combining ex-ante model probabilities and post-hoc deterministic verifier outcomes under an expected-max lambda-stopping rule.",
      "operational_change": "Add default-off Theorem-1 gamma-mixing adapter (lambda in R+, gamma in [0,1], unified polarity, exact marginal propensity logging) and Theorem-2/3 lambda-aware expected-max stopping replay with split estimator/lambda calibration & variance-units fixture.",
      "benefit_direction": "Hits target mean latency budgets within <= 2% with exact OPE propensities and improves quality-latency Pareto frontier on cascaded specialist/verifier transitions.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "100% pure-CPU [non-inference] (0 GPU, 0 CU), default-off flag, split-fold calibration, targeted pytest + ruff + check_runtime_wiring 4/4.",
      "closure_basis": "Immediate P5 packet (1 pure-CPU task)."
    },
    "P6": {
      "project_objective": "Cut AutoPilot search sample cost across numeric_swarm/prompt_forge/GEPA and replace HardwareCostModel's linear queue-wait heuristic with measured v14.2.3 P95 concurrency latency curves.",
      "implementation_ref": "epyc-orchestrator@6bc3d848d (scripts/autopilot/species/{numeric_swarm.py,prompt_forge.py,gepa_optimizer.py}, src/routing/decoupled_utility.py:130 HardwareCostModel)",
      "gap": "numeric_swarm searches raw threshold floats without load-fraction CDF encoding or log/logit transforms and sweeps all ParamSpecs without single-role importance pruning; prompt_forge/GEPA lack in-chunk successive halving; HardwareCostModel approximates queueing linearly above busy >= total.",
      "operational_change": "Implement default-off load-fraction CDF + log/logit transforms + AdaSeek single-role sensitivity pre-screen + chunked successive halving (eta=2/3) on CPU (S3), and sweep/serialize measured v14.2.3 P95 role x tier x concurrency {1..8} latency DB into HardwareCostModel (S2).",
      "benefit_direction": "Accelerates AutoPilot Pareto convergence on frozen T0/T1 loops and grounds decoupled utility & Aragog/Cascade routing in empirical contention physics.",
      "owner": "handoffs/active/autopilot-program.md",
      "execution_conditions": "S3 search-efficiency task is 100% pure-CPU [non-inference] (0 GPU, 0 CU); S2 P95 DB sweep is a bounded post-soak [inference] probe with static-prior fallback.",
      "closure_basis": "Immediate P6 packet (2 tasks: 1 pure-CPU S3 + 1 bounded S2 sweep)."
    },
    "P7": {
      "project_objective": "Test whether Kairos remaining-latency prioritization (Wasserstein + 1D MDS / SRPT) and 0.5 s time-slot KV-growth projection reduce multi-agent workflow tail latency and KV eviction bursts vs RampMeter/SALT/Tandem.",
      "implementation_ref": "epyc-orchestrator@6bc3d848d (src/scheduling/session_admission_gate.py, src/routing/gpu_concurrency_admission.py)",
      "gap": "SessionAdmissionGate currently compares only none/rampmeter/salt/tandem without app-level remaining-latency priority distributions; GpuConcurrencyAdmissionController lacks 0.5 s time-slot KV growth projection (prompt + decode_tps*t to modal latency).",
      "operational_change": "Add Kairos Wasserstein+MDS and mean-remaining SRPT policies to SessionAdmissionGate burst replay and add optional 0.5 s time-slot KV projection behind default-off flag in GpuConcurrencyAdmissionController.",
      "benefit_direction": "Improves multi-agent p95/p99 workflow latency and prevents concurrent decode KV oversubscription on 2xMI210 + Cool-48T.",
      "owner": "handoffs/active/kv-cache-program.md",
      "execution_conditions": "100% pure-CPU [non-inference] replay + unit tests (0 GPU, 0 CU), default-off flags, frozen WAL traces, predeclared stop rule (>= 10% p95 reduction vs best existing policy or zero regressions).",
      "closure_basis": "Immediate P7 packet (1 pure-CPU task)."
    },
    "P8": {
      "project_objective": "Quantify per-node error vulnerability across orchestrator workflows to place fixed verifier budgets optimally and evaluate shadow speculative run-ahead during neural verification.",
      "implementation_ref": "epyc-orchestrator@6bc3d848d (src/verification/deterministic_cascade.py, LangGraph checkpointing); intake-5070/5054",
      "gap": "Verifier placement lacks a quantified node-vulnerability map or zero-training Algorithm-1 topology baseline (terminal > initial > fan-in), and neural verifier latency runs strictly serially before downstream calls.",
      "operational_change": "Run offline WAL replay of Sherlock's T=0 fault mix (52.69% output / 28.63% prompt / 18.68% context drop) vs zero-training Algorithm 1, plus an Eq.-8 speculative run-ahead shadow simulator with rollback accounting.",
      "benefit_direction": "Places limited verifier compute where it yields maximum verified pass-rate lift (shipping zero-training Algorithm 1 if learned profiling cannot beat it by >= +2 pp) and quantifies speculative verification savings before any runtime changes.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "100% pure-CPU [non-inference] offline WAL replay (0 GPU, 0 CU); stop learned profile if Alg-1 is within 1 pp; stop speculative run-ahead if neural verifier wall time < 10% of request latency or match rate m_i < 0.5.",
      "closure_basis": "Immediate P8 packet (1 pure-CPU task)."
    },
    "P9": {
      "project_objective": "Determine empirically whether our quantized local GGUF lineup actually obeys output-token budgets before adding R2-Router's joint (role, budget) utility surface.",
      "implementation_ref": "epyc-orchestrator@6bc3d848d (src/routing/decoupled_utility.py, src/routing/effort_controller.py)",
      "gap": "CapabilityEstimate models a single expected output length per role; R2-Router assumes models comply with explicit token budgets {50..1000}, which is untested on our quantized local GGUF roles.",
      "operational_change": "Run a bounded 200-prompt compliance & quality heatmap across live v14.2.3 roles at budgets {50, 100, 200, 500, 1000} and certified efforts; ONLY if >= 2 roles clear >= 75% compliance (actual <= 1.1x budget), extend CapabilityEstimate & rank_roles_by_utility with 6-anchor sparse PCHIP.",
      "benefit_direction": "Unlocks joint quality-budget routing if quantized models comply, or immediately prevents dead-end PCHIP engineering if they ignore token caps.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "Bounded post-soak [inference] probe on frozen 200-prompt WAL slice (0.00 CU Colab); hard empirical stop gate at < 75% compliance.",
      "closure_basis": "Immediate P9 packet (1 gated [inference] probe)."
    },
    "P10": {
      "project_objective": "Harvest Apache-2.0 Rayline ARC-1.0's architectural primitives (4-leg usage decomposition, retained-encoder-session contract, unified policy receipt, native llama.cpp b11669 GGUF embeddings encoder & float64/float32 head parity) and wire a default-off shadow consumer of rank_roles_by_utility — especially urgent after MOBIUS-1 Flash DM-LoRA v6 scored NO-GO on MI210 (EIR@41cc7fed0).",
      "implementation_ref": "epyc-orchestrator@6bc3d848d (src/routing/decoupled_utility.py, src/routing/cache_affinity.py); EIR@41cc7fed0; intake-5058, 5065-5069 (Apache-2.0)",
      "gap": "decoupled_utility.py has no production shadow consumer at predispatch/transition ingress and no 4-leg usage breakdown (input/cache_read/cache_write/output) or unified lookup/generation provenance receipt; native llama.cpp b11669 GGUF encoder & float64 Stage-1 vs float32 Stage-2 parity on MI210/EPYC is unverified.",
      "operational_change": "Land default-off shadow utility consumer + 4-leg usage / retained-encoder-session / protocol-ownership contract + ARC-vs-MOBIUS paired offline replay on CPU (S3), and run bounded native b11669 GGUF + float64/float32 head parity screen on MI210/EPYC (S1/S2).",
      "benefit_direction": "Connects decoupled utility scoring to real ingress traffic in shadow mode, separates KVPCSPL2 cache-write vs cache-read economics, and tests whether ARC-1.0's 0.8B 12-layer specialized encoder + multi-head calibration outperforms or complements MOBIUS-1 Flash before spending any Colab CUs.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "S3 contract + shadow consumer is 100% pure-CPU [non-inference] (0 GPU, 0 CU); S1/S2 parity screen is bounded [inference] (0.00 CU Colab, experimental worktree, sealed v14.2.3 untouched).",
      "closure_basis": "Immediate P10 packet (2 tasks); strictly gates M1 Colab retraining & M2 vLLM retained pooling."
    },
    "M1": {
      "project_objective": "Avoid premature Colab CU spend on router/executor training until local offline OPE, branching capture, 5-arm ablation, and ARC parity screens prove head-room.",
      "implementation_ref": "epyc-root@7e43324f9 (colab-training-program.md); EIR@41cc7fed0 (DM-LoRA v6 NO-GO); intake-5052, 5056, 5058, 5063, 5067",
      "gap": "DM-LoRA v6 just scored NO-GO on MI210 (71.02% T4 / 6.67% TD-19); launching v7+ or ARC/InfraMind Colab training before fixing trajectory-aware OPE (P2), live branching evaluation (DM-REPLAY-GAP-BRANCHING-EVAL-1), and ARC native parity (P10) risks burning CUs on unvalidated labels.",
      "operational_change": "Hold all 3 Colab training items (ARC-LOCAL-MULTIHEAD-COLAB-1, COLAB-INFRAMIND-EXECUTOR-OFFLINE-1, COLAB-DMLORA-V7-BRANCHED-LINEAGE-1) as durable monitor prose at 0.00 CU.",
      "benefit_direction": "Preserves Colab CU budget until leak-free branched labels & positive local parity gates exist.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Unfreeze ONLY when (a) P2 + DM-REPLAY-GAP-BRANCHING-EVAL-1 certify branched lineage & OPE scope, (b) P10 native parity + shadow replay show ARC 4-leg heads clear >= +2 pp or >= 15% token-cost error reduction over MOBIUS-1 Flash, and (c) P4 confirms per-call adaptation beats HW-Router static-latency prior by >= +1 pp.",
      "closure_basis": "Closed as trigger-gated monitor M1 (0.00 CU)."
    },
    "M2": {
      "project_objective": "Track rayline-ai/vllm's 2-commit incremental retained causal pooling readout patch without prematurely porting custom pooling KV APIs into llama.cpp.",
      "implementation_ref": "epyc-root@7e43324f9 (kv-cache-program.md); intake-5069 (Apache-2.0)",
      "gap": "Existing llama.cpp generation KV prefix caching does not implement retained incremental causal pooling readouts, but local multi-turn encoder append latency is not yet established as a live bottleneck.",
      "operational_change": "Retain as durable monitor prose under kv-cache-program.md.",
      "benefit_direction": "Avoids intrusive encoder KV state plumbing until a real workload proves repeat encoder scoring dominates latency.",
      "owner": "handoffs/active/kv-cache-program.md",
      "execution_conditions": "Trigger: P10 shadow telemetry shows multi-turn encoder repeat scoring exceeds 15 ms p50 or 5% of request latency on local MI210/EPYC and names an exact compatible local encoder.",
      "closure_basis": "Closed as monitor M2."
    },
    "M3": {
      "project_objective": "Track Dyserve's per-request PuLP/CBC DAG ILP over (role, verifier) assignments without over-engineering for sequential chains.",
      "implementation_ref": "epyc-orchestrator@6bc3d848d; intake-5054",
      "gap": "Current production orchestrator traffic is predominantly sequential/branch-light; P3/P4 per-call utility + regime guards capture immediate gains at sub-millisecond overhead.",
      "operational_change": "Retain as durable monitor prose under routing-program.md.",
      "benefit_direction": "Prevents solver overhead on low-fanout requests.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "Trigger: multi-branch materialized workflows (>= 4 concurrent DAG nodes/request) exceed 10% of live traffic AND P3/P4 per-call utility leaves > 5% makespan gap vs oracle.",
      "closure_basis": "Closed as monitor M3."
    },
    "M4": {
      "project_objective": "Track Cognify's outer multi-layer budget escalation (1->2->3 layers, N_cogs^1.1) while P6 delivers the immediate single-layer sensitivity pruning and chunked successive halving.",
      "implementation_ref": "epyc-orchestrator@6bc3d848d (scripts/autopilot/); intake-5060, 5061",
      "gap": "AutoPilot currently runs flat species rounds (numeric_swarm, prompt_forge, structural_lab) rather than explicit nested 3-layer search loops.",
      "operational_change": "Retain as durable monitor prose under autopilot-program.md.",
      "benefit_direction": "Avoids premature meta-scheduler complexity until AutoPilot introduces nested multi-layer loops.",
      "owner": "handoffs/active/autopilot-program.md",
      "execution_conditions": "Trigger: AutoPilot adopts explicit nested structural -> numeric -> prompt joint rounds across >= 3 simultaneous species.",
      "closure_basis": "Closed as monitor M4."
    },
    "M5": {
      "project_objective": "Feed P1 Assay hardening into S0's open EVAL-FACTORIAL-INTERACTION-STUDY-1 and feed P2 Replay Gap schemas into S0's open DM-REPLAY-GAP-BRANCHING-EVAL-1 with ZERO duplicate checkboxes.",
      "implementation_ref": "epyc-root@7e43324f9 (routing-program.md:115, thesis-experiment-orchestrator-vs-strongest-model.md:140)",
      "gap": "Both downstream live evaluation boxes are already filed and owned by S0/S1/S3; duplicating them would clutter the backlog.",
      "operational_change": "Cross-link P1 & P2 receipts directly into S0's existing boxes when post-soak live windows open.",
      "benefit_direction": "Preserves single-owner accountability and zero backlog duplication.",
      "owner": "handoffs/active/thesis-experiment-orchestrator-vs-strongest-model.md",
      "execution_conditions": "Trigger: P1/P2 pure-CPU contracts land and S0 opens the post-soak v14.2.3 evaluation window.",
      "closure_basis": "Closed as coordination monitor M5 (zero duplicate boxes)."
    },
    "K1": {
      "project_objective": "Preserve explicit cross-checks without re-ingesting already-indexed papers or conflating homonymous Assay papers.",
      "implementation_ref": "epyc-root@7e43324f9 (research/intake_index/part-1501-2000.yaml, part-2001-2500.yaml)",
      "gap": "HW-Router (arXiv:2608.14575) is already intake-1797 and its missing static-latency-prior lesson is wired into P4; intake-2229 is skill-attribution ASSAY and strictly distinct from Dec 2026 inference-throughput Assay (intake-5055).",
      "operational_change": "Record cross-check pointers only; zero duplicate KB IDs created.",
      "benefit_direction": "Maintains strict KB deduplication and disambiguates Assay vs ASSAY.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "Knowledge-only cross-reference.",
      "closure_basis": "Closed as knowledge-only K1."
    },
    "K2": {
      "project_objective": "Record transparent provenance for resolving github.com/rayline-ai/ARC-1.0 (404) -> huggingface.co/rayline-ai/ARC-1.0 (intake-5058) and omitting unanchored binary PDF static.rayline.ai/rayline/reports/arc/latest (candidate intake-5064).",
      "implementation_ref": "manifest_resolved.json (21/21 verbatim-anchored entries)",
      "gap": "static.rayline.ai/rayline/reports/arc/latest served application/pdf without machine-anchored text extraction; all architectural, head, and serving specs were recovered verbatim from the 6 anchored Apache-2.0 repos/cards (5058, 5065-5069).",
      "operational_change": "Log provenance transparently without inserting unanchored entries into intake_index.",
      "benefit_direction": "Keeps 21/21 entries 100% verbatim-anchored (stage2-quality/v1 PASS, SC76 200/200 PASS).",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "Knowledge-only custody receipt.",
      "closure_basis": "Closed as knowledge-only K2."
    }
  },
  "opportunity_scan": [
    {
      "scan_id": "SC-01",
      "source_ref": "intake-5055",
      "implementation_ref": "epyc-root@7e43324f9 (scripts/champion/assay_promotion_gate.py, docs/policy/kernel-promotion-ladder.md); EIR@41cc7fed0",
      "mechanism": "Assay Deep Kernel Gate Hardening (Independent Token Audit, Dependency Revalidation, HIP Graph Replay & Integration-Tax Objective)",
      "consumer": "handoffs/active/kernel-champion-and-promotion.md",
      "application": "[non-inference] Extend `scripts/champion/assay_promotion_gate.py` & benchmark harness (`intake-5055`, building on closed `KRN-ASSAY-6STAGE-PROMOTION-LADDER-1`) with (a) runner-owned wall clocks, protected unseen-prompt throughput, and original-engine logit/KLD rescoring of actual timed tokens, plus (b) shape/cache/concurrency/dtype/graph dependency fingerprints triggering selective leave-one-out revalidation across stack shifts",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-ARCH-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@7e43324f9, epyc-orchestrator@6bc3d848d, epyc-inference-research@41cc7fed0) and mapped to handoffs/active/kernel-champion-and-promotion.md."
    },
    {
      "scan_id": "SC-02",
      "source_ref": "intake-5055",
      "implementation_ref": "epyc-root@7e43324f9 (scripts/champion/assay_promotion_gate.py, docs/policy/kernel-promotion-ladder.md); EIR@41cc7fed0",
      "mechanism": "Assay Deep Kernel Gate Hardening (Independent Token Audit, Dependency Revalidation, HIP Graph Replay & Integration-Tax Objective)",
      "consumer": "handoffs/active/autokernel-akx-program.md",
      "application": "[inference] Extend retained `G2/G3` & `gap_budget` harness (`intake-5055`) on an experimental branch with (a) cold/warm HIP graph replay over rewritten fixed buffers (aliasing/offset/non-contiguous tensor views, caller-input preservation, fresh-process `rocm-smi`/HIP driver VRAM delta) and (b) production-shape integration-tax weighting (null-site opportunity, baseline-wrapper tax, union-time intervals, dependency-keyed harness-to-engine transfer)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-ARCH-02"
      ],
      "basis": "Grounded against live origin/main (epyc-root@7e43324f9, epyc-orchestrator@6bc3d848d, epyc-inference-research@41cc7fed0) and mapped to handoffs/active/autokernel-akx-program.md."
    },
    {
      "scan_id": "SC-03",
      "source_ref": "intake-5056",
      "implementation_ref": "epyc-orchestrator@6bc3d848d (src/routing/propensity_ope.py, scripts/routing/eval_routing_ope.py, src/autopilot_core/selective_replay.py); epyc-root@7e43324f9 (DM-REPLAY-GAP-BRANCHING-EVAL-1)",
      "mechanism": "Replay Gap Trajectory-Aware OPE Support, Branched Lineage Capture Schema & Selective Replay Validity Fingerprints",
      "consumer": "handoffs/active/routing-program.md",
      "application": "[non-inference] Harden `src/routing/propensity_ope.py` & `scripts/routing/eval_routing_ope.py` (`intake-5056`, `5057`, `5063`, building on closed `RTG-PROPENSITY-IPS-OPE-1` and feeding open `DM-REPLAY-GAP-BRANCHING-EVAL-1`) with explicit target-action trajectory support coverage vs binary route overlap, fail-closed `unevaluable` refusal on deterministic out-of-band disagreements, `episode_id`-grouped block bootstrap CIs, MIT `replay-gap` action-distance/first-divergence/stitch metrics validated on pinned CC-BY-4.0 `ashritha0907/replay-gap-trajectories@3f3e9f54` (data-only fixture), and frozen container/tool-state + message-prefix-hash + rollout-cost branch-capture schema",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-ARCH-03"
      ],
      "basis": "Grounded against live origin/main (epyc-root@7e43324f9, epyc-orchestrator@6bc3d848d, epyc-inference-research@41cc7fed0) and mapped to handoffs/active/routing-program.md."
    },
    {
      "scan_id": "SC-04",
      "source_ref": "intake-5056",
      "implementation_ref": "epyc-orchestrator@6bc3d848d (src/routing/propensity_ope.py, scripts/routing/eval_routing_ope.py, src/autopilot_core/selective_replay.py); epyc-root@7e43324f9 (DM-REPLAY-GAP-BRANCHING-EVAL-1)",
      "mechanism": "Replay Gap Trajectory-Aware OPE Support, Branched Lineage Capture Schema & Selective Replay Validity Fingerprints",
      "consumer": "handoffs/active/autopilot-program.md",
      "application": "[non-inference] Harden `src/autopilot_core/selective_replay.py` (`plan_selective_replay` & `merge_selective_replay_results`, `intake-5056`, `5057`) to record and check descendant/tool-role trace sets, fork-state hashes, and message-prefix hashes alongside top-level `route` so multi-step REPL/tool mutations cannot silently reuse diverged trajectories",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-ARCH-04"
      ],
      "basis": "Grounded against live origin/main (epyc-root@7e43324f9, epyc-orchestrator@6bc3d848d, epyc-inference-research@41cc7fed0) and mapped to handoffs/active/autopilot-program.md."
    },
    {
      "scan_id": "SC-05",
      "source_ref": "intake-5052",
      "implementation_ref": "epyc-orchestrator@6bc3d848d (src/routing/decoupled_utility.py, src/backends/context_limits.py:611 parse_kv_cell_metrics, src/llm_primitives/primitives.py:482 get_request_deadline_s)",
      "mechanism": "InfraMind + Dyserve Live KV-Cell Telemetry, Deadline Budget Pressure, Dual-Ascent Lambda & Regime-Switch Guards",
      "consumer": "handoffs/active/routing-program.md",
      "application": "[non-inference] Upgrade `src/routing/decoupled_utility.py` (`intake-5052`, `5054`, building on closed `RTG-DECOUPLED-UTILITY-SCORER-1`, default-off behind `ORCHESTRATOR_FEATURE_DECOUPLED_COST_UTILITY=0`) with (1) `parse_kv_cell_metrics` (`kv_cells_used/size`) occupancy input to `_tier_utils`/`LoadRegimeClassifier`, (2) `get_request_deadline_s()` critical-path remaining-budget pressure `b_k = log(max(beta - d_k, 1))/log(beta_max)` in `compute_expected_utility`, (3) optional clipped dual-ascent `lambda <- clip(lambda + eta*(C_bar - 1), 0, lambda_max)` controller on realized WAL cost, and (4) Dyserve minimum dwell-time, quality-drop tolerance, dominant-model annotation, and undispatched-only regime switch guards",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-ARCH-05"
      ],
      "basis": "Grounded against live origin/main (epyc-root@7e43324f9, epyc-orchestrator@6bc3d848d, epyc-inference-research@41cc7fed0) and mapped to handoffs/active/routing-program.md."
    },
    {
      "scan_id": "SC-06",
      "source_ref": "intake-5071",
      "implementation_ref": "epyc-orchestrator@6bc3d848d (src/routing/decoupled_utility.py, src/routing/cache_affinity.py); KB intake-1797 (HW-Router)",
      "mechanism": "Aragog + HW-Router 5-Arm Load-Aware Evaluation Ladder, Hard Accuracy-Equivalence Rule & Role Upgrade Monotonicity Audit",
      "consumer": "handoffs/active/routing-program.md",
      "application": "[non-inference] Implement default-off Aragog (`intake-5071`) two-step accuracy-equivalence-set then `TD-33` `/slots` lowest-latency routing in `src/routing/decoupled_utility.py`, build the mandatory 5-arm WAL replay comparator (`HW-Router` `intake-1797` static-latency prior, JSQ, per-workflow fixed, per-input FLOPs, arrival-time `Per-input+`, per-call `Per-input++`) across >=2 synthetic load levels, and run the multi-call role-ladder upgrade monotonicity audit over frozen WAL traces",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-ARCH-06"
      ],
      "basis": "Grounded against live origin/main (epyc-root@7e43324f9, epyc-orchestrator@6bc3d848d, epyc-inference-research@41cc7fed0) and mapped to handoffs/active/routing-program.md."
    },
    {
      "scan_id": "SC-07",
      "source_ref": "intake-5059",
      "implementation_ref": "epyc-orchestrator@6bc3d848d (src/routing/decoupled_utility.py, src/routing/propensity_ope.py, src/verification/deterministic_cascade.py); intake-5059/5062 (Apache-2.0)",
      "mechanism": "Cascade Routing Theorem-1 Gamma-Mixing Tie Adapter & Theorem-2/3 Lambda-Aware Expected-Max Stopping",
      "consumer": "handoffs/active/routing-program.md",
      "application": "[non-inference] Add default-off Cascade Routing (`intake-5059`, `5062`, Apache-2.0) adapters to `src/routing/`: (a) Theorem-1 `gamma`-mixing between cheapest/most-expensive tie sets in `rank_roles_by_utility` (`lambda in R+`, `gamma in [0,1]`, unified polarity fixing `Router` vs `CascadeRouter` sign convention) with binary-searched `lambda` hitting mean latency budgets within <=2% while logging exact marginal propensities to `PropensityLogger`, and (b) Theorem-2/3 `lambda`-aware expected-max supermodel stopping replay on `post_specialist` and `fast_worker_gate` combining ex-ante `MOBIUS`/`DM-LoRA` probabilities + post-hoc `DeterministicVerifierCascade` verdicts with split estimator/`lambda` calibration and variance-units fixture",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-ARCH-07"
      ],
      "basis": "Grounded against live origin/main (epyc-root@7e43324f9, epyc-orchestrator@6bc3d848d, epyc-inference-research@41cc7fed0) and mapped to handoffs/active/routing-program.md."
    },
    {
      "scan_id": "SC-08",
      "source_ref": "intake-5053",
      "implementation_ref": "epyc-orchestrator@6bc3d848d (scripts/autopilot/species/{numeric_swarm.py,prompt_forge.py,gepa_optimizer.py}, src/routing/decoupled_utility.py:130 HardwareCostModel)",
      "mechanism": "BOute + Cognify AutoPilot Search Efficiency (Load-Fraction CDF, Step-Importance Pruning, Chunked Halving) & Measured P95 Concurrency DB",
      "consumer": "handoffs/active/autopilot-program.md",
      "application": "[non-inference] Add three default-off search-efficiency primitives (`intake-5053` BOute, `intake-5060`/`5061` Cognify Apache-2.0) to AutoPilot (`scripts/autopilot/species/{numeric_swarm.py,prompt_forge.py,gepa_optimizer.py}`): (1) per-role load-fraction CDF threshold reparameterization + `log(latency)`/`logit(quality)` outcome transforms, (2) Cognify `AdaSeek` single-role sensitivity pre-screen (freeze other roles at incumbent/cheapest, sweep `ParamSpec` extremes on T0, prune bottom sensitivity spread before Optuna/NSGA-II), and (3) in-chunk successive halving (`eta in {2,3}`) + convergence early-stop inside `prompt_forge`/GEPA candidate batches",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-ARCH-08"
      ],
      "basis": "Grounded against live origin/main (epyc-root@7e43324f9, epyc-orchestrator@6bc3d848d, epyc-inference-research@41cc7fed0) and mapped to handoffs/active/autopilot-program.md."
    },
    {
      "scan_id": "SC-09",
      "source_ref": "intake-5053",
      "implementation_ref": "epyc-orchestrator@6bc3d848d (scripts/autopilot/species/{numeric_swarm.py,prompt_forge.py,gepa_optimizer.py}, src/routing/decoupled_utility.py:130 HardwareCostModel)",
      "mechanism": "BOute + Cognify AutoPilot Search Efficiency (Load-Fraction CDF, Step-Importance Pruning, Chunked Halving) & Measured P95 Concurrency DB",
      "consumer": "handoffs/active/routing-program.md",
      "application": "[inference] Measure and serialize a BOute-style (`intake-5053`) offline P95 latency lookup DB per `role x tier (gpu0/gpu1/cpu) x concurrency {1..8}` from bounded `v14.2.3` live-lineup sweeps (with static-prior fallback on missing cells), and wire optional table interpolation into `HardwareCostModel.expected_latency_ms` (`src/routing/decoupled_utility.py`) replacing linear `busy >= total` queueing",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-ARCH-09"
      ],
      "basis": "Grounded against live origin/main (epyc-root@7e43324f9, epyc-orchestrator@6bc3d848d, epyc-inference-research@41cc7fed0) and mapped to handoffs/active/routing-program.md."
    },
    {
      "scan_id": "SC-10",
      "source_ref": "intake-5072",
      "implementation_ref": "epyc-orchestrator@6bc3d848d (src/scheduling/session_admission_gate.py, src/routing/gpu_concurrency_admission.py)",
      "mechanism": "Kairos App-Level Remaining-Latency Priority Policies & 0.5 s Time-Slot KV-Growth Admission Replay",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "[non-inference] Extend `SessionAdmissionGate` (`src/scheduling/session_admission_gate.py`) and `GpuConcurrencyAdmissionController` (`src/routing/gpu_concurrency_admission.py`) with default-off Kairos (`intake-5072`) primitives: (a) app-level remaining-latency priority policies (`Wasserstein + 1D MDS` with zero anchor and mean-remaining `SRPT`) benchmarked on frozen WAL burst traces against `none`/`rampmeter`/`salt`/`tandem`, and (b) optional `0.5 s` time-slot KV-growth projection (`prompt + decode_tps * t` until modal latency) for admission",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-ARCH-10"
      ],
      "basis": "Grounded against live origin/main (epyc-root@7e43324f9, epyc-orchestrator@6bc3d848d, epyc-inference-research@41cc7fed0) and mapped to handoffs/active/kv-cache-program.md."
    },
    {
      "scan_id": "SC-11",
      "source_ref": "intake-5070",
      "implementation_ref": "epyc-orchestrator@6bc3d848d (src/verification/deterministic_cascade.py, LangGraph checkpointing); intake-5070/5054",
      "mechanism": "Sherlock Counterfactual Node Vulnerability Profile (vs Algorithm-1 Baseline) & Speculative Verifier Run-Ahead Replay",
      "consumer": "handoffs/active/routing-program.md",
      "application": "[non-inference] Build an offline WAL replay & shadow simulator (`intake-5070` Sherlock, `intake-5054` Dyserve) implementing (a) `T=0` counterfactual fault-injection node vulnerability profiling (`52.69%` output / `28.63%` prompt / `18.68%` context drop -> `Psi(role, skill, fanin)`) benchmarked strictly against zero-training Algorithm-1 topology priority (`terminal > initial > fan-in`; ship Algorithm 1 unless learned profile gains >= +2 pp pass rate at fixed verifier budget `k`), and (b) Eq.-8 speculative verifier run-ahead shadow estimator (bounded by execution latency < verifier latency and waste `(1-m_i)*sum(C_exec+C_vrf) <= B` with LangGraph rollback for code/math; stop if neural verifier wall time < 10% of request latency or `m_i < 0.5`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-ARCH-11"
      ],
      "basis": "Grounded against live origin/main (epyc-root@7e43324f9, epyc-orchestrator@6bc3d848d, epyc-inference-research@41cc7fed0) and mapped to handoffs/active/routing-program.md."
    },
    {
      "scan_id": "SC-12",
      "source_ref": "intake-5073",
      "implementation_ref": "epyc-orchestrator@6bc3d848d (src/routing/decoupled_utility.py, src/routing/effort_controller.py)",
      "mechanism": "R2-Router Quantized Length-Compliance Empirical Gate & 6-Anchor PCHIP Joint (Role, Output-Budget) Utility Prototype",
      "consumer": "handoffs/active/routing-program.md",
      "application": "[inference] Run a bounded 200-prompt WAL length-compliance (`actual <= 1.1x budget`) and judge-scored quality probe (`intake-5073` R2-Router) across live `v14.2.3` quantized roles at output budgets `{50, 100, 200, 500, 1000}` and certified effort levels; ONLY if >= 2 roles achieve >= 75% compliance, implement default-off 6-anchor sparse PCHIP joint `(role, budget)` utility ranking inside `src/routing/decoupled_utility.py`",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-ARCH-12"
      ],
      "basis": "Grounded against live origin/main (epyc-root@7e43324f9, epyc-orchestrator@6bc3d848d, epyc-inference-research@41cc7fed0) and mapped to handoffs/active/routing-program.md."
    },
    {
      "scan_id": "SC-13",
      "source_ref": "intake-5058",
      "implementation_ref": "epyc-orchestrator@6bc3d848d (src/routing/decoupled_utility.py, src/routing/cache_affinity.py); EIR@41cc7fed0; intake-5058, 5065-5069 (Apache-2.0)",
      "mechanism": "Rayline ARC-1.0 4-Leg Usage Contract, Production Utility Shadow Consumer & Native GGUF/Float64 Parity Screen",
      "consumer": "handoffs/active/routing-program.md",
      "application": "[non-inference] Wire a default-off production shadow consumer of `rank_roles_by_utility` at predispatch/transition ingress implementing Apache-2.0 Rayline ARC (`intake-5058`, `5065`, `5067`, `5068`) contracts: (a) 4-leg usage decomposition (`input`, `cache_read`, `cache_write`, `output` tokens), explicit `requested`/`selected`/`executing` model+effort identity, and one policy receipt across lookup and generation separating metadata signals from routing controls, (b) inverse-permutation offset/refusal/binary-shape normalization + retained-encoder-session state machine (reconstructible history, idempotent retry, rebuild-on-divergence, TTL/LRU limits), and (c) paired offline replay comparing `ARC-1.0` vs `MOBIUS-1 Flash` under identical monetary, static-prior, and live-prefix/load cost views with price-only invariance check",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-ARCH-13"
      ],
      "basis": "Grounded against live origin/main (epyc-root@7e43324f9, epyc-orchestrator@6bc3d848d, epyc-inference-research@41cc7fed0) and mapped to handoffs/active/routing-program.md."
    },
    {
      "scan_id": "SC-14",
      "source_ref": "intake-5066",
      "implementation_ref": "epyc-orchestrator@6bc3d848d (src/routing/decoupled_utility.py, src/routing/cache_affinity.py); EIR@41cc7fed0; intake-5058, 5065-5069 (Apache-2.0)",
      "mechanism": "Rayline ARC-1.0 4-Leg Usage Contract, Production Utility Shadow Consumer & Native GGUF/Float64 Parity Screen",
      "consumer": "handoffs/active/model-evaluation-queue.md",
      "application": "[inference] Run a bounded native parity screen on pinned Apache-2.0 `rayline-ai/ARC-1.0` (`intake-5058`, `5066`, `5067`: 12-layer `Qwen3.5-0.8B` encoder + separate 24-layer `question_head`): verify native `llama.cpp` `b11669` GGUF embeddings encoder (`8192` chunk budget, output-flag patch, final norm, GDN state reset) on experimental MI210 `gfx90a` HIP & EPYC AVX-512 vs PyTorch reference, and verify Stage-1 `float64` calibrated ensemble vs Stage-2 `float32` quality/4-leg-usage heads separately from `question_head`/PII/domain scope",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-ARCH-14"
      ],
      "basis": "Grounded against live origin/main (epyc-root@7e43324f9, epyc-orchestrator@6bc3d848d, epyc-inference-research@41cc7fed0) and mapped to handoffs/active/model-evaluation-queue.md."
    },
    {
      "scan_id": "SC-15",
      "source_ref": "intake-5058",
      "implementation_ref": "epyc-root@7e43324f9 (colab-training-program.md); EIR@41cc7fed0 (DM-LoRA v6 NO-GO); intake-5052, 5056, 5058, 5063, 5067",
      "mechanism": "Monitor trigger-gated Colab S4 training at 0.00 CU: ARC local multi-head calibration (5058/5067), InfraMind ~471K joint ",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "M1",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-ARCH-15"
      ],
      "basis": "Held strictly at 0.00 CU in M1 until P2 + DM-REPLAY-GAP-BRANCHING-EVAL-1, P4 5-arm ablation, and P10 native parity/shadow replay clear their empirical gates (avoiding repeat of DM-LoRA v6 NO-GO)."
    },
    {
      "scan_id": "SC-16",
      "source_ref": "intake-5069",
      "implementation_ref": "epyc-root@7e43324f9 (kv-cache-program.md); intake-5069 (Apache-2.0)",
      "mechanism": "Monitor rayline-ai/vllm incremental retained causal pooling patch (dca0ed16e5, 5069) with explicit per-input gather and ",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "M2",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-ARCH-16"
      ],
      "basis": "Monitored in M2 until P10 shadow telemetry proves multi-turn encoder repeat scoring latency exceeds 15 ms p50 or 5% of request latency on local MI210/EPYC."
    },
    {
      "scan_id": "SC-17",
      "source_ref": "intake-5054",
      "implementation_ref": "epyc-orchestrator@6bc3d848d; intake-5054",
      "mechanism": "Monitor Dyserve per-request materialized DAG ILP solver (PuLP/CBC) over (role, verifier) assignments with precedence and",
      "consumer": "handoffs/active/routing-program.md",
      "application": "M3",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-ARCH-17"
      ],
      "basis": "Monitored in M3 until multi-branch materialized workflows (>=4 concurrent nodes) exceed 10% of live traffic and P3/P4 per-call utility leaves >5% makespan gap."
    },
    {
      "scan_id": "SC-18",
      "source_ref": "intake-5060",
      "implementation_ref": "epyc-orchestrator@6bc3d848d (scripts/autopilot/); intake-5060, 5061",
      "mechanism": "Monitor Cognify nested multi-layer AdaSeek round-budget scaling (N_cogs^1.1 across 1->2->3 layers, 5060/5061).",
      "consumer": "handoffs/active/autopilot-program.md",
      "application": "M4",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-ARCH-18"
      ],
      "basis": "Monitored in M4 until AutoPilot transitions from flat species sweeps to explicit nested structural -> numeric -> prompt joint rounds."
    },
    {
      "scan_id": "SC-19",
      "source_ref": "intake-5055",
      "implementation_ref": "epyc-root@7e43324f9 (routing-program.md:115, thesis-experiment-orchestrator-vs-strongest-model.md:140)",
      "mechanism": "Coordinate P1 Assay hardening and P2 Replay Gap schemas directly into S0's existing open boxes EVAL-FACTORIAL-INTERACTIO",
      "consumer": "handoffs/active/thesis-experiment-orchestrator-vs-strongest-model.md",
      "application": "M5",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-ARCH-19"
      ],
      "basis": "Monitored in M5 preserving single-owner accountability on S0's already-filed post-soak evaluation boxes."
    },
    {
      "scan_id": "SC-20",
      "source_ref": "intake-5052",
      "implementation_ref": "epyc-root@7e43324f9 (research/intake_index/part-1501-2000.yaml, part-2001-2500.yaml)",
      "mechanism": "Record cross-checks on existing KB entries HW-Router (intake-1797, not re-ingested; static-latency prior wired into P4) ",
      "consumer": "handoffs/active/routing-program.md",
      "application": "K1",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-ARCH-20"
      ],
      "basis": "Knowledge-only deduplication & disambiguation ledger K1."
    },
    {
      "scan_id": "SC-21",
      "source_ref": "intake-5058",
      "implementation_ref": "manifest_resolved.json (21/21 verbatim-anchored entries)",
      "mechanism": "Record HTTP 404 resolution of github.com/rayline-ai/ARC-1.0 -> huggingface.co/rayline-ai/ARC-1.0 (intake-5058) and omiss",
      "consumer": "handoffs/active/routing-program.md",
      "application": "K2",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-ARCH-21"
      ],
      "basis": "Knowledge-only provenance & anchor-custody receipt K2."
    },
    {
      "scan_id": "SC-22",
      "source_ref": "intake-5053",
      "implementation_ref": "epyc-root@7e43324f9 & epyc-orchestrator@6bc3d848d",
      "mechanism": "Decline BOute cloud GPU rental-market knapsack allocator and libP2P decentralized routing coordinator (intake-5053).",
      "consumer": "handoffs/active/routing-program.md",
      "application": "decline: inapplicable to fixed local 2xmi210 plus epyc 9655 single-box topology with zero elastic cloud gpu rental market or wan p2p fleet",
      "disposition": "declined",
      "ledger_ids": [
        "RI-ARCH-22"
      ],
      "basis": "Explicit topology-mismatch decline D1; all transferable BOute primitives (CDF encoding, log/logit transforms, P95 latency DB) extracted into P6."
    },
    {
      "scan_id": "SC-23",
      "source_ref": "intake-5060",
      "implementation_ref": "epyc-root@7e43324f9 & epyc-orchestrator@6bc3d848d",
      "mechanism": "Decline Cognify autonomous LLM code-rewrite cog for mutating orchestrator source code (intake-5060, 5061).",
      "consumer": "handoffs/active/routing-program.md",
      "application": "decline: redundant with and less safe than guarded prompt_forge and structural_lab surfaces enforced by deterministic mutation_apply_gate",
      "disposition": "declined",
      "ledger_ids": [
        "RI-ARCH-23"
      ],
      "basis": "Explicit safety-and-redundancy decline D2; transferable Cognify step-importance pruning and chunked successive halving extracted into P6."
    }
  ],
  "actionable_additions": [
    {
      "ledger_id": "RI-ARCH-01",
      "source": "intake-5055",
      "action": "[non-inference] Extend `scripts/champion/assay_promotion_gate.py` & benchmark harness (`intake-5055`, building on closed `KRN-ASSAY-6STAGE-PROMOTION-LADDER-1`) with (a) runner-owned wall clocks, protected unseen-prompt throughput, and original-engine logit/KLD rescoring of actual timed tokens, plus (b) shape/cache/concurrency/dtype/graph dependency fingerprints triggering selective leave-one-out revalidation across stack shifts",
      "terminal_mapping": "P1 / AKX-ASSAY-INDEPENDENT-AUDIT-AND-REVALIDATE-1"
    },
    {
      "ledger_id": "RI-ARCH-02",
      "source": "intake-5055",
      "action": "[inference] Extend retained `G2/G3` & `gap_budget` harness (`intake-5055`) on an experimental branch with (a) cold/warm HIP graph replay over rewritten fixed buffers (aliasing/offset/non-contiguous tensor views, caller-input preservation, fresh-process `rocm-smi`/HIP driver VRAM delta) and (b) production-shape integration-tax weighting (null-site opportunity, baseline-wrapper tax, union-time intervals, dependency-keyed harness-to-engine transfer)",
      "terminal_mapping": "P1 / AKX-ASSAY-HIP-REPLAY-AND-TAX-OBJECTIVE-1"
    },
    {
      "ledger_id": "RI-ARCH-03",
      "source": "intake-5056",
      "action": "[non-inference] Harden `src/routing/propensity_ope.py` & `scripts/routing/eval_routing_ope.py` (`intake-5056`, `5057`, `5063`, building on closed `RTG-PROPENSITY-IPS-OPE-1` and feeding open `DM-REPLAY-GAP-BRANCHING-EVAL-1`) with explicit target-action trajectory support coverage vs binary route overlap, fail-closed `unevaluable` refusal on deterministic out-of-band disagreements, `episode_id`-grouped block bootstrap CIs, MIT `replay-gap` action-distance/first-divergence/stitch metrics validated on pinned CC-BY-4.0 `ashritha0907/replay-gap-trajectories@3f3e9f54` (data-only fixture), and frozen container/tool-state + message-prefix-hash + rollout-cost branch-capture schema",
      "terminal_mapping": "P2 / RTG-TRAJECTORY-OPE-AND-BRANCH-SCHEMA-1"
    },
    {
      "ledger_id": "RI-ARCH-04",
      "source": "intake-5056",
      "action": "[non-inference] Harden `src/autopilot_core/selective_replay.py` (`plan_selective_replay` & `merge_selective_replay_results`, `intake-5056`, `5057`) to record and check descendant/tool-role trace sets, fork-state hashes, and message-prefix hashes alongside top-level `route` so multi-step REPL/tool mutations cannot silently reuse diverged trajectories",
      "terminal_mapping": "P2 / EV-TRAJECTORY-REPLAY-VALIDITY-1"
    },
    {
      "ledger_id": "RI-ARCH-05",
      "source": "intake-5052",
      "action": "[non-inference] Upgrade `src/routing/decoupled_utility.py` (`intake-5052`, `5054`, building on closed `RTG-DECOUPLED-UTILITY-SCORER-1`, default-off behind `ORCHESTRATOR_FEATURE_DECOUPLED_COST_UTILITY=0`) with (1) `parse_kv_cell_metrics` (`kv_cells_used/size`) occupancy input to `_tier_utils`/`LoadRegimeClassifier`, (2) `get_request_deadline_s()` critical-path remaining-budget pressure `b_k = log(max(beta - d_k, 1))/log(beta_max)` in `compute_expected_utility`, (3) optional clipped dual-ascent `lambda <- clip(lambda + eta*(C_bar - 1), 0, lambda_max)` controller on realized WAL cost, and (4) Dyserve minimum dwell-time, quality-drop tolerance, dominant-model annotation, and undispatched-only regime switch guards",
      "terminal_mapping": "P3 / RTG-INFRAMIND-DYSERVE-REGIME-GUARDS-1"
    },
    {
      "ledger_id": "RI-ARCH-06",
      "source": "intake-5071",
      "action": "[non-inference] Implement default-off Aragog (`intake-5071`) two-step accuracy-equivalence-set then `TD-33` `/slots` lowest-latency routing in `src/routing/decoupled_utility.py`, build the mandatory 5-arm WAL replay comparator (`HW-Router` `intake-1797` static-latency prior, JSQ, per-workflow fixed, per-input FLOPs, arrival-time `Per-input+`, per-call `Per-input++`) across >=2 synthetic load levels, and run the multi-call role-ladder upgrade monotonicity audit over frozen WAL traces",
      "terminal_mapping": "P4 / RTG-ARAGOG-ABLATION-AND-ACCURACY-SET-1"
    },
    {
      "ledger_id": "RI-ARCH-07",
      "source": "intake-5059",
      "action": "[non-inference] Add default-off Cascade Routing (`intake-5059`, `5062`, Apache-2.0) adapters to `src/routing/`: (a) Theorem-1 `gamma`-mixing between cheapest/most-expensive tie sets in `rank_roles_by_utility` (`lambda in R+`, `gamma in [0,1]`, unified polarity fixing `Router` vs `CascadeRouter` sign convention) with binary-searched `lambda` hitting mean latency budgets within <=2% while logging exact marginal propensities to `PropensityLogger`, and (b) Theorem-2/3 `lambda`-aware expected-max supermodel stopping replay on `post_specialist` and `fast_worker_gate` combining ex-ante `MOBIUS`/`DM-LoRA` probabilities + post-hoc `DeterministicVerifierCascade` verdicts with split estimator/`lambda` calibration and variance-units fixture",
      "terminal_mapping": "P5 / RTG-CASCADE-GAMMA-MIX-AND-LAMBDA-STOP-1"
    },
    {
      "ledger_id": "RI-ARCH-08",
      "source": "intake-5053",
      "action": "[non-inference] Add three default-off search-efficiency primitives (`intake-5053` BOute, `intake-5060`/`5061` Cognify Apache-2.0) to AutoPilot (`scripts/autopilot/species/{numeric_swarm.py,prompt_forge.py,gepa_optimizer.py}`): (1) per-role load-fraction CDF threshold reparameterization + `log(latency)`/`logit(quality)` outcome transforms, (2) Cognify `AdaSeek` single-role sensitivity pre-screen (freeze other roles at incumbent/cheapest, sweep `ParamSpec` extremes on T0, prune bottom sensitivity spread before Optuna/NSGA-II), and (3) in-chunk successive halving (`eta in {2,3}`) + convergence early-stop inside `prompt_forge`/GEPA candidate batches",
      "terminal_mapping": "P6 / AP-BOUTE-COGNIFY-SEARCH-EFFICIENCY-1"
    },
    {
      "ledger_id": "RI-ARCH-09",
      "source": "intake-5053",
      "action": "[inference] Measure and serialize a BOute-style (`intake-5053`) offline P95 latency lookup DB per `role x tier (gpu0/gpu1/cpu) x concurrency {1..8}` from bounded `v14.2.3` live-lineup sweeps (with static-prior fallback on missing cells), and wire optional table interpolation into `HardwareCostModel.expected_latency_ms` (`src/routing/decoupled_utility.py`) replacing linear `busy >= total` queueing",
      "terminal_mapping": "P6 / INF-ROLE-TIER-LATENCY-DB-1"
    },
    {
      "ledger_id": "RI-ARCH-10",
      "source": "intake-5072",
      "action": "[non-inference] Extend `SessionAdmissionGate` (`src/scheduling/session_admission_gate.py`) and `GpuConcurrencyAdmissionController` (`src/routing/gpu_concurrency_admission.py`) with default-off Kairos (`intake-5072`) primitives: (a) app-level remaining-latency priority policies (`Wasserstein + 1D MDS` with zero anchor and mean-remaining `SRPT`) benchmarked on frozen WAL burst traces against `none`/`rampmeter`/`salt`/`tandem`, and (b) optional `0.5 s` time-slot KV-growth projection (`prompt + decode_tps * t` until modal latency) for admission",
      "terminal_mapping": "P7 / RTG-KAIROS-PRIORITY-AND-TIMESLOT-KV-1"
    },
    {
      "ledger_id": "RI-ARCH-11",
      "source": "intake-5070",
      "action": "[non-inference] Build an offline WAL replay & shadow simulator (`intake-5070` Sherlock, `intake-5054` Dyserve) implementing (a) `T=0` counterfactual fault-injection node vulnerability profiling (`52.69%` output / `28.63%` prompt / `18.68%` context drop -> `Psi(role, skill, fanin)`) benchmarked strictly against zero-training Algorithm-1 topology priority (`terminal > initial > fan-in`; ship Algorithm 1 unless learned profile gains >= +2 pp pass rate at fixed verifier budget `k`), and (b) Eq.-8 speculative verifier run-ahead shadow estimator (bounded by execution latency < verifier latency and waste `(1-m_i)*sum(C_exec+C_vrf) <= B` with LangGraph rollback for code/math; stop if neural verifier wall time < 10% of request latency or `m_i < 0.5`)",
      "terminal_mapping": "P8 / RTG-SHERLOCK-VULNERABILITY-AND-SPEC-VERIFY-1"
    },
    {
      "ledger_id": "RI-ARCH-12",
      "source": "intake-5073",
      "action": "[inference] Run a bounded 200-prompt WAL length-compliance (`actual <= 1.1x budget`) and judge-scored quality probe (`intake-5073` R2-Router) across live `v14.2.3` quantized roles at output budgets `{50, 100, 200, 500, 1000}` and certified effort levels; ONLY if >= 2 roles achieve >= 75% compliance, implement default-off 6-anchor sparse PCHIP joint `(role, budget)` utility ranking inside `src/routing/decoupled_utility.py`",
      "terminal_mapping": "P9 / RTG-R2ROUTER-LENGTH-COMPLIANCE-AND-PCHIP-1"
    },
    {
      "ledger_id": "RI-ARCH-13",
      "source": "intake-5058",
      "action": "[non-inference] Wire a default-off production shadow consumer of `rank_roles_by_utility` at predispatch/transition ingress implementing Apache-2.0 Rayline ARC (`intake-5058`, `5065`, `5067`, `5068`) contracts: (a) 4-leg usage decomposition (`input`, `cache_read`, `cache_write`, `output` tokens), explicit `requested`/`selected`/`executing` model+effort identity, and one policy receipt across lookup and generation separating metadata signals from routing controls, (b) inverse-permutation offset/refusal/binary-shape normalization + retained-encoder-session state machine (reconstructible history, idempotent retry, rebuild-on-divergence, TTL/LRU limits), and (c) paired offline replay comparing `ARC-1.0` vs `MOBIUS-1 Flash` under identical monetary, static-prior, and live-prefix/load cost views with price-only invariance check",
      "terminal_mapping": "P10 / ARC-4LEG-CONTRACT-AND-SHADOW-CONSUMER-1"
    },
    {
      "ledger_id": "RI-ARCH-14",
      "source": "intake-5066",
      "action": "[inference] Run a bounded native parity screen on pinned Apache-2.0 `rayline-ai/ARC-1.0` (`intake-5058`, `5066`, `5067`: 12-layer `Qwen3.5-0.8B` encoder + separate 24-layer `question_head`): verify native `llama.cpp` `b11669` GGUF embeddings encoder (`8192` chunk budget, output-flag patch, final norm, GDN state reset) on experimental MI210 `gfx90a` HIP & EPYC AVX-512 vs PyTorch reference, and verify Stage-1 `float64` calibrated ensemble vs Stage-2 `float32` quality/4-leg-usage heads separately from `question_head`/PII/domain scope",
      "terminal_mapping": "P10 / ARC-NATIVE-GGUF-FLOAT64-PARITY-1"
    },
    {
      "ledger_id": "RI-ARCH-15",
      "source": "intake-5058",
      "action": "Monitor trigger-gated Colab S4 training at 0.00 CU: ARC local multi-head calibration (5058/5067), InfraMind ~471K joint (model, effort) offline executor (5052), and DM-LoRA v7+ branched counterfactual lineage refresh (5056/5063).",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "RI-ARCH-16",
      "source": "intake-5069",
      "action": "Monitor rayline-ai/vllm incremental retained causal pooling patch (dca0ed16e5, 5069) with explicit per-input gather and reconstruction fallback.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "RI-ARCH-17",
      "source": "intake-5054",
      "action": "Monitor Dyserve per-request materialized DAG ILP solver (PuLP/CBC) over (role, verifier) assignments with precedence and makespan constraints.",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "RI-ARCH-18",
      "source": "intake-5060",
      "action": "Monitor Cognify nested multi-layer AdaSeek round-budget scaling (N_cogs^1.1 across 1->2->3 layers, 5060/5061).",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "RI-ARCH-19",
      "source": "intake-5055",
      "action": "Coordinate P1 Assay hardening and P2 Replay Gap schemas directly into S0's existing open boxes EVAL-FACTORIAL-INTERACTION-STUDY-1 and DM-REPLAY-GAP-BRANCHING-EVAL-1 without filing duplicate checkboxes.",
      "terminal_mapping": "M5"
    },
    {
      "ledger_id": "RI-ARCH-20",
      "source": "intake-5052",
      "action": "Record cross-checks on existing KB entries HW-Router (intake-1797, not re-ingested; static-latency prior wired into P4) and skill-attribution ASSAY (intake-2229, strictly distinct from Dec 2026 inference Assay intake-5055).",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "RI-ARCH-21",
      "source": "intake-5058",
      "action": "Record HTTP 404 resolution of github.com/rayline-ai/ARC-1.0 -> huggingface.co/rayline-ai/ARC-1.0 (intake-5058) and omission of unanchored binary PDF ARC-Technical-Report.pdf (candidate intake-5064) whose specs are covered verbatim by anchored 5058 & 5065-5069.",
      "terminal_mapping": "K2"
    },
    {
      "ledger_id": "RI-ARCH-22",
      "source": "intake-5053",
      "action": "Decline BOute cloud GPU rental-market knapsack allocator and libP2P decentralized routing coordinator (intake-5053).",
      "terminal_mapping": "decline: inapplicable to fixed local 2xmi210 plus epyc 9655 single-box topology with zero elastic cloud gpu rental market or wan p2p fleet"
    },
    {
      "ledger_id": "RI-ARCH-23",
      "source": "intake-5060",
      "action": "Decline Cognify autonomous LLM code-rewrite cog for mutating orchestrator source code (intake-5060, 5061).",
      "terminal_mapping": "decline: redundant with and less safe than guarded prompt_forge and structural_lab surfaces enforced by deterministic mutation_apply_gate"
    }
  ],
  "steering_reconciliation": [
    {
      "seq": 1,
      "stage": 1,
      "verbatim": "Priority architecture-review research intake dispatched via S0 on behalf of Daniele (8 frontier topics / 10 input URLs + HW-Router intake-1797 cross-check; stop at Stage 3 for Daniele's approval; zero handoff writes before approval).",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Executed 2 clean Stage-2 sweeps (Wave 0: 10 anchored input sources across 5 workers; Wave 1: 11 anchored companion repos/papers across 5 workers -> 21 deeply dived entries intake-5052..5063, 5065..5073; 100% MIT/Apache-2.0/CC-BY-4.0, 0 MITNC-1.0, 0 AGPL-3.0; audit_stage2_quality PASS exit 0, 0 findings, 0 waivers; SC76 200/200 exit 0, 0 not_entailed). Zero Stage-4 files written prior to Stage-3 approval."
    },
    {
      "seq": 2,
      "stage": 1,
      "verbatim": "P0-1: INFRAMIND (https://arxiv.org/abs/2606.11440) — Infrastructure-aware multi-agent orchestration (KV-pressure, deadline budget, dual-ascent cost control, static-latency prior comparator vs HW-Router intake-1797).",
      "disposition": "planned",
      "plan_ref": "P3",
      "reason": "Anchored intake-5052 + expanded Kairos (5072) & Aragog (5071). Built strictly on closed RTG-DECOUPLED-UTILITY-SCORER-1 (EO@6efa9f143) & TD-33 (EO@e41aac9a9): KV-cell occupancy into LoadRegimeClassifier, deadline budget b_k, and clipped dual-ascent lambda in P3; 5-arm ablation ladder incl. HW-Router static-prior in P4; offline ~471K executor held at 0.00 CU in M1."
    },
    {
      "seq": 3,
      "stage": 1,
      "verbatim": "P0-2: BOute (https://arxiv.org/abs/2602.10729) — Cost-efficient heterogeneous LLM serving via multi-objective Bayesian optimization (load-fraction CDF encoding, log/logit transforms, measured concurrency P95 latency DB; exclude cloud GPU rental knapsack/libP2P).",
      "disposition": "planned",
      "plan_ref": "P6",
      "reason": "Anchored intake-5053. Adopted per-role load-fraction CDF threshold encoding & log(latency)/logit(quality) transforms in AutoPilot numeric_swarm + measured offline P95 role x tier x concurrency {1..8} latency DB into HardwareCostModel in P6; cleanly declined cloud GPU rental market knapsack & libP2P coordinator in D1."
    },
    {
      "seq": 4,
      "stage": 1,
      "verbatim": "P0-3: Dyserve (https://arxiv.org/abs/2607.02942) — Physical-plan compiler & adaptive runtime for agentic workflows (regime switch guards, node vulnerability profiling, DAG ILP shadow).",
      "disposition": "planned",
      "plan_ref": "P3",
      "reason": "Anchored intake-5054 + expanded Sherlock (5070) & Aragog (5071). Adopted minimum dwell-time, quality-drop tolerance, dominant-model annotation, and undispatched-only switch guards into LoadRegimeClassifier in P3; unified counterfactual fault-injection vulnerability profiling with Sherlock in P8; parked PuLP/CBC DAG ILP in M3."
    },
    {
      "seq": 5,
      "stage": 1,
      "verbatim": "P0-4: Assay (https://arxiv.org/abs/2612.31832) — Dec 2026 inference-throughput kernel gate paper (distinct from intake-2229 skill-attribution ASSAY); extract deltas beyond S0's closed KRN-ASSAY-6STAGE-PROMOTION-LADDER-1.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Anchored intake-5055 (explicitly separated from intake-2229 in K1). Extracted 4 concrete gaps beyond scripts/champion/assay_promotion_gate.py (epyc-root@a4f9c68a9): runner-owned wall clocks + original-engine token rescoring + dependency-fingerprinted leave-one-out revalidation (P1 non-inference) and HIP graph fixed-buffer/alias/driver-VRAM replay + integration-tax weighted objective (P1 S1 inference); feeds S0's open EVAL-FACTORIAL-INTERACTION-STUDY-1 (M5)."
    },
    {
      "seq": 6,
      "stage": 1,
      "verbatim": "P0-5: The Replay Gap (https://arxiv.org/abs/2608.08239 + https://github.com/AshrithaG/replay-gap) — Open-loop static replay fails 61-94% post-fork on agentic trajectories; complement closed RTG-PROPENSITY-IPS-OPE-1 and feed S0's open DM-REPLAY-GAP-BRANCHING-EVAL-1.",
      "disposition": "planned",
      "plan_ref": "P2",
      "reason": "Anchored intake-5056 & 5057 (MIT) + expanded pinned CC-BY-4.0 HF dataset ashritha0907/replay-gap-trajectories@3f3e9f54 (intake-5063: 896 runs, 358 pairs). Adopted trajectory-aware OPE support/unevaluable flag + episode-group bootstrap + MIT replay-gap metric validation + frozen branch-capture schema feeding S0's open DM-REPLAY-GAP-BRANCHING-EVAL-1, plus hardened selective_replay.py tool/descendant/prefix fingerprints in P2; held DM-LoRA v7+ branched retraining at 0.00 CU in M1."
    },
    {
      "seq": 7,
      "stage": 1,
      "verbatim": "P1-6: Rayline ARC / ARC-1.0 (https://github.com/rayline-ai/ARC-1.0 -> HTTP 404 resolved to canonical Apache-2.0 https://huggingface.co/rayline-ai/ARC-1.0) — Adaptive Routing Controller (0.8B 12-layer encoder, 4-leg usage heads, native llama.cpp GGUF embeddings, vllm retained pooling).",
      "disposition": "planned",
      "plan_ref": "P10",
      "reason": "Resolved 404 cleanly to HF rayline-ai/ARC-1.0 (intake-5058) + expanded 5 Apache-2.0 companions: rayline-cli (5065), local-mode.md (5066), vllm-arc (5067), atlasfutures/semantic-router (5068), rayline-ai/vllm (5069); logged unanchored PDF ARC-Technical-Report.pdf transparently in K2. Adopted 4-leg usage contract + production shadow consumer of rank_roles_by_utility + ARC-vs-MOBIUS paired replay & retained-encoder-session contract (P10 S3) plus native b11669 GGUF & float64/float32 head parity screen (P10 S1/S2); held Colab multi-head retraining in M1 & vLLM retained pooling port in M2."
    },
    {
      "seq": 8,
      "stage": 1,
      "verbatim": "P1-7: Cascade Routing (https://arxiv.org/abs/2410.10347) — Unified routing and cascading with Theorem-1 gamma-mixing and Theorem-2/3 lambda-aware expected-max stopping.",
      "disposition": "planned",
      "plan_ref": "P5",
      "reason": "Anchored intake-5059 + expanded Apache-2.0 eth-sri/cascade-routing (intake-5062). Adopted Theorem-1 gamma-mixing tie-set adapter (lambda in R+, gamma in [0,1], unified polarity, logged marginal propensities) into rank_roles_by_utility + Theorem-2/3 lambda-aware expected-max stopping rule combining MOBIUS/DM-LoRA + DeterministicVerifierCascade on post_specialist & fast_worker_gate in P5."
    },
    {
      "seq": 9,
      "stage": 1,
      "verbatim": "P1-8: Cognify (https://arxiv.org/abs/2502.08056 + https://github.com/GenseeAI/cognify) — Hierarchical workflow autotuning (AdaSeek step-importance pruning, chunked TPE/successive halving; skip LLM code-rewrite cog).",
      "disposition": "planned",
      "plan_ref": "P6",
      "reason": "Anchored intake-5060 & 5061 (Apache-2.0). Adopted single-role step-importance pre-screen before numeric_swarm Optuna/NSGA-II and in-chunk successive halving (eta=2/3) + convergence early-stop in prompt_forge/GEPA in P6; parked multi-layer N_cogs^1.1 nesting in M4; declined autonomous LLM code-rewrite cog in D2."
    },
    {
      "seq": 10,
      "stage": 1,
      "verbatim": "Cross-checks & Wave-1 frontier companions: HW-Router (intake-1797, do not re-ingest), Sherlock (2511.00330), Aragog (2511.20975), Kairos (2508.06948), R2-Router (2602.02823).",
      "disposition": "planned",
      "plan_ref": "P4",
      "reason": "Verified intake-1797 & intake-2229 without re-ingesting (K1). Anchored Sherlock (5070), Aragog (5071), Kairos (5072), R2-Router (5073): Aragog accuracy-set + 5-arm ablation + monotonicity audit in P4; Kairos remaining-latency priority & 0.5 s time-slot KV admission in P7; Sherlock fault-injection profile + Alg-1 baseline & speculative verifier run-ahead in P8; R2-Router quantized length-compliance gate + 6-anchor PCHIP joint (role, budget) utility in P9."
    }
  ],
  "outcome_reviews": {
    "RI-ARCH-01": {
      "required_outcome": "Adversarial poisoned fixtures fail deterministically while genuine controls pass under targeted pytest + ruff on CPU with zero GPU usage.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox AKX-ASSAY-INDEPENDENT-AUDIT-AND-REVALIDATE-1 in handoffs/active/kernel-champion-and-promotion.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "AKX-ASSAY-INDEPENDENT-AUDIT-AND-REVALIDATE-1",
          "task_text": "- [ ] **AKX-ASSAY-INDEPENDENT-AUDIT-AND-REVALIDATE-1** [non-inference] Extend `scripts/champion/assay_promotion_gate.py` & benchmark harness (`intake-5055`, building on closed `KRN-ASSAY-6STAGE-PROMOTION-LADDER-1`) with (a) runner-owned wall clocks, protected unseen-prompt throughput, and original-engine logit/KLD rescoring of actual timed tokens, plus (b) shape/cache/concurrency/dtype/graph dependency fingerprints triggering selective leave-one-out revalidation across stack shifts — done when: adversarial poisoned fixtures (early timer, cached answer, perturbed token, stale dependency fingerprint) fail deterministically while genuine controls pass under targeted pytest + ruff on CPU.",
          "acceptance": "Adversarial poisoned fixtures fail deterministically while genuine controls pass under targeted pytest + ruff on CPU with zero GPU usage."
        }
      ]
    },
    "RI-ARCH-02": {
      "required_outcome": "Known-good and poisoned HIP graph replay/alias fixtures separate cleanly on MI210 gfx90a and gap_budget emits integration-tax-weighted reachable gain on frozen shapes with sealed v14.2.3 untouched.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox AKX-ASSAY-HIP-REPLAY-AND-TAX-OBJECTIVE-1 in handoffs/active/autokernel-akx-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AKX-ASSAY-HIP-REPLAY-AND-TAX-OBJECTIVE-1",
          "task_text": "- [ ] **AKX-ASSAY-HIP-REPLAY-AND-TAX-OBJECTIVE-1** [inference] Extend retained `G2/G3` & `gap_budget` harness (`intake-5055`) on an experimental branch with (a) cold/warm HIP graph replay over rewritten fixed buffers (aliasing/offset/non-contiguous tensor views, caller-input preservation, fresh-process `rocm-smi`/HIP driver VRAM delta) and (b) production-shape integration-tax weighting (null-site opportunity, baseline-wrapper tax, union-time intervals, dependency-keyed harness-to-engine transfer) — done when: known-good and poisoned replay/alias fixtures separate cleanly on MI210 `gfx90a` and `gap_budget` emits integration-tax-weighted reachable gain on frozen shapes with sealed `v14.2.3` untouched.",
          "acceptance": "Known-good and poisoned HIP graph replay/alias fixtures separate cleanly on MI210 gfx90a and gap_budget emits integration-tax-weighted reachable gain on frozen shapes with sealed v14.2.3 untouched."
        }
      ]
    },
    "RI-ARCH-03": {
      "required_outcome": "Unit and pinned CC-BY-4.0 replay-gap fixture tests pass targeted pytest + ruff + check_runtime_wiring 4/4 with fail-closed unevaluable detection and episode-grouped bootstrap CIs.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox RTG-TRAJECTORY-OPE-AND-BRANCH-SCHEMA-1 in handoffs/active/routing-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/routing-program.md",
          "task_id": "RTG-TRAJECTORY-OPE-AND-BRANCH-SCHEMA-1",
          "task_text": "- [ ] **RTG-TRAJECTORY-OPE-AND-BRANCH-SCHEMA-1** [non-inference] Harden `src/routing/propensity_ope.py` & `scripts/routing/eval_routing_ope.py` (`intake-5056`, `5057`, `5063`, building on closed `RTG-PROPENSITY-IPS-OPE-1` and feeding open `DM-REPLAY-GAP-BRANCHING-EVAL-1`) with explicit target-action trajectory support coverage vs binary route overlap, fail-closed `unevaluable` refusal on deterministic out-of-band disagreements, `episode_id`-grouped block bootstrap CIs, MIT `replay-gap` action-distance/first-divergence/stitch metrics validated on pinned CC-BY-4.0 `ashritha0907/replay-gap-trajectories@3f3e9f54` (data-only fixture), and frozen container/tool-state + message-prefix-hash + rollout-cost branch-capture schema — done when: unit & pinned fixture replay tests pass targeted pytest + ruff + `check_runtime_wiring 4/4` with zero GPU usage.",
          "acceptance": "Unit and pinned CC-BY-4.0 replay-gap fixture tests pass targeted pytest + ruff + check_runtime_wiring 4/4 with fail-closed unevaluable detection and episode-grouped bootstrap CIs."
        }
      ]
    },
    "RI-ARCH-04": {
      "required_outcome": "Synthetic multi-step post-fork divergence fixtures fail closed to full eval while genuinely untouched screening preserves savings under targeted pytest + ruff.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox EV-TRAJECTORY-REPLAY-VALIDITY-1 in handoffs/active/autopilot-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/autopilot-program.md",
          "task_id": "EV-TRAJECTORY-REPLAY-VALIDITY-1",
          "task_text": "- [ ] **EV-TRAJECTORY-REPLAY-VALIDITY-1** [non-inference] Harden `src/autopilot_core/selective_replay.py` (`plan_selective_replay` & `merge_selective_replay_results`, `intake-5056`, `5057`) to record and check descendant/tool-role trace sets, fork-state hashes, and message-prefix hashes alongside top-level `route` so multi-step REPL/tool mutations cannot silently reuse diverged trajectories — done when: synthetic multi-step post-fork divergence fixtures fail closed to full eval while genuinely untouched single-role screening preserves savings under targeted pytest + ruff.",
          "acceptance": "Synthetic multi-step post-fork divergence fixtures fail closed to full eval while genuinely untouched screening preserves savings under targeted pytest + ruff."
        }
      ]
    },
    "RI-ARCH-05": {
      "required_outcome": "Flag-off path is byte-identical with zero live HTTP and all 4 InfraMind/Dyserve upgrades pass targeted pytest + ruff + check_runtime_wiring 4/4.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox RTG-INFRAMIND-DYSERVE-REGIME-GUARDS-1 in handoffs/active/routing-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/routing-program.md",
          "task_id": "RTG-INFRAMIND-DYSERVE-REGIME-GUARDS-1",
          "task_text": "- [ ] **RTG-INFRAMIND-DYSERVE-REGIME-GUARDS-1** [non-inference] Upgrade `src/routing/decoupled_utility.py` (`intake-5052`, `5054`, building on closed `RTG-DECOUPLED-UTILITY-SCORER-1`, default-off behind `ORCHESTRATOR_FEATURE_DECOUPLED_COST_UTILITY=0`) with (1) `parse_kv_cell_metrics` (`kv_cells_used/size`) occupancy input to `_tier_utils`/`LoadRegimeClassifier`, (2) `get_request_deadline_s()` critical-path remaining-budget pressure `b_k = log(max(beta - d_k, 1))/log(beta_max)` in `compute_expected_utility`, (3) optional clipped dual-ascent `lambda <- clip(lambda + eta*(C_bar - 1), 0, lambda_max)` controller on realized WAL cost, and (4) Dyserve minimum dwell-time, quality-drop tolerance, dominant-model annotation, and undispatched-only regime switch guards — done when: flag-off path is byte-identical with zero live HTTP and all 4 upgrades pass targeted pytest + ruff + `check_runtime_wiring 4/4`.",
          "acceptance": "Flag-off path is byte-identical with zero live HTTP and all 4 InfraMind/Dyserve upgrades pass targeted pytest + ruff + check_runtime_wiring 4/4."
        }
      ]
    },
    "RI-ARCH-06": {
      "required_outcome": "One JSON receipt reports all 5 comparator arms across >=2 load levels plus role upgrade monotonicity audit with predeclared stop/pruning thresholds, and pytest + ruff pass.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox RTG-ARAGOG-ABLATION-AND-ACCURACY-SET-1 in handoffs/active/routing-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/routing-program.md",
          "task_id": "RTG-ARAGOG-ABLATION-AND-ACCURACY-SET-1",
          "task_text": "- [ ] **RTG-ARAGOG-ABLATION-AND-ACCURACY-SET-1** [non-inference] Implement default-off Aragog (`intake-5071`) two-step accuracy-equivalence-set then `TD-33` `/slots` lowest-latency routing in `src/routing/decoupled_utility.py`, build the mandatory 5-arm WAL replay comparator (`HW-Router` `intake-1797` static-latency prior, JSQ, per-workflow fixed, per-input FLOPs, arrival-time `Per-input+`, per-call `Per-input++`) across >=2 synthetic load levels, and run the multi-call role-ladder upgrade monotonicity audit over frozen WAL traces — done when: one JSON receipt reports all 5 arms + monotonicity violation rate (stop/freeze per-call adaptation if within 1 pp of static prior; license monotone pruning iff violations <= 5% and mean drop <= 2 pp) and pytest + ruff pass.",
          "acceptance": "One JSON receipt reports all 5 comparator arms across >=2 load levels plus role upgrade monotonicity audit with predeclared stop/pruning thresholds, and pytest + ruff pass."
        }
      ]
    },
    "RI-ARCH-07": {
      "required_outcome": "Offline replay verifies <=2% mean latency budget tracking with logged marginal propensities, split-fold expected-max Pareto behavior, and byte-identical flag-off path under pytest + ruff.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox RTG-CASCADE-GAMMA-MIX-AND-LAMBDA-STOP-1 in handoffs/active/routing-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/routing-program.md",
          "task_id": "RTG-CASCADE-GAMMA-MIX-AND-LAMBDA-STOP-1",
          "task_text": "- [ ] **RTG-CASCADE-GAMMA-MIX-AND-LAMBDA-STOP-1** [non-inference] Add default-off Cascade Routing (`intake-5059`, `5062`, Apache-2.0) adapters to `src/routing/`: (a) Theorem-1 `gamma`-mixing between cheapest/most-expensive tie sets in `rank_roles_by_utility` (`lambda in R+`, `gamma in [0,1]`, unified polarity fixing `Router` vs `CascadeRouter` sign convention) with binary-searched `lambda` hitting mean latency budgets within <=2% while logging exact marginal propensities to `PropensityLogger`, and (b) Theorem-2/3 `lambda`-aware expected-max supermodel stopping replay on `post_specialist` and `fast_worker_gate` combining ex-ante `MOBIUS`/`DM-LoRA` probabilities + post-hoc `DeterministicVerifierCascade` verdicts with split estimator/`lambda` calibration and variance-units fixture — done when: offline replay verifies <=2% budget tracking, split-fold Pareto lift, and byte-identical flag-off behavior under pytest + ruff + `check_runtime_wiring 4/4`.",
          "acceptance": "Offline replay verifies <=2% mean latency budget tracking with logged marginal propensities, split-fold expected-max Pareto behavior, and byte-identical flag-off path under pytest + ruff."
        }
      ]
    },
    "RI-ARCH-08": {
      "required_outcome": "Deterministic replay and unit tests verify load-fraction CDF round-trip, sensitivity pruning, successive halving budget reduction, and unchanged default-off behavior under pytest + ruff.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox AP-BOUTE-COGNIFY-SEARCH-EFFICIENCY-1 in handoffs/active/autopilot-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/autopilot-program.md",
          "task_id": "AP-BOUTE-COGNIFY-SEARCH-EFFICIENCY-1",
          "task_text": "- [ ] **AP-BOUTE-COGNIFY-SEARCH-EFFICIENCY-1** [non-inference] Add three default-off search-efficiency primitives (`intake-5053` BOute, `intake-5060`/`5061` Cognify Apache-2.0) to AutoPilot (`scripts/autopilot/species/{numeric_swarm.py,prompt_forge.py,gepa_optimizer.py}`): (1) per-role load-fraction CDF threshold reparameterization + `log(latency)`/`logit(quality)` outcome transforms, (2) Cognify `AdaSeek` single-role sensitivity pre-screen (freeze other roles at incumbent/cheapest, sweep `ParamSpec` extremes on T0, prune bottom sensitivity spread before Optuna/NSGA-II), and (3) in-chunk successive halving (`eta in {2,3}`) + convergence early-stop inside `prompt_forge`/GEPA candidate batches — done when: deterministic replay & unit tests verify CDF round-trip, sensitivity ranking, halving budget reduction, and unchanged default-off behavior under pytest + ruff.",
          "acceptance": "Deterministic replay and unit tests verify load-fraction CDF round-trip, sensitivity pruning, successive halving budget reduction, and unchanged default-off behavior under pytest + ruff."
        }
      ]
    },
    "RI-ARCH-09": {
      "required_outcome": "Serialized role x tier x concurrency {1..8} P95 latency DB + HardwareCostModel interpolation achieve lower P95 MAE than linear queueing on held-out contention traces and pass pytest + ruff.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox INF-ROLE-TIER-LATENCY-DB-1 in handoffs/active/routing-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/routing-program.md",
          "task_id": "INF-ROLE-TIER-LATENCY-DB-1",
          "task_text": "- [ ] **INF-ROLE-TIER-LATENCY-DB-1** [inference] Measure and serialize a BOute-style (`intake-5053`) offline P95 latency lookup DB per `role x tier (gpu0/gpu1/cpu) x concurrency {1..8}` from bounded `v14.2.3` live-lineup sweeps (with static-prior fallback on missing cells), and wire optional table interpolation into `HardwareCostModel.expected_latency_ms` (`src/routing/decoupled_utility.py`) replacing linear `busy >= total` queueing — done when: committed JSON latency table + interpolated `HardwareCostModel` pass unit/replay validation with lower P95 latency prediction MAE than the linear baseline on held-out contention traces.",
          "acceptance": "Serialized role x tier x concurrency {1..8} P95 latency DB + HardwareCostModel interpolation achieve lower P95 MAE than linear queueing on held-out contention traces and pass pytest + ruff."
        }
      ]
    },
    "RI-ARCH-10": {
      "required_outcome": "Deterministic WAL burst replay compares Kairos Wasserstein+MDS, SRPT, and existing policies on p50/p95/evictions plus 0.5 s time-slot KV projection unit tests under pytest + ruff.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox RTG-KAIROS-PRIORITY-AND-TIMESLOT-KV-1 in handoffs/active/kv-cache-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "RTG-KAIROS-PRIORITY-AND-TIMESLOT-KV-1",
          "task_text": "- [ ] **RTG-KAIROS-PRIORITY-AND-TIMESLOT-KV-1** [non-inference] Extend `SessionAdmissionGate` (`src/scheduling/session_admission_gate.py`) and `GpuConcurrencyAdmissionController` (`src/routing/gpu_concurrency_admission.py`) with default-off Kairos (`intake-5072`) primitives: (a) app-level remaining-latency priority policies (`Wasserstein + 1D MDS` with zero anchor and mean-remaining `SRPT`) benchmarked on frozen WAL burst traces against `none`/`rampmeter`/`salt`/`tandem`, and (b) optional `0.5 s` time-slot KV-growth projection (`prompt + decode_tps * t` until modal latency) for admission — done when: deterministic replay receipt compares p50/p95/evictions across all policies (predeclared stop/adopt threshold >= 10% p95 reduction with zero KV-eviction regression) and pytest + ruff pass.",
          "acceptance": "Deterministic WAL burst replay compares Kairos Wasserstein+MDS, SRPT, and existing policies on p50/p95/evictions plus 0.5 s time-slot KV projection unit tests under pytest + ruff."
        }
      ]
    },
    "RI-ARCH-11": {
      "required_outcome": ">=200-workflow WAL replay receipt and unit tests pass pytest + ruff and emit an explicit GO/ALG1/STOP verdict under predeclared >= +2 pp and verifier-share thresholds.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox RTG-SHERLOCK-VULNERABILITY-AND-SPEC-VERIFY-1 in handoffs/active/routing-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/routing-program.md",
          "task_id": "RTG-SHERLOCK-VULNERABILITY-AND-SPEC-VERIFY-1",
          "task_text": "- [ ] **RTG-SHERLOCK-VULNERABILITY-AND-SPEC-VERIFY-1** [non-inference] Build an offline WAL replay & shadow simulator (`intake-5070` Sherlock, `intake-5054` Dyserve) implementing (a) `T=0` counterfactual fault-injection node vulnerability profiling (`52.69%` output / `28.63%` prompt / `18.68%` context drop -> `Psi(role, skill, fanin)`) benchmarked strictly against zero-training Algorithm-1 topology priority (`terminal > initial > fan-in`; ship Algorithm 1 unless learned profile gains >= +2 pp pass rate at fixed verifier budget `k`), and (b) Eq.-8 speculative verifier run-ahead shadow estimator (bounded by execution latency < verifier latency and waste `(1-m_i)*sum(C_exec+C_vrf) <= B` with LangGraph rollback for code/math; stop if neural verifier wall time < 10% of request latency or `m_i < 0.5`) — done when: >=200-workflow WAL replay receipt + unit tests pass pytest + ruff and emit an explicit GO/ALG1/STOP verdict.",
          "acceptance": ">=200-workflow WAL replay receipt and unit tests pass pytest + ruff and emit an explicit GO/ALG1/STOP verdict under predeclared >= +2 pp and verifier-share thresholds."
        }
      ]
    },
    "RI-ARCH-12": {
      "required_outcome": "Frozen 200-prompt compliance heatmap receipt records per-role compliance and quality and either lands passing 6-anchor PCHIP utility tests (>=75% compliance on >=2 roles) or closes cleanly on non-compliance stop.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox RTG-R2ROUTER-LENGTH-COMPLIANCE-AND-PCHIP-1 in handoffs/active/routing-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/routing-program.md",
          "task_id": "RTG-R2ROUTER-LENGTH-COMPLIANCE-AND-PCHIP-1",
          "task_text": "- [ ] **RTG-R2ROUTER-LENGTH-COMPLIANCE-AND-PCHIP-1** [inference] Run a bounded 200-prompt WAL length-compliance (`actual <= 1.1x budget`) and judge-scored quality probe (`intake-5073` R2-Router) across live `v14.2.3` quantized roles at output budgets `{50, 100, 200, 500, 1000}` and certified effort levels; ONLY if >= 2 roles achieve >= 75% compliance, implement default-off 6-anchor sparse PCHIP joint `(role, budget)` utility ranking inside `src/routing/decoupled_utility.py` — done when: frozen 200-prompt compliance heatmap receipt records per-role compliance/quality and either lands passing PCHIP utility tests or closes cleanly with documented non-compliance stop verdict.",
          "acceptance": "Frozen 200-prompt compliance heatmap receipt records per-role compliance and quality and either lands passing 6-anchor PCHIP utility tests (>=75% compliance on >=2 roles) or closes cleanly on non-compliance stop."
        }
      ]
    },
    "RI-ARCH-13": {
      "required_outcome": "Default-off shadow ingress, 4-leg usage contract, retained-encoder-session state machine, and ARC-vs-MOBIUS paired replay pass targeted pytest + ruff + check_runtime_wiring 4/4 with zero live routing mutation.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox ARC-4LEG-CONTRACT-AND-SHADOW-CONSUMER-1 in handoffs/active/routing-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/routing-program.md",
          "task_id": "ARC-4LEG-CONTRACT-AND-SHADOW-CONSUMER-1",
          "task_text": "- [ ] **ARC-4LEG-CONTRACT-AND-SHADOW-CONSUMER-1** [non-inference] Wire a default-off production shadow consumer of `rank_roles_by_utility` at predispatch/transition ingress implementing Apache-2.0 Rayline ARC (`intake-5058`, `5065`, `5067`, `5068`) contracts: (a) 4-leg usage decomposition (`input`, `cache_read`, `cache_write`, `output` tokens), explicit `requested`/`selected`/`executing` model+effort identity, and one policy receipt across lookup and generation separating metadata signals from routing controls, (b) inverse-permutation offset/refusal/binary-shape normalization + retained-encoder-session state machine (reconstructible history, idempotent retry, rebuild-on-divergence, TTL/LRU limits), and (c) paired offline replay comparing `ARC-1.0` vs `MOBIUS-1 Flash` under identical monetary, static-prior, and live-prefix/load cost views with price-only invariance check — done when: shadow ingress, 4-leg contract, session state machine, and paired replay pass targeted pytest + ruff + `check_runtime_wiring 4/4` with zero live routing mutation.",
          "acceptance": "Default-off shadow ingress, 4-leg usage contract, retained-encoder-session state machine, and ARC-vs-MOBIUS paired replay pass targeted pytest + ruff + check_runtime_wiring 4/4 with zero live routing mutation."
        }
      ]
    },
    "RI-ARCH-14": {
      "required_outcome": "Parity receipt records native b11669 GGUF encoder and Stage-1 float64 vs Stage-2 float32 head max abs diff, latency, and VRAM on frozen fixtures with sealed v14.2.3 untouched.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox ARC-NATIVE-GGUF-FLOAT64-PARITY-1 in handoffs/active/model-evaluation-queue.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/model-evaluation-queue.md",
          "task_id": "ARC-NATIVE-GGUF-FLOAT64-PARITY-1",
          "task_text": "- [ ] **ARC-NATIVE-GGUF-FLOAT64-PARITY-1** [inference] Run a bounded native parity screen on pinned Apache-2.0 `rayline-ai/ARC-1.0` (`intake-5058`, `5066`, `5067`: 12-layer `Qwen3.5-0.8B` encoder + separate 24-layer `question_head`): verify native `llama.cpp` `b11669` GGUF embeddings encoder (`8192` chunk budget, output-flag patch, final norm, GDN state reset) on experimental MI210 `gfx90a` HIP & EPYC AVX-512 vs PyTorch reference, and verify Stage-1 `float64` calibrated ensemble vs Stage-2 `float32` quality/4-leg-usage heads separately from `question_head`/PII/domain scope — done when: parity receipt records max abs diff, latency, and VRAM footprint on frozen fixtures with sealed `v14.2.3` untouched and feeds the M1 Colab decision gate.",
          "acceptance": "Parity receipt records native b11669 GGUF encoder and Stage-1 float64 vs Stage-2 float32 head max abs diff, latency, and VRAM on frozen fixtures with sealed v14.2.3 untouched."
        }
      ]
    },
    "RI-ARCH-15": {
      "required_outcome": "Monitor trigger-gated Colab S4 training at 0.00 CU: ARC local multi-head calibration (5058/5067), InfraMind ~471K joint (model, effort) offline executor (5052), and DM-LoRA v7+ branched counterfactual lineage refresh (5056/5063).",
      "review_status": "closed-with-basis",
      "review_basis": "Held strictly at 0.00 CU in M1 until P2 + DM-REPLAY-GAP-BRANCHING-EVAL-1, P4 5-arm ablation, and P10 native parity/shadow replay clear their empirical gates (avoiding repeat of DM-LoRA v6 NO-GO).",
      "task_refs": []
    },
    "RI-ARCH-16": {
      "required_outcome": "Monitor rayline-ai/vllm incremental retained causal pooling patch (dca0ed16e5, 5069) with explicit per-input gather and reconstruction fallback.",
      "review_status": "closed-with-basis",
      "review_basis": "Monitored in M2 until P10 shadow telemetry proves multi-turn encoder repeat scoring latency exceeds 15 ms p50 or 5% of request latency on local MI210/EPYC.",
      "task_refs": []
    },
    "RI-ARCH-17": {
      "required_outcome": "Monitor Dyserve per-request materialized DAG ILP solver (PuLP/CBC) over (role, verifier) assignments with precedence and makespan constraints.",
      "review_status": "closed-with-basis",
      "review_basis": "Monitored in M3 until multi-branch materialized workflows (>=4 concurrent nodes) exceed 10% of live traffic and P3/P4 per-call utility leaves >5% makespan gap.",
      "task_refs": []
    },
    "RI-ARCH-18": {
      "required_outcome": "Monitor Cognify nested multi-layer AdaSeek round-budget scaling (N_cogs^1.1 across 1->2->3 layers, 5060/5061).",
      "review_status": "closed-with-basis",
      "review_basis": "Monitored in M4 until AutoPilot transitions from flat species sweeps to explicit nested structural -> numeric -> prompt joint rounds.",
      "task_refs": []
    },
    "RI-ARCH-19": {
      "required_outcome": "Coordinate P1 Assay hardening and P2 Replay Gap schemas directly into S0's existing open boxes EVAL-FACTORIAL-INTERACTION-STUDY-1 and DM-REPLAY-GAP-BRANCHING-EVAL-1 without filing duplicate checkboxes.",
      "review_status": "closed-with-basis",
      "review_basis": "Monitored in M5 preserving single-owner accountability on S0's already-filed post-soak evaluation boxes.",
      "task_refs": []
    },
    "RI-ARCH-20": {
      "required_outcome": "Record cross-checks on existing KB entries HW-Router (intake-1797, not re-ingested; static-latency prior wired into P4) and skill-attribution ASSAY (intake-2229, strictly distinct from Dec 2026 inference Assay intake-5055).",
      "review_status": "closed-with-basis",
      "review_basis": "Knowledge-only deduplication & disambiguation ledger K1.",
      "task_refs": []
    },
    "RI-ARCH-21": {
      "required_outcome": "Record HTTP 404 resolution of github.com/rayline-ai/ARC-1.0 -> huggingface.co/rayline-ai/ARC-1.0 (intake-5058) and omission of unanchored binary PDF ARC-Technical-Report.pdf (candidate intake-5064) whose specs are covered verbatim by anchored 5058 & 5065-5069.",
      "review_status": "closed-with-basis",
      "review_basis": "Knowledge-only provenance & anchor-custody receipt K2.",
      "task_refs": []
    },
    "RI-ARCH-22": {
      "required_outcome": "Decline BOute cloud GPU rental-market knapsack allocator and libP2P decentralized routing coordinator (intake-5053).",
      "review_status": "closed-with-basis",
      "review_basis": "Explicit topology-mismatch decline D1; all transferable BOute primitives (CDF encoding, log/logit transforms, P95 latency DB) extracted into P6.",
      "task_refs": []
    },
    "RI-ARCH-23": {
      "required_outcome": "Decline Cognify autonomous LLM code-rewrite cog for mutating orchestrator source code (intake-5060, 5061).",
      "review_status": "closed-with-basis",
      "review_basis": "Explicit safety-and-redundancy decline D2; transferable Cognify step-importance pruning and chunked successive halving extracted into P6.",
      "task_refs": []
    }
  },
  "proposed_tasks": [
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **AKX-ASSAY-INDEPENDENT-AUDIT-AND-REVALIDATE-1** [non-inference] Extend `scripts/champion/assay_promotion_gate.py` & benchmark harness (`intake-5055`, building on closed `KRN-ASSAY-6STAGE-PROMOTION-LADDER-1`) with (a) runner-owned wall clocks, protected unseen-prompt throughput, and original-engine logit/KLD rescoring of actual timed tokens, plus (b) shape/cache/concurrency/dtype/graph dependency fingerprints triggering selective leave-one-out revalidation across stack shifts — done when: adversarial poisoned fixtures (early timer, cached answer, perturbed token, stale dependency fingerprint) fail deterministically while genuine controls pass under targeted pytest + ruff on CPU."
    },
    {
      "owner": "handoffs/active/autokernel-akx-program.md",
      "task_text": "- [ ] **AKX-ASSAY-HIP-REPLAY-AND-TAX-OBJECTIVE-1** [inference] Extend retained `G2/G3` & `gap_budget` harness (`intake-5055`) on an experimental branch with (a) cold/warm HIP graph replay over rewritten fixed buffers (aliasing/offset/non-contiguous tensor views, caller-input preservation, fresh-process `rocm-smi`/HIP driver VRAM delta) and (b) production-shape integration-tax weighting (null-site opportunity, baseline-wrapper tax, union-time intervals, dependency-keyed harness-to-engine transfer) — done when: known-good and poisoned replay/alias fixtures separate cleanly on MI210 `gfx90a` and `gap_budget` emits integration-tax-weighted reachable gain on frozen shapes with sealed `v14.2.3` untouched."
    },
    {
      "owner": "handoffs/active/routing-program.md",
      "task_text": "- [ ] **RTG-TRAJECTORY-OPE-AND-BRANCH-SCHEMA-1** [non-inference] Harden `src/routing/propensity_ope.py` & `scripts/routing/eval_routing_ope.py` (`intake-5056`, `5057`, `5063`, building on closed `RTG-PROPENSITY-IPS-OPE-1` and feeding open `DM-REPLAY-GAP-BRANCHING-EVAL-1`) with explicit target-action trajectory support coverage vs binary route overlap, fail-closed `unevaluable` refusal on deterministic out-of-band disagreements, `episode_id`-grouped block bootstrap CIs, MIT `replay-gap` action-distance/first-divergence/stitch metrics validated on pinned CC-BY-4.0 `ashritha0907/replay-gap-trajectories@3f3e9f54` (data-only fixture), and frozen container/tool-state + message-prefix-hash + rollout-cost branch-capture schema — done when: unit & pinned fixture replay tests pass targeted pytest + ruff + `check_runtime_wiring 4/4` with zero GPU usage."
    },
    {
      "owner": "handoffs/active/autopilot-program.md",
      "task_text": "- [ ] **EV-TRAJECTORY-REPLAY-VALIDITY-1** [non-inference] Harden `src/autopilot_core/selective_replay.py` (`plan_selective_replay` & `merge_selective_replay_results`, `intake-5056`, `5057`) to record and check descendant/tool-role trace sets, fork-state hashes, and message-prefix hashes alongside top-level `route` so multi-step REPL/tool mutations cannot silently reuse diverged trajectories — done when: synthetic multi-step post-fork divergence fixtures fail closed to full eval while genuinely untouched single-role screening preserves savings under targeted pytest + ruff."
    },
    {
      "owner": "handoffs/active/routing-program.md",
      "task_text": "- [ ] **RTG-INFRAMIND-DYSERVE-REGIME-GUARDS-1** [non-inference] Upgrade `src/routing/decoupled_utility.py` (`intake-5052`, `5054`, building on closed `RTG-DECOUPLED-UTILITY-SCORER-1`, default-off behind `ORCHESTRATOR_FEATURE_DECOUPLED_COST_UTILITY=0`) with (1) `parse_kv_cell_metrics` (`kv_cells_used/size`) occupancy input to `_tier_utils`/`LoadRegimeClassifier`, (2) `get_request_deadline_s()` critical-path remaining-budget pressure `b_k = log(max(beta - d_k, 1))/log(beta_max)` in `compute_expected_utility`, (3) optional clipped dual-ascent `lambda <- clip(lambda + eta*(C_bar - 1), 0, lambda_max)` controller on realized WAL cost, and (4) Dyserve minimum dwell-time, quality-drop tolerance, dominant-model annotation, and undispatched-only regime switch guards — done when: flag-off path is byte-identical with zero live HTTP and all 4 upgrades pass targeted pytest + ruff + `check_runtime_wiring 4/4`."
    },
    {
      "owner": "handoffs/active/routing-program.md",
      "task_text": "- [ ] **RTG-ARAGOG-ABLATION-AND-ACCURACY-SET-1** [non-inference] Implement default-off Aragog (`intake-5071`) two-step accuracy-equivalence-set then `TD-33` `/slots` lowest-latency routing in `src/routing/decoupled_utility.py`, build the mandatory 5-arm WAL replay comparator (`HW-Router` `intake-1797` static-latency prior, JSQ, per-workflow fixed, per-input FLOPs, arrival-time `Per-input+`, per-call `Per-input++`) across >=2 synthetic load levels, and run the multi-call role-ladder upgrade monotonicity audit over frozen WAL traces — done when: one JSON receipt reports all 5 arms + monotonicity violation rate (stop/freeze per-call adaptation if within 1 pp of static prior; license monotone pruning iff violations <= 5% and mean drop <= 2 pp) and pytest + ruff pass."
    },
    {
      "owner": "handoffs/active/routing-program.md",
      "task_text": "- [ ] **RTG-CASCADE-GAMMA-MIX-AND-LAMBDA-STOP-1** [non-inference] Add default-off Cascade Routing (`intake-5059`, `5062`, Apache-2.0) adapters to `src/routing/`: (a) Theorem-1 `gamma`-mixing between cheapest/most-expensive tie sets in `rank_roles_by_utility` (`lambda in R+`, `gamma in [0,1]`, unified polarity fixing `Router` vs `CascadeRouter` sign convention) with binary-searched `lambda` hitting mean latency budgets within <=2% while logging exact marginal propensities to `PropensityLogger`, and (b) Theorem-2/3 `lambda`-aware expected-max supermodel stopping replay on `post_specialist` and `fast_worker_gate` combining ex-ante `MOBIUS`/`DM-LoRA` probabilities + post-hoc `DeterministicVerifierCascade` verdicts with split estimator/`lambda` calibration and variance-units fixture — done when: offline replay verifies <=2% budget tracking, split-fold Pareto lift, and byte-identical flag-off behavior under pytest + ruff + `check_runtime_wiring 4/4`."
    },
    {
      "owner": "handoffs/active/autopilot-program.md",
      "task_text": "- [ ] **AP-BOUTE-COGNIFY-SEARCH-EFFICIENCY-1** [non-inference] Add three default-off search-efficiency primitives (`intake-5053` BOute, `intake-5060`/`5061` Cognify Apache-2.0) to AutoPilot (`scripts/autopilot/species/{numeric_swarm.py,prompt_forge.py,gepa_optimizer.py}`): (1) per-role load-fraction CDF threshold reparameterization + `log(latency)`/`logit(quality)` outcome transforms, (2) Cognify `AdaSeek` single-role sensitivity pre-screen (freeze other roles at incumbent/cheapest, sweep `ParamSpec` extremes on T0, prune bottom sensitivity spread before Optuna/NSGA-II), and (3) in-chunk successive halving (`eta in {2,3}`) + convergence early-stop inside `prompt_forge`/GEPA candidate batches — done when: deterministic replay & unit tests verify CDF round-trip, sensitivity ranking, halving budget reduction, and unchanged default-off behavior under pytest + ruff."
    },
    {
      "owner": "handoffs/active/routing-program.md",
      "task_text": "- [ ] **INF-ROLE-TIER-LATENCY-DB-1** [inference] Measure and serialize a BOute-style (`intake-5053`) offline P95 latency lookup DB per `role x tier (gpu0/gpu1/cpu) x concurrency {1..8}` from bounded `v14.2.3` live-lineup sweeps (with static-prior fallback on missing cells), and wire optional table interpolation into `HardwareCostModel.expected_latency_ms` (`src/routing/decoupled_utility.py`) replacing linear `busy >= total` queueing — done when: committed JSON latency table + interpolated `HardwareCostModel` pass unit/replay validation with lower P95 latency prediction MAE than the linear baseline on held-out contention traces."
    },
    {
      "owner": "handoffs/active/kv-cache-program.md",
      "task_text": "- [ ] **RTG-KAIROS-PRIORITY-AND-TIMESLOT-KV-1** [non-inference] Extend `SessionAdmissionGate` (`src/scheduling/session_admission_gate.py`) and `GpuConcurrencyAdmissionController` (`src/routing/gpu_concurrency_admission.py`) with default-off Kairos (`intake-5072`) primitives: (a) app-level remaining-latency priority policies (`Wasserstein + 1D MDS` with zero anchor and mean-remaining `SRPT`) benchmarked on frozen WAL burst traces against `none`/`rampmeter`/`salt`/`tandem`, and (b) optional `0.5 s` time-slot KV-growth projection (`prompt + decode_tps * t` until modal latency) for admission — done when: deterministic replay receipt compares p50/p95/evictions across all policies (predeclared stop/adopt threshold >= 10% p95 reduction with zero KV-eviction regression) and pytest + ruff pass."
    },
    {
      "owner": "handoffs/active/routing-program.md",
      "task_text": "- [ ] **RTG-SHERLOCK-VULNERABILITY-AND-SPEC-VERIFY-1** [non-inference] Build an offline WAL replay & shadow simulator (`intake-5070` Sherlock, `intake-5054` Dyserve) implementing (a) `T=0` counterfactual fault-injection node vulnerability profiling (`52.69%` output / `28.63%` prompt / `18.68%` context drop -> `Psi(role, skill, fanin)`) benchmarked strictly against zero-training Algorithm-1 topology priority (`terminal > initial > fan-in`; ship Algorithm 1 unless learned profile gains >= +2 pp pass rate at fixed verifier budget `k`), and (b) Eq.-8 speculative verifier run-ahead shadow estimator (bounded by execution latency < verifier latency and waste `(1-m_i)*sum(C_exec+C_vrf) <= B` with LangGraph rollback for code/math; stop if neural verifier wall time < 10% of request latency or `m_i < 0.5`) — done when: >=200-workflow WAL replay receipt + unit tests pass pytest + ruff and emit an explicit GO/ALG1/STOP verdict."
    },
    {
      "owner": "handoffs/active/routing-program.md",
      "task_text": "- [ ] **RTG-R2ROUTER-LENGTH-COMPLIANCE-AND-PCHIP-1** [inference] Run a bounded 200-prompt WAL length-compliance (`actual <= 1.1x budget`) and judge-scored quality probe (`intake-5073` R2-Router) across live `v14.2.3` quantized roles at output budgets `{50, 100, 200, 500, 1000}` and certified effort levels; ONLY if >= 2 roles achieve >= 75% compliance, implement default-off 6-anchor sparse PCHIP joint `(role, budget)` utility ranking inside `src/routing/decoupled_utility.py` — done when: frozen 200-prompt compliance heatmap receipt records per-role compliance/quality and either lands passing PCHIP utility tests or closes cleanly with documented non-compliance stop verdict."
    },
    {
      "owner": "handoffs/active/routing-program.md",
      "task_text": "- [ ] **ARC-4LEG-CONTRACT-AND-SHADOW-CONSUMER-1** [non-inference] Wire a default-off production shadow consumer of `rank_roles_by_utility` at predispatch/transition ingress implementing Apache-2.0 Rayline ARC (`intake-5058`, `5065`, `5067`, `5068`) contracts: (a) 4-leg usage decomposition (`input`, `cache_read`, `cache_write`, `output` tokens), explicit `requested`/`selected`/`executing` model+effort identity, and one policy receipt across lookup and generation separating metadata signals from routing controls, (b) inverse-permutation offset/refusal/binary-shape normalization + retained-encoder-session state machine (reconstructible history, idempotent retry, rebuild-on-divergence, TTL/LRU limits), and (c) paired offline replay comparing `ARC-1.0` vs `MOBIUS-1 Flash` under identical monetary, static-prior, and live-prefix/load cost views with price-only invariance check — done when: shadow ingress, 4-leg contract, session state machine, and paired replay pass targeted pytest + ruff + `check_runtime_wiring 4/4` with zero live routing mutation."
    },
    {
      "owner": "handoffs/active/model-evaluation-queue.md",
      "task_text": "- [ ] **ARC-NATIVE-GGUF-FLOAT64-PARITY-1** [inference] Run a bounded native parity screen on pinned Apache-2.0 `rayline-ai/ARC-1.0` (`intake-5058`, `5066`, `5067`: 12-layer `Qwen3.5-0.8B` encoder + separate 24-layer `question_head`): verify native `llama.cpp` `b11669` GGUF embeddings encoder (`8192` chunk budget, output-flag patch, final norm, GDN state reset) on experimental MI210 `gfx90a` HIP & EPYC AVX-512 vs PyTorch reference, and verify Stage-1 `float64` calibrated ensemble vs Stage-2 `float32` quality/4-leg-usage heads separately from `question_head`/PII/domain scope — done when: parity receipt records max abs diff, latency, and VRAM footprint on frozen fixtures with sealed `v14.2.3` untouched and feeds the M1 Colab decision gate."
    }
  ]
}
```
