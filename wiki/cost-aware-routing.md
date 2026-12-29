# Cost-Aware Routing

**Category**: `cost_aware_routing`
**Confidence**: verified
**Sources**: 47+ documents (added 2026-08-25: optical-context-compression.md OCC-2 record + qwen-chat-template-evaluation.md CT-2/CT-5/CT-E7 + progress 2026-08-23 + progress 2026-08-25-mainA-rtg53; prior additions unchanged) (added 2026-08-16 intake-1140 HarnessOpt-Bench + the Qwen3.8-27B swap/candidate-surface pair; added 2026-07-24 reasoning-effort-levels.md measured ladder + token-budget study; 2026-07-05 the GPU CoT-scaffold sidecar campaign: single-shot scaffold-injection falsified in both regimes, self-debug loop weak (4% rescue), verifier/selector best-of-N pivot, blended-wall-clock objective correction, reasoning-effort axis framing, plus the 2026-07-02 SPIRAL recursive-self-aggregation intake; prior 2026-06-22 F7 economic-ledger completion with its first standing-rule trigger and the X-MAS constrained-policy A/B hold; prior 2026-06-20 AVB offline quality-oracle reward stack, OpenRouter Fusion typed-judge method-selection ideas, and F7 economic-ledger digest wiring)

## Compiled update — 2026-11-27: Budget lookahead and same-score pacing controls

