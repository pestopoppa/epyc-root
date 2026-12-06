# Reinforcement Learning

**Category**: `reinforcement_learning`
**Confidence**: verified
**Sources**: 17 documents

## Summary

Reinforcement learning in the EPYC context spans two distinct domains: (1) RL as a training methodology for the LLMs that EPYC serves, and (2) RL-inspired mechanisms within the orchestrator itself (MemRL Q-value learning, routing model training). The project has evaluated multiple RL training systems and concluded that large-scale distributed RL training (AReaL, 128+ H800 GPUs) is fundamentally irrelevant to EPYC's routing needs, but RL training techniques like GRPO and DAPO are deeply relevant to model quality.

The orchestrator's own RL system, MemRL (Ch.07), uses Q-value scoring with a 7-dimensional reward signal (latency, quality gap, memory tier, regret, speedup, etc.) to learn routing decisions from experience. This is not policy-gradient RL -- it is supervised learning on accumulated Q-values via a 2-layer MLP classifier (~1K params) trained with NumPy on a single CPU in seconds. The routing classifier was distilled from the full HybridRouter retrieval pipeline following a 3-stage process inspired by ColBERT-Zero: unsupervised task embedding, supervised Q-weighted training, and HybridRouter decision compression.

The calibration and risk control system (Ch.16) adds conformal-style safety margins to RL-learned routing confidence. When confidence falls below calibrated thresholds, the system emits `risk_abstain_escalate` and hands off to a configured target role. Budget controls (worker call cap=30, token budget cap=200K) provide hard limits on runaway task execution. Skill effectiveness from SkillBank feeds back into confidence calibration -- high-effectiveness skills boost routing confidence for covered task types.

Among the RL training methods referenced across the research corpus, GRPO (Group Relative Policy Optimization) is the most prevalent. It appears in ACT's contrastive training (Stage 2 and 3), Goedel-Code-Prover's hybrid RL stage (100 steps with auxiliary SFT replay), OPSDC's self-distillation, and is supported by AReaL alongside DAPO, PPO, GSPO, and many others. Nemotron-Cascade 2 (intake-238) introduces cascade RL with multi-domain distillation specifically for small models -- relevant because the EPYC stack runs 2B-35B models where small-model RL training matters most.

AReaL (intake-111) was thoroughly evaluated and ruled out. It solves distributed GPU-scale RL training (128-512 H800 GPUs) for billion-parameter models. EPYC's routing models are ~1K parameter classifiers trained in seconds on CPU. The mismatch is approximately 6 orders of magnitude in compute. No extractable patterns were found beyond the conceptual similarity between AReaL's staleness-bounded off-policy learning and EPYC's existing Q-value decay.

## Key Findings

