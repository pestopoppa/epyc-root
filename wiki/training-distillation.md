# Training & Distillation

**Category**: `training_distillation`
**Confidence**: verified
**Sources**: 37 documents

## Compiled update — 2026-11-27: Learner-rated repairs for all-fail rollout groups

- When all binary rewards in a group are zero, SPLICE restores a failed trajectory at a selected decision point, asks a teacher for short options, and values nonterminal options through continuations by the current learner. The paper reports 18.9% SWE training-task graduation versus 15.9% for its adapted ReLIFT and 8.1% for GRPO on initially failed tasks. Comparisons hold available tasks fixed and use different compute. The filed audit counts reproducible restore points and verifier-passing continuations before considering training or changes to the existing reward. [intake-3014#record](../research/deep-dives/intake-nov27-kernel-systems/intake-3014.md).

### Source References (2026-11-27 research intake)

- [Verified dive digest](../research/deep-dives/intake-digests/2026-11-27-ids-3006-3024.md)
- [Run summary](../research/deep-dives/intake-nov27-kernel-systems/run-summary.md)
- [Approved Stage 3 plan](../research/deep-dives/intake-nov27-kernel-systems/stage3-plan.md)

## Summary

Training and distillation research for the EPYC stack focuses on three pillars: (1) improving worker model quality through contrastive training techniques like ACT, (2) compressing reasoning output through self-distillation methods like OPSDC, and (3) the SkillBank experience distillation system that converts raw episodic trajectories into structured, reusable behavioral principles.

The PostTrainBench study (intake-105/106) established that autonomous agent-driven post-training can beat official model instruction tuning on narrow tasks (BFCL +22pp on Gemma-3-4B) but achieves less than half the performance on general benchmarks. A critical finding is that medium reasoning effort outperforms high reasoning effort for strong models -- over-deliberation wastes budget on planning rather than experimentation. The 5-hour training plateau observed is specifically an SFT plateau; RL-based methods like ACT demonstrate gains beyond it.

ACT (Agentic Critical Training) introduces contrastive action discrimination where a model learns WHY certain actions are better, not just that they are. Trained via GRPO with no reasoning supervision, ACT produces +5pp gains over both imitation learning and RL baselines while preserving general reasoning (unlike IL which causes -6.91pp catastrophic forgetting on GPQA-Diamond). Cross-size transfer is validated: a 4B model trained on 8B trajectories matches or exceeds the 8B on out-of-distribution tasks.

The SkillBank system (Ch.15) operationalizes distillation in production. Three teacher models (Claude Opus 4.6, gpt-5.3-codex, Qwen3-235B local) distill raw trajectories into structured skills stored in SQLite + FAISS. Two-level retrieval injects skills into prompts at under 2ms latency with 5-15x token compression over raw trajectories. Recursive skill evolution promotes effective skills and deprecates failing ones. The system is gated behind the `ORCHESTRATOR_SKILLBANK=1` feature flag with 139 tests and graceful degradation.

SEAL control vectors for concise reasoning (seal-concise-reasoning experiment) showed mixed results: MoE models responded well (-7.5% tokens, no accuracy loss), dense models were neutral, and SSM-hybrid models (Qwen3.5-35B-A3B) suffered catastrophic failure (generation collapsed to 1 token). The experiment was parked in favor of AM KV compaction which delivers 5x compression at zero degradation.

A critical finding from SFT generalization research (intake-374, intake-378) is that **reasoning pattern structure determines SFT generalization quality more than quantity, loss, or data diversity**. DeepSeek-R1's divergent, branch-heavy traces produce 21pp worse generalization than gpt-oss-120b's convergent, deductive traces on Llama3.1-8B -- despite lower training loss. The "dilution effect" means low SFT loss is a misleading quality signal: R1's lower loss comes from trivially learned routine tokens, not better reasoning. Filtering branch-heavy trajectories by branching keyword proportion (Proxy 2) yields +3.6pp average improvement at zero cost. Independently, repeated exposure dominates coverage: 128 epochs on 400 samples beats 1 epoch on 51,200 by 12-26pp on AIME'24/25 (confirmed across two independent studies).

Aletheia RLVR (intake-370) provides scale-dependent training recipes for verification models: 1.5B models need on-policy GRPO with negative samples but can skip thinking traces; 14B models require thinking traces and negative samples for stability; DPO is catastrophic at 1.5B scale (-23.4%) but viable at 14B with Easy-to-Hard data. Training is GPU-only (16 rollouts/step), making the 1.5B scale the sweet spot for CPU inference verification with training deferred to DGX Spark.

The 2026-07-02 cross-model LoRA-transfer / hypernetwork-adapter cluster (intake-764..771 + existing DocToLoRA, intake-707 and intake-618) unifies eight works around one operational value proposition — adapt a frozen LLM cheaply, then carry that adaptation across a rotating open-weight roster without full re-training per base. The cluster shares one blocker (adapter/hypernetwork/converter training is gradient-based and GPU-gated, the same Phase-B gate that backbones the doc-to-LoRA line), with two exceptions cutting through: Cross-LoRA (intake-765) is the only CPU-plausible member (pure SVD + least-squares weight-space port, no training, but only ~14% per-task lift recovery), and Text-to-LoRA (intake-771, Sakana, ICML'25) is the only member shipping open code AND open pretrained hypernetwork weights — enabling a genuinely zero-cost CPU validation spike. The Platonic Representation Hypothesis (intake-770) is the cited theoretical basis, but its Capacity corollary is the load-bearing caveat for us: representation convergence is strongest for large/capable models and weakest for small/heterogeneous ones — exactly the regime our small drafters and mixed roster occupy. Do not assume portability; local re-measurement gates any adoption.

## Key Findings

### New (2026-07-28, looped-transformer / recurrent-depth lineage — intake-902..912, 7 Stage-2 dives)

- **The lineage map is now dive-verified end-to-end**: Universal Transformers (intake-902, superseded root) → MoEUT shared-layer MoE (intake-903) → Relaxed Recursive Transformers (intake-904, ICLR 2025) → Huginn depth-recurrence (intake-905, NeurIPS 2025 spotlight) → Mixture-of-Recursions (intake-906, NeurIPS 2025) → DeepLoop loop-aware normalization (intake-907) / Loopie layer-loop MoE (intake-908). Four distinct **loop placements**: model-loop (Ouro), layer-loop R=2 (Loopie), token-routed recursion (MoR), converted recurrence (Retrofitted Recurrence, intake-911). All share one gate: no llama.cpp/GGUF path exists for any of them.
- **Naive layer sharing loses; every viable design restores capacity another way** — MoEUT via fine-grained MoE experts in the shared layer (C4 PPL wins of 0.13–0.25 at ≥244M, small and from a ~6.5B-token regime), RRT via SVD-initialized layer-wise LoRA (+up to 6.5pp over zero-init). Follow-up work (Mixture-of-LoRAs, 2512.12880) already contests RRT's static-LoRA choice at BERT scale.
- **Conversion beats from-scratch, but is not cheap**: RRT's pretrained-weight init and intake-911's recurrence curriculum (GSM8K 26.5→51.2 over r=1→32 on converted TinyLlama) both verify, but conversion costs 26–52B uptraining tokens on cluster hardware, and the converted model is *worse* than a non-recurrent post-trained control at r=1 (26.5 vs 45.2) — the test-time knob only buys back quality at ~32× core FLOPs.
- **Huginn's "50B-parameter equivalent" is FLOPs-unrolling arithmetic** (num_steps × 1.5B + 2B), not parity with any 50B model — absolute MMLU is 31.38 vs OLMo-7B's 60.56. Its four zero-shot inference mechanisms are unevenly evidenced: per-token KL-exit and cyclic KV-cache sharing are quantified (KV budget 4 of 32 steps with **no** MTBench loss), continuous-CoT is weak (~1–2 steps), and self-speculative decoding has **zero published numbers**.
- **Recurrence depth is not a CoT substitute at 3.5B** (intake-910 probe, verified figures): CoT-suppressed GSM8K rises only 3.11→4.93 strict from r=4→32 and plateaus, vs 24.87/38.13 for the same model with explicit CoT. The probe does not refute latent computation wholesale (lens methods only detect token-decodable content — authors concede this) and does not touch the compute-scaling claim.
- **No throughput number in this family is a serving number**: RRT's 2.66× is an oracle-exit *simulation* with unspecified hardware; MoR's 2.06× is a bespoke H100 depth-wise-batching harness with no prefill workload; MoR also *loses* to vanilla under isoFLOPs at 135M (recursive capacity bottleneck) — its Pareto claim holds at ≥360M only.
- **Loopie is the credibility cautionary tale of the batch** (dive-overturned): its claimed HF preview weights and vllm/megatron code links were all dead 11 days post-publication; its v1 abstract-level IMO/IPhO gold claims (GPT-5.5 LLM-as-judge self-scoring landing exactly on the 35/35 gold threshold) were silently removed in v2 three days later while newsletters still restate them; its "compute-matched" crossover is wall-clock-matched on the authors' own Megatron stack vs their own 800B-token baseline reproduction, explicitly not FLOP-matched and explicitly not established for inference.
- **EPYC posture: watch-only, with corroboration banked** — the family independently confirms the TIDE post-mortem (competitive early exit/adaptive depth was only ever demonstrated with training-time loop/exit losses; no paper ran a post-hoc control). Watch triggers recorded in `reasoning-compression.md`: conversion recipe ≤5B tokens or single-GPU scale, a ≥7B instruct-tuned looped checkpoint, or upstream GGUF/llama.cpp looped-model support.

### New (2026-07-02, cross-model LoRA-transfer cluster; F3 trusted-label authority + trace-publish/self-distill; reasoning-compression SPIRAL + diverse-RL)

- **The cross-model LoRA cluster has exactly one CPU-runnable-now action: the Text-to-LoRA validation spike.** Text-to-LoRA (Sakana, ICML'25) is the sole cluster member shipping open code plus open pretrained hypernetwork weights (Mistral-7B, Llama-3.1-8B, Gemma-2-2b-it). The no-GPU spike: pull the released Gemma-2-2b-it T2L hypernetwork, generate a LoRA from a natural-language task description (single forward pass through a ~5-55M-param hypernet), convert the adapter to GGUF, hot-swap into llama.cpp on Gemma-2-2b-it (hot-swap is DONE per 08-doc-to-lora Finding 1), and observe whether text-conditioned adapters do anything useful. This tests the inference-side mechanism end-to-end without touching the training GPU-gate. Blocker to close first: the orchestrator `--lora` wiring gap (08-doc-to-lora Finding 7) — the same wiring gap already flagged in this page's 2026-06-20 findings. Source: [cross-model LoRA-transfer cluster](../research/deep-dives/2026-07-02-cross-model-lora-transfer-cluster.md).
- **The adapter-transfer design space splits on two axes, and fidelity trades directly against training cost — none dominates.** Axis A (how the adapter is generated) spans task-description (Text-to-LoRA, intake-771), document ([DocToLoRA prototype](../handoffs/completed/08-doc-to-lora-prototype.md)), code-repo/diff (Code2LoRA, intake-707), in-context tokens (SHINE, intake-768), and user-profile (Profile-to-PEFT, intake-769) conditioning. Axis B (how the adapter is ported to a new base) ranges from cheap-but-weak weight-space SVD projection (Cross-LoRA ~14% lift recovery, CPU; LoRA-X same-family-only, intake-766) through per-pair GPU-trained activation-manifold heads (CAST, intake-767, weak evidence) to high-fidelity base-agnostic latent + per-base converter refit (PorTAL ~98%, intake-764, GPU). The tradeoff is monotone: Cross-LoRA (cheap/CPU/low) — LoRA-X (cheap/same-family) — CAST (per-pair GPU/weak) — PorTAL (converter-refit/high). Every high-fidelity option needs a gradient step on a GPU. Source: [cross-model LoRA-transfer cluster](../research/deep-dives/2026-07-02-cross-model-lora-transfer-cluster.md).
- **The Platonic-representation basis for cross-model transfer is undercut for OUR roster by the Capacity Hypothesis.** The Platonic Representation Hypothesis (intake-770, MIT/Isola, ICML'24) is the cited reason weight-space/latent adapter transfer works at all — models converge to a shared representation, so task behavior is partly portable. But its Capacity corollary says convergence is strongest for large/capable models and weakest for small/heterogeneous ones — precisely the regime our Qwen3-0.6B/1.7B drafters and rotating mixed roster occupy, and consistent with our own cross-tokenizer spec-dec finding that acceptance is capped by capability gap plus vocab overlap. The actionable residue is not "transfer freely" but the mutual-kNN alignment metric as a cheap per-pair pre-screen (itself GPU/representation-extraction-gated). All cluster fidelity figures are self-reported preprints (only LoRA-X and Text-to-LoRA peer-reviewed; PorTAL is a product-lab writeup) — hypothesis-shaping, never decision-gating per MEASUREMENT.md. Source: [cross-model LoRA-transfer cluster](../research/deep-dives/2026-07-02-cross-model-lora-transfer-cluster.md).
- **F3's reviewed-label authority is now operator-by-default: shadow/synthetic labels no longer satisfy any training gate.** The `f8738b24` commit made `operator` the default trusted label source across the intake-triage builder, review-queue preparer, readiness reporter, and baseline trainer; `shadow_job` rows no longer satisfy baseline readiness, baseline training, reviewed-label overlays, or operator-review-queue suppression unless explicitly opted in via new trusted-source flags. A 120-row prompt-free actionable review queue landed (`c27664f8`) and a readiness reporter (`4f860e20`) reports the live gate as 120 queue rows / 0 trusted reviewed labels / 100 needed / `ready_for_baseline=false`. The triage baseline remains NULL for lack of labels — the flywheel captures data but still cannot train, and W3 GPU fine-tunes stay HW-gated on the MI210. Source: [frontier-f3-data-flywheel.md](../handoffs/completed/frontier-lab-automation.md#track-frontier-f3-data-flywheel).
- **F3 now carries two forward training-plans that are explicitly UNTRUSTED-source-gated: a trace-publish/redaction step and an on-policy self-distillation variant.** W-aux mines the MIT `pi-share-hf` tool (Collect → Redact → TruffleHog secret-scan → LLM-review → JSONL → Upload-to-HF, intake-736) as a pattern reference for two gaps the flywheel lacks — an UPLOAD/publish step and general secret/PII redaction of RAW traces — with a mandate to add entropy/ML secret backstops and scan reasoning spans (>60% of secret leakage is in reasoning traces, per our own upstream Hermes issues). The W3 self-distillation variant (intake-736 context / intake-739 reference) would self-distill the compressed CPU worker from its own agent-tool traces plus a GLM-5.2-FP8 generation loop plus ~210 GB frontier HF traces — an on-policy variant distinct from W3a's offline planner-distill QLoRA. Both external-trace sources are UNTRUSTED under the `f8738b24` authority model and require an explicit trusted-source opt-in before feeding gold/held-out sets, plus a MEASUREMENT.md protocol and shadow-approval before any binding use. Source: [frontier-f3-data-flywheel.md](../handoffs/completed/frontier-lab-automation.md#track-frontier-f3-data-flywheel).
- **SPIRAL's trained aggregator is GPU-gated, but its training-free parallel-trace + aggregation pattern is minable at the worker/coder tier.** SPIRAL (arXiv 2606.23595, intake-732) trains one model to jointly emit parallel CoT traces plus a learned aggregation trace via "set RL" — the trained aggregator is not deployable on the CPU stack. The extractable inference pattern is: sample N parallel traces, then run a prompted aggregation trace, plus recursive self-aggregation (intake-746/747) — the aggregation-trace generalization of the Tier-1 short-m@k majority vote and the multi-sample complement to the single-sample reasoning-length-alarm re-roll. Full parallel generation is infeasible on the architect tier (`-np 1`); scope the fan-out to the worker/coder tier (`-np ≥ 2`) on NUMA-concurrent serving. MANDATORY control: any test must include a same-inference-compute majority-vote / self-consistency baseline, since aggregation gains often reflect ordinary sample-count scaling and SPIRAL's set-RL gains are math/verifiable-only and may not transfer to largely non-verifiable production traffic. Source: [reasoning-compression.md](../handoffs/active/context-and-token-economy.md#track-reasoning-compression).
- **Diverse-exploration RL objectives are the training-side answer to the diversity-collapse bound — filed as HW-gated forward-pointers.** Poly-EPO (arXiv 2604.17654, intake-748) and Polychromic Objectives for RL (arXiv 2509.25424, intake-749) are training-time diversity-preserving RL objectives — the training-side counterpart to the established finding that inference-time interventions cannot recover training-time diversity loss (see the 2026-04-22 diversity-collapse finding). They are Tier-3 references filed alongside TPO / RLTF / RLSD and materialize only with the MI210. Source: [reasoning-compression.md](../handoffs/active/context-and-token-economy.md#track-reasoning-compression).

### New (2026-07-07, F3 trusted-label baseline passed and F2 tuple evidence closed)

- **The F3 trusted-label gate is now satisfied on count and baseline agreement.** Operator-delegated review batches brought `orchestration/datasets/intake_triage_reviewed.jsonl` to `100` trusted operator-source labels, `intake_triage_review_status_20260707T000650Z.json` reports `ready_for_baseline=true`, and the held-out baseline report `intake_triage_baseline_report_20260707T000910Z.json` passed at `18/20` correct (`0.90` accuracy vs `0.85` threshold). That closes the data gate for the flywheel; the next binding gate is gfx90a training-viability smoke before any gradient-based fine-tune is treated as promotable evidence. Sources: [frontier-f3-data-flywheel.md](../handoffs/completed/frontier-lab-automation.md#track-frontier-f3-data-flywheel), [progress 2026-07-07](../progress/2026-07/2026-07-07.md).
- **The quiet-window F2 batch now yields actual gold tuples, which makes the distillation input path evidence-bearing instead of speculative.** The 2026-07-07 quiet-window run produced real `handoff_freshness_lint` and `attestation_watch` rows; review accepted one positive `lab_gold_tuple.v1`, rejected one negative `lab_gold_tuple.v1` after a false attestation-empty claim, and left the queue at `pending_reviews=0`. That means the F2 tuple lane is closed for the current protocol and can feed F3 without relying on mock outputs or unresolved review state. Sources: [frontier-f2-self-running-lab.md](../handoffs/completed/frontier-lab-automation.md#track-frontier-f2-self-running-lab), [progress 2026-07-07](../progress/2026-07/2026-07-07.md).

### New (2026-06-22, data-flywheel capture in-flight; GPU fine-tunes HW-gated; triage baseline NULL)

- **The F3 data flywheel is collecting training data but cannot train yet, and its first non-GPU baseline returned a null result for lack of labels.** Capture hygiene and dataset builders (planner-SFT, intake-triage) are scaffolded; reviewed-label joins and a stdlib naive-Bayes baseline landed 2026-06-21. But the intake-triage baseline is NULL (`insufficient_reviewed_labels`, currently 0 reviewed rows; needs ~100 reviewed labels to gate acceptance). W3 GPU fine-tunes (planner-distill, drafters, judge) are BLOCKED — hardware-gated on the MI210 portfolio; F7's economic review marks the spend justified (planner spend $410.75 over budget tripped the priority bump) but no training happens before the card arrives. This keeps the standing position that adapter/distillation training is GPU-blocked, with CPU-side data capture as the only currently-runnable lane. Source: [frontier-f3-data-flywheel.md](../handoffs/completed/frontier-lab-automation.md#track-frontier-f3-data-flywheel).

### New (2026-06-20, evolution-aware code adapters + CPU-trainable reward/coder recipes)

- **The CPU-relevant blocker for hypernetwork-generated adapters is orchestrator LoRA *wiring*, not adapter hot-swap.** A recurring conflation is that doc/code-to-LoRA adapters can't be served on this stack because hot-swap is missing. That is wrong: llama.cpp LoRA hot-swap is fully implemented on our fork -- load-at-startup, per-request adapter override, aLoRA auto-activate, and selective KV-cache clearing (08-doc-to-lora Finding 1, verified). The actual gap is the orchestrator wiring (08-doc-to-lora Finding 7, verified): no `--lora` in `build_server_command()`, no `lora_path`/`lora_adapters` in `ModelConfig`, no `"lora"` field in `_build_payload()`. Any serving-layer follow-up attaches to the existing LoRAX/S-LoRA serving note, not to a multi-file-coding-completion capability. Hypernetwork *training* stays GPU-gated. Sources: [08-doc-to-lora-prototype.md](../handoffs/completed/08-doc-to-lora-prototype.md) Findings 1+7, [08-doc-to-lora Code2LoRA addendum 2026-06-20](../handoffs/completed/08-doc-to-lora-prototype.md).
- **Code2LoRA extends the hypernetwork-to-LoRA line to *evolving* codebases via a recurrent diff-tracking state -- the one genuinely-new mechanism vs already-ingested DocToLoRA** [intake-707, arXiv:2606.06492, external/preprint]. The static variant (Code2LoRA-Static, one adapter per repo snapshot) merely reproduces DocToLoRA's known hypernetwork->adapter recipe and matches the per-repository-LoRA upper bound (63.8% cross-repo / 66.2% in-repo assertion-completion EM). The net-new contribution is **Code2LoRA-Evo**: a GRU hidden state updated *per code diff* that amortizes per-commit adapter maintenance into a recurrent state, hitting 60.3% cross-repo EM (+5.2pp over a single shared LoRA). This is time-aware adapter specialization -- a candidate for keeping a coder-role adapter fresh as a repo changes without regenerating from scratch. On reopen of 08-doc-to-lora (GPU + REPL-uncovered need), evaluate the Evo/GRU variant starting from Finding 5 (architecture compatibility) onward, not from Phase A. Source: [intake-707](../research/intake_index.yaml).
- **Code2LoRA ships RepoPeftBench -- a static+evolution evaluation harness with commit-derived tasks** [intake-707, external/preprint]. 604 Python repos: static split 40K/12K tasks, evolution split 215K/87K commit-derived tasks. This is the first benchmark in our corpus that scores adapter quality *under software evolution* (commit-by-commit), distinct from one-shot SQuAD/DROP/LongBench that DocToLoRA used. Relevant if a per-repo coder adapter ever becomes load-bearing -- it provides an externally-defined, evolution-aware fit metric rather than a static snapshot score. Source: [intake-707](../research/intake_index.yaml).
- **A tiny pointwise reference-grounded MSE reward model is CPU-trainable today and is the distillation-training datapoint to mine, not a Bradley-Terry ranker** [AVB offline reward stack, intake-706/716/717/719, external/practitioner-self-reported]. The recipe: a small sentence-transformer encoder (`all-MiniLM-L6-v2` ~22M or `distilbert-base-cased` ~66M), input formatted as `"{reference} [SEP] {response}"`, meanmax pooling (concat mean+max) -> dropout -> single linear scalar head, trained with **MSE** against a 1-5 rubric label normalized to [0,1], early-stopping on validation MSE. Two-stage finetune: encoder **frozen first, then last 3 layers unfrozen** with **differential learning rates** (head 5e-4, encoder 5e-5). Augmentation: contrastive minimal-edit pairs + synthetic-confound decoys for surface-similarity robustness. The entire stack -- training and serving -- runs on CPU, which is what makes it relevant to this hardware (no TRL/RLHF framework, plain PyTorch). All magnitude numbers (~0.72/0.76 Spearman, ~0.93 answer-equivalence) are self-reported observations, never decision-gating. Source: [AVB offline reward stack deep dive](../research/deep-dives/2026-06-20-avb-offline-reward-stack.md). (Primary home is cost-aware-routing; the *training-recipe* angle is logged here.)
- **The published AVB checkpoint is paraphrase-blind, which is the load-bearing failure mode for any quality-oracle training target** [intake-719, external/practitioner]. `neuraltxt-reward-tiny` (22M MiniLM, 0-1 score) self-reports good confound resistance (~6% fooled) but catches only **~3% of synonym swaps** -- a correct-but-reworded answer is frequently scored low. Before reusing this recipe to *train* a graded label for distillation/verifier targets, a paraphrase-correct vs verbatim-correct stress test is mandatory; a paraphrase-blind oracle injects systematic noise against verbose/reworded specialist outputs and is worse than an honest binary ladder. Dataset provenance (intake-717: 22,423 rows, undocumented judge/rubric) must be inspected before trusting `orig_score` as a clean training target. Source: [AVB offline reward stack deep dive](../research/deep-dives/2026-06-20-avb-offline-reward-stack.md).
- **Execution-verified, test-gated chain-of-thought is a concrete CPU-deployable distillation recipe instance** [intake-702, external/community fine-tune, credibility null]. A community gemma-4-12B coder fine-tune (`gemma-4-12B-coder`, base `google/gemma-4-12B-it`, Apache 2.0) distills from two CoT sources where **every training trace is execution-verified before ingestion**: Composer 2.5 traces are kept only when the solution passed tests, and Fable 5 re-derives self-consistent CoT for Composer-2.5 failures (also test-gated). This is rejection-sampling distillation with a test-pass filter -- no synthetic reasoning without test validation -- a clean datapoint for the "quality > quantity, verified traces" thread already established by Simula's double-critic rejection sampling and the SFT-generalization filtering findings. Caveat: the v1 card carries no coding benchmarks (only a v2 self-report that isn't this checkpoint), and a dense 12B reads ~12B params/token vs ~3B active for the MoE incumbent worker_general, so it is likely slower per-token on BW-bound CPU; gemma4_unified mainline support must be confirmed before any bench. Source: [intake-702](../research/intake_index.yaml).

### New (2026-06-05, adapter-serving references)

- **MinT is useful as a scaling reference, not an implementation target.** The June 5 intake corrected the provenance of the "Mind Lab" paper and found a concrete companion paper, but the implementation is closed-source. For EPYC's adapter-serving layer, LoRAX and S-LoRA are the code-backed primary references; MinT remains a conceptual scaling datapoint rather than the base of the local serving plan. Sources: [progress 2026-06-05](../progress/2026-06/2026-06-05.md), [08-doc-to-lora-prototype.md](../handoffs/completed/08-doc-to-lora-prototype.md).
- **Static small-adapter sets fit the single-user CPU host better than large dynamic adapter markets.** The actionable adapter-serving scope is a bounded set of known LoRA adapters plus per-request override, measured against bandwidth and memory behavior on this host. That keeps the design aligned with LoRAX/S-LoRA patterns while avoiding GPU-class assumptions that the current serving stack cannot satisfy. Sources: [progress 2026-06-05](../progress/2026-06/2026-06-05.md), [08-doc-to-lora-prototype.md](../handoffs/completed/08-doc-to-lora-prototype.md).

### New (2026-05-28, OPD diagnostics and training-only agent RL references)

- **OPD research now has a clearer "when does it help" diagnostic, but it remains training-side.** Intake-639 adds a per-token gradient-alignment framework for on-policy distillation, giving token/question/teacher granularity for where teacher guidance aligns with the ideal student-success gradient. This complements OPSDC/OPD survey notes but requires gradient access, so it is a future training-pipeline reference, not an inference-stack task. Source: [reasoning-compression.md](../handoffs/active/context-and-token-economy.md#track-reasoning-compression).
- **TIP is the canonical post-OPSDC token-selection refinement; SDAR is only a future agent-RL pointer.** TIP scores tokens with entropy plus teacher-student divergence and reports Qwen3-8B to 4B MATH-500 improvement at 50% retention, while SDAR layers a sigmoid-gated OPSD auxiliary loss on GRPO for multi-turn agent RL. Both are GPU/training-time techniques; swarm-dataset-distillation remains a data assembly and verification track, not a policy-training track. Sources: [reasoning-compression.md](../handoffs/active/context-and-token-economy.md#track-reasoning-compression), [swarm-dataset-distillation.md](../handoffs/completed/swarm-dataset-distillation.md).

### New (2026-05-27, swarm-as-dataset-generator gate)

- **Swarm-as-dataset-generator is gated on an external artifact, not accepted from the founder claim.** The Fortytwo-derived dataset-distillation handoff is deliberately stubbed until Strand-Rust-Coder-14B independently clears RustEvo2. A strong or qualified result promotes the pipeline; weak/no-go keeps the idea parked. This prevents spending weeks on fan-out, pairwise ranking, and fine-tuning based only on marketing evidence. Sources: [swarm-dataset-distillation.md](../handoffs/completed/swarm-dataset-distillation.md), [strand-rust-coder-rustevo2-verification.md](../handoffs/active/model-evaluation-queue.md#track-strand-rust-coder-rustevo2-verification).
- **If promoted, the pipeline reuses existing EPYC infrastructure rather than inventing a separate swarm stack.** Candidate generation should reuse the bulk-inference campaign fan-out, ranking should reuse the autopilot Bradley-Terry machinery, and evaluation must use a held-out domain suite that the BT judge never sees. Fine-tuning remains GPU-gated; EPYC's CPU role is generation, ranking, verification, and deployment of a quantized specialist. Source: [swarm-dataset-distillation.md](../handoffs/completed/swarm-dataset-distillation.md).

### New (2026-04-22, DD4)

- **Post-training diversity collapse is STRUCTURAL (in weights), not a generation-format issue** [intake-441, arxiv:2604.16027]. OLMo 3 three-lineage study: Think models lose most semantic diversity at SFT stage; Instruct models see larger effects from DPO. CoT suppression preserves answer-level diversity in Think models — collapse is in the weights, not the generation format. **Inference-time interventions (conciseness prompts, temperature adjustment, reasoning-length alarms) cannot recover training-time diversity loss.** Decomposition: diversity loss = quality-control component + residual/genuine-narrowing component. Task-dependent. **Implication for EPYC**: (1) model selection must include diversity metrics (distinct-2, self-BLEU, entropy, TTR) alongside accuracy for any checkpoint swap — see `eval-tower-verification.md` EV-8; (2) PromptForge mutation diversity is fundamentally bounded by base-model diversity, so a diversity-coverage term is needed (autopilot AP-35); (3) SFT-dominant narrowing on reasoning tracks, DPO on chat tracks — training-pipeline choices have measurable downstream impact. Deep dive: `/workspace/research/deep-dives/diversity-collapse-posttraining.md`. **Tier 2b amended 2026-04-22 (Verbalized Sampling, arXiv 2510.01171)**: load-bearing "inference-irrecoverable" claim is refuted — a distributional-sampling prompt recovers 66.8% of the base-model diversity gap. EV-8 amended to multi-signal gate (Tier 1 WARN / Tier 2 REJECT only when distinct-2 drop > 20% AND semantic-embedding-agreement drop > 10% AND quality not up AND VS-recovery < 50%). **Scaffolding landed 2026-04-22 (NIB2-42)**: `src/safety_gate.py` (EvalResult + SafetyGate, NaN-safe, warn-only default), `src/tools/diversity/metrics.py` (entropy/distinct-n/self-BLEU/TTR/semantic-agreement), `src/tools/diversity/verbalized_sampling.py` (recovery probe). Baseline population + warn→reject flip inference-gated.


- Agents can beat official model instruction tuning on narrow tasks like function calling (+22pp on BFCL) but achieve only 23% vs 51% on general post-training benchmarks [agent-training-posttrainbench-act.md]
- Medium reasoning effort outperforms high for strong models: GPT-5.1 scored 19.7% (medium) vs 17.2% (high) while using half the tokens [agent-training-posttrainbench-act.md]
- ACT contrastive training preserves general reasoning (+1.85pp GPQA-Diamond) while imitation learning causes catastrophic forgetting (-6.91pp) [agent-training-posttrainbench-act.md]
- Cross-size ACT transfer works: 4B trained from 8B data achieves 91.79% OOD vs 8B's own 88.06% [agent-training-posttrainbench-act.md]
- SkillBank structured skills use 30-80 tokens each vs 200-500 for raw trajectories, yielding 5-15x compression [Ch.15 SkillBank]
- A 7B model with SkillRL skill augmentation (89.9% ALFWorld) outperforms GPT-4o (48.0%) and Gemini-2.5-Pro (60.3%), validating memory quality over model size [Ch.15 SkillBank]
- OPSDC self-distillation shows reasoning can be actively harmful: removing ~2,750 tokens predicts 28%+ relative accuracy improvement under independent error model [reasoning-compression.md]
- SEAL control vectors are incompatible with SSM-hybrid architectures (Gated Delta Net collapses generation to 1 token) [seal-concise-reasoning experiment]
- The SkillBank FailureBridge exports high-quality mitigations (success_rate >= 0.7, >= 3 attempts) from the Kuzu FailureGraph as failure_lesson skills [Ch.15 SkillBank]
- **SFT generalization depends on reasoning pattern structure**: DeepSeek-R1 traces (33.3% Propose steps, 0.53 Propose-to-Propose transition) produce 21pp worse generalization than gpt-oss-120b traces (22.5% Propose, 0.34 transition) on Llama3.1-8B despite lower training loss [sft-generalization-reasoning-patterns.md]
- **Low SFT loss is a misleading quality signal**: R1's lower overall loss comes from trivially learned routine tokens ("dilution effect"), not better reasoning on hard transitions where loss is comparable [sft-generalization-reasoning-patterns.md]
- **Trajectory filtering by branching density is a zero-cost fix**: Removing branch-heavy trajectories from R1 data improves AIME24 by +3.2pp and BeyondAIME by +5.5pp on Qwen2.5-7B. Filtering by branching keywords has limited overlap with filtering by length [sft-generalization-reasoning-patterns.md]
- **Repeated exposure dominates coverage**: 2.5k samples x 8 epochs outperforms 20k x 1 under fixed 640-step budget; independently confirmed: 128 epochs on 400 samples beats 1 epoch on 51.2k by 12-26pp (arxiv:2602.11149) [sft-generalization-reasoning-patterns.md]
- **Safety degrades asymmetrically with reasoning SFT**: Reasoning improves while safety degrades with long-CoT SFT -- any future fine-tuning must include safety benchmarks [sft-generalization-reasoning-patterns.md]
- **Aletheia RLVR training is scale-dependent**: 1.5B needs on-policy GRPO + negative samples, skip thinking traces. 14B needs thinking traces + negative samples for stability. DPO is catastrophic at 1.5B (-23.4%) but viable at 14B [eval-tower-verification.md]
- **TTS accuracy does not predict RL training effectiveness**: SWE-RM (intake-368) showed two verifiers with identical accuracy produce completely different RL outcomes (AUC 0.805 smooth vs AUC 0.710 collapse). ECE + AUC are critical missing eval metrics [eval-tower-verification.md]
- **Simula provides a principled mechanism-design framework for synthetic data generation and evaluation.** Simula (arxiv:2603.29791, intake-410, TMLR 2026 with J2C certification) decomposes data generation into four independently controllable axes: coverage (taxonomy-based global diversification), local variation (meta-prompting), complexity (configurable complexification fraction), and quality (double-critic rejection sampling). Key finding: there is no single optimal way to generate synthetic data -- the relationship between data properties and downstream performance is deeply idiosyncratic. High complexity yields +10% accuracy on GSM8k (strong teacher, 88%) but hurts on LEXam (weak teacher, 57%). The full system (all axes) almost always dominates simpler baselines despite costing 5x more inference per data point -- training costs dominate generation costs. Quality > Quantity: better data scales better. [simula-synthetic-data-generation.md](../research/deep-dives/simula-synthetic-data-generation.md)
- **Simula's taxonomy generation nearly doubles coverage over zero-shot approaches** (Level Ratio Coverage 1.72 vs 0.83) while maintaining soundness (0.97). The generator-critic refinement loop discovers edge cases humans missed (novelty score 0.94). Global diversification (deep taxonomy sampling) drives dataset-wide embedding diversity; local diversification (meta-prompting) drives within-cluster variation. The two are additive. [simula-synthetic-data-generation.md](../research/deep-dives/simula-synthetic-data-generation.md)
- **Student-teacher saturation bounds distillation utility.** Simula shows CTI-RCM saturates at ~65% student accuracy vs 70% teacher (bridging 83% of the gap at 128k samples). Beyond this point, more data yields diminishing returns regardless of quality. When teacher accuracy is low (LEXam 57%), the double-critic correctly rejects 61% of generated data -- the pipeline becomes extremely inefficient but produces correct behavior (not generating wrong training data). [simula-synthetic-data-generation.md](../research/deep-dives/simula-synthetic-data-generation.md)

## Actionable for EPYC

- **ACT training pipeline (5-day PoC)**: Collect 5K-10K expert trajectories from architect model on orchestrator tasks, sample alternative actions from worker, train worker via GRPO to discriminate. Expected +5pp on agentic tasks with reasoning preservation. Data collection: 1-2 days, training: 1 day, eval: 1 day.
- **SkillBank is deployable now**: Feature-flagged, 139 tests passing, all infrastructure wired. Enable `ORCHESTRATOR_SKILLBANK=1` and run distillation with available teacher models.
- **Conciseness prompting already deployed**: Added to worker_general, worker_math, coder_primary agent files (Action 1, reasoning-compression.md). Zero-cost, 37% token reduction on easy problems.
- **OPSDC difficulty signal**: KL divergence between concise-prompted and base output is itself a difficulty routing signal -- large divergence = easy problem, small = hard. Implementable at zero training cost.
- **Memento block-level reasoning compression**: 2-3x KV cache savings composing with existing Hadamard quantization. llama.cpp feasibility confirmed (2026-04-13). Blocked on training data (OpenMementos-228K available, MIT).
- **SEAL control vectors**: Viable only for MoE and dense models. Do NOT apply to SSM-hybrid architectures.
- **Trajectory filtering for any future training data**: If using OpenR1-Math-220k or DeepSeek-R1 distilled data, MUST filter by branching density (Proxy 2: branching keyword proportion) before training. Unfiltered R1 traces produce 21pp worse generalization on Llama3.1-8B. Zero training cost -- preprocessing only.
- **Depth over breadth for SFT**: When training reasoning adapters, use repeated exposure (128 epochs on curated subset) rather than large single-pass datasets. Token accuracy serves as the saturation indicator. Safety evaluation mandatory alongside capability evaluation.
- **Aletheia 1.5B for CPU verification inference**: Pre-trained ThinkPRM-1.5B or Aletheia-1.5B models can be downloaded and quantized today for T2 eval tower process verification. Training recipe (on-policy GRPO, binary rewards, 2:1 pos/neg ratio, temperature 1.0, no thinking traces at 1.5B) deferred to DGX Spark.
- **Simula's taxonomy-based coverage analysis for eval set construction**: Generate deep taxonomies for eval domains (coding, math, reasoning, tool use), map existing eval questions to taxonomy nodes, compute Level Ratio Coverage to identify under-represented sub-domains, and generate targeted questions for gaps. Zero training cost -- uses local LLM for taxonomy generation and coverage scoring. Applicable to benchmark construction and specialist routing seeder.
- **Simula's complexity-aware insights for routing**: A model's optimal complexity band is bounded by its competence (teacher ceiling). For routing: high-complexity queries should route to strongest model, low-complexity to cheapest. Elo complexity scores could serve as routing classifier features.

## Open Questions

- Can ACT's cross-size transfer scale from 2x ratio (4B from 8B) to 4.5x (7B from 32B)?
- Does SkillBank skill injection measurably improve routing outcomes in production A/B tests?
- What is the interaction between reasoning compression and speculative decoding acceptance rates?
- Can OPSDC's self-distillation be applied to Qwen models with LoRA (paper only tested full fine-tuning)?
- What is the quality cliff when stacking Memento block masking with Hadamard KV quantization and AM compaction?
- Does the 21pp architecture-dependent gap (Llama3.1-8B vs Qwen2.5-7B at 5.1pp) generalize beyond math to code and agentic tasks?
- Can branching density (Propose step %) serve as a runtime quality signal for routing decisions, not just training data filtering?
- At what model scale does DPO become viable for RLVR verification training (Aletheia shows -23.4% at 1.5B, viable at 14B)?
- Is TPO (intake-404) a viable GRPO replacement for Tier 3 training? TPO claims 7x fewer steps on sparse rewards (7.4% vs 50.4% at H=10) and stable multi-epoch training. Only tested at 1.5-1.7B; awaiting 7B+ replication.
- Does Code2LoRA-Evo's GRU per-diff recurrent state degrade over long commit histories (state drift), or does it stay stable enough to keep a coder adapter fresh without periodic full regeneration? (intake-707 reports +5.2pp at the benchmark horizon; long-horizon behavior untested.)
- Does the AVB meanmax-pool + freeze-then-unfreeze-last-3 + differential-LR recipe transfer from the author's `paper_answers_reward` distribution to *our* seeding/eval `(reference, response, score)` pairs, and does it beat the 3-level binary `q_reward` ladder on rank-agreement with graded truth?
- Can the AVB paraphrase-blindness be fixed with a paraphrase-augmentation stage on top of the recipe, or is a 22-66M sentence-transformer fundamentally too small to learn synonym-equivalence -- forcing a larger encoder and breaking the CPU-cheap premise?
- Does test-gated execution-verified CoT distillation (intake-702 recipe) actually beat unfiltered or non-executed CoT for a CPU coder role once measured against the real incumbents (Qwen3.6-35B coder_escalation, gemma4-26B-A4B worker_general), or is the dense-12B per-token cost on BW-bound CPU a disqualifier regardless of trace quality?
- Does the Text-to-LoRA validation spike (intake-771, Gemma-2-2b-it hypernetwork) actually produce a useful text-conditioned adapter on a base we can load, and does that finding justify reopening the doc-to-LoRA line — or does REPL/in-context retrieval already cover every specialization need the spike would target?
- Does Cross-LoRA's ~14% per-task lift recovery (intake-765) hold on OUR bases and tasks when re-measured, rather than on the paper's <1% commonsense-QA deltas where a high base score masks the gap — i.e. is a training-free CPU weight-space port ever worth the fidelity loss for this roster?
- Can the mutual-kNN alignment metric (from the Platonic/Capacity analysis, intake-770) serve as a cheap per-pair pre-screen for whether an adapter or drafter will transfer across two of our roster bases, given that extracting the representations is itself GPU-gated?
- Does the SPIRAL-style training-free parallel-trace + recursive self-aggregation pattern (intake-732/746/747) beat a same-inference-compute majority-vote baseline on our largely non-verifiable production traffic, or do its math/verifiable-only gains evaporate (or invert under correlated errors) off the verifiable-reward regime?
- Once external frontier-HF / GLM-loop traces (intake-736/739) are opted into a trusted source, does on-policy self-distillation of the compressed CPU worker beat the offline W3a planner-distill QLoRA — and can the trace-publish redaction step (W-aux) reliably catch reasoning-span secret leakage that deny-patterns miss?

## Related Categories

- [Reinforcement Learning](reinforcement-learning.md) -- ACT uses GRPO; OPSDC uses reverse KL; SkillBank references SkillRL; TPO (intake-404) replaces GRPO via cross-entropy target fitting; Poly-EPO/Polychromic (intake-748/749) are diversity-preserving RL objectives
- [Cost-Aware Routing](cost-aware-routing.md) -- reasoning compression directly reduces routing costs; adapter/drafter transfer feeds the rotating-roster specialization question; AVB reward-model recipe's primary home
- [Speculative Decoding](speculative-decoding.md) -- the Platonic/Capacity portability caveat (intake-770) mirrors the cross-tokenizer spec-dec acceptance-cap finding; drafter distillation (FastDraft, TIP/TRACE token selectors) is trained here, consumed there
- [KV Cache](kv-cache.md) -- Memento block masking and SEAL interact with KV cache management
- [Context Management](context-management.md) -- SkillBank prompt injection and context-folding are complementary

## Source References

- [Reasoning Compression handoff — 2026-07-28 looped-transformer lineage section](/workspace/handoffs/active/context-and-token-economy.md#track-reasoning-compression) -- loop-placement taxonomy, dive-verified Huginn/probe/Loopie/retrofit rows, watch triggers; backed by intake-902..912 in `research/intake_index.yaml` (7 Stage-2 dives 2026-07-28, per-entry `dive_corrections` carry the primary-source evidence)
- [Progress 2026-07-28 — research intake digest](/workspace/progress/2026-07/2026-07-28.md) -- session-level record of the batch outcomes (Loopie overturned, Huginn 50B framing, throughput provenance corrections)
- [PostTrainBench + ACT deep dive](/workspace/research/deep-dives/agent-training-posttrainbench-act.md) -- Agent-driven post-training results, ACT contrastive training methodology, cross-size transfer validation
- [Ch.15 SkillBank & Experience Distillation](/mnt/raid0/llm/epyc-orchestrator/docs/chapters/15-skillbank-experience-distillation.md) -- Production SkillBank architecture, distillation pipeline, recursive evolution, ~2,020 LOC implementation
- [SEAL Concise Reasoning experiment](/mnt/raid0/llm/epyc-inference-research/docs/experiments/seal-concise-reasoning.md) -- Control vector results across MoE/dense/SSM architectures
- [Reasoning Compression handoff](/workspace/handoffs/active/context-and-token-economy.md#track-reasoning-compression) -- OPSDC analysis, TrimR evaluation framework, difficulty-adaptive routing signal
- [Memento handoff](/workspace/handoffs/active/context-and-token-economy.md#track-memento-block-reasoning-compression) -- Block-level KV compression, dual information stream discovery, composability analysis
- [SFT Generalization & Reasoning Patterns deep dive](/workspace/research/deep-dives/sft-generalization-reasoning-patterns.md) -- Branching density taxonomy, dilution effect, trajectory filtering, repeated exposure findings (intake-373/374/378)
- [Eval Tower Verification handoff](/workspace/handoffs/active/eval-tower-program.md) -- Aletheia scale-dependent RLVR recipes, SWE-RM TTS vs RL effectiveness, ECE/AUC metrics, ThinkPRM deployment plan
- [Simula Synthetic Data Generation deep dive](/workspace/research/deep-dives/simula-synthetic-data-generation.md) -- intake-410, TMLR 2026, reasoning-driven seedless framework, double-critic rejection sampling, calibrated Elo complexity scoring, taxonomy-based coverage (1.72 vs 0.83), mechanism design principles (no silver bullet, quality>quantity, complexity requires calibration), student-teacher saturation bounds
- [Ch.16 Calibration & Risk Control](/mnt/raid0/llm/epyc-orchestrator/docs/chapters/16-calibration-and-risk-control.md) -- Skill effectiveness scoring integration with confidence calibration
- [Swarm-as-Dataset-Generator handoff](../handoffs/completed/swarm-dataset-distillation.md) -- gated narrow-domain SFT distillation pipeline using bulk fan-out plus Bradley-Terry ranking
- [Strand-Rust-Coder RustEvo2 verification](../handoffs/active/model-evaluation-queue.md#track-strand-rust-coder-rustevo2-verification) -- gate benchmark for the Fortytwo public artifact before dataset-distillation promotion
- [Doc-to-LoRA Prototype (completed)](../handoffs/completed/08-doc-to-lora-prototype.md) -- Finding 1 (llama.cpp LoRA hot-swap IMPLEMENTED, verified), Finding 7 (zero orchestrator LoRA wiring, verified), reopen-trigger (GPU + REPL-uncovered need), and the 2026-06-20 Code2LoRA addendum
- [intake-707 Code2LoRA](../research/intake_index.yaml) (arXiv:2606.06492) -- hypernetwork-generated repo-specific LoRA adapters; net-new vs DocToLoRA = Evo/GRU per-diff variant + RepoPeftBench (604 repos, static+evolution). Hypernetwork training GPU-gated; external preprint, credibility 1
- [AVB Offline Reward Stack deep dive](../research/deep-dives/2026-06-20-avb-offline-reward-stack.md) -- tiny CPU-trainable pointwise MSE reward-model recipe (intake-706/716/717/719): 22-66M sentence-transformer, meanmax pool, freeze-then-unfreeze-last-3 + differential LRs, contrastive/confound augmentation, paraphrase-blindness caveat. Practitioner self-reported observations only
- [intake-702 gemma-4-12B coder fine-tune](../research/intake_index.yaml) -- execution-verified, test-gated CoT distillation (Composer 2.5 + Fable 5 traces, kept only on test-pass); community Apache-2.0 GGUF, no v1 benchmarks, credibility null
- [Cross-model LoRA-transfer / hypernetwork-adapter cluster deep-dive](../research/deep-dives/2026-07-02-cross-model-lora-transfer-cluster.md) -- two-axis map of adapter generation (task/doc/code/in-context/profile conditioning) vs porting (weight-space SVD / SVD-subspace / activation-heads / latent+converter-refit); identifies Text-to-LoRA (intake-771) as the one open-code+open-weights CPU-runnable spike and Cross-LoRA (intake-765) as the sole training-free CPU port; Platonic/Capacity portability caveat for small/heterogeneous rosters; all fidelity figures self-reported preprints (hypothesis-shaping only)
- [intake-764 PorTAL / intake-765 Cross-LoRA / intake-766 LoRA-X / intake-767 CAST / intake-768 SHINE / intake-769 Profile-to-PEFT / intake-770 Platonic Representation Hypothesis / intake-771 Text-to-LoRA](../research/intake_index.yaml) -- the eight-work adapter-transfer cluster; only LoRA-X and Text-to-LoRA are peer-reviewed; PorTAL is a product-lab writeup with no independent corroboration
- [intake-732 SPIRAL / intake-746 recursive self-aggregation / intake-747 aggregate-your-own-responses](../research/intake_index.yaml) -- trained "set RL" aggregator is GPU-gated; the training-free sample-N-parallel-traces + prompted/recursive aggregation pattern is minable at the worker/coder tier with a mandatory same-compute majority-vote control (via [reasoning-compression.md](../handoffs/active/context-and-token-economy.md#track-reasoning-compression) §2026-07-02)
- [intake-748 Poly-EPO / intake-749 Polychromic Objectives for RL](../research/intake_index.yaml) -- training-time diversity-preserving RL objectives; Tier-3 HW-gated forward-pointers, the training-side answer to the diversity-collapse bound
- [intake-736 pi-share-hf trace-publish/redaction / intake-739 on-policy self-distillation reference](../research/intake_index.yaml) -- F3 W-aux upload/secret-redaction pattern (scan reasoning spans; >60% secret leakage there) and the W3 self-distill variant; both external-trace sources UNTRUSTED under the operator-default label authority

## 2026 On-Policy-Distillation cluster — converging on token-selective objectives (2026-05-28)

**Maturing subfield, not collapsing.** Tier-2b expansion 2026-05-28 surfaced four concurrent 2026 OPD papers (`arxiv:2603.25562` Fu/CASIA · `arxiv:2604.13016` Li/Tsinghua "Rethinking OPD" → intake-644 · `arxiv:2605.11182` Zhu "Many Faces" · `arxiv:2605.10194` Wang TRACE → intake-645). None cite each other or the three existing OPD entries (intake-639 Apple "Unmasking OPD" · intake-642 Sang/Xu/Zhou TIP · intake-643 EffOPD) — independent parallel discovery. Convergent picture: naive sampled-token / all-token OPD on long reasoning trajectories is consistently broken (entropy spikes, length shortening, val drops, repetition loops); the fix family converges on **support-restriction** (top-K, overlap-mass, Soft-OR, per-token routing) and **distribution-shift stabilization** (cold-start SFT, RLVR-adapted teachers).

**Inference-side angles the initial intake missed.** Three of the family have downstream-checkpoint or logprobs-only artifacts deployable on our forward-only stack:
- **intake-639 (Apple, Unmasking OPD)**: diagnostic is logprobs-only (not gradient-access-requiring). Runs against any (student, teacher) checkpoint pair on our llama.cpp stack to screen third-party OPD-distilled releases. Relevance low → medium; credibility 5 → 6.
- **intake-644 (Tsinghua, Rethinking OPD)**: token-overlap-concentration metric (72%→91% overlap ratio during training; 97-99% of useful gradient mass on overlap tokens) is a single scalar computable from logprobs over teacher top-K — strictly simpler and more falsifiable than the gradient-alignment cosine. Two-stage cold-start-SFT-then-OPD recipe with 3K-7K response-length sweet spot. **Likely v1 token selector for any drafter we'd fund on cloud GPU**, over TIP Soft-OR.
- **intake-645 (TRACE)**: per-token tri-routing among {FKL, RKL, ∅(GRPO)}. **Scale-inversion** is the load-bearing finding — FKL dominates at 8B, RKL dominates at 1.7B. Anneal-to-GRPO schedule means trained model has **zero inference-time overhead**. For ≤2B drafters specifically, RKL-on-error variant is the v1 recipe candidate over Soft-OR.
- **intake-643 (EffOPD)**: SVD analysis shows OPD-trained 8B checkpoints have effective rank 2,341 vs 2,754 for RL-trained (top 1% captures 94.7%). Direct (un-tested by authors) corollary: **OPD-distilled models should LoRA-compress better than RL-trained ones** — evidence for the existing rank-8 default in Doc-to-LoRA Phase B ([`08-doc-to-lora-prototype.md`](../handoffs/completed/08-doc-to-lora-prototype.md)). Verdict not_applicable → worth_investigating.

**For Doc-to-LoRA Phase B** (when cloud-GPU rental opens): measure BOTH effective rank (from intake-643) AND top-K overlap-mass-fraction (from intake-644) on candidate OPD checkpoints — both predict LoRA fit-quality, prefer the simpler one if they agree.

**For FastDraft drafter training** (intake-624): for a 14B→1.5B drafter on rented cloud GPU, the v1 recipe candidate is intake-644's two-stage (cold-start SFT + overlap-restricted OPD); for ≤2B targets specifically, intake-645's RKL-on-error TRACE variant may dominate. TIP Soft-OR (intake-642) is reasonable but bench against both.

Sources: `research/intake_index.yaml` intake-639/642/643/644/645 + parked arxiv:2605.11182/2603.25562 · [`handoffs/active/context-and-token-economy.md` §2026-05-28](../handoffs/active/context-and-token-economy.md#track-reasoning-compression) · [`handoffs/completed/08-doc-to-lora-prototype.md` §Research-Intake-Update](../handoffs/completed/08-doc-to-lora-prototype.md) · `progress/2026-05/2026-05-28.md` §research-intake-batch.

## Compile Log

_Generated by `render_wiki.py restructure`: compile history, newest first. The sections above are the current state._

**Last compiled**: 2026-11-27 (kernel and systems research intake). Earlier: 2026-11-26 (research intake). Earlier: 2026-11-01 (intake backfill, IDs ≤2060, workspace-58). Earlier: 2026-11-01 (10-31 intake deep dives, workspace-58). Earlier: 2026-08-12 (the byte-level weight-delta geometry probe below has now EXECUTED, not merely been proposed: both ground-truth gates pass, GGUF delta-geometry is confirmed trustworthy at Q8, and the lineage statistic named as a risk in the prior text was independently confirmed to need the correction it predicted — see the same section)

### Compiled Update — 2026-11-01 (intake backfill, IDs ≤2060)

Verified research-intake findings (dive-verified entries not previously compiled into the wiki). Each bullet carries its anchored claim or `#record` citation; EPYC relevance is stated per entry.

- **MathSmith synthetic hard math** (intake-170#02) RL (GRPO) forges new hard math problems from scratch, rewarding structural validity, reasoning complexity and answer consistency. Already integrated; no new EPYC action.
- **BackLite FA3 sparse backward** (intake-178#record) Sparse FlashAttention-3 backward-pass layer. Dive: strongest not_applicable; training-only kernel, Hopper-only (H100/H200, CUDA >= 12.8), no CPU or ROCm path.
- **Simple self-distillation (SSD) for code** (intake-264#02) Sample at temperature then plain SFT lifts Qwen3-30B-Instruct from 42.4% to 55.3% pass@1 on LiveCodeBench v6, gains concentrated on harder problems. Worth investigating for local coder-model tuning.
- **On-policy distillation survey** (intake-266#04) First survey of OPD with an f-divergence framework and a three-axis taxonomy (feedback signal, teacher access, loss granularity). Worth investigating as a map for distillation work.
- **MegaTrain** (intake-334#00) Host-memory parameter/optimizer storage with GPUs as transient compute and pipelined double buffering, for 100B+ training on one GPU. Worth investigating only as a host-RAM offload idea; CUDA-stream based.
- **Math-CoT-20k** (intake-375#record) 20,480 verified long-CoT math samples. Dive correction: the `advantage` column is a uniform constant 1.0, so there is no quality signal; more dismissible than recorded.
- **OpenR1-Math-220k** (intake-376#01) 220k+ math problems with DeepSeek R1 traces (25 solutions/hour/H100). Dive correction: verdict changed not_applicable to already_integrated, since it supports the live reasoning-compression handoff (75%-solve-under-8k-tokens statistic).
- **KAT-Coder-V2.5 report** (intake-916#record) Frames agentic coding as a systems problem: AutoBuilder reconstructs repos into sandboxed fail-to-pass environments, with harness randomization. Dive re-derived Table 4 twice and confirmed alignment; adopt_component for the environment-building idea.
- **Qwopus3.6-27B-Fusion GGUF merge** (intake-924#record) Layer-weighted task-vector merge W = V2 + alpha(L)(Coder - V2) with embeddings, lm_head and MTP modules frozen. Dive redirected rather than rejected: MTP presence differs by quant (checked via GGUF header ranged reads), backwards from useful.
- **Decoupled DMD** (intake-929#04) DMD gradient splits into CFG-Augmentation and Distribution-Matching terms; CA drives few-step quality and DM stabilizes. Dive confirms the algebra (Eq. 5-6) and corrects one numeric mislabel; adopt patterns for image-model distillation.
- **KAT-Coder technical report** (intake-932#00) Four-stage curriculum with masking of erroneous tool-call gradients and trie-packed multi-branch trajectories. Superseded; dive answered the entry's central open question opposite to its guess and found an open artifact it missed.
- **KAT-Coder-V2** (intake-933#record) Specialize-then-Unify with five domain experts, and MCLA to reduce MoE RL log-prob variance; scaffold choice can flip benchmark rankings. Tables re-derived three times and agreed; adopt patterns.
- **Performance-aligned HPC code LLMs** (intake-984#00) PPO with a KL penalty where the CodeContests reward is stored-reference median runtime divided by generated runtime. Dive preserves the stored-reference hazard (reward depends on stale timings) and withdraws claims about isolated campaigns.
- **Multi-teacher distillation dataset** (intake-1007#record) Intended 57,937 SFT traces (48,283 Qwen, 5,307 GLM, 4,347 Kimi), but every config resolves to a 953,708-row union of current and stale Parquet. Dive overturned it as a safely consumable leakage-controlled dataset; release-engineering patterns only.
- **Rationales for direct preference alignment** (intake-1143#00) Adding a rationale log-likelihood term (RDPO) speeds convergence (DPO ~60% win rate at 9,000 steps) and works with ORPO and SimPO; permuted rationales collapse performance. Version drift (v4 current) noted; knowledge only.
- **Self-generated critiques for reward modeling** (intake-1145#00) Critic-RM improves reward-model accuracy 3.7%-4.7% (reported range 3.7%-7.3%) with self-generated critiques; unfiltered critiques hurt. v1 versus v3 differ by two cosmetic sentences.
- **Fine-grained human feedback** (intake-1146#00) Dense (sentence-level) rewards give the lowest toxicity and perplexity and better sample efficiency; per-category reward models beat a holistic one. One claim materially narrowed; version diff itself noted as a finding.
- **Qwen2.5-Coder report** (intake-1155#record) Six sizes (0.5B-32B) continue-pretrained on over 5.5T tokens, data-centric rather than architectural. Referent entry (already integrated), dived at abstract depth; Qwen coder weights run on the llama.cpp stack.
- **InstructCoder / EditEval** (intake-1158#record) Over 114,000 instruction-input-output instances for code editing; the dive product is an identification: the code EditEval lives inside InstructCoder and is not the identically named text benchmark. Superseded.
- **ProgramAsWeights (PAW) docs: hosted compile, local llama.cpp run** (intake-1466#01) Compilation is hosted (paw-4b-qwen3-0.6b); the artifact is pseudo-program text plus a ~23 MB Q4_0 GGUF LoRA adapter (intake-1466#01) run locally over Qwen3-0.6B Q6_K (~594 MB) via llama.cpp, with a compact GPT-2 124M WebAssembly path (~200 ms/call). All 7 key claims confirmed, but the claim that no accuracy numbers exist was overturned. The local runtime fits llama.cpp on EPYC; compile needs the hosted service.
- **programasweights-python SDK** (intake-1467#00) MIT SDK is a client for a hosted compile service (_DEFAULT_API_URL programasweights.com, intake-1467#00); inference is local with only httpx and llama-cpp-python, a base GGUF plus per-program LoRA with SHA/size checks, bundles are GGUF ZIP .paw archives. The repo's local-compile entry imports modules absent from the tree and it ships zero weight files (intake-1467#04), so local compile is not reproducible from the repo.
- **paw-4b-qwen3-0.6b compiler weights** (intake-1478#03) PAW Standard compiler built on Qwen3-4B-Instruct-2507 emitting LoRA programs for a Qwen3-0.6B interpreter; meta.json shows lora_rank 64, alpha 16, 64 bases, prefix_steps 64, reward gt_logprob (intake-1478#03). model.safetensors is 8,043,942,720 bytes; HF downloads are untracked (0 is not disuse), and the documented compile path remains hosted. Local compile of a 4B model is feasible in principle on EPYC CPU.
- **paw-4b-gpt2 Compact compiler weights** (intake-1483#03) Compact compiler (Qwen3-4B base, 8,043,942,720 B) producing LoRA for a custom GPT-2 124M interpreter with rank 64, alpha 16, 64 bases and prefix_steps 64 (intake-1483#03). The card says positions extended to 2048 while another source says 1024; the contradiction is recorded, not resolved, and there is no license.
- **paw-programs published corpus** (intake-1484#00) Corrected scale: 44,342 files, 7,362 program dirs, 7,226 .paw zips, 933,769,570,790 bytes and 32,726 downloads (intake-1484#00), replacing Stage-1's 434 bundles. Bundles are heterogeneous (6,500 canonical five-member dirs, 311 lacking meta.json); the runtime contract is inspectable from meta.json without compiling.
- **Luce open recipe for calibrated decision models** (intake-1516#00) Qwen3-4B-Base with LoRA r16/alpha32 plus a small decision head, trained with soft-target cross-entropy plus a Brier term (intake-1516#00), with per-type temperature calibration fitted after training (intake-1516#01). Rule-ticket results (E17) are self-reported and not recountable, and the '78% at 91%' figure is EXPERIMENTS.md-only from a different run block. Candidate recipe for a calibrated routing head.
- **DiscoPOP: LLM-discovered preference optimization** (intake-1592#02) LLM-squared loop proposes executable preference losses, trains and evaluates each on MT-Bench for ~100 candidates (intake-1592#00); LRML is a sigmoid-modulated logistic/exponential blend (tau=0.05). AlpacaEval 2.0 reproduces DPO 11.23 to LRML 13.21 (intake-1592#02), but PADLL scores 14.07 and differences are mostly not significant. Corrected: Eq. 4 reverses a sign; transfer is benchmark-dependent and unstable at extreme beta.
- **Looped Models Part II** (intake-1853#00) Author manuscript on terminal KV sharing, truncated BPTT and endpoint reuse near recurrent fixed points, with learned depth sampling and orthogonal input injection. Static verification only.
- **Multi-harness RL guide** (intake-1856#01) Guide requires exact engine token IDs, aligned behavior logprobs and explicit sampled-token masks for training; eval-only capture raises an error rather than counting as training data. Each GRPO group uses a single harness (intake-1856#02); mixture ranking is observational (single-seed, unequal exposure). Relevant to EPYC only as a recipe for trace capture if local models are ever RL-tuned.
- **JEV-27B decision adapter** (intake-1859#00) Jev 1.13 probabilities are distilled into a detachable adapter over a frozen Qwen3.8-27B backbone; base generation stays available by disabling the adapter (intake-1859#01). Authors concede inherited teacher mistakes and limited in-distribution fidelity evidence. EPYC: a one-token decision head on the 27B served model is a cheap routing primitive.
- **FineEnvs multi-harness RL** (intake-1867#00) Provides SETA, OpenCode and Harbor training/evaluation scripts; harness assignment follows task identity and manifests carry instruction hashes (intake-1867#02). Correction: failures after verifier grading can discard the grade, so evaluation reuse is not fully loss-free (intake-1867#01).
- **SmolDataEnv RL** (intake-1872#00) LFM final OpenCode-only 523/1000 vs multi-harness 542/1000 after 1000 optimizer steps each; baseline 421/998 is not a complete 1000-case measurement. Token and tool-savings comparisons are descriptive, not causal (intake-1872#01), and episode-level provenance is not exposed for recount (intake-1872#04).
- **OpenEnv capture/qualification** (intake-1873#00) Strict Harbor training API demands a training rollout and explicit loss_mask, preserving engine token IDs and per-token logprobs; eval purpose suppresses training eligibility (intake-1873#01). Optimizer diagnostic does not prove reward-normalized learning or weight sync (intake-1873#04).
- **Multi-harness credit assignment** (intake-1874#01) Unseen weak-ReAct Cross-Within is +0.25pp [-0.48,+1.02] at eight attempts, no equivalence established; Cross advantage reveals harness identity at +4.48pp above permutation null (intake-1874#02). Correction: residualization used a mismatched baseline population (intake-1874#03).
- **JEV-27B release code** (intake-1875#01) System 1 reads an option-normalized distribution from one-token outputs (max_tokens=1); wide-option, fallback and reasoning paths need extra calls. Calibration (fit_rows 10954) measures agreement with teacher distributions, not gold correctness (intake-1875#02); acceptance table lacks usable B0 values (intake-1875#03).
- **Jev Distill Corpus v3** (intake-1878#00) Three streams: Jev-labelled synthetic scenarios, memory-relevance pairs and reschematized Open-Jev rows, stored as normalized probability targets (intake-1878#02). Correction: the memory-relevance stream is contradicted by the companion model's exact-uniform [0.5,0.5] placeholder audit (intake-1878#03).
- **TRL capture and packing consumer** (intake-1887#00) Experimental GRPO rollout callback consumes prompt_ids, completion_ids and logprobs and must return the configured completions per prompt. All-None reward rows get zero advantage, but token-loss denominators are separate (intake-1887#02).
- **SmolDataEnv SFT** (intake-1896#00) Aggregate records for six completed two-epoch SFT runs; not a public, reproducible implementation. Correction: Bash 907 has 999/1000 and 850/1000 graded cells, and Bash 4677 has 33 notebook overlaps, so results are not clean held-out (intake-1896#01).

### Compiled Update — 2026-07-29: the Experience-Distillation premise inverts — the data is the lever, not the objective

**Confidence**: verified against the source's own tables (the readings below were
checked against the primary paper, not a summary); the figures themselves remain
**observation-grade** external results under MEASUREMENT.md.

#### Premise correction: this paper SUPPORTS dataset distillation

An earlier reading treated arXiv 2607.21051 ("Experience Distillation") as
evidence **against** the dataset-distillation thesis. That framing was
**inverted**. The paper's own ablations put the weight on the **data**, not the
objective:

- **Table 6** — the distillation *objective* is worth **~2pp** versus plain
  cross-entropy.
- **Table 7** — a teacher **prompting** change is worth **~38pp**.

Experience Distillation is therefore SFT on a **hindsight-conditioned,
regenerated corpus** — structurally the same shape as our own P2→P3→P4 pipeline,
with a concrete data-construction recipe attached. It is a **recipe source, not a
refutation**.
[`swarm-dataset-distillation.md`](../handoffs/completed/swarm-dataset-distillation.md) §Premise correction

**Two qualifiers that must travel with any number lifted from it:**

1. The headline **64.8% is same-task RETENTION**; out-of-distribution transfer is
   **+4.22pp**. Do not quote 64.8% as capability or transfer evidence.
2. The paper is **UNSIZED** — it publishes **no model size, no GPU count and no
   compute figure at all**. Any GPU-gated scoping built on it rests on a guess;
   mark the gap rather than imputing a scale.

**Three importable levers**, all text-space, all executable on frozen models with
no GPU: **hindsight conditioning**; an **enhanced teacher-reasoning prompt**; and
**branch packing** (>10× time reduction at equal-or-better quality).

#### A reverse-KL / on-policy-distillation negative worth keeping as a guardrail

The same source's Table 5 records GICL at **9.1% / 0.4%** against forward-KL's
**96.7% / 98.4%** — which rules out the currently fashionable on-policy-distillation
approach for **context-dependent** capabilities. Filed as a standing guardrail on
any future weight-space work rather than as a result we would cite forward.
[`gpu-acceleration-path.md`](../handoffs/completed/mi210-serving-program.md#track-gpu-acceleration-path) §2026-07-29 Stage-2 dive

#### The weight-space RL training half is DECLINED, not bridged

A first-party RL-training adapter exists for one harness candidate, and the
question of whether to preserve compatibility with it was live. The dive settles
it: llama.cpp has **none of the seven control endpoints** that path requires
(`/get_world_size`, `/pause`, `/resume`, `/init_weight_transfer_engine`,
`/start_weight_update`, `/update_weights`, `/finish_weight_update`), and the
reference weight-transfer module **hard-imports a vLLM NCCL engine**. Our stack
could therefore only ever act as a **frozen off-policy sampler**, which defeats
the async-GRPO premise outright — on top of separate-GPU, FSDP2-only and no
PEFT/LoRA path. The adapter's *existence* stays as a decision-matrix column;
the training capability is declined.
[`harness-selection-and-integration.md`](../handoffs/active/harness-program.md#track-harness-selection-and-integration) §HS-5 caveat

#### A merged LoRA fine-tune is inspectable at byte level — and its zero-delta set is free instrumentation

Byte-level comparison against the shared base established that one fine-tune is
**exactly** base + **256 LoRA target modules** (r=64, α=128, merged scaling 2.0),
matching the upstream merge report. The consequence for measurement is the useful
part: **~600 non-LoRA tensors are exactly zero-delta**, so any weight-delta
geometry probe over quantized artifacts gets a **free ground-truth measurement of
the dequant noise floor** — the quantity that decides whether such a probe is
trustworthy at all. A second free control: two fine-tunes that are independent
siblings off the same base should show a lineage statistic near 0 and flat; if it
drifts to 1.0 anyway, the statistic is an artifact rather than a finding.

**✅ 2026-08-12 — the probe executed, and both gates pass.** Streaming the local Q8 GGUFs
(stock / ThinkingCap / Fable-Fusion / MTP control) and dequantizing per tensor, auditor-recomputed
from the raw 401-row JSONL: **Gate (a), the noise-floor control, is decisive** — exactly 256
tensors carry real ThinkingCap deltas (the byte-level LoRA set, hit with zero threshold-tuning),
140/145 comparable non-LoRA tensors are bit-identical, and the residual on the rest tops out at
2.7e-9 RMS/element — a **~3,150× signal-to-noise separation**, which is the number that makes GGUF
weight-delta geometry a trustworthy instrument at Q8 rather than an assumption. **Gate (b), the
lineage control, confirms the predicted artifact**: `cos(L)` stays ≤0.011 and flat across all 64
layers (ThinkingCap and Fable-Fusion are independent edits off stock, as expected), but `p(L)`
drifts to ~0.45 — not because of shared lineage, but because `p(L) = cos(L)·r(L)` and `r(L)` runs
43–145× (Fable-Fusion's edit is far larger in magnitude than ThinkingCap's LoRA). **`p(L)` is
therefore scale-confounded and must never be read standalone; `cos(L)` is the lineage
discriminator.** A provenance finding fell out of the same run: ThinkingCap carries 15 extra
`blk.64.*` tensors that are name-identical to the MTP checkpoint's, not to plain stock — its tensor
topology descends from the MTP lineage, not from a plain-stock conversion. Two instrument defects
(a silent-drop exclusion path, and a broadcasting bug that attempted a 112 TiB allocation on a
non-single-block chunk) were found and fixed on this first real execution, with 3 new regression
tests. Observation-grade only; authorizes no model/role/lineup action on its own.
[`architect-model-selection-bench.md`](../handoffs/active/model-evaluation-queue.md) §zero-inference weight-delta geometry, [`progress/2026-08/2026-08-12.md`](../progress/2026-08/2026-08-12.md) §Weight-delta geometry probe EXECUTED

#### Reconstruct the baseline before crediting any fine-tune delta

A vendor's reported uplift of **+5.00 / +6.00 / +5.33** collapsed when its own
baseline was compared to the base model's **official published numbers**: the
vendor baseline runs **~10pp under** official, so the claimed uplift is **smaller
than the vendor-vs-vendor gap on the identical base model**, and the vendor's
headline 69.40 sits *below* the base model's published 73.4. This is a general
screen for any published fine-tune improvement — the delta is only meaningful
relative to a baseline you can independently locate.
[`progress/2026-07/2026-07-29.md`](../progress/2026-07/2026-07-29.md) §dive table

#### Source References

- [`swarm-dataset-distillation.md`](../handoffs/completed/swarm-dataset-distillation.md) — the inverted premise (Table 6 ~2pp objective vs Table 7 ~38pp prompting); same-task retention vs OOD transfer; the UNSIZED flag; the three importable data-construction levers
- [`gpu-acceleration-path.md`](../handoffs/completed/mi210-serving-program.md#track-gpu-acceleration-path) — the reverse-KL / on-policy-distillation negative recorded as a weight-space guardrail
- [`harness-selection-and-integration.md`](../handoffs/active/harness-program.md#track-harness-selection-and-integration) — HS-5: the weight-space RL training half declined on missing control endpoints and a hard vLLM dependency
- [`architect-model-selection-bench.md`](../handoffs/active/model-evaluation-queue.md) — byte-level LoRA merge structure and the zero-delta tensor set as free noise-floor instrumentation; the EXECUTED weight-delta geometry probe (~3,150× signal/noise separation, `cos(L)` vs scale-confounded `p(L)`, ThinkingCap's MTP-lineage tensor topology)
- [`progress/2026-07/2026-07-29.md`](../progress/2026-07/2026-07-29.md) — the vendor-baseline reconstruction that killed a published uplift claim

### Compiled Update — 2026-10-29: PAW compiled-specialist feasibility and abstention observations

- **PAW-2 feasibility (diagnostic, CPU only):** one compile with the pinned standard compiler (`paw-4b-qwen3-0.6b-20260407`, LoRA kind) produced a 21.8 MB GGUF-ZIP bundle (adapter.gguf, prompt template, meta, pseudo-program); one SDK call on the `qwen3-0.6b-q6_k` interpreter returned `positive`. 108.0 s wall, peak sampled RSS 6.16 GB (transients may be missed). No decision rule was declared, so this is not a tick.
- **Abstention on the author-labelled 100-case set:** binary 97/100; semantic 3-class 88 decided, 12 unsure, 87/88 correct on decided (0.989). Logit-confidence thresholding caught 0/3 baseline errors at 0.60-0.95 and 1/3 at 0.99 (22 abstentions). Direction matches the source record; single-domain, archive identity unproven.
- **Own-slice transfer is mixed (n=8 each, exploratory):** paraphrase TRANSFER_SUPPORTED (7/7 decided correct, 1/8 unsure); the contradiction slice TRANSFER_NOT_SHOWN (semantic 5/8 vs required 90%), with errors on superlative and differing-comparison-scope cases. Sentiment was not supported. No threshold superiority or general efficacy claim; noise floor not enrolled.

Sources: [paw-compiled-specialists handoff](../handoffs/active/model-evaluation-queue.md#track-paw-compiled-specialists); [paw3 paraphrase reserve progress](../progress/2026-10/2026-10-29-paw3-paraphrase-reserve.md); [paw3 sentiment preparation](../progress/2026-10/2026-10-29-paw3-sentiment-q0-preparation.md); [paw standard capacity checkpoint](../progress/2026-10/2026-10-29-paw-standard-capacity-checkpoint.md)

### Compiled Update — 2026-11-01 (10-31 intake deep dives, workspace-58)

**Confidence: dive-verified source readings; paper and vendor numbers are claims, not local measurements, and every derived task is proposed, not run.** Source record: [ws58-20261031 deep dives](../research/deep-dives/ws58-20261031/README.md).

- Declining Soft-MTP as pretraining (MTP-5) does not decline drafter fine-tuning: on a frozen trunk it equals forward KL (intake-2548#record, intake-2549#record; [w5_ft](../research/deep-dives/ws58-20261031/dives/w5_ft.yaml)). DF2-FT-1/2 and the onboarding rule W5FT-5 are summarised under speculative-decoding; W5FT-2 (frontdoor MTP head) and W5FT-3 (Flash-Next head, 1-2 week torch port) are smaller candidates.
- Looped transformers ([w1_loop](../research/deep-dives/ws58-20261031/dives/w1_loop.yaml), [w2_loop](../research/deep-dives/ws58-20261031/dives/w2_loop.yaml)): full-stack looping is strongest at fixed parameters (intake-2547#record, no wall-clock); PLT is the only wall-clock evidence (+2% latency for 2 loops, in-house GPU; intake-2571#record); LoopCoder-v2 R=2 lifts SWE-bench Verified 43.0 -> 64.4 but R=3 collapses (intake-2584#record); looped MoE still trails a non-looped larger MoE (intake-2551#record).
- llama.cpp: Nanbeige looped arch #25994 is merged upstream but absent from v10; the Ouro port #29823 is open, decoding at ~1/R (intake-2586#record, intake-2585#record). Proposed W2LOOP-1/CH-34: build both on an experimental branch and measure Ouro-1.4B at loops 1/2/4 on EPYC, promoting only if loops=4 decode >= 0.35x of loops=1 (predicted ~0.26x).
- GDN beta cap (intake-2587#record, single-author blog): OLMo-Hybrid (beta up to 2) solves a parity task where Qwen3.5-4B (beta capped at 1) is at chance. Knowledge-only.

### Compiled Update — 2026-11-01 (intake dive digest backfill, batch b, workspace-58)

**Confidence: verified** — 3 dive-verified intake entries whose Stage-2 results lived only as fields in `research/intake_index.yaml`. Each bullet cites the entry in `#record` form; the full claims, anchors and corrections are in the run digest linked per heading.


#### Run 2026-10-20, IDs 2116–2190 — [digest](../research/deep-dives/intake-digests/2026-10-20-ids-2116-2190.md)

- intake-2170#record (Harness-Zero): Evidence about where harness gains can live (weights vs external scaffolding), not input to the HIL-4 A/B/C loop-architecture decision. Portable mechanisms include a reviewer wrapper. Verdict worth_investigating, integrated; linked to episodic-memory-integrity.
- intake-2183#record (AI4AI at Test-Time): Mechanism and caution only: a strong model writing deterministic, routed, format-enforcing scaffold code for a weak model is the weights-free form of consultant/grunt, with gains scaling with the weak target. Verdict adopt_patterns, integrated; linked to delegation-context-preassembly.
- intake-2184#record (EvoHarness-RL): Evidence that frozen prompt-level memory/skill stores do not help a small open policy (mixed to negative against ReAct) while trained coordination does, plus an experience-store maintenance design. Verdict adopt_patterns, integrated; linked to episodic-memory-integrity.

### Compiled Update — 2026-11-01 (intake dive digest backfill, batch d, workspace-58)

**Confidence: verified** — 5 dive-verified intake entries whose Stage-2 results lived only as fields in `research/intake_index.yaml`. Each bullet cites the entry in `#record` form; the full claims, anchors and corrections are in the run digest linked per heading.


#### Run 2026-10-21, IDs 2341–2373 — [digest](../research/deep-dives/intake-digests/2026-10-21-ids-2341-2373.md)

- intake-2357#record (MCR-RNNT unified ASR transducer): NVIDIA trains one RNN-T for offline plus buffered streaming with a symmetric KL between modes, halving the low-latency WER penalty (12.48 to 8.24 at 0.32 s) at 2x training compute; wave-1 curve and code-availability claims narrowed. Disposition monitor; linked to conversation-stack.
- intake-2358#record (UltiMed French-medical fine-tune): single-author fine-tune of parakeet-ultra: in-domain macro WER 9.0 to 3.4 on partly synthetic data at a measured +1.0 pp macro cost on general FLEURS; headline gain narrowed. Verdict adopt_patterns; linked to conversation-stack.
- intake-2368#record (Nemotron 3.5 ASR fine-tuning posts): marketing-plus-tutorial posts; the Greek and Bulgarian results are outside our language gate and the notebook is an AN4 toy, overturning the wave-2 'recipe' pointer. Transferable only as practice: replay and re-check non-target languages. Verdict adopt_patterns; linked to conversation-stack.

#### Run 2026-10-31, IDs 2546–2602 — [digest](../research/deep-dives/intake-digests/2026-10-31-ids-2546-2602.md)

- intake-2547#record (Looped Transformer paper): dive adds scope limits (dense, up to 1B, no MoE) and confirms the paper carries no latency data; usable as design guidance (full-loop vs middle-block, normalized re-injection for PLT) but not as decode-speedup evidence. Integrated via autokernel-champion-aggregate and gpu-acceleration-path.
- intake-2572#record (ThinkingCap HF model card): stage-1 GGUF list confirmed with exact sizes (IQ4_XS 95.5 GB); finetune keeps the MTP head (vendor statement), acceptance 2.77 vs 2.72 in vLLM, only 2 prompts on llama.cpp. Not a solution to INF-70 Axis E. Integrated via architect-model-selection-bench.

### Compiled Update — 2026-11-01 (intake dive digest backfill, batch a+c+e, workspace-58)

**Confidence: verified** — 1 dive-verified intake entries whose Stage-2 results lived only as fields in `research/intake_index.yaml`. Each bullet cites the entry in `#record` form; the full claims, anchors and corrections are in the run digest linked per heading.


#### Run 2026-10-20, IDs 2191–2213 — [digest](../research/deep-dives/intake-digests/2026-10-20-ids-2191-2213.md)

- intake-2193#record (Qwen3.8-27B-Coder390-EfficientThink card): Full-card read re-framed the LCB gain as a likely cap artifact versus the official LCB v6 figure and narrowed the "official MTP head fused" claim. Worth investigating; integrated via architect-model-selection-bench.

### Compiled Update — 2026-11-26 (research intake): evidence-ranked turns for distillation

**Confidence: external.** CARE-OPD uses student-seeded teacher completions and a response-confidence filter to collect histories, then uses downstream execution evidence to prioritize turns for distillation. On SWE-bench Verified, the authors report 59.5% success in 3.0 hours versus 57.1% in 5.5 hours for asynchronous one-turn online OPD, with 171.2k versus 308.1k environment actions. The replay-allocation ablation reports a 3.6-point success advantage over uniform replay and a same-size random subset. Teacher confidence measures distributional certainty. The execution effects of the individual replay responses are unobserved, and the fixed history pool can drift away from the current student. [CARE-OPD dive](../research/deep-dives/intake-nov26-kernels/2611.34756.md) (intake-2996#record).

The intake proposes a local diagnostic if source-era HIL recordings can be joined to independent first-deviation labels. Hold out whole tasks and compare evidence-ranked, random and depth-ranked turn lists at equal budgets, recording independently judged hit rate, late-turn recall and abstentions. This would measure offline turn selection. HIL-16b's four-arm real-prefix replay has its own execution acceptance criteria. [Harness handoff](../handoffs/active/harness-program.md).

#### Source References (2026-11-26, evidence-ranked turns)

- [CARE-OPD paper review](../research/deep-dives/intake-nov26-kernels/2611.34756.md)
- [November 26 intake plan, RI-2996](../research/deep-dives/intake-nov26-kernels/stage3-plan.md)
- [Harness handoff, HIL-16b and research-intake monitor M9](../handoffs/active/harness-program.md)

## Compiled Update (2026-12-29)

**Confidence: verified** — S4 Colab closures with committed receipts; figures are measured, not author-reported.

- **`COLAB-MOBIUS-FLASH-DMLORA-V5-1` — `GO`** (`intake-4982`, `intake-5020`, `EIR@1e144bc02`, `9.59 CU` on `G4`, `/mnt/raid0/llm/artifacts/mobius_flash_dmlora_v5/`): `val` macro AUROC `0.6062->0.7859` (+18.0 pts), Acc `45.3%->72.1%`, NLL `1.463->0.624` (-57.4%); `hardneg_val` `1.0000` ceiling held with NLL `-65.1%`; exact `0.0` TD-16/17 frozen-core non-interference. Upstream fixes: `mobius_network.delta_rule` upper-triangle `exp(+inf)*0=NaN` (256/256 -> 0/256 NaNs via `masked_fill(-inf)`) and `inverse` in-place `.copy_()` autograd.
- **`DM-LoRA v6` (`KnowLine-4B-Gen5.5`)** (lineage `intake-4982`, `EIR@cfcf1285f`, `6.41 CU` on `A100`, `/mnt/raid0/llm/artifacts/knowline_4b_dmlora_v6/`): live 3-tier tool-equipped capture (`2,937` train / `437` val / `80` hardneg_val, `0` overlap) lifted `fast_worker_gate` (+2.08 pp acc, +0.0048 AUROC, -0.0129 ECE), `pre_routing.route_tier` (+0.0095 AUROC, -0.1244 ECE, -0.1295 NLL) and aggregate NLL (-0.0127); legacy-val AUROC/acc dipped slightly (-0.0084 / -1.01 pp); `gguf_security_gate scan CLEAN`.
- **`COLAB-TILDA-4B-SELF-DISTILL-PILOT-1` — `DROP`** (`intake-5011`, `EIR@68d6ad28c`, `49.71 CU <= 62 CU`, `/mnt/raid0/llm/artifacts/tilda_4b_self_distill/`): 2 seeds (`42, 137`), 150-item GSM8K held-out (`k=4`), `Qwen3-4B-Thinking-2507`, selection-tuned `lambda*=0.50` (`50.0%` vs `34.4%`/`43.8%`). `GRPO` `41.67%` (`pass@4 54.33%`) and `SDPO` `39.92%` (`pass@4 51.33%`; shortest chains `679.6` vs `719.7` base) both beat `TILDA(0.5)` `37.58%` (-2.33 pp vs SDPO, 95% CI [-5.00, +0.25]; -4.08 pp vs GRPO, [-6.92, -1.42]).

### Source References (2026-12-29, S4 Colab closures)

- [S4 Colab progress 2026-12-29](../progress/2026-12/2026-12-29-s4-colab.md)
- [Colab training program handoff](../handoffs/active/colab-training-program.md)

#### Compiled Update (2026-12-29, intake-20261229-dec29)

P1 and P15 specify three Dec-8-approved Colab pilots with a combined ceiling of 118 CU.

- **COLAB-MOBIUS-FLASH-DMLORA-V5-1 (P1, ≤18 CU).** Train a rank-16, alpha-32 DM-LoRA v5 adapter on frozen MOBIUS-1 Flash using existing transition-edge labels and Choice/Yes-No readouts. Calibrate per edge on validation data. Check AUROC, NLL and directional flips against zero-shot MOBIUS on validation and hard negatives, then verify TD-16/TD-17 non-interference with the adapter off. The exported adapter supplies the adapted arm of the paired comparison against zero-shot MOBIUS and both live deciders (intake-4982, intake-5020).
- **COLAB-TORCHSPEC-V2-DF2-REPLAY-PILOT-1 (P15, ≤38 CU).** Reuse one target hidden-state capture for DS41F-1214/Qwen4 DFlash2 training. Check `anchors.py` eligibility and offsets, Zen 5 SMG token-ID and loss-mask parity, and bit-exact interrupted Drive resume. Measure epoch-2 replay speed and held-out mean acceptance length for dense versus strided anchor schedules (intake-5010, intake-5043).
- **COLAB-TILDA-4B-SELF-DISTILL-PILOT-1 (P15, ≤62 CU).** Compare two seeds on Qwen3-4B-Thinking-2507 with shared sampling and an external verifier. TILDA computes the arithmetic mixture of reference and prompted-teacher probabilities with `logaddexp`. Compare with SDPO (λ=1) and GRPO, tune λ only on the selection split, and score a disjoint 150-item holdout. The gate is ≥3 percentage points over SDPO with a positive paired 95% lower bound and ≤1 point of pass@4 loss. Track reasoning length alongside accuracy and coverage (intake-5011).
- **M1 holds.** DSpine2-lite, H-Spec-lite, RSI-Galaxy SFT, s³ swarm RL, Skill2Env, 27B PHOTON, PHOTON-v2 and own-harness RL remain at 0.00 CU under their respective triggers or operator holds. [Stage 3 plan](../research/deep-dives/intake-20261229-dec29/stage3-plan.md)
- **Hessian self-distillation (M6).** The study trains an auxiliary head on a frozen interatomic model to predict molecular coordinate curvature. Its exact-reference validation is relevant as an evaluation pattern. The molecular workload is outside the LLM training program and remains at 0.00 CU pending an explicit chemistry consumer (intake-5017).

##### Source References (2026-12-29, intake-20261229-dec29)

- [stage3-plan](../research/deep-dives/intake-20261229-dec29/stage3-plan.md)
- [k0_mirage_torchspec](../research/deep-dives/intake-20261229-dec29/k0_mirage_torchspec.md)
- [k0_tilda_qwen4dsh](../research/deep-dives/intake-20261229-dec29/k0_tilda_qwen4dsh.md)
- [k0_hessian_inline](../research/deep-dives/intake-20261229-dec29/k0_hessian_inline.md)

### Compiled Update (2027-01-01, Dec 30-Jan 1 intakes: intake-5074..5285)

- **Forecasting and RL stability.** Mantic’s scalable forecasting agent blends outcome log scores with a reference ensemble’s expected log score and uses Stable-REINFORCE for asynchronous training. The Dec 31 S4 comparison kept SDPO (lam=1) over Stable-REINFORCE with tail-aware masking. Jan 1 confirmed the choice in the five-arm Premise-Lift RLVR ablation, closed at `b5dc3d5b1` as KEEP SDPO (lam=1) / DROP Premise-Lift. The final vLLM run cost 16.19 CU. (`intake-5118`, `intake-5119`, `intake-5245`)
- **P12 decontamination and retention.** Use uniform rank-16 LoRA, four-stage decontamination, assistant loss-token accounting and acquisition/backward-transfer/net scoring. The Jan 1 guard returned HOLD_KEEP_BASE after arithmetic training degraded tool formatting. (`intake-5169`, `intake-5182`, `intake-5245`)
- **FROST calibration.** S3’s disk-streaming dry run with per-layer checkpoints passed the ≤16 GiB RAM gate, unblocking Colab P13 for Qwen4-35B-A3B codebook calibration. (`intake-5203`, `intake-5206`)
- **Swarm-native worker LoRA.** The landed MCP referee prep unblocked the Colab pilot. The referee attributes calls to workers and scores shared profiling traces and failure reports for the matched-budget evaluation. (`intake-5229`, `intake-5231`, `intake-5274`)
- **Model transfer.** Weave-8B is a noncommercial research reference. SelfForge-12B-Dense’s verified-trace selection and held-out OptBench receipt inform the bounded Qwen repair LoRA transfer evaluation. (`intake-5093`, `intake-5094`, `intake-5115`, `intake-5145`, `intake-5146`)

#### Source References (2027-01-01, Dec 30-Jan 1 intakes)

- [Dec 30 Stage 3 plan](../research/deep-dives/intake-20261230-dec30/stage3-plan.md)
- [Dec 30 intake digest](../research/deep-dives/intake-digests/2026-12-30-ids-5074-5147.md)
- [Dec 31 Stage 3 plan](../research/deep-dives/intake-20261231-dec31/stage3-plan.md)
- [Dec 31 intake digest](../research/deep-dives/intake-digests/2026-12-31-ids-5148-5201.md)
- [Jan 1 Stage 3 plan](../research/deep-dives/intake-20270101-jan01/stage3-plan.md)
- [Jan 1 intake digest](../research/deep-dives/intake-digests/2027-01-01-ids-5202-5285.md)
- [Jan 1 research intake progress](../progress/2027-01/2027-01-01-research-intake.md)
- [Jan 1 S3 closeouts](../progress/2027-01/2027-01-01-antigravity-s3-orch.md)
- [Dec 31 S4 Colab results](../progress/2026-12/2026-12-31-s4-colab.md)
- [Jan 1 S4 Colab results](../progress/2027-01/2027-01-01-s4-colab.md)