- CoordRoute estimates the opportunity cost of routing each request from recent demand, queued work, and forecast arrivals. Generation can stop or restart on a stronger model. The authors report 18.72% higher per-arrival satisfaction than fixed CARROT over two timestamp traces and 21 modeled budgets. The pre-recorded-answer replay treats FLOPs as fungible and GPU redeployment as instantaneous. Dropped, unstarted, and truncated requests score zero. [intake-3016#record](../research/deep-dives/intake-nov27-kernel-systems/intake-3016.md).
- PILOT offers a lighter comparator by applying a knapsack threshold to scores from a separate ranker, using a known request-count horizon and carrying unused budget across bins. The approved replay keeps scores fixed for an allocator-only comparison, prices CPU/GPU occupancy and late work, and preserves chronological arrival information. [intake-3023#record](../research/deep-dives/intake-nov27-kernel-systems/intake-3023.md).

### Source References (2026-11-27 research intake)

- [Verified dive digest](../research/deep-dives/intake-digests/2026-11-27-ids-3006-3024.md)
- [Run summary](../research/deep-dives/intake-nov27-kernel-systems/run-summary.md)
- [Approved Stage 3 plan](../research/deep-dives/intake-nov27-kernel-systems/stage3-plan.md)

## Summary

Cost-aware routing in the EPYC stack addresses a fundamental pathology of reasoning LLMs: they allocate compute inversely to problem difficulty. On trivially easy problems like "2+3=?", QwQ-32B generates 901 tokens across 13 redundant solution attempts -- a 1,953% token overhead where 95.7% of compute is pure waste. This is not an edge case: across difficulty levels, 50-70% of reasoning tokens contribute nothing to reaching the correct answer, and 92% of correct answers appear in the first solution round. The distinctness ratio of later solution attempts decays rapidly, falling 11.5 percentage points from round 3 to round 4+. After three attempts, additional reasoning is overwhelmingly redundant.

The theoretical foundation for addressing this comes from the Conditional Information Bottleneck (CIB) framework, which formally proves that flat token budgets are suboptimal. CIB's Proposition 4.1 shows that linear length penalties correspond to a uniform vocabulary prior -- implicitly assuming all tokens carry equal information, when in reality filler tokens ("Let me think about this...") and essential reasoning tokens ("Therefore x = 3 by substitution") have vastly different information content. The optimal compression objective maximizes the information the reasoning trace provides about the answer *beyond what the prompt already tells us*, while minimizing redundant information leakage from the prompt into the trace. CIB dominates the Pareto frontier: at DLER-7B scale, it achieves 53.5% accuracy at -8% tokens or 52.9% at -32%, outperforming both L1-Exact (51.5% at -29%) and L3L1 (39.7% at -65%).

The practical consequence is a three-tier compression strategy: zero-training methods (conciseness prompting, TrimR pruning, short-m@k parallel generation), activation steering (SEAL/FlowSteer control vectors on dense models), and training-based methods (OPSDC self-distillation, CIB semantic cost training). Each tier trades implementation complexity for compression quality. The EPYC orchestrator has implemented all of tier 1 and has infrastructure for tier 2, while tier 3 remains blocked on GPU training access.

A critical recent finding reshapes the entire routing cost model: the Omega metric evaluation (2026-04-09) revealed that tools and REPL pipelines *hurt* accuracy on 7 of 10 benchmark suites. Agentic tasks suffered -54.5pp, coding -44pp, general QA -26pp, and math -26pp when routed through tool-equipped paths versus direct generation. Only hotpotqa (+12pp) and gpqa (+6pp) benefited. The "cost" of routing to a tool path is not just tokens -- it is accuracy. Default routing should prefer direct mode, with REPL/tool use opt-in for known-beneficial task types.

The EPYC orchestrator has a three-band difficulty classifier (easy/medium/hard) in shadow mode at recalibrated thresholds (0.15/0.35), band-adaptive token budgets (1500/3500/7000) gated behind enforce mode, a reasoning length alarm that cancels and re-generates when think blocks exceed 1.5x the band budget, and an autopilot system continuously optimizing routing via a 4D Pareto archive. The missing piece is validation of the recalibrated thresholds -- the original 0.3/0.6 split produced 92% easy / 0% hard classification, which is useless for routing.

A 2026-07 addition to the category's conclusions: the "offload reasoning to a cheap fast model and hand the trace to the expensive one" routing pattern was experimentally falsified -- transplanted reasoning does not transplant capability (single-shot scaffold injection net-negative in both generator-strength regimes; the self-debug loop rescued only 4%), matching the published field consensus. The working way for one model to help another is **verifier/selector best-of-N** -- the helper grades/ranks the target's candidates instead of reasoning for it -- now the operator-approved next experiment. The falsification also settled the cost objective: minimize blended GPU+CPU wall-clock at quality-parity, which is autopilot's *existing* 4D Pareto + cost-penalized reward, so new reasoning levers register as `capability_registry` levers rather than new optimizers, unified on a single per-task-class "reasoning effort" axis (nothink → think-budget → scaffold → loop-depth → model-escalation).

## Key Findings

### New (2026-06-22, economic ledger live + text-routing A/B still net-negative on quality)

- **The F7 economic ledger shipped (COMPLETED) and its first standing rule already fired a real priority change.** A weekly ledger aggregates cloud spend (planner via logs), local eval wall-time, and operator decision throughput; the AutoPilot daily digest now carries an economics section with planner spend, a monthly projection, and a gate-latency rule; standing decision rules live in `orchestration/economic_rules.yaml`. The first monthly review (2026-06-21) tripped the planner-spend threshold ($410.75 actual vs $250.00 budget), which raised the priority of F3-W3a (GPU fine-tunes). The gate-latency rule has not yet evaluated (canonical events missing). This makes cost a first-class, automatically-surfaced optimization input rather than an ad-hoc check. Source: [frontier-f7-economic-ledger.md](../handoffs/completed/frontier-f7-economic-ledger.md).
- **Text-mediated X-MAS routing still does not pass: the latest A/B improved latency but regressed quality, so enforce stays OFF.** The constrained incumbent-aware policy (`incumbent_constrained_cheapfirst_v2`: only replace a role when both roles are evaluated and the challenger proves lift or material speed within a 1.10 cap) repaired the earlier same-cheap-role bypass failure mode. But the 2026-06-21 quiet-window A/B (100 rows) recorded score_delta -0.250 (vs required +0.050) at latency_ratio 0.714 — a speed win that fails the quality gate. The earlier 25-prompt held-out run was worse (overall -0.35, latency up to 16x, zero lift domains, X-MAS overrode 23/25 prompts mostly swapping coder_escalation→worker_general with 0 X-MAS-only wins). Next gate is to diagnose/repair the regression-causing cells before re-running; do not enable enforce until a passing verdict, and defer RMAS/LatentMAS/Dead-Weights paths until the text-mediated route either passes or is formally killed. Sources: [x-mas-text-routing.md](../handoffs/active/routing-program.md#track-x-mas-text-routing), [progress 2026-06-21](../progress/2026-06/2026-06-21.md). Related: [routing-intelligence.md](routing-intelligence.md).

### The Overthinking Problem

- **50-70% of reasoning tokens are waste**: Outcome efficiency (xi_O) across QwQ-32B ranges from 41.9% on trivial problems (ASDIV) to 32.8% on very hard problems (AIME24). Process efficiency (xi_P) is somewhat better but still shows 59.8% on trivial and 58.4% on very hard -- substantial compute wasted even on diverse exploration. [overthinking-info-bottleneck.md](../research/deep-dives/overthinking-info-bottleneck.md)

- **92% of correct answers appear in the first solution round**: The first round comprises less than 60% of total tokens but contains nearly all correct answers. Solution round 4+ has 11.5% lower distinctness ratio than round 3 -- later rounds restate what was already tried. The empirical ceiling for useful reasoning depth is approximately 3 solution rounds. [overthinking-info-bottleneck.md](../research/deep-dives/overthinking-info-bottleneck.md)

- **Easy problems suffer more from overthinking than hard ones**: Within MATH500, levels 1-2 (easy) trigger 3.7 solution rounds on average while levels 4-5 (hard) trigger 3.0 rounds. The compute allocation is inverted from what efficiency demands. [overthinking-info-bottleneck.md](../research/deep-dives/overthinking-info-bottleneck.md)

### Theoretical Foundation

- **Flat token budgets are provably suboptimal** (CIB Proposition 4.1): Linear length penalties assume all tokens carry equal information -- a uniform vocabulary prior. The optimal approach assigns semantic cost via surprisal under a language model prior: low-surprisal tokens (predictable filler) are cheap to compress, high-surprisal tokens (novel reasoning) are expensive. CIB eliminates the former while preserving the latter. [overthinking-info-bottleneck.md](../research/deep-dives/overthinking-info-bottleneck.md)

- **Three distinct compression mechanisms identified**: CIB training produces (1) algorithmic generalization -- discovering mathematically superior solution paths, (2) elimination of exploration bloat -- removing trial-and-error loops and self-verification tautologies, and (3) syntactic noise filtering -- stripping conversational scaffolding while preserving computational logic. These correspond to progressively finer-grained waste identification. [overthinking-info-bottleneck.md](../research/deep-dives/overthinking-info-bottleneck.md)

- **Information density analysis validates the semantic cost approach**: Baseline models show information density valleys at ~0.1 nats (predictable filler tokens). CIB-trained models raise the floor to 0.2+ nats -- every retained token carries at least 0.2 nats of information about the answer. This is the measurable signal of effective compression. [overthinking-info-bottleneck.md](../research/deep-dives/overthinking-info-bottleneck.md)

### Compression Methods by Tier

- **SEER's MAD-based filtering doubles naive compression**: Best-of-N sampling with Median Absolute Deviation outlier filtering achieves 39.8% compression versus 18.2% for naive BoN at matched or better accuracy. N=3 saturates -- marginal returns beyond 3 candidates are negligible. MAD is more robust than mean/stddev for skewed length distributions. [reasoning-compression-s3cot-adaptive.md](../research/deep-dives/reasoning-compression-s3cot-adaptive.md)

- **Failed outputs are consistently longer than successful ones**: SEER confirms across 7B, 14B, and 32B scales. On HumanEval/129 with DeepSeek-Qwen-7B, failed cases had median 9,489 tokens versus 8,296 for successes. Length is a negative quality signal, motivating reasoning length alarms. [reasoning-compression-s3cot-adaptive.md](../research/deep-dives/reasoning-compression-s3cot-adaptive.md)

- **Easy problems tolerate aggressive compression; hard problems resist it**: OPSDC achieves 56-59% compression on easy problems with accuracy parity or improvement. Hard problems tolerate only 35% compression with 3.4-5.4pp accuracy drops on AIME-class tasks. This validates difficulty-adaptive budgets. [intake-110#03](https://arxiv.org/abs/2603.05433)

- **SimPO with FCS+Reflection achieves 37-48% token reduction**: Across difficulty levels, accuracy is preserved (only -0.2% on MATH500). For fine-tuning scenarios, this is the empirically validated recipe: shortest correct response as positive, longest correct response as negative. [overthinking-info-bottleneck.md](../research/deep-dives/overthinking-info-bottleneck.md)

- **TrimR is valuable on hard tasks, irrelevant on easy ones**: Evaluation (2026-04-09) showed GPQA: full 58.3% vs think-strip 52.6% vs trimr 45.7% (thinking helps ~6pp). GSM8K: all strategies identical at 66% (model barely generates think tokens on easy math). Aligns perfectly with difficulty-adaptive routing. [reasoning-compression handoff]

### Routing Intelligence

- **Tools/REPL hurt accuracy on 7/10 suites**: Omega metric evaluation found agentic tasks -54.5pp, coder -44pp, general -26pp, math -26pp when using tools versus direct generation. Only hotpotqa (+12pp) and gpqa (+6pp) benefit. The implication is that default routing should prefer direct mode, with tool use as an opt-in for known-beneficial task types. [reasoning-compression handoff]

- **Tool output compression is slightly net-positive (+4pp REPL overall)**: Controlled A/B test (100q ON vs 99q OFF, 5 suites, WS-3 bug fixed) showed compression helps math (+25pp, noise reduction) but hurts hotpotqa (-25pp, retrieval context lost). Coder/general/gpqa near-neutral. Default kept ON. The test also exposed a routing bug (WS-3): `routing.py` hardcoded `task_type="chat"` causing 100% web search in Arm B -- fixed with role-to-task_type derivation. [bulk-inference-campaign.md]

- **Risk signal does not predict escalation need**: Package B risk distribution analysis (2,433 decisions) found low-risk prompts escalate MORE (64.4%) than high-risk prompts (50.0%), counterintuitively. However, the high-risk sample was tiny (n=16), too small for reliable conclusions. The RI-10 canary window has been extended to 2026-04-27 to accumulate at least 50 high-risk samples. [bulk-inference-campaign.md]

- **OPSDC's length ratio is a free difficulty signal**: Comparing output length with and without a conciseness prompt yields a difficulty estimate at zero additional cost. Large ratio = easy (compressible); small ratio = hard (reasoning is load-bearing). Alternatively, just add a conciseness instruction: short output = easy, long output = hard. [intake-110#03](https://arxiv.org/abs/2603.05433)

- **Explicit word limits outperform vague conciseness**: intake-276 deep-dive revealed that "be concise" prompts are the weakest tested form. Explicit numeric limits (e.g., "answer in under 15 words for factual questions") based on CCoT's 30-60 word sweet spot significantly outperform open-ended brevity instructions. Worker prompts have been upgraded accordingly. [reasoning-compression handoff]

### Methodological Taxonomy of Learned Routers (2026-04-26 — Trinity deep-dive)

The cost-aware-routing literature now divides cleanly into **four methodological classes** of learned router. Tracking these explicitly so design discussions can place new proposals on the map. Chapter 08-cost-aware-rewards in `epyc-inference-research/docs/chapters/` is queued for an update reflecting this (P19.7 in `routing-and-optimization-index.md`).

| Class | Representative | Training | Action space | When applicable |
|---|---|---|---|---|
| RL-trained end-to-end | xRouter (arxiv:2510.08439, Salesforce 2025), Router-R1 (arxiv:2506.09033) | DAPO / GRPO with cost-aware reward; 7B router; multi-GPU | (model) | Cloud routing with API-cost reward; not CPU-feasible |
| Preference / matrix-factorisation | RouteLLM (arxiv:2406.18665, LMSYS ICLR 2025) | Preference data; matrix factorization or BERT classifier | Binary strong/weak | Two-model routing with preference data |
| Backprop on contrastive / decision-aware loss | DAR-2/3/4 (this stack), SPO+, bilinear scorer | Closed-form gradient on contrastive Q or SPO+ surrogate | (model) | When labelled routing decisions are available; CPU-feasible |
| **Black-box ES against task fitness** (NEW 2026-04-26) | **Trinity (arxiv:2512.04695, ICLR 2026, Sakana AI)** | sep-CMA-ES on terminal binary reward; no labels, no gradients | (model, role) decoupled | When labels do not yet exist (cold-start); when loss is block-ε-separable; CPU-feasible at 10K-param head |

**Trinity (intake-474)** is the canonical example of class 4. Reports 86.2% on LiveCodeBench v6 (claimed coordinator-system record), 21.9% mean relative-error reduction over 2nd-best multi-agent baseline. **Crucial for class-3 vs class-4 choice**: Trinity's REINFORCE ablation collapses to 0.253 LCB vs 0.615 for sep-CMA-ES at the same budget — pure policy gradients drown in off-block noise on block-ε-separable losses. The block-ε-separability of *our* routing landscape is testable (LRC P4.2) and gates whether class-4 ES becomes a viable cold-start trainer for our setup. Deep-dive: [`research/deep-dives/trinity-evolved-llm-coordinator-methodology.md`](../research/deep-dives/trinity-evolved-llm-coordinator-methodology.md). [intake-474]

### Offline Quality-Oracle Labels & Method-Selection (2026-06-20)

- **The live "quality" reward term is binary, and the only graded path is disabled** (verified in code). `q_reward.py` maps an outcome to a fixed three-level ladder — success=1.0 / partial=0.3 / failure=-0.5 — then applies a cost penalty; there is no continuous answer-quality term. The only graded path, ClaudeAsJudge, is off (`claude_as_judge.enabled: false` in `model_registry.yaml`; chapter-08 lists it under Future Work). Anything downstream wanting a fine-grained "how good was this answer" signal has nothing to read but a 3-level ladder, which collapses two genuinely-different "partial" outcomes into one value. [deep-dive](../research/deep-dives/2026-06-20-avb-offline-reward-stack.md)

- **A tiny CPU reference-grounded MSE regressor is a candidate offline quality oracle (AVB stack)**: a pointwise (not Bradley-Terry) sentence-transformer scorer — 22M MiniLM or 66M DistilBERT, meanmax-pooled + linear head, MSE on `"{reference} [SEP] {response}"`, two-stage finetune (freeze then unfreeze last 3 layers, differential LR head 5e-4 / encoder 5e-5). It is CPU-trainable and CPU-servable, fitting the hardware constraint exactly. Self-reported (external, observation-only) ~0.72 Spearman MiniLM / ~0.76 DistilBERT vs 0.44 RewardBert, plus a published 22M checkpoint (`neuraltxt-reward-tiny`) and a 22,423-row `(reference, response, score)` dataset. [deep-dive](../research/deep-dives/2026-06-20-avb-offline-reward-stack.md), [intake-706], [intake-716], [intake-717], [intake-719]

- **This is OFFLINE-only — a label-generation oracle, never a live router**: a reference-grounded scorer is by construction only computable where a reference exists, and references live only in the seeding/eval path (`seed_specialist_routing.py`, `debug_scorer` expected-fields) — the live chat pipeline carries no `expected_answer` plumbing. So its scope is offline graded-label generation and eval scoring, not a live quality gate and not a live substitute for ClaudeAsJudge (which is reference-free). Its concrete home is the Phase-6 frontdoor verifier debiasing (NEXT-A2/A3 in `learned-routing-controller.md`): the verifier was trained on a policy-biased Q/outcome label, and NEXT-A asked for a `final_task_quality_score` from a quality oracle independent of the Q-update loop — a reference-grounded scorer not derived from the TD loop is exactly that independent label. Do not propose it under `decision-aware-routing.md` or `retrain-routing-models.md` (both expansion-FROZEN). [deep-dive](../research/deep-dives/2026-06-20-avb-offline-reward-stack.md)

- **Synonym/paraphrase blindness is the load-bearing adoption risk**: the published checkpoint catches only ~3% of synonym swaps — a correct-but-reworded answer is frequently scored low, a systematic false-negative against our often-verbose specialist outputs. Dataset provenance (judge, rubric, source models behind `orig_score`) is undocumented. A paraphrase + confound stress test is mandatory before adoption; a paraphrase-blind oracle is worse than the honest binary ladder. All magnitude numbers are self-reported observations, never decision-gating. [deep-dive](../research/deep-dives/2026-06-20-avb-offline-reward-stack.md)

- **Typed-judge method-selection ideas (OpenRouter Fusion → P21.B, GATED not-built)**: the Fusion Mixture-of-Agents server tool yields three `n`-free portable ideas for the still-gated method-selection axis (the "which test-time technique, above role-routing" item, P21.B; it has no body section in the routing index — it lives in the OptiLLM deep-dive and `program.md`): (1) a **typed judge schema** emitting structured deliberation over fixed fields (consensus / contradictions / partial_coverage / unique_insights / blind_spots) instead of a naive merge or majority vote — a single typed-JSON judge call needs no multi-sampling; (2) **model-discretionary invocation** with a `tool_choice: required` operator override (a policy/flag surface); (3) **recursion-depth bounding** — one deliberation call per turn, no panel-inside-a-panel (a counter/guard). Fusion itself is SaaS over frontier APIs (governs deploy, not analyze); the self-hostable MoA analogue is OptiLLM (intake-601). The parallel panel underneath is the already-documented `n`-degraded MoA path (llama.cpp lacks `n`, falls back to sequential generation) — only the judge contract + invocation policy + recursion bound port cleanly. [optillm deep-dive](../research/deep-dives/optillm-test-time-techniques.md), [intake-712], [intake-714]

## Updates — 2026-04-28

### New findings (BaRP + LLM Bandit + design-space landscape)

- **Bandit-feedback training pattern (BaRP, intake-495, arxiv:2510.07429).** Production logs only record the chosen specialist's outcome, not counterfactuals — closes a real train/test mismatch in EPYC's routing data. BaRP solves this with REINFORCE on bandit feedback. For the EPYC stack the rationale is adopted into DAR-3 SPO+ design: convex surrogate loss with 10% epsilon-greedy exploration manufactures counterfactual data; the SPO+ surrogate avoids REINFORCE's high-variance gradient. Source: [`decision-aware-routing.md`](../handoffs/active/routing-program.md) DAR-3.

- **2-D performance-cost preference vector at inference time (BaRP).** Trained router can be modulated at test time via `ω = (ω_perf, ω_cost)` on the simplex, shifting the routing decision distribution **without retraining**. Per-tenant or per-task ω override (e.g., interactive ω_perf=0.8, batch ω_perf=0.3). Calibrated cost scaling τ exposed as a runtime knob (env var `DAR_COST_TAU`). Implementation footprint: ~50–100 LoC across `retriever.py` selection scoring + `routing.py` ω plumbing. Adopted as **DAR-4b** — orthogonal to DAR-4 bilinear scorer; can ship independently if DAR-4 slips. Source: [`decision-aware-routing.md`](../handoffs/active/routing-program.md) DAR-4b; intake-495.

- **IRT score predictor for prompt features (LLM Bandit, intake-496, arxiv:2502.02743).** Per-prompt `(latent_difficulty, latent_discrimination)` over BGE pooled output, fitted to observed model outcomes. Discrimination scores stratify prompt selection — high-discrimination prompts separate model abilities; low-discrimination prompts are uninformative. Feeds DAR-5 (Q-value feature engineering) and LRC P4.1.3 (feature-position audit). Calibrated via Platt scaling. Source: [`learned-routing-controller.md`](../handoffs/active/routing-program.md#track-learned-routing-controller) P4.1.3 / P5.1; intake-496.

- **Model identity vectors (LLM Bandit).** Replace the hard-coded `v_model = [baseline_tps, baseline_quality, memory_cost, param_count_log, is_moe, quant_bits]` with a learned d-dim model identity vector trained jointly with the bilinear scorer. Initialized from spec features so cold-start is preserved. Adopted as **DAR-5** (~150 LoC, conditional on DAR-4). Source: [`decision-aware-routing.md`](../handoffs/active/routing-program.md) DAR-5; intake-496.

- **Methodological taxonomy of learned routers extended to four published reference points.** The class table above (RL-trained end-to-end / preference-MF / contrastive-DA / black-box ES) now has named representatives at each point: BaRP (intake-495) is the canonical bandit-feedback class-1 with 2-D ω knob; LLM Bandit (intake-496) sits at the class-3 boundary with IRT prompt features + learned model identity; Trinity (intake-474) anchors class-4; Conductor (intake-493, arxiv:2512.04388, ICLR 2026 Sakana AI) sits at class-1 with `(worker_id, NL_subtask, access_list)` action space and 7B GRPO on 2× H100 80GB. Conductor is **competitive intelligence only** — GPU-required, out of CPU stack — and informs OC-0.6 design-space comparison but is not a target architecture. Source: intake-474, intake-493, intake-495, intake-496.

- **Class-4 black-box ES is the new methodological insight.** When the routing loss is block-ε-separable and labels do not yet exist, ES outperforms REINFORCE at our scale (Trinity: 0.615 vs 0.253 LCB at matched budget). This is the unique class-4 lever and the realistic cold-start trainer for new role surfaces lacking episodic labels. Empirical block-ε-separability of EPYC's routing landscape is **testable on our own 175K-label episodic dataset** (LRC P4.2 diagnostic: full-rank vs rank-10 vs diagonal weight regularization). The diagnostic gates whether sep-CMA-ES ever becomes a viable trainer for our setup. Source: [`learned-routing-controller.md`](../handoffs/active/routing-program.md#track-learned-routing-controller) P4.2 / P4.4.

- **Closure-inflation discipline (2026-04-28).** Do not generalize "Conductor 7B GRPO is out of CPU stack" to "no learned coordinator could ever work". The four published reference points (BaRP, LLM Bandit, Trinity, Conductor) occupy distinct positions in (action-space × optimizer × scale × hardware) space; only Conductor is GPU-bound at our review-pass-quality threshold. BaRP, LLM Bandit, and Trinity are each individually CPU-feasible at the head-size scales we operate.

### Cost-side actionables added

- **DAR-3 (SPO+ + 10% epsilon-greedy)** → ~100 LoC; cost-side rationale for the convex surrogate is "no high-variance REINFORCE gradient on bandit-feedback data".
- **DAR-4b (2-D ω preference vector + cost τ)** → ~50–100 LoC; pure runtime knob, no retraining; immediate per-tenant cost steering.
- **DAR-5 (IRT prompt features + learned model identity)** → ~150 LoC; conditional on DAR-4 land.
- **LRC P4.1.3 (IRT-feature variant inside P4.1 audit)** → +1 session.
- **LRC P5.2 (cold-start IRT-stratified A/B vs on-disk full sweep)** → highest-leverage single experiment from intake-495/496; if validated, every model swap compresses from a multi-hour sweep to ~30 min.

### Open questions added

- Empirical block-ε-separability of EPYC's routing loss surface — gates whether sep-CMA-ES (Trinity-class) becomes a viable cold-start trainer for new role surfaces (LRC P4.2).
- Optimal exposure of `ω = (ω_perf, ω_cost)` and `τ` to autopilot vs production traffic — should ω be a per-request knob, a per-tenant default, or an autopilot-tuned Pareto-archive coordinate?
- Does IRT-stratified onboarding (50 prompts) actually agree with on-disk full benchmark sweeps within ≤5% on every baseline feature? If yes, model-onboarding latency drops from hours to ~30 min; if no, the onboarding pipeline must keep the full sweep.

### Cross-references

For the routing-architecture impact (tri-role axis, DAR phase plan, design-space comparison table) see [Routing Intelligence](routing-intelligence.md). For the optimizer-design-space (sep-CMA-ES vs REINFORCE vs GRPO; class-4 ES) see [Reinforcement Learning](reinforcement-learning.md).

## 2026-06-13 Update — Task Rate, Goodput, And Bloat

Fable 5 identified a cost blind spot in the live AutoPilot objective: `quality`, generated-token throughput, tier-cost proxy, and reliability can all fail to distinguish a terse correct config from a verbose correct config that consumes more wall time per task. The proposed replacement is `task_rate = questions / eval_wall_hours`, with `goodput = quality * task_rate / 3` reported as solved tasks per hour. This maps directly to cost-aware routing because the cost paid by the lab is wall time and scarce serving capacity, not tokens produced per second.

The first implementation deliberately stopped short of flipping live dominance. `task_rate_qph`, `goodput_qph`, and `tokens_per_solved_task` are now journaled as shadow telemetry, and historical replay over 656 rows parsed cleanly. The proof gate did not pass: only 1 of 5 legacy canonical T1 frontier points fell off under `task_rate_3d_v1`, and raw task-rate admitted a zero-quality high-rate point. Live Pareto dominance stays on the existing vector until the evidence-plane restart, core/version boundary, and quality-eligible replay prevent that failure mode.

Sources: [Fable 5 objective design](../handoffs/completed/fable5-findings-05-objective-design.md), [objective-task-rate-goodput.md](../handoffs/active/autopilot-program.md#track-objective-task-rate-goodput).

## 2026-06-13 Update — Stack-Prior Cost Contract

The model-stack audit found that the next routing/scoring reliability problem is not a missing optimizer; it is stale model constants. `q_scorer.py` now prefers generated stack-prior data, and seeding rewards now prefer generated stack-prior throughput with an explicit degraded path through `orchestration/model_descriptors.yaml` before the legacy static fallback table. That keeps cost-aware reward shaping aligned with the live stack when generated priors are healthy, and still preserves an auditable offline fallback when generated priors are missing.

The durable rule is that stack-dependent quantities must flow through generated `orchestration/derived/stack_priors.yaml`: throughput, memory cost, hot/warm status, context limits, quality/latency priors, and provenance. Local tables are allowed only as explicit degraded-mode fallback and must exclude retired live roles. This makes model swaps data-only: edit registry/descriptors, regenerate priors, run `stack_change_guard.py`, and fail if a live consumer still owns hardcoded model facts.

The same rule applies to learned or distilled routing artifacts. Agent-config and MemRL distillation action spaces should be compiled from live stack priors, with historical labels preserved through era metadata, rather than letting a stale role roster leak into new policies. This keeps q_scorer, seeding rewards, GraphRouter, AutoPilot journals, and future distillation datasets on one model-stack contract.

Sources: [model-stack-update-pipeline-audit.md](../handoffs/active/stack-lifecycle-program.md#track-model-stack-update-pipeline-audit), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), [progress 2026-06-19](../progress/2026-06/2026-06-19.md), [MEMRL distillation design](../docs/reference/agent-config/MEMRL_DISTILLATION_DESIGN.md).

## 2026-06-20 Update - Stack-Prior Contract Freshness

The generated stack-prior contract is now treated as a source-hash freshness contract, not just a value file. After recent stack-manifest and stack-launch source edits, `stack_change_pipeline.py check --run-promotion-gate` correctly failed because `orchestration/model_descriptors.yaml` and `orchestration/derived/stack_priors.yaml` still carried older source-artifact hashes. The canonical `stack_change_pipeline.py update` path regenerated only metadata: compile timestamp, repo commit fields, and source-artifact hashes. No role/model values changed.

The follow-up full gate passed with `summary: ok`, `guard: ok`, `guard_all_surfaces: ok`, `guard_strict: ok`, `runtime_attestation: ok`, and promotion gate `174 passed in 5.78s`. Operationally, this makes cost-aware consumers safer during non-model source changes: a stale generated contract now blocks before q_scorer, seeding, GraphRouter, launch/preflight, or operator summaries can silently rely on out-of-date stack source provenance.

Sources: [progress 2026-06-20](../progress/2026-06/2026-06-20.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `epyc-orchestrator` `e6d5ce6`.

## 2026-06-20 Update - Launch-Map Auxiliary Classification

The wrap-up manifest audit narrowed the remaining model-stack SSoT migration
queue: P1 is closed, the named P2/HIGH surfaces are either migrated,
generated, or explicitly re-audited, and `launch_maps` is now explicitly
guarded. This matters for cost-aware routing because launch maps bind role,
port, alias, context, runtime requirements, and command-argument truth before
q_scorer, seeding, and distillation consumers can trust a stack change.

Generated stack priors already carry launch entries for live llama roles such
as `frontdoor`, `worker_general`, `architect_general`, `worker_vision`, and
`vision_escalation`; the hardcoded-surface inventory remains
`consumer_surface_count=13`, `rule_count=27`. Orchestrator `471a4d2` adds the
missing reverse guard: launch-manifest targets without generated live priors
now fail unless they are covered aliases whose primary role is live, embedding
services that are manifest-owned auxiliaries, or the explicit warm
`worker_fast` legacy worker-pool candidate.

The no-inference stack-change promotion gate passed after this change (`174`
tests) and `stack_change_pipeline.py check --run-promotion-gate` returned
`summary: ok`. Treat `launch_maps` as a guarded/re-audited surface now; do not
reopen already-audited routing/scoring consumers without a new duplicated
model, role, serving, or runtime fact.

Sources: [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), [progress 2026-06-20](../progress/2026-06/2026-06-20.md), `epyc-orchestrator` `471a4d2`.

## 2026-06-20 Update - Economic Ledger Digest Wiring

The economic-ledger frontier (F7) now surfaces lab-real costs — operator-minutes and cloud-API dollars per decision — alongside the local quality x speed objective, closing a blind spot the out-of-credits halt exposed. The ledger aggregates existing logs only (no new telemetry): cloud spend by purpose from `planner_archive.jsonl`, local inference-hours by consumer summed from `eval_wall_s`, and operator decision throughput from gated-row state changes and halt->resume latencies. The W2 digest wiring is live in orchestrator code (`a64e88ff`, `ae4d3410`): the nightly digest's `_economics_section()` renders total cloud spend, planner monthly projection vs threshold, and operator gate-latency rule state.

Two operator-review-only standing rules (W3, `orchestration/economic_rules.yaml`) connect cost back to routing investment: planner cloud spend over threshold raises the planner-distill priority, and median operator gate-latency over 3 days argues for a prepared-evidence one-click decision-queue surface. The 2026-06-06 weekly report already trips the planner-spend review at a projected $410.75/month against a $250.00 threshold. These are reporting numbers feeding monthly decisions, labeled by estimation method per MEASUREMENT.md, not decision-gating attestations.

Sources: [Frontier F7 — Economic Ledger](../handoffs/completed/frontier-f7-economic-ledger.md), `epyc-orchestrator` `a64e88ff` / `ae4d3410`.

## Actionable for EPYC

### Implemented (Production)

- **Q-scorer with sweep-verified TPS baselines**: Calibrated quality scoring for routing, using benchmark-derived throughput baselines per model/quant combination.
- **Difficulty classifier** (`difficulty_signal.py`): 7 regex features producing 3-band classification. Shadow mode with recalibrated thresholds (0.15/0.35 for ~40/40/20 split).
- **Band-adaptive token budgets**: `_repl_turn_token_cap()` returns 1500/3500/7000 by difficulty band when enforce mode is active. Derived from overthinking efficiency metrics.
- **Conciseness prompting with explicit word limits**: Format-specific limits on worker_general.md (MC: letter+1 sentence, factual: under 15 words, open: under 60 words) and worker_math.md (MC: letter+1 sentence, numeric: under 50 words, proof: under 100 words). Architect has aggressive "<150 tokens" limit. Coder uses "code only".
- **N-gram loop detection**: `detect_think_block_loop()` catches repetition within reasoning traces.
- **Reasoning length alarm**: `_check_reasoning_length_alarm()` cancels and re-generates when think blocks exceed 1.5x band budget. Double-gated (feature flag + enforce mode), retry includes conciseness nudge.
- **Answer-tag stop sequences**: `<answer></answer>` XML tags with `</answer>` in stop sequences eliminate post-answer rumination loops across all benchmark prompts.
- **OAA metric**: `eval_metrics.py` with alpha-penalized excess token scoring and per-token intelligence metric for benchmark evaluation.

### In Progress

- **Difficulty signal validation at new thresholds (FAILING)**: Original 0.3/0.6 thresholds yielded 92% easy / 0% hard -- useless. Recalibrated to 0.15/0.35 for ~40/40/20 split. However, Package B large-sample validation (2,433 routing decisions, 2026-04-09) showed NO predictive spread: escalation rates are flat at 62.2%/60.7%/62.2% across easy/medium/hard bands. The difficulty signal at current thresholds does not differentiate routing needs. Recommendation: re-examine feature weights or add semantic features before moving to enforce mode. [bulk-inference-campaign.md]
- **SEAL control vector generation for Qwen3-32B**: Contrastive pair generator (80 problems) and evaluation script (scaling sweep at 0.3/0.5/0.7) prepared. Awaiting model servers. Works via existing `--control-vector` flag in llama.cpp on dense models. Blocked on Qwen3.5 hybrid SSM (no `build_cvec()` in `qwen35.cpp`).
- **Autopilot GEPA integration**: GEPA evolutionary prompt optimization now runs 30% of PromptForge trials via `OrchestratorGEPAAdapter`. 35x fewer rollouts than GRPO. Comparing acceptance rates against LLM mutation in AR-3 journal.

### Planned

- **Enforce mode activation**: Route easy problems to worker tier (fast, cheap), hard problems to architect tier (expensive, accurate). Requires validated difficulty signal at new thresholds.
- **Direct-mode-first routing**: Based on Omega findings, default routing should prefer direct generation over REPL/tool paths. Tool use opt-in only for known-beneficial types (hotpotqa, gpqa).
- **Outcome efficiency telemetry** (xi_O per band): Instrument REPL turns with total tokens, correctness, and first-correct tokens. Calibrate band thresholds until xi_O is roughly uniform (target 60-70%) across bands.
- **Information density monitoring**: Track token-level log-probabilities during generation. Rolling surprisal below 0.2 nats for 50+ consecutive tokens indicates filler. Start with post-hoc analysis before real-time stopping.
- **Surprisal-based adaptive stopping** (Phase 3, research-grade): If information density monitoring shows a clear filler detection signal, replace token cap entirely with content-aware stopping. The CIB framework predicts this should be strictly better than any fixed budget.

### Not Actionable

- **CIB semantic token cost training**: Requires GRPO training with frozen language model prior on GPU. Theoretically optimal but requires training infrastructure we do not operate.
- **FlowSteer nonlinear activation steering**: MLP ODE solve at intervention points has no llama.cpp infrastructure. Only the weaker SEAL linear baseline is deployable, and only on dense models.
- **CoLaR latent reasoning compression**: Model-level training at 1B-1.5B scale only. Incompatible with speculative decoding.
- **TALE dynamic budget estimation**: A/B test (2026-04-11) showed static word limits outperform TALE on OAA metric (static -3.48 vs TALE -5.95). Pre-pass adds latency without benefit. Deferred.

## 2026-06-15 Update — Decision-Aware Routing Stayed Frozen

- **DAR-1 replay remains the gate for any expansion beyond the current local cost-aware policy.** The Q-scorer still has the predict-then-optimize pathology, so learned routing is frozen until regret replay and per-question vectors justify a broader rollout. Sources: [decision-aware-routing.md](../handoffs/active/routing-program.md), [fable5-findings-02-impl-plan.md](../handoffs/completed/fable5-findings-02-impl-plan.md).
- **The practical CPU-feasible path is still decision-aware losses plus runtime cost weights.** Trinity anchors the black-box ES class, while BaRP/LLM Bandit-style knobs reinforce the idea that the local design surface is in decision shaping, not end-to-end router training. Sources: [decision-aware-routing.md](../handoffs/active/routing-program.md), [model-capability-descriptors.md](../handoffs/active/routing-program.md#track-model-capability-descriptors).
- **Shadow telemetry now covers task-rate and goodput, but it is not yet a live objective.** The Fable 5 objective change tracks solved-task throughput, not just token throughput, yet the old Pareto vector remains authoritative until evidence-plane replay proves the new one. Sources: [objective-task-rate-goodput.md](../handoffs/active/autopilot-program.md#track-objective-task-rate-goodput), [fable5-findings-05-objective-design.md](../handoffs/completed/fable5-findings-05-objective-design.md).

## Open Questions

- What are the recalibrated difficulty thresholds' predictive power? Package B validation (2,433 decisions) shows zero predictive spread -- escalation rate is flat across all three bands. The 7-feature regex classifier may lack sufficient signal. Options: (a) add semantic features (embedding-based difficulty), (b) use OPSDC length-ratio signal, (c) accept that difficulty is not reliably predictable from prompt alone and use runtime feedback instead.
- Does the Omega finding (tools hurt on 7/10 suites) replicate with the current orchestrator version? Specific model and tool configurations may have improved since evaluation.
- Can OPSDC's length-ratio difficulty signal be used at runtime, or is it too expensive (requires generating two responses)?
- How does TrimR interact with speculative decoding acceptance rates? Pruning reasoning tokens changes the distribution, which may affect draft model alignment.
- What is the right enforcement strategy for band-adaptive budgets -- hard truncation, soft penalty (reduced temperature), or retry with conciseness nudge? The current reasoning length alarm uses retry, but the optimal approach may vary by difficulty band.
- Is the ~5pp accuracy drop on AIME-class problems under any compression method an irreducible cost of the task structure, or can per-problem adaptive budgets (finer than per-band) recover it?
- Should the autopilot shift budget allocation from NumericSwarm to PromptForge/StructuralLab based on the finding (intake-265) that architectural changes outperform parameter tuning on broken baselines?
- Does the AVB reference-grounded MSE scorer beat the binary q_reward ladder on rank-agreement with graded ground truth on *our* seeding/eval distribution — specifically, can it separate two outcomes the ladder collapses into "partial"? And does it survive the mandatory paraphrase/synonym stress test (the published checkpoint catches only ~3% of synonym swaps)? If it systematically under-scores correct-but-reworded answers, the null disqualifies it as a quality oracle.
- Is the AVB dataset's `orig_score` (intake-717) a clean target or itself a noisy LLM-judge artifact? The judge, rubric, and source models are undocumented — verify the parquet before trusting it as a training target.
- For the GATED P21.B method-selection axis, is the typed-judge contract (consensus/contradictions/partial_coverage/unique_insights/blind_spots) worth a single judge call when the panel underneath inherits the `n`-degraded sequential-fallback cost (1-8 sequential completions on CPU)? The judge/policy/bound layer is additive over plain OptiLLM MoA; the panel is the same already-documented degraded primitive.
- Once the F7 ledger runs in a live nightly digest, does the planner-spend rule (projected $410.75/month vs $250 threshold) actually justify raising the planner-distill priority, or is the projection an artifact of the archiving window (cost fields only cover archived calls)?

## Decision-Aware Routing

The predict-then-optimize architecture of the Q-scorer has been identified as a fundamental pathology in cost-aware routing. The Q-scorer learns Q-values per model independently via TD update (`Q_new = Q_old + alpha * (reward - Q_old)`), then selects models by argmax over `selection_score = Q_value - cost_lambda * (expected_cost / cold_cost)`. This architecture separates prediction from the routing decision -- the gradient is unaware of whether a Q-value change would actually flip the routing choice.

> Source: [decision-aware-routing.md](/workspace/handoffs/active/routing-program.md)

### DAR-1: 96% Uniform Q-Values

Offline regret analysis (DAR-1, 2026-04-15) over 7,211 routing decisions confirmed the predict-then-optimize pathology empirically:

- **96% of Q-values are uniform** (spread < 0.001) -- the Q-scorer has barely learned model preferences after thousands of decisions.
- Selection score spread is non-trivial (median 0.107) but comes entirely from cost and similarity terms, not from learned Q-values.
- 25% of decisions have trivial spread (< 0.01); 75% have meaningful differentiation only via cost terms.
- 3,355 learned decisions vs 3,856 rules/classifier decisions.

The implication is stark: Q-values are decorative, not decision-driving. Cost and similarity dominate all routing choices. This explains the zero predictive spread in the difficulty signal (Package B, n=2,433) -- the upstream Q-values feeding the routing pipeline carry almost no learned signal.

> Source: [decision-aware-routing.md](/workspace/handoffs/active/routing-program.md) DAR-1

### SPO+ Formulation

Decision-aware learning aligns training with the routing DECISION rather than prediction accuracy. The SPO+ (Smart Predict-then-Optimize) loss provides a convex surrogate with closed-form gradients:

```
L_SPO+ = sum(max(0, 2*c_hat[j] - c_true[j])) - c_hat[i*] + c_true[i*]
```

where `c_hat` = predicted costs, `c_true` = true costs, `i*` = true optimal model. The gradient is zero when the routing decision is already correct -- learning signal only flows when the prediction would lead to a wrong decision. Because the EPYC action space is trivially small (N=3-5 models), the intractability concerns from the operations research literature (differentiating through LP/MIP solvers) do not apply. SPO+ and contrastive losses are cheaper than the current TD updates.

DAR-3 (planned) will implement SPO+ with 10% epsilon-greedy exploration routing to accumulate the counterfactual data needed for decision-aware training.

> Source: [decision-aware-routing.md](/workspace/handoffs/active/routing-program.md) DAR-3

### Contrastive Q-Score

DAR-2 (implemented, 2026-04-15) adds a contrastive adjustment to the Q-scorer reward signal. The `_compute_contrastive_adjustment()` method in `q_scorer.py` retrieves top-10 similar routing memories, compares the selected model's Q-value against alternatives with learned Q-values, and computes a bounded adjustment (max +/-0.1, margin=0.05) that sharpens the decision boundary between models. The adjustment is zero when ranking is already correct with sufficient margin. It skips the 96% of memories at default Q=0.5 (unlearned) and only fires when alternatives have real learned Q-values. Gated by `CONTRASTIVE_Q_UPDATES` feature flag (ON by default).

> Source: [decision-aware-routing.md](/workspace/handoffs/active/routing-program.md) DAR-2

### Bilinear Model-Feature Scorer (Zero Cold-Start)

DAR-4 (planned) replaces per-action Q-value tables with a bilinear scorer: `Q(prompt, model) = sigmoid(v_model^T W v_prompt + b)`. Model features are already available in `ScoringConfig` (baseline_tps, baseline_quality, memory_cost, param_count_log, is_moe, quant_bits). When a new model joins the fleet, its features are known from specs -- no routing history is needed for cold-start. This eliminates the current bootstrapping problem where new models receive default Q=0.5 until enough traffic accumulates.

> Source: [decision-aware-routing.md](/workspace/handoffs/active/routing-program.md) DAR-4

### Validation Campaign

Package I in the bulk inference campaign consolidates the decision-aware routing validation tasks: I1 (DAR-3 SPO+ exploration with sustained traffic for counterfactual data), I2 (DAR-4 bilinear scorer A/B test against per-action Q-tables), and I3 (EV-5 ThinkPRM-1.5B for T2 process verification). I1 is highest priority as it generates the counterfactual data needed for all downstream decision-aware training.

> Source: [bulk-inference-campaign.md](/workspace/handoffs/active/eval-tower-program.md#track-bulk-inference-campaign) Package I

## 2026-07-05 Update — CoT Scaffold Falsified in Both Regimes; Verifier/Selector Is the Forward Path

> **Review flag (project-wiki writer-evidence policy):** model-compiled, not adopted until human or measured review. Every GPU number in this section is an OBSERVATION per MEASUREMENT.md (single MI210, serial, contended host, single-sample seed=42, no `P-GPU-1` protocol) — usable for direction, never decision-gating.

### The lane and its objective

The GPU CoT-scaffold sidecar lane (opened 2026-07-04 out of the Fable-5 distillation intake, entries 773-778) tested the most direct cost-aware-routing bet available with the MI210: have a small fast GPU reasoner generate the chain-of-thought and inject it into the expensive CPU beneficiary, so reasoning tokens move off slow CPU decode. Two objective corrections landed before the verdict:
- **The value metric is NOT "scaffold beats nothink on average tokens."** Operator reframe: an accuracy-vs-token feature is gated by **rescue rate on tasks the cheap path FAILS** (with a 0-regression gate) — completing at 3x tokens beats failing at 1x; token-normalized averages bury the rescues (memory `feedback_accuracy_token_tradeoff_rescue_metric`).
- **The formal objective — minimize blended GPU+CPU wall-clock s.t. quality >= quality-parity(ownthink) — is autopilot's EXISTING objective, not a new one.** Verified: `safety_gate.objectives() = (quality, speed, -cost, reliability)` is a 4D Pareto and `q_reward.compute_reward` already penalizes wall-clock only on correct answers (= minimize-cost-subject-to-correctness). Any reasoning lever therefore registers as a `capability_registry` prompt-kind LEVER beside `per_role_enable_thinking`, evaluated by the existing Pareto + episodic gating — the work is never building a parallel cost optimizer.

### The falsification (single-shot injection, both regimes)

Rescue-rate experiment, suite `mode_advantage_hard` (60q, nothink unsaturated at 41/60), rescue metric + 0-regression gate, observation-grade:

| pairing | regime | result |
|---|---|---|
| 4B-Thinking → 35B-A3B-Q8 | gen << beneficiary | 0 rescues / 9 regressions / net −9 |
| Qwable-v1 (35B distill, IQ4) → 35B-A3B-Q8 | gen ≈ beneficiary | 2 rescues / 4 regressions / net −2 |
| Qwable-v1 → gemma-4-26B (format-native) | gen > beneficiary | 1/21 rescue (5%) / 4 regressions / net −3 |

**Mechanism: transplanted reasoning does not transplant capability** — a pre-made trace neither unlocks tasks the receiver fails nor is cost-free (occasional derail), independent of the strength ordering. The CPU-cost mechanism itself works (scaffold beneficiary 641 tok/q vs nothink 1071 = −40% CPU decode) but at a quality loss. The **recursive/self-debug loop** — the hypothesized rescue for the weak-generator case via execution-feedback self-correction — was then also measured weak: 35B on bigcodebench 60q, write→execute→feed-error→revise, MAX_ITERS=3, rescued **2/47 = 4%** with a **flat** effort curve (both rescues at iter 2, none at 3), matching the RL-ceiling result (arXiv:2504.13837 — self-refinement is bounded by base pass@k). Caveat: bigcodebench is library-API-heavy (knowledge gaps, not reasoning); a GPQA reasoning-diagnostic (nothink vs ownthink vs scaffold) is in flight to test the distribution objection. The path to the verdict is itself a methodology lesson: three successive "scaffold wins" headlines each died to a baseline cleanup (suite saturation → a `-c 8192` rope-scaling artifact that suppressed nothink → a `-fa off` misconfig that made the generator look too slow).

**Literature cross-check confirms the negatives are field consensus**, not a local artifact: transplanted reasoning is a "capability amplifier, not a substitute" (arXiv:2605.28913); small-model plans drop a larger executor below its own baseline (arXiv:2506.11578); reasoning is elicited, not installed (LIMO 2502.03387, s1 2501.19393); below ~3-7B long-CoT actively hurts (arXiv:2502.12143 — the fable5-distilled 4B sits at that boundary).

### What survives, and the pivot

Two components stand IF an injection mechanism is ever revisited: **distillation adds value** (Qwable fixed 9 of the vanilla 4B's derails; net −2 vs −9) and **format-native reasoning-slot injection** is the correct cross-model delivery primitive (+11pp/0-regressions vs a literal foreign `<think>` tag at −18.5pp; context-side detail in [context-management.md](context-management.md)). Fork-4 resolved: external generators only, in-house reasoner build PARKED.

**The forward path is VERIFIER/SELECTOR best-of-N** — the one published mode where a reasoner helps another model that sidesteps the transplant problem entirely: the GPU reasoner does *its own* task, grading/ranking the beneficiary's N candidates. Evidence base: GenRM (arXiv:2408.15240, best-of-N 5%→45%, 73%→93%) and GenPRM (arXiv:2504.00891 — a 1.5B generative PRM beats GPT-4o as a judge; 7B beats 72B). It fits the GPU-reasoner + CPU-beneficiary topology, is testable **entirely on GPU** by hosting the beneficiary on-GPU and artificially rescaling its t/s to sweep the CPU-cost pivots, and plugs into the existing EV-9 DRACO/MindDR scorer. Operator-approved as the recommended next GPU-reasoner experiment. The reframed GPU-reasoner role: (1) standalone routing target for reasoning-heavy tasks; (2) verifier/selector over CPU-model outputs; (3) offline CoT data-gen for fine-tuning CPU models.

### The reasoning-effort axis (routing framing)

Loop-depth is a "reasoning effort" knob — the local analog of cloud `reasoning_effort`/thinking budgets. This unifies `{nothink → think-budget → single-shot scaffold → loop-depth → model-escalation}` on ONE effort axis, exposed as an operator flag plus an autopilot per-task-class tunable through the existing 4D-Pareto + per-request-reasoning-budget plumbing. Even negative runs yield calibration data (the rescue-vs-effort curve, flat here). This is the routing-side consolidation of what this page previously tracked as separate levers (band budgets, think-mode toggles, escalation).

Adjacent multi-sample pattern (2026-07-02 intake, [reasoning-compression.md](../handoffs/active/context-and-token-economy.md#track-reasoning-compression)): SPIRAL-style **recursive self-aggregation** — sample N parallel traces, then a prompted aggregation trace — is the training-free multi-sample-selection complement to the verifier/selector pivot (worker/coder tier only, `-np >= 2`; any test must carry a same-compute majority-vote control since aggregation gains often reduce to sample-count scaling).

Related but owned elsewhere: the same MI210 campaign converged the MTP-on-GPU-MoE flip-flop (~neutral at production temperature; never A/B spec-dec at temp 0 — greedy inflates draft acceptance) — that angle lives in [speculative-decoding.md](speculative-decoding.md).

### The reasoning-effort ladder gets its first real measurements (2026-07-20→24)

The framing above predicted a `{nothink → think-budget → single-shot scaffold → loop-depth → model-escalation}` effort axis; the architect-candidate GPU bench then measured its two cheapest rungs directly, plus discovered a third, previously-uncounted axis. **The accuracy lever is the PROMPT, not the native `<think>` channel**: on identical GPQA-Diamond items with `enable_thinking=false` in both arms, allowing CoT in `content` ("reason step by step, then answer" vs "answer with the letter only") is worth **+32.0pp** (52.0%→84.0%, McNemar p=8.6e-04) at 4× the tokens — and this result independently validated the harness (84.0% sits within noise of the model's vendor-published 86.0%). By contrast the native `--reasoning on` channel, unlimited, **loses** for both tested models (−16pp to −36pp) — not from a reasoning deficit but from a **non-termination tail** (18–50% of items burn the entire token budget inside `<think>` and emit zero content); a `--reasoning-budget N` force-close recovers to parity with `<think>` off at ~1.6–3× tokens instead of 6×. **Effort levels must be certified per (model, quant), never inherited or role-indexed** — the non-termination severity alone varies 18% vs 50% between two models on the same suite, mirroring the spec-dec-depth and repetition-penalty invariants elsewhere in the stack (see [Speculative Decoding](speculative-decoding.md), [Quantization](quantization.md)). [reasoning-effort-levels](../handoffs/active/context-and-token-economy.md#track-reasoning-effort-levels), [architect-model-selection-bench](../handoffs/active/model-evaluation-queue.md) §R2

**A third, previously-invisible axis surfaced: `max_tokens` (completion budget) as a silent quality lever, independent of both the prompt-effort and native-thinking axes.** On a hard, non-saturated suite (`olympiadbench_hard`), a model that can solve 76.9% of items when allowed to finish scored only 50.0% overall because 46% of responses were truncated mid-derivation by the token cap — a ~57pp swing driven purely by budget, not capability. Because every production role runs with an effective completion ceiling, any role whose ceiling sits below its model's accuracy "knee" is **silently losing quality on hard tasks** in a way that looks like a wrong answer, not a truncation, in aggregate metrics. The proposed router extension (**TB-6-ROUTER**, gated on the GPU joining the serving stack) treats `max_tokens`/`reasoning_budget` as a per-request tunable the router sets from assessed task complexity, jointly with an admission-control constraint: KV per slot scales linearly with the budget and is strongly per-architecture (a dense 27B costs ~2.4× the KV/slot of the MoE arms at the same context), so budget selection and concurrency admission are one coupled scheduling problem, not two independent knobs. [reasoning-effort-levels](../handoffs/active/context-and-token-economy.md#track-reasoning-effort-levels) §Token-budget study

## 2026-08-16 Update — Two additions to the effort ladder: a harness rung, and what a role swap costs when its quality gate is declined

### A. The effort ladder has an unmodelled rung: the harness itself

The `{nothink → think-budget → single-shot scaffold → loop-depth → model-escalation}` axis this page
consolidated in 2026-07 treats the harness a request runs through as fixed substrate. External
evidence suggests that is the wrong default.

**EXTERNAL claim, not ours.** `intake-1140` (HarnessOpt-Bench, arXiv 2608.06301v1, Scale AI —
unrefereed nine-day-old preprint, credibility `3/6`), dive-verified against the primary source on
2026-08-15. Its Table 3 is a controlled swap in which the *target* harness is the only variable (same
dataset, partition, rounds and target model): OfficeQA `0.341 → 0.734`, BrowseComp-Plus
`0.462 → 0.701`, Terminal-Bench `0.241 → 0.607`, GAIA `0.000 → 0.508`. Normalizing those to gain and
comparing against the best of **111** frontier-optimizer runs — arithmetic **our dive performed and
the paper never states** — the best off-the-shelf harness is statistically unresolved from the best
optimizer run on three of four tasks, and beats every optimizer on Terminal-Bench by about 3.6 of the
paper's own noise-floor bands.

**Cost reading**: changing harness can be worth about as much as an entire frontier-model
optimization campaign, at essentially zero marginal token cost — which places a harness rung at least
alongside the model-escalation rung at the expensive end of the ladder, rather than below it.
**Do not** cite this entry's headline (*"model choice has a larger effect than coding-harness
choice"*, `0.142` vs `0.079`, ~`1.8×`) as a routing or cost result: that contrast varies the
**optimizer's own coding agent**, not the target harness, and reads backwards. Cite
`intake-1140#record`. No EPYC measurement exists on this axis and none is proposed — the entry is
filed record-only, no task, no build. Routing-side framing:
[Routing Intelligence](routing-intelligence.md).

### B. The first role swap decided without a comparative quality gate

The Qwen3.8-27B → Qwen3.6-27B refresh for `architect_general` + `coder_escalation` (staged 2026-08-14,
registry swap still pending) is the first role change in this stack justified **without** running the
comparative quality gate. The operator declined it explicitly — *"quality will improve certainly"* —
on the grounds that a same-day release refresh is cheap to stage. Three consequences are worth
carrying as cost-of-evidence lessons:

1. **The declined evidence was re-labelled, not omitted.** The candidate surface ships the
   coding-ladder cell as `operator-declined — deferred`, never blank: a blank cell reads as
   *unmeasured* to a downstream consumer choosing between arms, which is a different — and cheaper —
   claim than *declined*. The deferred ladder is the same recipe already in use (LCB-hard n=53 /
   BCB-hard n=90 / SWE-40 n=40).
2. **The throughput step survived the declined gate on purpose.** It "exists to record the serving
   baseline, not to gate the decision" — the swap was expected to be throughput-neutral (dense,
   bandwidth-bound), so its measurement value is a baseline for later comparison, not a decision
   input. That is the correct disposition for a measurement whose decision has already been made
   elsewhere: keep it, and say why it is being kept.
3. **The uplift arrived anyway, from a different instrument.** The architect bench measured it a day
   later (2026-08-15, MEASURED here): mmlu_pro 56.7%, gpqa_diamond 42.4% (letter) / 81.3% (CoT),
   aime25 **76.7%**, olympiadbench_hard 47.1%; humaneval 96.3%, BCB-hard 31.1%, LCB-hard **52.8%**
   against the stock arm's 45.3%, SWE-oracle 39/40 single-shot with two hard tool-using instances
   deferred to the agentic rung. So the banked uplift is real on LCB-hard and aime25 and near-parity
   elsewhere. The lesson is *not* that the gate was unnecessary — the evidence came from another
   instrument, and had it not, the swap would have shipped on an assertion.

**The gpqa split is this page's own lever, re-observed on a new model.** `42.4%` letter-only vs
`81.3%` with CoT allowed in `content` is a **38.9pp** gap on identical items — the same prompt-effort
lever measured at +32.0pp (52.0%→84.0%, McNemar p=8.6e-04) in the 2026-07-24 ladder above. A role
swap judged on a letter-only harness would have understated this arm by roughly that margin. Effort
levels stay certified per (model, quant); the harness/prompt shape is not a property of the
benchmark, it is a cost-and-quality decision the router makes.

## 2026-08-25 Update — Provider image-billing asymmetry: a time-pinned external cost shape (OCC-2)

**Confidence: external, time-pinned.** This is a provider-pricing reference, not a measurement claim
under MEASUREMENT.md. Every cell was re-verified against primary provider docs on 2026-08-25, and the
table can silently go stale — it already has (below).

The OCC-2 record ([optical-context-compression.md](../handoffs/completed/optical-context-compression.md))
was created independent of the bitmap-frame-compression question (OCC-1): the asymmetry is a
cost-aware-routing input in its own right. Per provider, as of 2026-08-25:

- **Google Gemini 3.x** bills a **fixed per-image budget at any pixel size**, keyed only by
  `media_resolution` (LOW 280 / MEDIUM 560 / HIGH 1120 / ULTRA_HIGH 2240 tokens per image; default
  HIGH). The one flat-rate reader: **larger frames are free characters** — pack text up to the
  model's pixel/request limits.
- **OpenAI (gpt-4.1 / gpt-5.x vision)** bills **area-proportionally** (32×32 px patches × a per-model
  multiplier 1.2×–2.46×; gpt-5.6 default bills raw patch count with no cap). Larger frames never
  help: cost scales with area.
- **Anthropic (Claude 4.7+, high-res tier)** bills patch-based visual tokens (⌈w/28⌉×⌈h/28⌉) under a
  hard per-image cap (high-res 2576 px / 4784 tokens). Bigger frame = more tokens, never free.
- **Kimi (kimi-k2.6 / k3)** bills **dynamically, resolution-proportional**, docs recommend ≤4K; the
  previously-cited 1792 px downscale is **not** in current Kimi API docs — unverified as of 2026-08-25.

**The staleness caveat is demonstrated, not hypothetical**: the Anthropic cell's tile formulation in
the upstream note (768 px tiles @ 1600 tokens, 100-tile cap) is gone from current docs. Every cell
carries its as-of date and source; re-verify against the cited source before any decision consumes
these numbers.

**Consumer, and the boundary on it**: this is a per-provider cost-shape prior for the live
cost-aware-routing surface in [decision-aware-routing.md](../handoffs/active/routing-program.md)
§DAR-4b — the inference-time preference vector `ω_cost` and cost-scaling `τ` at the retriever
selection score — **if and only if** a hosted vision reader (Gemini/OpenAI/Anthropic/Kimi) ever
enters the routing pool. Nothing consumes it today. For local readers (OCC-1's actual subject) image
billing is irrelevant: their cost is tokens-decoded, not billed input.

### Source References (2026-08-25 OCC-2)

- [optical-context-compression.md](../handoffs/completed/optical-context-compression.md) — the OCC-2 Record (billing-shape table, per-provider verification status, staleness caveat, consumer pointer).
- [progress 2026-08-25-mainA-rtg53.md](../progress/2026-08/2026-08-25-mainA-rtg53.md) — per-claim verification against primary sources and the DAR-4b consumer selection (scaffold-autopilot-cost-lever rejected as consumer).
- [decision-aware-routing.md](../handoffs/active/routing-program.md) §DAR-4b — the ω/τ cost surface the table would feed.

## 2026-08-25 Update — The effort ladder's certification stamp is now (model, quant, kernel_era, template_sha); the native-`<think>` verdict amends to "tied at fair budget"

**Confidence: verified** for the validator code/tests (`0e801e68`, `2746c652`) and for the CT-5c
paired-run decomposition (60 pinned gpqa_diamond_cot pairs, v9 HIP, symmetric caps); "every
historical anti-reasoning datum is infrastructure" is the owning handoff's synthesis, recorded as
such, not a new measurement.

- **The chat template is now a calibration-voiding axis in the E-7 stamp** (extends the
  "certified per (model, quant), never inherited" invariant compiled 2026-07-24). CT-2 priced the
  void: every measured row this stack owns was captured under each model's **GGUF-embedded** template
  (`--chat-template-file` has zero occurrences in the orchestrator launcher and registry code), so a
  template swap moves every row off its measured condition simultaneously — and a template change is
  the prompt-side analogue of the intake-892 "weights change ⇒ different model" precedent. E-7 was
  amended 2026-08-23 (orchestrator `0e801e68`): `REQUIRED_CERTIFICATION_FIELDS` is now
  `(model, quant, kernel_era, template_sha)`, the bound sha read from `roles.<role>.chat_template`
  (fallback `server_mode.<role>.chat_template`), 16 tests. The first template-stamped recalibration
  ran 2026-08-22 (CT-E7): frontdoor + architect_general re-measured on the live path with template
  `1443ea9ab4bb` in the stamp; the CT-E7b master-registry propagation voided frontdoor
  `quality_pct 93` and the architect/coder `swe_verified 57.5` rows as a direct consequence (those
  rows were stamped to a model the roles no longer run).
- **The kernel-era side of the stamp was caught stale and made structural.** The E-7 ledger's
  `active_kernel_era` read `production-consolidated-v8` — a field written 2026-08-03, before the
  2026-08-11 v9 freeze; the v9 promotion never rolled it because the ledger was empty. Corrected to
  v9, and enforcement is now mechanical: `instrument_eras.yaml` cpu-kernel rows carry machine-readable
  `kernel_name` and the validator (orchestrator `2746c652`) fails the stack-change pipeline whenever
  the ledger era ≠ current era — a promotion that forgets either side fails by name (live proof: a
  forced-back v8 ledger fails with "does not match the current production cpu-kernel era
  'E9-cpu-kernel'").
- **The native-`<think>` verdict amends: at fair budget it is TIED, not worse.** CT-5c (2026-08-21,
  Qwen3.8-27B on MI210, symmetric 16,384 caps): thinking-off 85.0% vs thinking-on 86.7%, paired flips
  2:3 **in favour of thinking** (n.s.); cost +21% tokens-per-solved (4,809 vs 3,972). The same pairs
  at a 4,096 cap read 70.0 vs 63.3 — and the entire 6.7pp deficit decomposes to **truncation**:
  completed-subset accuracy 95.1 vs 94.9, truncated-on runs nearly never emit an answer line
  (truncated-T1 median think 11,078 chars vs 3,187 for completed). The 2026-07-24 ladder's "native
  `<think>` loses" (−16pp to −36pp) is now accounted for as infrastructure (loops, termination,
  templates, caps) on the models where it was measured; the accuracy lever remains the prompt
  (+32pp CoT), and posture stays thinking-off on **economics alone**: +21% tokens for n.s. quality.
  One caveat for anyone reusing the E-6 force-close recipe: the `--reasoning-budget N` /
  `--reasoning-budget-message` lever the E-6 row cites does **not exist in the frozen v9 build** —
  the tail is bounded by `max_tokens` there.

### Source References (2026-08-25 effort-ladder extension)

- [reasoning-effort-levels.md](../handoffs/active/context-and-token-economy.md#track-reasoning-effort-levels) — E-7 amendment (template_sha in the stamp), the CT-2 cross-handoff finding, the 2026-08-23 ledger-era correction and validator enforcement.
- [qwen-chat-template-evaluation.md](../handoffs/active/harness-program.md#track-qwen-chat-template-evaluation) — CT-2 calibration-void inventory (4 expensive / 5 moderate / 2 cheap), CT-5c 16K result and truncation decomposition, CT-E7/CT-E7b live-path re-stamps at template `1443ea9ab4bb`.
- [progress 2026-08-23.md](../progress/2026-08/2026-08-23.md) — CT-E7b master-registry propagation, era-enforcement follow-up (instrument_eras `kernel_name`, `2746c652`, `7fe84d9c`).
- [qwen38-27b-replace-qwen36.md](../handoffs/completed/mi210-serving-program.md#track-qwen38-27b-replace-qwen36) — the served-Unsloth-template digest row (9,993 B / `12827f24b742`) the stamps are bound to.

## 2026-11-06 Update — Agent-fleet token spend: the dispatcher era and the main-plus-subagents takeover were both expensive

Measured from raw Codex rollouts and Claude transcripts (audit `docs/reports/coordination/token-efficiency-audit-20261106.md`, cc312a985). Verdict: half right.

- The dispatcher (hs-dispatcher-v3) burned Codex at ~313M context tokens/h; one weekly budget lasted 21 h.
- The takeover regime (main plus subagents) was not cheap: ~$203/h list-price-equivalent of Claude spend, at least 42% of the Claude week in 24 h; the weekly limit was hit on 11-06 ~09:10Z.
- Three mechanisms: full-context re-send multiplied by width; an unbounded resume loop; and no model/effort passed to spawns, so every Codex spawn inherited terra/high from `~/.codex/config.toml`.
- Guards landed in 51874fcdb: explicit model/effort per spawn (refused if unresolved), 15M-token per-thread ceiling, 5400 s lease, max 12 resumes/24 h with park/unpark, quota backoff to `resets_at`, a zero-token budget meter with 50/80% alarms, 60k-context rotation, and a width cap of min(2, budget-derived). Registry default is codex gpt-6.1-sol/medium, Claude sonnet/medium. The dispatcher stays stopped until the operator ratifies two doctrine lines and the Codex week resets (11-11).
- EPYC relevance: cost-aware routing applies to the agent fleet itself, not only to the served models. Model/effort must be a property of the spawn (row > handoff > registry > default), and a budget meter with `paused_until` is the quota-blindness fix. The Claude side of the meter is not yet wired (TOKEN-CLAUDE-BUDGET-METER).

## Related Categories

- [Context Management](context-management.md) -- Compression techniques reduce context pressure, which is the primary cost driver; tool output compression is a routing-adjacent optimization; format-native injection and the transplant ceiling are compiled there from the context side
- [LLM Prompting](llm-prompting.md) -- Conciseness prompting is a tier-1 zero-cost routing optimization; controllability research bounds its effectiveness, especially on RL-trained workers
- [Context Extension](context-extension.md) -- Larger effective context windows change the cost calculus for routing by reducing the need for aggressive compression
- [Speculative Decoding](speculative-decoding.md) -- The latency-side complement to reasoning-cost routing; owns the MTP/spec-dec angle of the 2026-07 MI210 campaign (production-temperature convergence, temp-0 acceptance-inflation lesson)

## Source References

- [token-efficiency-audit-20261106.md](../docs/reports/coordination/token-efficiency-audit-20261106.md) -- the measured dispatcher-era vs takeover token spend, the three mechanisms, and the delete lens (cc312a985).
- [engineering-hygiene-backlog.md](../handoffs/active/engineering-hygiene-backlog.md) -- the TOKEN-* boxes filed from the audit and the ROWFLOW-PASS4-EMERGENCY tick.
- [backlog-churn-flow.md](../docs/guides/agent-workflows/backlog-churn-flow.md) -- the dispatcher token-guard behaviour as documented with 51874fcdb.
- [intake-1140](https://arxiv.org/abs/2608.06301) HarnessOpt-Bench (Scale AI) -- EXTERNAL, credibility `3/6`, unrefereed preprint dive-verified 2026-08-15: the controlled target-harness swap (Table 3), the published per-suite noise floor and its reading rule, the 111-run normalized-gain comparison our dive derived, and the explicit warning that the `0.142` vs `0.079` headline varies the optimizer's coding agent rather than the target harness. Cite as `intake-1140#record`; it does not inherit `intake-1134`'s ICML venue credit
- [routing-intelligence.md](../handoffs/active/routing-program.md#track-routing-intelligence) §*Research Intake Update — 2026-08-15* -- the record-only filing of the harness-as-routing-dimension finding and the correction attached to it
- [qwen38-27b-replace-qwen36.md](../handoffs/completed/mi210-serving-program.md#track-qwen38-27b-replace-qwen36) -- the operator-declined quality gate ("quality will improve certainly"), the throughput step retained as a serving baseline rather than a decision gate, and the 2026-08-15 architect-bench ladders (mmlu_pro / gpqa letter-vs-CoT / aime25 / olympiadbench_hard; humaneval / BCB-hard / LCB-hard 52.8% vs stock 45.3% / SWE-oracle 39/40)
- [gpu-candidates-surface-qwen38-update.md](../handoffs/active/model-evaluation-queue.md#track-gpu-candidates-surface-qwen38-update) -- the `operator-declined — deferred` cell convention, the deferred ladder recipe (LCB-hard n=53 / BCB-hard n=90 / SWE-40 n=40), and the presentation-vs-evidence-authority split
- [reasoning-effort-levels.md](../handoffs/active/context-and-token-economy.md#track-reasoning-effort-levels) -- the measured effort ladder: +32pp prompt-CoT lever, native-`<think>` non-termination-tail failure mode + budget-cap fix, the per-model calibration invariant, and the §Token-budget study (`max_tokens` as a silent quality lever + TB-6-ROUTER admission-control design)
- [architect-model-selection-bench.md](../handoffs/active/model-evaluation-queue.md) §R2 -- the R2a/R2b/R2c/R2d ablation runs the reasoning-effort ladder findings are measured from
- [Overthinking + Information Bottleneck](../research/deep-dives/overthinking-info-bottleneck.md) -- xi_O/xi_P efficiency metrics, CIB theory (Propositions 4.1/4.2), difficulty-adaptive budgets, surprisal-based filler detection, three compression mechanisms
- [Reasoning Compression (S3-CoT + SEER)](../research/deep-dives/reasoning-compression-s3cot-adaptive.md) -- SEER MAD-based filtering, failed-longer-than-successful finding, integration paths A-D, n-gram loop parameters
- [FlowSteer Concise Reasoning](../research/deep-dives/flowsteer-concise-reasoning.md) -- SEAL linear baseline compatibility, Qwen3.5 hybrid SSM blocker, FlowSteer MLP infeasibility
- [CoLaR Latent Compression](../research/deep-dives/colar-latent-compression.md) -- Latent compression trade-offs, not-actionable assessment
- [Reasoning Compression handoff](../handoffs/active/context-and-token-economy.md#track-reasoning-compression) -- OPSDC analysis, 3-tier approach taxonomy, TrimR/Omega evaluation results, all action items
- [Autopilot Continuous Optimization handoff](../handoffs/active/autopilot-program.md) -- 4D Pareto archive, species-based optimization, GEPA integration, safety gates
- [intake-110#04](https://arxiv.org/abs/2603.05433) OPSDC -- 57-59% compression at accuracy parity (+0.0 to +3.3pp); difficulty adaptation is emergent; length-ratio routing signal. **The v1 abstract's "+9-16 points" was revised away by the authors** (their Appendix D: the base model was mis-scored by a boxed-only grader) — do not cite an accuracy uplift from this entry
- [intake-125](https://arxiv.org/abs/2602.01982) S3-CoT -- Self-sampled activation steering; progressive curriculum; VL-D in residual stream
- [intake-126](https://arxiv.org/abs/2602.05539) FlowSteer -- Nonlinear activation steering; SEAL linear baseline; +6% accuracy at 14.5% reduction
- [intake-127](https://arxiv.org/abs/2505.17155) TrimR -- Verifier-based inference-time pruning; valuable on hard tasks, irrelevant on easy
- [intake-128](https://arxiv.org/abs/2509.14093) SEER -- Best-of-N + MAD filtering; N=3 saturation; 73-97% loop elimination
- [intake-129](https://arxiv.org/abs/2505.17813) short-m@k -- Parallel generation with early stopping; 34.5% more accurate than longest chains
- [intake-130](https://arxiv.org/abs/2412.21187) Overthinking analysis -- 50-70% token waste; inverse difficulty allocation; distinctness ratio decay
- [intake-133](https://arxiv.org/abs/2603.08462) CIB theory -- Formal unification of budget forcing; Pareto-dominant compression; semantic token cost
- [intake-134](https://arxiv.org/abs/2505.16552) CoLaR -- Latent reasoning embeddings; 2-5x chain reduction; speculative decoding incompatibility
- [intake-276](https://arxiv.org/abs/2604.00025) Brevity constraints -- Explicit word limits outperform vague conciseness instructions
- [Decision-Aware Routing](/workspace/handoffs/active/routing-program.md) -- DAR-1 regret analysis (96% uniform Q-values), DAR-2 contrastive Q-score, DAR-3 SPO+ formulation, DAR-4 bilinear model-feature scorer
- [Bulk Inference Campaign](/workspace/handoffs/active/eval-tower-program.md#track-bulk-inference-campaign) -- Package B validated findings: difficulty signal has no predictive spread at 0.15/0.35, risk signal counterintuitively anti-correlated with escalation (n=16 high too small), tool A/B compression slightly net-positive (+4pp), WS-3 routing bug fixed; Package I consolidates DAR-3/4 + EV-5 validation
- [Model Stack Update Pipeline Audit](../handoffs/active/stack-lifecycle-program.md#track-model-stack-update-pipeline-audit) -- stack-prior consumer contract for q_scorer/seeding cost priors, degraded fallback policy, and data-only model-swap guard.
- [AVB Offline Reward Stack](../research/deep-dives/2026-06-20-avb-offline-reward-stack.md) -- tiny CPU reference-grounded MSE answer-quality regressor as an OFFLINE quality-oracle label source; binary q_reward ladder + disabled ClaudeAsJudge gap (code-verified); NEXT-A2/A3 verifier debiasing anchor; paraphrase-blindness risk; self-reported metrics are observations only. [intake-706], [intake-716], [intake-717], [intake-719]
- [OptiLLM & Test-Time-Compute Techniques](../research/deep-dives/optillm-test-time-techniques.md) -- method-selection axis home (P21.B, GATED/not-built); OpenRouter Fusion typed-judge schema + model-discretionary invocation + recursion-depth bounding as `n`-free portable ideas; OptiLLM as self-hostable MoA analogue; `n`-degraded panel caveat. [intake-601], [intake-712], [intake-714]
- [Frontier F7 — Economic Ledger](../handoffs/completed/frontier-f7-economic-ledger.md) -- cost ledger (cloud spend, local inference-hours, operator decision throughput) aggregated from existing logs; W2 digest economics section live in code; W3 operator-review-only standing rules tying planner spend / gate-latency back to routing investment.
- [GPU CoT-Scaffold Sidecar handoff](../handoffs/active/model-evaluation-queue.md#track-gpu-cot-scaffold-sidecar) -- single-shot scaffold-injection falsified (both regimes), self-debug loop 4%/RL-ceiling, verifier/selector pivot (GenRM 2408.15240 / GenPRM 2504.00891), blended-wall-clock objective + capability-registry lever registration, distillation-adds-value + format-native-injection survivors, Fork-4 external-generators-only.
- [progress 2026-07-05 — CoT falsification + MTP](../progress/2026-07/2026-07-05-cot-falsification-and-mtp.md) -- session narrative + commit index for the falsification, design-dialogue outcomes table, reasoning-effort framing, literature cross-check; MTP convergence angle owned by [speculative-decoding.md](speculative-decoding.md).
- [progress 2026-07-05 — MI210 residency + CoT reframe](../progress/2026-07/2026-07-05-mi210-residency-and-cot-reframe.md) -- the operator rescue-rate reframe (metric/distribution/deployment corrections) that re-scoped the experiment before the close.
- [progress 2026-07-04 daily](../progress/2026-07/2026-07-04.md) -- lane opening: Fable-5 distillation intake (773-778, incl. Qwable-v1 MTP-head-dropped GGUF finding), reasoning-economics cluster framing (MD-9 == G1 shared gate), seed-corpus cache with Groq-key redaction.
- [Reasoning Compression handoff — 2026-07-02 update](../handoffs/active/context-and-token-economy.md#track-reasoning-compression) -- SPIRAL / recursive self-aggregation training-free pattern (intake-732/746/747) with the mandatory same-compute self-consistency control; diverse-exploration RL objectives filed as Tier-3 HW-gated forward pointers.


## 2026-10-06 confidence arithmetic preparation

The [supplied-score expectation helper](../docs/reference/confidence-expectation-preparation.md) preserves exact synthetic coverage, existing grading φ maps and explicit missing/unresolved dispositions. [Original off-host CI37446388954](../artifacts/ni07/run-37446388954/README.md) passes26/26 after MAIN source/API custody review. Candidate-normalized native probabilities and JSON-reported probabilities do not establish parity with the historical T1 score-token instrument. No reviewer threshold, route, native writer or calibration result changed; RC-10 and SC43 live work remain open.

## Compile Log

_Generated by `render_wiki.py restructure`: compile history, newest first. The sections above are the current state._

### Compiled Update — 2026-11-07 (operator wiki sweep, operator-adhoc-ops-20261105): token doctrine ratified

- **Fan-out is a ceiling, not a floor**: the operator ratified the doctrine lines (7d06fe0a8, a3b0d739e) and the heading (73c15b32b): fan out when the work is parallel, at most 3-5 subagents. The delete-lens audit had shown the old "3-5 always" wording acting as a floor.
- **Landed (a67569903)**: `token_guards.cfg()` deep-merges registry overrides, the Claude weekly meter feeds the dispatcher (registry `claude_weekly_tokens` 5.5B), the index regenerates once per batch, handoffs declare `model:`/`effort:`, and the dispatcher keeps a preflight restart gate.
- **Not landed**: audit recommendation 6 (per-row token accounting at filing) and 7 (circuit breaker on rows that fail smoke or arming three times), plus a still-firing triple index regen; all filed as boxes in `engineering-hygiene-backlog.md`.

#### Source References (2026-11-07 operator-adhoc-ops-20261105 sweep)
- `progress/2026-11/2026-11-07-operator-adhoc-ops-20261105.md`, `handoffs/active/engineering-hygiene-backlog.md`, `docs/reports/coordination/token-efficiency-audit-20261106.md`

#### Compiled Update — 2026-11-25 (operator wiki sweep 2, rowflow scheduling slice)

- **The scheduler never reconsidered its placements; humans did.** `allocate()` is greedy per tick and the only look-ahead is a family of hand-coded reservation rules; on 2026-11-24 owners issued 8 STOPs to undo keeper placements. A replay with exact estimates favors the reservation fix (B: EASY backfill, depth 1), but under +-30% estimate noise B is the worst strategy (urgent mean wait 53 +- 32 min versus 44 for greedy) ([re-planning design](../docs/design/rowflow-replanning-scheduler.md)).
- **Re-planner C is robust under noise.** On the +-30% noise runs C has weighted work 116.1 +- 3.1 to 16:00Z against 106.8 for greedy and 98.9 for B, urgent mean wait 21 +- 8 min against 44 and 53, at about 55 ms per state change; over a full day it equals greedy within noise, so the gain is when high-rank work lands, not how much. Recommendation: build C on B's admission path through shadow then enforce, keep B in `RESERVATION_MODE=shadow`, do not build C' (pause at unit boundaries adds nothing measurable). Enforce criteria after 7 shadow days: zero `conflict()` violations, solver p99 under 1 s, C at least greedy on rank-weighted work, urgent wait at most 0.7x greedy, at most 1 BUILD-LANE quiet collision per day, no row waiting beyond the 12 h pin bound ([re-planning design](../docs/design/rowflow-replanning-scheduler.md)).
- **Most CPU idle is structural, not packing.** Every strategy leaves 43-57 quarter-hours idle while CPU work is queued; QUIET-SERIAL is host-wide and quiet-host rows refuse any loud grant, so with those rules off greedy idle-while-queued falls from 49 to 3. The levers are measured per-NUMA-node quiet sides, classifying AK rows quiet only with a decision-grade timing claim, and a quiet budget for light claims ([re-planning design](../docs/design/rowflow-replanning-scheduler.md)). The operator later ruled that paired interleaved lever gates run quarter-shaped and concurrent, with `requires_quiet_host` reserved for absolute floors, and that concurrent measuring rows sit on opposite IO-die halves ([agent-loop-design](../docs/guides/agent-workflows/agent-loop-design.md), [AK progress 11-25](../progress/2026-11/2026-11-25-autokernel.md)).
- **Batching builds behind a long quiet row.** When two or more builds are queued behind a resumable quiet row with over an hour left, its owner pauses it once and opens one build window of at most 90 minutes; SLOT-KEEP holds the paused row's slot and the keeper only proposes it ([compute-fillers](../docs/guides/agent-workflows/compute-fillers.md)).
- **Stage-3 packet P1.** PM-REPLAN-C-SOAK then PM-RESERVE-RETIRE-PATCHES, with the enforce criteria fixed in advance so no operator-decision box was filed; `REPLAN_MODE` was not yet in `rowflow.py` on origin/main at plan time ([always-on stage-3 plan](../research/deep-dives/intake-always-on-1124/stage3-plan.md)).
- **Landed keeper work.** Reservation (EASY backfill) ships in shadow, plus QUIET-SERIAL urgent-first, BUILD-INTERSTICE, SLOT-KEEP, rc75 no-requeue-on-complete, the 12-check preflight lane and the GPU smoke-hold release (R8). Preflight's `store` check is now enforced, while `estimate` is not ([progress pipeline-mgmt 11-24](../progress/2026-11/2026-11-24-pipeline-mgmt.md), [B5-B11 status](../docs/design/ak-audit-b5-b11-status-20261124.md), [R8 progress](../progress/2026-11/2026-11-25-handoff-pm-akw-r8.md)).

##### Source References (2026-11-25, operator wiki sweep 2, rowflow scheduling slice)
- [re-planning design](../docs/design/rowflow-replanning-scheduler.md), [waste audit](../docs/design/ak-waste-audit-20261125.md), [compute-fillers](../docs/guides/agent-workflows/compute-fillers.md), [agent-loop-design](../docs/guides/agent-workflows/agent-loop-design.md)
- [always-on stage-3 plan](../research/deep-dives/intake-always-on-1124/stage3-plan.md), [pipeline-mgmt progress](../progress/2026-11/2026-11-24-pipeline-mgmt.md), [B5-B11 status](../docs/design/ak-audit-b5-b11-status-20261124.md)

#### Compiled Update — 2026-11-26 (research intake): evaluating trace-tuned delegation

**Confidence: external.** Partial Routing clusters solo traces into subtask categories and uses the mean and worst observed worker quality drops to assess substitution risk. It keeps coordination with the lead and makes delegation conditional for low-confidence categories. On 10 held-out ViBench applications with three repeats, the authors report 78.5 at $0.67 per build for the profiled policy. The profile gained 8.3 points and cost 19% less than the lead alone. Unguided delegation scored 75.6 at $0.59 and plan-only scored 68.9 at $0.50. The Terminal-Bench profile raised reported success from 54.3% to 60.9% while spending $1.19 versus $1.17 for the lead alone. Limited task diversity, judge-derived subtask labels and benchmark-specific model pairs constrain transfer. [Partial Routing dive](../research/deep-dives/intake-nov26-kernels/2611.33402.md) (intake-2994#record).

The P3 monitor uses bounded worker traces to check whether delegated spans and costs are identifiable. A held-out comparison would keep the lead and worker fixed across lead-only, plan-only, unguided and profiled execution. Measure quality, stage latency and queue wait, and account for duplicate prefill and model residency by device pair. Provider prices describe the paper's setting. A local deployment decision requires served evidence. [Routing handoff](../handoffs/active/routing-program.md).

##### Source References (2026-11-26, trace-tuned delegation)

- [Partial Routing paper review](../research/deep-dives/intake-nov26-kernels/2611.33402.md)
- [November 26 intake plan, RI-2994](../research/deep-dives/intake-nov26-kernels/stage3-plan.md)
- [Routing handoff, P3 and research-intake monitor M8](../handoffs/active/routing-program.md)

### Compiled Update — 2026-11-06 (wrap-up 7, operator-adhoc-ops-20261105)

Fleet token-spend audit and dispatcher token guards compiled into the 2026-11-06 section above (cc312a985, 51874fcdb; boxes TOKEN-* in `handoffs/active/engineering-hygiene-backlog.md`). Scoped touch; other pending sources left in the delta.


**Last compiled**: 2026-11-27 (kernel and systems research intake). Earlier: 2026-11-26 (research intake). Earlier: 2026-11-01 (intake backfill, IDs ≤2060, workspace-58). Earlier: 2026-10-31 (operator wiki sweep, workspace-58): live-only quality prior in the cost-aware scorer; contention counter relabel. Earlier: 2026-10-24 (wrap-up sweep 25, workspace-58 convergence delta): PB-QCOST-1 confirm is graded per phase. Earlier: 2026-10-24 (wrap-up sweep 9). Earlier: 2026-08-16 (adds a harness/scaffold rung to the effort ladder from external HarnessOpt-Bench evidence — with the correction that its headline separation figure varies the optimizer's coding agent, not the target harness — and the cost-of-evidence lessons from the first role swap decided without a comparative quality gate; prior 2026-07-24 compile: the first real measurements of the reasoning-effort ladder — the +32pp prompt-CoT lever, the native-`<think>` non-termination-tail failure mode, and the `max_tokens` silent-quality-lever/admission-control third axis)

### Compiled Update — 2026-11-01 (intake backfill, IDs ≤2060)

Verified research-intake findings (dive-verified entries not previously compiled into the wiki). Each bullet carries its anchored claim or `#record` citation; EPYC relevance is stated per entry.

- **Every Mini-Vibe Check with Jev** (intake-1476#record) Jev judged 37 documents x 21 questions (777 judgments) in under 0.7 s, and 11 experiments totalled 1,709 judgments for under one cent; on 12 synthetic passages Jev median 0.35 s vs Fable 5.1 8.83 s (~25x faster) at ~580x lower estimated cost. Vendor-adjacent, with a conflict-of-interest note and no new Stage-2 declines; supports the many-cheap-judgments routing pattern.
- **Paired Qwen 3.8 27B (Cerebras) vs Jev benchmark** (intake-1485#01) Seven scenes run side by side: p50/p95/p99 215/452/912 ms for Qwen vs 176/336/532 ms for Jev, validated 475/476 vs 479/480 (intake-1485#01); estimated cost $0.310581 vs $0.011919, a token x list-price estimate not an invoice (intake-1485#03). Agreement is workload-dependent (home 24/24 vs 15/24). Third-party evidence with no vendor performance claim carried as measured.
- **JEV-as-a-Judge: accept when confident, escalate when unsure** (intake-1606#01) JEV 1.13.0 is within three points of GPT-6 Astra on selected tasks at 0.36% of its estimated cost (intake-1606#00), but trails by 14.6 points on JudgeBench (intake-1606#01). At threshold 0.9 the cascade accepts 53.7% of 510 pairs and scores 92.5% vs 93.1% (99.36% retained) at 56.8% of fallback fee. Costs are estimated provider fees, live latency is absent, and temperature scaling transfers unevenly; the confidence-cascade pattern fits our routing.
- **jev-bench spam and Banking77** (intake-1621#01) On 500 paired Banking77 items the cheap LLM was 3.4 points more accurate than Jev (intake-1621#00), spam was consistent with parity. Jev was 139x cheaper than the frontier comparator on spam and 84x on Banking77 but only ~2.2x cheaper or at price parity against the cheap LLM (intake-1621#01). The offline spam cascade matched frontier accuracy on the same 130 items with no separate threshold split or live latency.
- **Clef on Workers AI** (intake-1876#00) Hosted Clef priced at $0.24 per million input tokens; request takes one state and 1-64 typed questions (intake-1876#01) with 65,536-token context and state truncation (intake-1876#02). EPYC: cost reference for a cloud decision-model alternative to local routing.
- **Clef-Flash on Workers AI** (intake-1877#00) 9B model priced at $0.09 per million input tokens with the same typed multi-question contract (intake-1877#01); "fast" wording is not a latency guarantee (intake-1877#02).
- **Clef on JevBench** (intake-1880#00) Text-only Clef evaluated on 1,624 decisions on evaluator-owned H100 infrastructure. Displayed latency is adjusted and cost estimated, not measured hosted service (intake-1880#01); headline uses a post-leaderboard method amendment (intake-1880#02).
- **JevBench repository** (intake-1885#00) Frozen v1.5 method plus versioned amendments; headline includes a disclosed post-result amendment. Runner keeps raw evidence hashes but does not require immutable served-model identity (intake-1885#01); complete raw-to-score reproduction not established (intake-1885#05).
- **Benchmark Heaven data sources** (intake-1897#01) Adjusted cost combines endpoint tariffs, task-token inputs and workload/cache assumptions (modelled USD per task). Composite uses linked ranks with a neutral fallback of 50 for zero evidence (intake-1897#02).
- **JevBench v1.5.6 ranking** (intake-1898#00) Frozen release of 1,624 decisions per system (904 open, 720 sealed); sealed results published only as system-level aggregates. Added Vansa row rests on private raw outputs, so it cannot be independently verified (intake-1898#02).

### Compiled Update — 2026-10-24 (wrap-up sweep 25, workspace-58 convergence delta): PB-QCOST-1 confirm is graded per phase

**Confidence: verified** for the recorded run; grade INDICATIVE.

- **PB-QCOST-1 confirm CONFIRMED; q axis PASS; grade INDICATIVE (per-phase rule).** Run-wide aggregate contention is UNCONTENDED, but the amended per-phase rule grades the run INDICATIVE because ub 1024 failed (sibling busy median 8.87% against the 5% bar). ub 512 (0.26%) and ub 256 are UNCONTENDED, and ub 512 decides the confirm: refit held-out MAPE 2.65% (n = 1) and 5.27% (n = 4), coefficients within the noise floor. confirm-q stays open: measured b = 1.457 / 1.357 ms/token does not agree with 0.9865.

Sources: [gpu-serving-tie-in-program](../handoffs/completed/mi210-serving-program.md) (PB-QCOST-1 confirm-R) · [2026-10-24 workspace-58 progress](../progress/2026-10/2026-10-24-workspace-58.md)

### Compiled Update — 2026-10-24 (wrap-up sweep 9, delta over 2026-10-23)

- **PB-QCOST-1 re-derived offline and reproduced exactly.** Per-n intercepts: n = 1 A = 766.85 ms/iter, n = 4 A = 871.40; held-out P99 abs residual 72.29 and 210.69 ms/iter. The frozen cost model FAILS the 10% request-level MAPE bar (12.84% at n = 1, 26.32% at n = 4); the per-n refit passes (2.40%, 3.83%). The frozen model agrees with the n = 0 control within 7%, so the failure is specific to decode rows being present.
- **Slope rises with decode rows:** B = 0.010794 (n = 1), 0.012137 (n = 3, offline), 0.013798 (n = 4) ms per cached token, the pattern a real decode-batch effect gives. Leave-one-length-out P99 is 73.8 / 122.4 ms/iter, so 210.7 is the conservative n = 4 margin for KVU-16g-2.
- **The refit does not identify the q coefficient:** dn sat at 504 / 480, so the 0.9865 ms/token term is carried over. A second q point per n (`-ub 256` or `1024`) needs compute.
- **Conditional replay of an 80k neighbour:** a constant-ms budget cuts the worst iteration 26.3% / 27.2% / 27.8% (n = 1 / 3 / 4) at iso neighbour-prefill time, decode proxy ratio 1.005 / 1.005 / 1.000 (no mean decode gain). The run is INDICATIVE (shared the host); the confirm row needs an uncontended re-run, so nothing ticked.

Sources: [PB-QCOST-1 results](../docs/design/pb-qcost-1-results-20261023.md)

### Compiled Update — 2026-10-31 (operator wiki sweep, workspace-58)

**Confidence: verified** for the source fix and its regression coverage; no new measurement, threshold or reload.

- **Cost-aware scoring no longer reads quality from non-live records.** `_baseline_quality_by_role()` (orchestrator `0815be05`) filters to `deployment_status == live_stack` before either structured quality or model-filename fallback. The compiled artifact had a benchmark-only record with quality_for_role 0.852 / overall 0.8387; the higher-is-better direction, 0.75 reference and quality-gap formula are unchanged. GitNexus rated upstream impact HIGH (9 nodes, 3 direct callers); 102 q_scorer/q_reward tests pass. ([source](../handoffs/active/eval-tower-program.md#track-scoring-infra-standardization))
- **The N-way contention metric now names its event.** `contention_nway_non_allow_count` counts N-way checks returning non-ALLOW whether or not the pairwise result changed, and is no longer divided by the unrelated admitted count; the old key remains a deprecated alias. Admission decisions are unchanged. ([source](../handoffs/active/autopilot-program.md))

Sources: [scoring-infra-standardization](../handoffs/active/eval-tower-program.md#track-scoring-infra-standardization) · [autopilot-continuous-optimization](../handoffs/active/autopilot-program.md) · [2026-10-30 progress](../progress/2026-10/2026-10-30.md)

### Compiled Update — 2026-11-01 (intake dive digest backfill, batch d, workspace-58)

**Confidence: verified** — 2 dive-verified intake entries whose Stage-2 results lived only as fields in `research/intake_index.yaml`. Each bullet cites the entry in `#record` form; the full claims, anchors and corrections are in the run digest linked per heading.


#### Run 2026-10-31, IDs 2546–2602 — [digest](../research/deep-dives/intake-digests/2026-10-31-ids-2546-2602.md)

- intake-2567#record (ThinkingCap Qwen3.8-Flash-Next blog): stage 1 had no numbers and implied a method; dive fills the vendor-run, single-source BF16/vLLM table, discloses no method, and shows all six deltas negative, so 'no quality loss' is not carried. Not evidence for our quant. Integrated via architect-model-selection-bench.
- intake-2582#record (d1-2B and d1-3B GGUF cards): corrects 'text-only' (both are VL models) and supplies quant sizes and the board comparison; speeds are Transformers-only, not llama.cpp, EPYC or MI210, and no ECE is reported. Integrated via typed-decision-plane.

### Compiled Update — 2026-11-01 (intake dive digest backfill, batch a+c+e, workspace-58)

**Confidence: verified** — 12 dive-verified intake entries whose Stage-2 results lived only as fields in `research/intake_index.yaml`. Each bullet cites the entry in `#record` form; the full claims, anchors and corrections are in the run digest linked per heading.


#### Run 2026-10-21, IDs 2214–2340 — [digest](../research/deep-dives/intake-digests/2026-10-21-ids-2214-2340.md)

- intake-2216#record (Dual-Pool Token-Budget Routing): Simulation-only, same-group-corroborated argument that length-tiering a fleet by max_model_len pays when a large short-request fraction exists and the engine reserves max-context KV per request. Adopt-patterns, integrated; linked to within-role-placement-state-machine.md.
- intake-2243#record (METR Metrics of Agent Ability): Cite for metric vocabulary only (score-at-fixed-expenditure, score-at-plateau, expenditure-at-fixed-score, cost-of-pass); it contains no measurements of its own. Worth-investigating; linked to harness-improvement-loop.md.
- intake-2244#record (Minions on-device/cloud collaboration): Cite for the mechanism (code-generated job grid, answer-or-abstain workers with citations, sufficiency-gated aggregation) and the authors' own small-LM failure analysis. Worth-investigating; linked to delegation-context-preassembly.
- intake-2262#record (Cost-of-Pass): Cite for the definition, the frontier form, and the C.8 random-guesser weakness with its mitigations; the paper's dollar figures and halving claims are not imported. Adopt-patterns; linked to harness-improvement-loop.md.
- intake-2274#record (Large Language Monkeys): Repeated-sampling coverage grows without bound but is only collectable with a selector; majority vote or reward models flatten near 100 samples while a deterministic checker converts coverage. Worth-investigating; linked to delegation-context-preassembly.
- intake-2293#record (Planner+executor model-mixing benchmark): Unforced, no model delegated in any of 7 variants (n=1 each) despite 'Use PROACTIVELY' language and a registered subagent; the main model did all the work. Worth-investigating, integrated; linked to harness-improvement-loop.md.
- intake-2296#record (The Larger the Better? (budget-matched code generation)): Cite as the budget-matched comparison method (equal FLOPs or wall-time, sweep model size versus sample count) and as evidence that a deterministic checker makes small-model many-sample runs pay. Adopt-patterns; linked to repl-turn-efficiency.md.
- intake-2312#record (Are More LLM Calls All You Need?): 'More calls can lower accuracy' holds for plurality or filter-then-vote selection and not for any-sample-correct with a checker; check this before running any N-sample arm with a vote. Adopt-patterns; linked to repl-turn-efficiency.md.

#### Run 2026-10-31, IDs 2535–2544 — [digest](../research/deep-dives/intake-digests/2026-10-31-ids-2535-2544.md)

- intake-2535#record (Spotify Portal token-usage post): Headline 90% narrowed to a Claude-context-token estimate with no accuracy measurement; HN practitioner replication (anecdotal) reports 5-7%. Adopt-patterns; companion plugin source dived as intake-2536#record.
- intake-2539#record (Anthropic advisor strategy post): Confirmed as vendor-reported. Worth investigating; related sources were dived as intake-2541#record and inside intake-2540#record.
- intake-2540#record (Claude Code docs: subagents, hook agent fields, advisor): Advisor doc read in full in wave 2; no further sources surfaced. Adopt-component for subagent and advisor configuration.
- intake-2541#record (Anthropic doc: Optimizing for cost and intelligence): Full read; the benefit-shrinks-as-executor-approaches-advisor point is supported by two passages, not a curve. Adopt-patterns; surfaced sources declined at the two-wave cap.



### Compiled Update (2026-12-29, intake-20261229-dec29)

- **SLA-UCB shadow scorer.** P10 proposes a default-off CPU replay of logged role routes. Ridge heads for quality, on-time probability, token cost and reliability share an inverse updated by Sherman–Morrison. Lower confidence bounds certify floors, upper bounds screen ceilings, and uncertified requests take the safe fallback. Compare certified-round on-time misses against Mean-gate with paired intervals and track abstention and fallback outcomes. The local scorer target is ≤1 ms p99 on one Zen 5 core. (intake-4994, intake-5023)
- **VectraFlow-D standing monitor.** Specify a fail-closed Jev adapter over archived diagnostics. Validate endpoint capability and model identity, candidate names and score polarity before scoring. Preserve explicit-role, vision and long-context guards. Keep filters advisory and use crash-replay fixtures to verify that source offsets, operator state and emitted outputs recover consistently. (intake-5003, intake-5004)

#### Source References (2026-12-29, intake-20261229-dec29)

- [Stage 3 plan](../research/deep-dives/intake-20261229-dec29/stage3-plan.md)
- [SLA-UCB review](../research/deep-dives/intake-20261229-dec29/k0_hapc_slaucb_provgauge.md)
- [VectraFlow-D review](../research/deep-dives/intake-20261229-dec29/k0_msgboard_vectraflow.md)

### Compiled Update (2026-12-29, intake-20261229-arch-review)

- **Load fractions and measured latency (P6).** BOute's empirical score CDF maps raw thresholds to per-role load fractions. Fit on log latency and logit quality, with bounded quality inputs. The separate serving probe measures a P95 lookup by role, tier and concurrency 1–8, with a static prior for missing cells and held-out prediction error against the linear queueing model. (`intake-5053`)
- **Deadline and cost pressure (P3).** InfraMind normalizes remaining critical-path time for deadline-aware utility and uses clipped dual ascent, `lambda <- clip(lambda + eta * (mean_normalized_cost - 1), 0, lambda_max)`. Realized cost above budget raises the penalty and slack lowers it. (`intake-5052`)
- **Mean-budget mixing and stopping (P5).** Theorem 1 binary-searches lambda and mixes cheapest and most expensive maximizers of quality minus lambda times cost with weight gamma. Theorems 2–3 compare stopping with the expected maximum quality over longer cascade prefixes or other eligible supersets, charging summed cost. Calibrate estimators and lambda on separate folds, align routing and cascade cost polarity, and log exact marginal propensities. (`intake-5059`, `intake-5062`)
- **Four-leg usage (P10).** ARC prices uncached input, cache reads, cache writes and output independently. Keep those usage predictions fixed in a price-only replay while recomputing expected cost and utility. Carry model and effort identities alongside the estimates through lookup and generation. (`intake-5058`, `intake-5065`, `intake-5066`, `intake-5067`, `intake-5068`)
- **Aragog ablation (P4).** Compare five arms (JSQ, fixed workflow, per-input FLOPs, arrival-time Per-input+, per-call Per-input++) against the HW-Router static-latency reference across load levels. Apply the accuracy-equivalence gate before minimizing latency and require a one-point improvement over the static prior before advancing per-call adaptation. (`intake-5071`, `intake-1797#04`)
- **Length-compliance gate (P9).** Probe 200 frozen prompts at 50, 100, 200, 500 and 1,000 output tokens. Fit the six-anchor PCHIP role-budget utility only if at least two quantized roles meet the cap within 10% on at least 75% of their trials. (`intake-5073`)

#### Source References (2026-12-29, intake-20261229-arch-review)

- [Stage 3 plan and local gates](../research/deep-dives/intake-20261229-arch-review/stage3-plan.md)
- [BOute and Cascade Routing deep dive](../research/deep-dives/intake-20261229-arch-review/w0_boute_cascade.md)
- [Architecture review intake digest](../research/deep-dives/intake-digests/2026-12-29-ids-5052-5073.md)