- EPYC's routing training is supervised classification on Q-values, NOT policy-gradient RL. The 2-layer MLP has ~1K params and trains in seconds on CPU [Ch.07 MemRL, areal-async-rl-system.md]
- AReaL is NOT RELEVANT: 6 orders of magnitude compute mismatch. 128+ H800 GPUs vs 1 CPU core. Nothing worth extracting [areal-async-rl-system.md]
- GRPO is the dominant RL training algorithm across evaluated papers: used by ACT, Goedel-Code-Prover, OPSDC, DeepSeek-R1 pipeline [multiple deep-dives]
- ACT uses GRPO with composite reward (R_acc=1.0 for expert selection, R_adm=0.1 for valid non-expert, R_fmt=-0.5 for malformed output) and no reasoning supervision [agent-training-posttrainbench-act.md]
- Goedel-Code-Prover uses hybrid RL: GRPO with auxiliary SFT loss (lambda=0.08) to prevent regression during proof search training [goedel-code-prover-analysis.md]
- Conformal risk gate operates on output-side uncertainty; two input-side classifiers (factual risk, difficulty signal) complement it with pre-routing assessment [Ch.16 Calibration]
- Budget controls inspired by Fast-RLM: worker_call_budget=30, task_token_budget=200K, checked before each `_execute_turn()` across all 7 graph node types [Ch.16 Calibration]
- Nemotron-Cascade 2 introduces cascade RL training specifically for small models with multi-domain distillation -- directly relevant to EPYC's 2B-35B model range [intake-238](https://arxiv.org/abs/2603.19220)
- Agent Lightning (intake-344) claims RL can be added to AI agents without code changes -- worth investigating for orchestrator integration [intake-344](https://arxiv.org/abs/2508.03680)
- RL Latent Thought Trajectories (intake-341) proposes reward-shaping for looped language models -- potentially relevant to reasoning compression [intake-341](https://pli.princeton.edu/events/2026/prioritize-process-not-just-outcome-rewarding-latent-thought-trajectories-improves)
- UniRL (intake-709, Tencent Hunyuan) is a unified RL post-training framework spanning diffusion / autoregressive / multimodal models with three team algorithms: Flow-DPPO (divergence trust-region masks for flow-matching), DRPO (advantage-weighted divergence regularization), and CPPO (position-weighted cumulative-prefix token-level trust regions). Multi-GPU only (Ray+FSDP), training-only — `not_applicable` on CPU-only EPYC; CPPO/DRPO are the LLM-targeted variants and the only members that could transfer to a FUTURE DGX LLM-RL track [intake-709](https://arxiv.org/abs/2606.09821)
- UniRL's CPPO/DRPO are distinct optimizer-design-space points from the GRPO/sep-CMA-ES/BaRP cluster already cataloged here — both are divergence-regularized trust-region variants for the policy-gradient-on-billion-parameter class (the same class the AReaL compute-mismatch argument retired). Confidence is external/DGX-gated: no CPU or local results exist [intake-709](https://arxiv.org/abs/2606.09821)

## Verification Framework Research

### Eval Tower Calibration (ECE/AUC)

SWE-RM (intake-368) demonstrated that accuracy alone is insufficient for RLVR reward design: two verifiers with nearly identical test-time-scaling performance (+4.7% vs +4.5%) produced completely different RL training outcomes because one had AUC 0.805 (smooth training) and the other AUC 0.710 (training collapse). The eval tower must track **ECE** (Expected Calibration Error) and **AUC** (Area Under ROC Curve) alongside accuracy before it can serve as an RLVR environment.

EV-1 and EV-2 (both complete, 2026-04-15) add a `confidence` field to `QuestionResult` and ECE/AUC/calibration_violations computation to `EvalResult` in the eval tower. With binary confidence proxy, ECE is trivially 0 -- it becomes meaningful once logprob passthrough from llama-server provides continuous confidence values. EV-6 (complete) adds a cross-family verification constraint to `eval_tower.py` supporting Qwen, Llama, DeepSeek, Ouro, Mistral, and Gemma families.

> Source: [eval-tower-verification.md](/workspace/handoffs/active/eval-tower-program.md) EV-1, EV-2, EV-6

### ThinkPRM Process Verification

ThinkPRM (intake-371) is a generative process reward model that verifies solution steps via verification chain-of-thought. It achieves PRM800K parity with only 1% of labels and +8% out-of-distribution on GPQA-Diamond versus discriminative PRMs. Scoring uses `P("yes") / (P("yes") + P("no"))` from logprobs.

EV-5 (planned) will deploy ThinkPRM-1.5B (Q4_K_M, ~2GB RAM) for T2 process verification on the most uncertain questions identified by T1 calibration data. This provides PromptForge with actionable feedback: not just "wrong answer" but "step 3 introduced the error." Cross-family verification is mandatory -- the verifier model must be a different family than the generator.

> Source: [eval-tower-verification.md](/workspace/handoffs/active/eval-tower-program.md) EV-5; intake-371

### Aletheia Scale-Dependent RLVR Training Recipes

Aletheia (intake-370) provides systematic ablation of RLVR training recipes across model scales:

- **1.5B**: On-policy GRPO is essential. Thinking traces are skippable. Negative samples are required (+10-20% without). DPO is not viable (-23.4%).
- **7B**: On-policy GRPO preferred. Thinking traces helpful. Negative samples required. DPO viable with good data.
- **14B**: On-policy GRPO preferred. Thinking traces mandatory. Negative samples critical for stability. DPO viable (Easy-to-Hard).

For the EPYC CPU-only environment, the 1.5B scale is the sweet spot for verification model inference. Training requires GPU (GRPO needs 16 rollouts/step) and is deferred to DGX Spark. Pre-trained ThinkPRM-1.5B or Aletheia-1.5B models can be downloaded and quantized today. The training roadmap calls for binary outcome rewards, 16 rollouts/step, temperature 1.0, constant LR 1e-6, 2:1 positive-to-negative ratio (SWE-RM finding), no thinking traces at 1.5B (Aletheia finding), on-policy GRPO (not DPO, not RAFT).

> Source: [eval-tower-verification.md](/workspace/handoffs/active/eval-tower-program.md) Aletheia Training Recipes; intake-370

### Cross-Family Verification Requirement

Repeated same-family verification amplifies bias: adversarial success increases from 52% (first attempt) to 87% after 4 iterative review rounds. Cross-family verification is the strongest defense -- Gemini verifying GPT gives +4.6pp benefit versus +1.7pp for same-family. The design rule for the EPYC eval tower is: if evaluating Qwen-family generator output, the verifier must be non-Qwen (e.g., Llama, DeepSeek, or Ouro-2.6B). EV-6 implements `check_cross_family()` as a runtime guard for ThinkPRM deployment and AP-27 RLVR integration.

> Source: [eval-tower-verification.md](/workspace/handoffs/active/eval-tower-program.md) EV-6, Confirmation Bias Mitigation

### Scoring Verifiers Protocol

The Scoring Verifiers benchmark (intake-367, COLM 2025) establishes a 4-metric evaluation standard: Top-1 Accuracy (best solution identification), Bottom-1 Accuracy (worst solution rejection), Spearman rho (full ordering quality), and MAE (calibration accuracy). Key findings: reasoning models dominate by 5-9pp for verification (o3-mini 88.2% vs Qwen2.5-Coder-32B 79.1%), distilled reasoning gives almost no benefit (78.2%), and showing the candidate solution to the test generator causes 10-15pp self-evaluation bias. EV-3 (planned) will download the Scoring Verifiers benchmarks (HE-R+, MBPP-R+) and integrate them as eval tower suites.

> Source: [eval-tower-verification.md](/workspace/handoffs/active/eval-tower-program.md) Scoring Verifiers Benchmark Protocol; intake-367

### AP-27 RLVR Integration

AP-27 in the autopilot continuous optimization handoff formalizes the eval tower tiers (T0/T1/T2) as RLVR verification functions with deterministic reward signals per tier. The implementation plan is now fully specified in the eval-tower-verification handoff (EV-1 through EV-7). EV-7 depends on all preceding phases plus Ouro P7 results, and will export eval environments for actual RL model training when DGX Spark becomes available. The three metrics (quality + ECE + AUC) form the minimal signal for RLVR reward design.

> Source: [autopilot-continuous-optimization.md](/workspace/handoffs/active/autopilot-program.md) AP-27; [eval-tower-verification.md](/workspace/handoffs/active/eval-tower-program.md) EV-7

## Updates — 2026-04-28

### Optimizer-design-space findings (Trinity + BaRP + LLM Bandit + Conductor)

- **Evolutionary strategies (sep-CMA-ES) are optimizer-competitive on block-ε-separable surfaces (Trinity, intake-474, ICLR 2026 Sakana AI).** Trinity trains a 10K-parameter routing head on top of Qwen3-0.6B (with SVD-scale FT, ~9K extra params) using sep-CMA-ES against terminal binary task reward — no labels, no gradients. Population λ≈32, replication m=16, total budget 1.5k–40k evaluations. Empirical: REINFORCE collapses to 0.253 LCB at the same budget where sep-CMA-ES achieves 0.615. 21.9% mean relative-error reduction over 2nd-best multi-agent baseline. The block-ε-separability of the loss surface is the critical mechanism (paper Definition 1 / Proposition 2). Diagnostic trainable on EPYC's own 175K-label episodic dataset (LRC P4.2: train identical heads with full-rank vs rank-10 vs diagonal weight regularization). CPU-feasible at our scale: ~10h overnight at 32-way concurrency for the LRC P4.4 feasibility-test spike on a 200K-param head. Source: [`learned-routing-controller.md`](/workspace/handoffs/active/routing-program.md#track-learned-routing-controller) P4.2 / P4.4; [`research/deep-dives/trinity-evolved-llm-coordinator-methodology.md`](/workspace/research/deep-dives/trinity-evolved-llm-coordinator-methodology.md); intake-474.

- **Bandit-feedback training requires no counterfactual labels (BaRP, intake-495, arxiv:2510.07429).** Production logs only record the chosen specialist's outcome; BaRP solves via REINFORCE on bandit feedback. For EPYC, the rationale informs DAR-3 SPO+ design: 10% epsilon-greedy exploration manufactures counterfactuals; the SPO+ convex surrogate avoids REINFORCE's high-variance gradient pathology. SPO+ gradient is zero when the routing decision is already correct — learning signal flows only when prediction would lead to a wrong decision. ~100 LoC implementation. Source: [`decision-aware-routing.md`](/workspace/handoffs/active/routing-program.md) DAR-3.

- **Item Response Theory scoring for fast model onboarding (LLM Bandit, intake-496, arxiv:2502.02743).** 20–50 IRT-stratified prompts compress model-onboarding latency from multi-hour benchmark sweeps to ~30 min, with baselines agreeing within ~2 points. EPYC's most actionable single experiment from intake-495/496: LRC **P5.2 cold-start A/B** vs on-disk full sweep. Reuse the same IRT scorer for DAR-5 prompt features (`(latent_difficulty, latent_discrimination)` over BGE pooled output, Platt-calibrated) and LRC P4.1.3 feature audit. Source: [`learned-routing-controller.md`](/workspace/handoffs/active/routing-program.md#track-learned-routing-controller) Phase 5; intake-496.

- **GRPO with terminal task reward at 7B scale (Conductor, intake-493, arxiv:2512.04388, ICLR 2026 Sakana AI).** 200 iterations × batch 256 × 2× H100 80GB, randomized agent pool. Action space `(worker_id, NL_subtask, access_list)`; topology emerges from `access_list` emissions; **role is NOT a Conductor primitive**. Reported deltas: +1.03 pp LCB vs GPT-5 (within pass@1 noise), +2.7 pp GPQA-Diamond, +~10 pp open-source-only inference vs Claude Sonnet 4 (the strongest ablation). **Not a target architecture for EPYC** (GPU-required, 2× H100 80GB out of CPU stack) — competitive intelligence only. Cited in OC-0.6 design-space comparison table inside the outer-coordinator scoping handoff. Source: [`outer-coordinator-learned-head.md`](/workspace/handoffs/completed/outer-coordinator-learned-head.md) OC-0.6; intake-493.

- **REINFORCE pathology on block-ε-separable losses (DAR-1.5 audit, pending).** Trinity's REINFORCE collapse raises the question whether DAR-3 (SPO+) and DAR-4 (bilinear) gradients share the off-block-noise weakness. Analytical-only audit (no code, no rerun) — 1 session. Cross-references LRC P4.2 (empirical block-ε diagnostic). If our landscape IS block-ε-separable AND DAR-3/4 gradients couple across blocks, mitigation options are: (a) regularise the bilinear scorer toward block-diagonal weights, (b) add a population-style outer loop around the closed-form gradient, (c) re-weight by an inverse off-block coupling estimate, or (d) explicitly accept the risk and characterise downstream impact. Source: [`decision-aware-routing.md`](/workspace/handoffs/active/routing-program.md) DAR-1.5.

- **Closure-inflation discipline (2026-04-28).** Do NOT generalize "Conductor 7B GRPO is out of CPU stack" to "no learned coordinator could ever work". Trinity's sep-CMA-ES on a 10K-param head is the CPU-feasible counterexample that falsifies the generalization. Each system is a distinct point in optimizer-design space, **not a class**: BaRP (REINFORCE on bandit feedback), LLM Bandit (joint-trained bilinear + IRT features), Trinity (sep-CMA-ES on terminal reward), Conductor (GRPO on 7B with NL action space). The compute-mismatch argument that retired AReaL (6 orders of magnitude beyond routing-classifier needs) does not extend to all RL-trained routing — it applies only to the policy-gradient-on-billion-parameter-policy class.

### New source pointers

- intake-474 (Trinity, ICLR 2026 Sakana AI, arxiv:2512.04695) — sep-CMA-ES + 10K head + tri-role action space; class-4 black-box ES; LRC P4.2/P4.4 + DAR-1.5 cross-reference.
- intake-491 (Mamba Drafters) — referenced for cross-architecture optimizer context.
- intake-493 (Conductor, ICLR 2026 Sakana AI, arxiv:2512.04388) — 7B GRPO; competitive intelligence only; OC-0.6 reference.
- intake-495 (BaRP, arxiv:2510.07429) — bandit-feedback training rationale for DAR-3.
- intake-496 (LLM Bandit, arxiv:2502.02743) — IRT prompt scorer + learned model identity vectors; DAR-5 + LRC P5.

### Cross-references

For routing-architecture adoption (tri-role axis, DAR phase plan extension, design-space landscape) see [Routing Intelligence](routing-intelligence.md). For cost-side adoption rationale (2-D ω preference vector, cost τ, IRT prompt features) see [Cost-Aware Routing](cost-aware-routing.md).

## Actionable for EPYC

- **MemRL routing is production-ready**: Q-value scoring, HybridRouter with calibrated confidence, routing classifier distillation -- all implemented and tested.
- **Calibration workflow**: Run replay on recent trajectories with baseline config, then with candidate settings. Compare ECE, Brier, conformal coverage metrics. Promote only if targets pass.
- **GRPO-based worker training**: If fine-tuning workers, use GRPO (not PPO). Supported by most training frameworks (TRL, verl). ACT's composite reward design is a good template.
- **Nemotron-Cascade 2 patterns**: Cascade RL training for small models could improve our 2B/4B/9B dense workers. Worth investigating when GPU access becomes available.
- **Agent Lightning evaluation**: If it delivers on "RL without code changes," could enhance orchestrator routing without retraining -- stub handoff recommended.
- **Do NOT pursue AReaL or large-scale distributed RL**: The compute requirements (128+ H800 GPUs) are 6 orders of magnitude beyond what routing model training needs.

## Open Questions

- Would online RL fine-tuning of specialist LLMs (using orchestrator feedback as reward) improve quality enough to justify GPU costs?
- Can Nemotron-Cascade 2's cascade RL methodology be applied to our Qwen-based workers without NVIDIA's full training infrastructure?
- Does Agent Lightning's "RL without code changes" actually work for routing optimization, or is it limited to simpler agent tasks?
- What is the optimal GRPO configuration (group size, KL penalty, learning rate) for Qwen3 model family fine-tuning?
- Could reward shaping from RLTT (intake-341) improve reasoning model performance on looped/iterative tasks?

## Related Categories

- [Training & Distillation](training-distillation.md) -- ACT and OPSDC use GRPO; SkillBank distillation is complementary to RL training
- [Routing Intelligence](routing-intelligence.md) -- MemRL Q-values and routing classifier are the RL-trained components of the routing stack
- [Cost-Aware Routing](cost-aware-routing.md) -- Q-scorer cost penalties and budget controls interact with RL-learned routing decisions
- [Speculative Decoding](speculative-decoding.md) -- RL reward design referenced in MTP acceptance rate optimization

## Source References

- [AReaL deep dive](/workspace/research/deep-dives/areal-async-rl-system.md) -- Comprehensive evaluation and rejection of distributed RL training system for EPYC
- [Ch.07 MemRL System](/mnt/raid0/llm/epyc-orchestrator/docs/chapters/07-memrl-system.md) -- Episodic memory, Q-value scoring, two-phase retrieval, routing classifier
- [Ch.16 Calibration & Risk Control](/mnt/raid0/llm/epyc-orchestrator/docs/chapters/16-calibration-and-risk-control.md) -- Conformal risk gate, budget controls, skill effectiveness scoring
- [PostTrainBench + ACT deep dive](/workspace/research/deep-dives/agent-training-posttrainbench-act.md) -- GRPO usage in ACT training pipeline
- [Goedel-Code-Prover analysis](/workspace/research/deep-dives/goedel-code-prover-analysis.md) -- Hybrid GRPO + SFT training for proof search
- [Reasoning Compression handoff](/workspace/handoffs/active/context-and-token-economy.md#track-reasoning-compression) -- OPSDC self-distillation using reverse KL
- [ColBERT-Zero integration](/workspace/handoffs/completed/colbert-zero-research-integration.md) -- MemRL distillation design inspired by ColBERT-Zero 3-stage pipeline
- [Eval Tower Verification](/workspace/handoffs/active/eval-tower-program.md) -- ECE/AUC calibration metrics, ThinkPRM process verification, Aletheia scale-dependent RLVR recipes, Scoring Verifiers protocol, cross-family verification constraint
- [Autopilot Continuous Optimization](/workspace/handoffs/active/autopilot-program.md) -- AP-27 RLVR formalization pointing to eval-tower-verification.md EV-1--EV-7
- [intake-709](https://arxiv.org/abs/2606.09821) UniRL (Tencent Hunyuan) -- unified RL post-training framework (Flow-DPPO / DRPO / CPPO) across diffusion/AR/multimodal; multi-GPU training-only, not_applicable on CPU EPYC; CPPO/DRPO are the LLM-targeted variants for a future DGX LLM-RL track (companion arxiv:2606.11025, 2606.10968)

## Evolution Strategies at LLM scale cluster + Hoy 2026 evaluation protocol (2026-05-19)

Four May 2026 papers significantly expanding the gradient-free post-training tier and **adding mandatory evaluation gates** that all future ES work in this project must meet.

**EGGROLL** (intake-532, arxiv:2511.16652, Foerster lab — Oxford/Mila, Courville/Whiteson lineage) — structures individual ES perturbations as rank-r matrices so batched forward passes recover near-inference arithmetic intensity. **~100× throughput at billion-parameter scale, 91% of pure batch-inference throughput**. Enables backprop-free pretraining of int8 nonlinear RNNs (custom EGG architecture); competitive with GRPO for RWKV post-training on countdown/GSM8K. JAX implementation. PDF body could not be fully extracted at intake time; content from project landing page + arxiv abstract.

**ES-at-Scale** (intake-563, arxiv:2509.24372, Cognizant AI Labs — Miikkulainen/Hodjat/Meyerson) — **the result that matters most for EPYC**: pop=30 suffices for billion-parameter LLM fine-tuning (vs >=10k in prior small-scale ES work). 30 parallel forward passes on a 1B GGUF fit comfortably in 1.1 TB RAM with the NUMA-concurrent stack (per `project_concurrent_split_throughput`) — opens a CPU-only fine-tuning path for small drafters / q_scorer heads that would otherwise have no training avenue. Outperforms PPO/GRPO across multiple axes (long-horizon tolerance, robustness, reduced reward-hacking, training stability). Erodes EGGROLL's "huge populations required" framing: if pop=30 is enough, EGGROLL's throughput advantage shrinks at the actual operating point.

**ESSA** (intake-564, arxiv:2507.04453, T-Bank/Yandex) — **single most EPYC-relevant paper in the cluster**. **INT4/INT8 quantized inference for fitness evaluation** — the only ES-LLM paper that runs the optimizee in low-bit quant. Maps directly onto our Q4_K_M GGUF + AVX-512BW Q8_0 kernel stack (per `project_q8_8x8_avx512bw_outcome`). LoRA-SVD parameter-space restriction keeps the search space tractable at modest population sizes. +12.6% GSM8K, +22.5% IFEval; 6× faster than GRPO on 128 GPUs to near-optimal. CPU-only ES fine-tuning loop using llama-cli forward passes on Q4_K_M / Q8_0 weights as the fitness evaluator is mechanistically feasible TODAY — no GPU acquisition required (per `project_dgx_spark_target`).

**Matching Accuracy, Different Geometry** (intake-565, arxiv:2604.01499, Hoy/Wang/Pan — Harvard + Miami) — **the qualifying study**. ES and GRPO match on task accuracy but produce **nearly orthogonal update directions** in parameter space. ES induces **substantially larger off-task KL drift** than GRPO; ES updates are broad, GRPO updates are localized. ES and GRPO solutions are linearly connected with no loss barrier — sit on same loss basin despite orthogonal trajectories. Sequential continual-learning: ES competitive **only when iteration budget is capped** — otherwise catastrophic forgetting is worse than GRPO. EGGROLL/ES-at-Scale/ESSA all report accuracy parity with GRPO; none of them report off-task KL or continual-learning behavior. Hoy 2026 shows the equal-accuracy outcome **masks materially different model behavior off-task**.

**ES-LLM evaluation protocol** (mandatory for any future ES work in this project, per `routing-and-optimization-index.md`):
1. Accuracy on training task (standard).
2. Accuracy AND KL on ≥1 held-out off-task distribution.
3. Linear-mode-connectivity to gradient-trained baseline if available.
4. Iteration-budget control as a first-class hyperparameter in any sequential setting.

**Trinity grandfathering** (intake-474) — sep-CMA-ES on a separate 10K-param routing head with frozen backbone. **Grandfathered** because the frozen-backbone design sidesteps the off-task-drift mechanism (backbone weights don't move). New full-parameter ES proposals **must** meet the four-point protocol above before adoption. Per user 2026-05-19: Trinity retroactive audit will be a **calibration check, not a pass/fail gate** — pass reinforces grandfathering rationale; fail opens a separate discussion handoff (no auto-action).

**Sources**: [intake-532](https://arxiv.org/abs/2511.16652) EGGROLL · [intake-563](https://arxiv.org/abs/2509.24372) ES-at-Scale · [intake-564](https://arxiv.org/abs/2507.04453) ESSA · [intake-565](https://arxiv.org/abs/2604.01499) Matching Accuracy/Different Geometry · [Deep-dive](../research/deep-dives/2026-05-19-es-llm-scale-cluster.md) · [Routing-and-optimization index — ES protocol section](../handoffs/active/routing-and-optimization-index.md)

## UniRL unified RL post-training framework (2026-06-21)

**UniRL** (intake-709, Tencent Hunyuan team) is a unified RL post-training framework that spans diffusion, autoregressive, and multimodal model families under one abstraction. Three team-authored algorithms:

- **Flow-DPPO** — divergence trust-region masks adapted to flow-matching generators.
- **DRPO** — advantage-weighted divergence regularization.
- **CPPO** — position-weighted cumulative-prefix token-level trust regions.

**EPYC disposition: `not_applicable` on CPU-only hardware.** The framework is multi-GPU only (Ray + FSDP) and training-only — there is no inference or CPU path. Of the three algorithms, **CPPO and DRPO are the LLM-targeted variants** (Flow-DPPO is diffusion-specific) and are therefore the only members that could transfer to a FUTURE DGX-based LLM-RL track once GPU access exists (per `project_dgx_spark_target`). Both are divergence-regularized trust-region policy-gradient methods operating on billion-parameter policies — the same class the AReaL 6-orders-of-magnitude compute-mismatch argument retired for routing-classifier training, and a distinct design-space point from the GRPO / sep-CMA-ES (Trinity) / BaRP / Conductor cluster cataloged in the 2026-04-28 update. **Confidence: external / DGX-gated** — no CPU, local, or quantized results, no third-party replication at intake.

**Sources**: [intake-709](https://arxiv.org/abs/2606.09821) UniRL · [intake-709b](https://arxiv.org/abs/2606.11025) · [intake-709c](https://arxiv.org/abs/2606.10968)

## Compile Log

_Generated by `render_wiki.py restructure`: compile history, newest first. The sections above are the current state._

**Last compiled**: 2026-12-06 (intake Dec 5 + Dec 6 dive compile). Earlier: 2026-11-01 (intake backfill, IDs ≤2060, workspace-58). Earlier: 2026-06-21

### Compiled Update — 2026-11-01 (intake backfill, IDs ≤2060)

Verified research-intake findings (dive-verified entries not previously compiled into the wiki). Each bullet carries its anchored claim or `#record` citation; EPYC relevance is stated per entry.

- **Self-Distilled RLVR (RLSD)** (intake-286#01) Pure privileged-teacher self-distillation leaks information and destabilizes training; RLSD uses it only for token-level update magnitudes while RLVR sets direction. Worth investigating.
- **LLM-as-a-Verifier** (intake-363#record) Verifier reward via logprobs over criteria/verifications/granularity; Terminal-Bench 2 86.4% vs 81.8%, SWE-Bench Verified 77.8% vs 76.1%. Dive (2026-08-19) OVERTURNS the recorded Gemini-dependency blocker: the pinned MIT source builds a client for any OpenAI-compatible server returning logprobs, so a local llama.cpp server qualifies.
- **TRL AsyncGRPO + OpenEnv** (intake-889#record) Loop-owning (black-box) RL training of an unmodified agent via HarnessRolloutWorker. Dive: decline rather than bridge; llama.cpp has none of the seven vLLM control endpoints it needs, and the multi-harness claim is not supported by the code.
- **RLPF staged correctness-gated reward** (intake-974#00) Staged reward where every correct program receives at least 0.15 (epsilon 0.05 above the 0.10 wrong-output stage). Correction: all arms are correctness-gated and results are one-seed point estimates, so it does not show gating beats blending.
- **Dark Room reward collapse** (intake-990#record) Dense prediction rewards collapse GRPO-trained agents, but the mechanism does not reach MemHarness whose reward shape is the paper's own non-collapsing baseline. It can still destabilize MemHarness measurement: the 32-episode binomial noise floor is about 8.8 points.
- **Memory-R1** (intake-1023#record) RL-trained Memory Manager (ADD/UPDATE/DELETE/NOOP) and an Answer Agent distilling sixty retrieved memories, trained on only 152 LoCoMo QA pairs. Verified as a research pattern; overturned as a reproducible released RL component.
- **RL's Razor** (intake-1083#record) Forward KL to the base model on the new task predicts forgetting, and weight sparsity is dismissed as a numerical artefact. Narrowed: a pooled correlation of r = 0.516 (n = 18) deflates the recorded R^2 = 0.71 and the caveat must travel with the datum.
- **RL Forgets (continual policy optimization)** (intake-1084#record) Standard RL retains more than SFT but still shows clear forgetting on the MRCL benchmark; earlier contrary findings trace to benchmark age and methodology. Dive overturned the entry's claim that the distance-from-base reconciler was untested.
- **Retaining by Doing (on-policy data)** (intake-1097#record) RL forgets less than SFT; reconciling condition is initial-policy modality (SFT can be more robust when uni-modal). Correction to our expectation: the r = 0.52 statistic is real but does not simply kill a related entry's R^2 = 0.71. Knowledge only, no post-training on EPYC.
- **Visual continual learning via RFT** (intake-1098#record) RFT beats SFT but still forgets; measures per-rollout token-level KL drift, and equal-reward rollouts differ in drift. Reframed as a corroborator rather than an opposing tiebreaker; drift instrument is CPU-only and training-free.
- **RFT mitigates forgetting in continual post-training** (intake-1099#01) 7-task sequence on Qwen2.5-VL-7B: GRPO AvgAcc 60.0% vs MTL upper bound 62.9% vs sequential SFT 54.0%; MMLU-Pro base 47.5 falls to 30.6 under SFT but GRPO holds 48.3. Corrected the framing of the contamination critique in a related entry.
- **RL heals OOD forgetting in SFT** (intake-1100#01) Title overstated: recovery is partial (85.1% at 7B, 36.3% at 3B), never exceeds the pre-damage early SFT peak, and goes via a different representational route. Knowledge only for us.
- **RiVER: RL without ground-truth solutions** (intake-1632#00) Ranks executable solvers on the same hidden instances without gold solutions: invalid maps to -1, the unique best to 1 and valid non-winners into [-0.5, 0.5] (intake-1632#00). Reports ALE rating 845 to 987 (Qwen) and 805 to 962 (GLM); the 8.9 and 9.4 gains are corrected to absolute rank-percentage points (intake-1632#01). Raw score matrices, code and total training budget are missing, limiting causal conclusions; relevant to rewarding kernels by ranking rather than gold.

### Compiled Update — 2026-11-23 (operator wiki sweep): ROAM-GRPO reasoning-diversity claim (intake 2764)

- **ROAM-GRPO (`intake-2764#record`, monitor)**: the "+4.7%" headline is +4.7 absolute pp pass@16 (41.3 -> 46.0) for the delayed variant at its single best checkpoint, chosen on the same 400 Omni-MATH test problems; undelayed ROAM gains +1.9 pp. It trades pass@1 for dispersion (MATH pass@1 55.5% vs GRPO 69.7% at step 6000), training is admitted unstable, and diversity is measured with the same kind of LLM-judge signal it optimises (Qwen3.5-2B LoRA, 1,000 MATH-L5 problems) ([dive](../research/deep-dives/ak-intake-20261121/2611.25926v1.md)).

#### Source References (2026-11-23, operator wiki sweep)
- [digest 2026-11-21 ids 2752-2787](../research/deep-dives/intake-digests/2026-11-21-ids-2752-2787.md), [ROAM-GRPO dive](../research/deep-dives/ak-intake-20261121/2611.25926v1.md)

### Compiled Update — 2026-12-06 (intake Dec 5 dives): async RL trainers on a CPU-rollout/MI210 split, rollout allocation, mismatch
**Confidence: inferred.** Library facts are from docs and blog text (a March 2026 survey), not tested here; no GPU was used.
- **No surveyed async RL library takes llama.cpp rollouts, and none documents ROCm for gfx90a.** `intake-3563` (16 libraries; 0 hits for ROCm, AMD, llama.cpp): SGLang is accepted by nine; Atropos additionally lists an OpenAI endpoint and is the only shim candidate; adapter-only LoRA sync exists in ten. TRL AsyncGRPO `intake-3551`, `intake-3564` (HarnessAsyncGRPOTrainer) needs a separate vLLM server (`processed_logprobs`, NCCL or file-path weight sync, tool-calling flags) and a hosted sandbox; steps are token-budgeted micro-batches, not "N rollouts". Recommended pilot trainer: synchronous GRPO with trainer-side rescoring; keep AsyncGRPO as the semantic reference (staleness cap 4, importance ratio clip [0.5, 5.0]). ([w2c-asyncgrpo-rollout-allocation-notes](../research/deep-dives/intake-20261205-dec5/w2c-asyncgrpo-rollout-allocation-notes.md), [w3b-vosti-code-margingate-asyncrl-ga](../research/deep-dives/intake-20261205-dec5/w3b-vosti-code-margingate-asyncrl-ga.md))
- **The no-NCCL path is a file path plus an HTTP call, and llama-server cannot take it.** `intake-3568`: adapter saved to a versioned directory, atomically renamed, path POSTed to vLLM's `/v1/load_lora_adapter` (TRL v1.14, PR #7017; author-reported 3 h 27 min to 53 min over 500 steps, one run per config). llama-server `/lora-adapters` only sets scales of adapters loaded at startup with `--lora` (`tools/server/README.md:1126-1165 @ 32a68f0`); the orchestrator forbids `--lora` in pinned serving. Shim cost: restart per version, merge to Q8_0 offline, or an experimental-branch patch. `n_probs` and `return_tokens` exist, so capture is plumbing, but ratio-near-1 was measured on vLLM serving vs trainer, not llama.cpp CPU vs a ROCm bf16 forward. Delta weight sync `intake-3569` is for full-weight sync (about 99% of bf16 weights bit-identical per step under Adam; PULSE, not read); at independent 1% (2%) element change about 27.5% (47.6%) of Q8_0 32-element blocks change (derived, independence assumed). ([w4a-no-nccl-lora-and-delta-weight-sync](../research/deep-dives/intake-20261205-dec5/w4a-no-nccl-lora-and-delta-weight-sync.md))
- **Rollout allocation does not help at 30 tasks x 8; screen instead.** CARAT `intake-3528`: +5.0 to +6.1 over GRPO and 2.41x wall-clock to accuracy on single-turn math (4xH100), the 2.96x is at 8K cutoff only, no code link, token pricing is blunted when rollouts are prompt-dominated. TRACE `intake-3552`, Pilot-Commit `intake-3553`: smallest budgets 1024 units or n=16 with batch 128, math only. Dropping pass-rate 0/1 tasks from base screening and logging the zero-std group fraction is the cheap equivalent; adopt a live allocator only if >= 30% of groups are degenerate and failure/success wall-clock ratio >= 2. ([w1f-notetaker-codejudge-carat](../research/deep-dives/intake-20261205-dec5/w1f-notetaker-codejudge-carat.md), [w2c-asyncgrpo-rollout-allocation-notes](../research/deep-dives/intake-20261205-dec5/w2c-asyncgrpo-rollout-allocation-notes.md))
- **Rollout/trainer mismatch is a kernel problem; do not chase bitwise match.** `intake-3537` (zero-mismatch-rl, vLLM + Megatron on GB200/GB300/H100): importance-sampling peak 442.54x vs 1.50x with aligned kernels at 2.3-17% rollout cost; applies as principle, not code, since quantized llama.cpp kernels cannot bit-match PyTorch bf16. Sample with temperature only (or log the truncation mask) because top-k/top-p masking breaks the importance ratio. ([w1e-local-adapter-pilot-evidence](../research/deep-dives/intake-20261205-dec5/w1e-local-adapter-pilot-evidence.md), [w3b-vosti-code-margingate-asyncrl-ga](../research/deep-dives/intake-20261205-dec5/w3b-vosti-code-margingate-asyncrl-ga.md))

#### Source References (2026-12-06, intake Dec 5 + Dec 6 dive compile)
- [w2c-asyncgrpo-rollout-allocation-notes](../research/deep-dives/intake-20261205-dec5/w2c-asyncgrpo-rollout-allocation-notes.md) — dive write-up cited above
- [w3b-vosti-code-margingate-asyncrl-ga](../research/deep-dives/intake-20261205-dec5/w3b-vosti-code-margingate-asyncrl-ga.md) — dive write-up cited above
- [w4a-no-nccl-lora-and-delta-weight-sync](../research/deep-dives/intake-20261205-dec5/w4a-no-nccl-lora-and-delta-weight-sync.md) — dive write-up cited above
- [w1f-notetaker-codejudge-carat](../research/deep-dives/intake-20261205-dec5/w1f-notetaker-codejudge-carat.md) — dive write-up cited above
- [w1e-local-adapter-pilot-evidence](../research/deep-dives/intake-20261205-dec5/w1e-local-adapter-pilot-evidence.md) — dive write-up cited above
