# Speculative Decoding

**Category**: `speculative_decoding`
**Confidence**: verified

## Compiled update — 2026-11-27: Weight reuse across F32 verification columns

- The merged OpenCL F32 verification path reuses a loaded weight vector across narrow columns. The final predicate limits it to 2–8 columns and at most 512 output rows, with alignment and workgroup guards. Wider output matrices retain tiled GEMM. The Adreno result exercises one model and one acceptance trace. The filed local census groups retained calls by data type, rows, K, width, and actual dispatch to bound the possible benefit of this reuse pattern for HIP and CPU. [intake-3010#record](../research/deep-dives/intake-nov27-kernel-systems/intake-3010.md).

### Source References (2026-11-27 research intake)

- [Verified dive digest](../research/deep-dives/intake-digests/2026-11-27-ids-3006-3024.md)
- [Run summary](../research/deep-dives/intake-nov27-kernel-systems/run-summary.md)
- [Approved Stage 3 plan](../research/deep-dives/intake-nov27-kernel-systems/stage3-plan.md)

## Compiled update — 2026-11-26: Target-KV sharing, hidden-state mixing and draft-only exemplars

**Scope**: Partial paper and artifact reviews, author-reported benchmarks and filed EPYC follow-ups.

### DFly2 target-KV sharing

DFly2 uses the last accepted token's sparse-index selection to read paired target-layer MLA latents, eliminating a separate draft KV cache and scoring pass. For DS-V4.1-Flash the attended set includes 512 selected positions, a 128-token local window and six block rows. The near-90% prior-index overlap reported for one DeepSeek target measures selection coverage. The authors separately report 62% and 81% higher greedy serving throughput than DSpark on CodeSpan 64K and SWE 64K on H20 at matched per-user decode speed. AngelSpec's pinned docs cover export and serving for Hy4 variants and describe DS-V4.1/GLM vLLM serving as future work, despite released weights and training configs. [DFly2 paper review (intake-2988#record)](../research/deep-dives/intake-nov26-kernels/2611.34776.md) · [AngelSpec review (revision e02ea36, intake-2999#record)](../research/deep-dives/intake-nov26-kernels/angel.md).

EPYC filed **DF2-TARGET-KV-CONTRACT** for source and artifact inspection. Pin target/drafter revisions and map the layer pairs, KV stride and dtype, sparse selection epoch and rollback owner through accept, reject and slot reuse for DS41 and a dense 27B full-attention control. The dense arm checks target-context reuse. A GPU gather or NUMA-local CPU read still needs runtime validation at matched verification width after the ABI and artifact check. [Filed contract brief](../research/deep-dives/intake-nov26-kernels/stage3-plan.md#p5--speculative-decoding) · [Filing record](../progress/2026-11/2026-11-26-intake-nov26-kernels.md).

### HSM and HSGD for MTP heads

The paper's uniform HSM samples an aligned backbone or previous MTP state per token position at each training step. HSGD stochastically stops gradients after the first step while preserving forward values. The paper reports mean acceptance length rising from 5.19 to 5.57 at draft length 11 and temperature zero in its joint-training comparison. Its EAGLE-3 Qwen3-8B four-step comparison reports TTT versus HSM peak reserved memory of 70.3 versus 36.3 GiB per GPU across four GB300s. That leaves single-MI210 training fit unresolved. EPYC monitor M4 requires a per-position acceptance deficit and a compatible head/backbone pair. Compare acceptance by position and wall time at the same draft length for a released head, and account for weights, optimizer, gradients, activations and allocator peak in a one-card microbatch dry fit if training is needed. [HSM/HSGD review (intake-2989#record)](../research/deep-dives/intake-nov26-kernels/2611.34092.md) · [Monitor M4](../research/deep-dives/intake-nov26-kernels/stage3-plan.md#m4--speculative-decoding).

### AsymSpec draft-only exemplars

This AsymSpec conditions a separate draft model on solved examples and keeps the verifier prompt fixed. Its rejection-sampling guarantee requires the actual proposal probabilities on a shared token space and aligned generation histories. The authors report 2.29–4.95× faster decoding than autoregressive decoding on their tasks. In their A6000 ablation acceptance kept improving past 1,024 exemplar-prompt tokens as throughput fell. EPYC monitor M5 requires a compatible separate-checkpoint drafter serving a recurring task family. Compare target-only, symmetric draft, length-matched irrelevant exemplars and held-out task-matched exemplars at equal cache state, with the same verifier and sampler. Track draft KV, prefill time, TTFT and full session time as well as distributional correctness. [AsymSpec review (intake-2990#record)](../research/deep-dives/intake-nov26-kernels/2611.34010.md) · [Monitor M5](../research/deep-dives/intake-nov26-kernels/stage3-plan.md#m5--speculative-decoding).

## Compiled update — 2026-11-02: matched SR-6 and CAFE-1 outcomes

The Qwen3.6 greedy draft-MTP SR-6 diagnostic completed 45/45 responses with 15/15 matched token-identical pairs. Its width-3 aggregate gain of 11.57% was below the within-window A/A floor of 18.14%, as were all class gains, so the result is **inconclusive**; no registry change follows. The SW-2 successor's original parser rejected padded trace numbers; a corrected, separately retained parser matched observed caps and totals, but did not establish a v10 or universal result.

The archived-v9 SW-2 same-slot sequence requested caps 7, 0, omitted and 12, and echoed 7, 0, 8 and 8; draft totals were 32, absent, 38 and 23. Loaded implementation and serialization evidence support interpreting the absent count as zero and show drafting resumed at the default. The first run had no per-step trace. A separate successor had a native inconclusive verdict because its parser rejected padded trace numbers; a corrected, separately tested parser found observed maximum widths 7/1/2/7 for caps 7/1/2/7. The combined evidence supports scoped private-v9 behavior, not a v10 or universal claim. ([first run](../progress/2026-11/2026-11-01-handoff-speculative-decoding-mtp.md), [successor](../progress/2026-11/2026-11-02-handoff-speculative-decoding-mtp.md))

In the inspected experimental C5 qwen35 source, output normalization precedes `h_nextn`/`result_norm` and output projection. Do not normalize captured post-norm features a second time for KL-logit reconstruction; conditional output-row selection still requires position/selection binding and aligned-logit validation. This is a source finding, not numerical validation. ([source](../progress/2026-11/2026-11-02-handoff-df2.md))

The tested CAFE-1 p-min values 0.5, 0.75 and 0.9 failed mandatory greedy identity at 4/15, 6/15 and 5/15 respectively, with a 15/15 repeat baseline. The tested values were declined; the native rc1 and post-run predicate revision remain part of the record, with no performance or deployment claim.

Sources: [speculative-decoding progress](../progress/2026-11/2026-11-02-handoff-speculative-decoding-mtp.md), [independent SR-6 filing](../progress/2026-11/2026-11-02-handoff-codex-gen.md), [active handoff](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh).

**Sources**: 135 native document references (source review 2026-10-07)

## Compiled update — 2026-11-25: draft-tree and drafter-calibration dives (intake-kspec-1125)

**Confidence: inferred** (literature dives verified against paper text; our MI210 numbers are cited from existing rows, nothing new was measured).

The kspec Stage-2 dives re-read five draft-side papers against our served stack (Qwen3.8-27B GDN hybrid with DFlash2, MI210, mostly T 0.1-0.3). The common pattern: headline gains are real in the paper's regime (T = 1, GPU, modelled latency) and mostly do not transfer to ours.

- **Pando noise-coupled trees (`intake-2963#record`).** The noise-coupling losslessness proof holds only under a target-sampling verifier; it does not carry over to our recursive-rejection tree verifier, where a tree shape that depends on verifier randomness biases output. The effect vanishes at T = 0 and is small at low T, while the paper measures only T = 1. The 5.27x / 4.22x headline is greedy Pando without coupling and is roofline-modelled (only acceptance length is measured). Our own replay of the same idea (SPEC-DTREE-DICE V3) found no gain on A3B or 27B even at T = 1.
- **The ridge-point cost model does not predict MI210 verify cost.** It predicts 16-node verification within 1.02x of a decode step; we measured a 1.32x round-cost ratio at T16 (W1/8/12/16 = 31.4/43.5/61.3/62.4 ms). Kernel and hybrid-state costs dominate on our hardware; the official C21 T1.0 T16 sampled-tree gain is 1.035x and T0.3 is null.
- **Concurrency evidence is the load-adaptive-tree paper, not the deterministic-drafting one.** A fixed 64-node tree falls below the chain at C = 32; load-adaptive trees stay 7-16% ahead. The closest external datapoint to our lineup is UBTree on Qwen3.8-27B (tau 7.08, 4.78x) vs DFlash 2 (tau 5.78, 4.24x), TP4 batch 1 on GPU.
- **Draft temperature scaling (`intake-2964#record`).** Open drafters are underconfident, and one T_d < 1 yields about 5-10% accepted length, but only at T_t = 1 untruncated; a token-adaptive head gains under 1% over the global scalar, and our 27B replay gave +0.47% at best. **TreeSpark (`intake-2975#record`)** beats DDTree by 9-16% at equal budget (greedy) but beats a tuned chain only at batch 1; its load-aware policy shrinks to a chain, consistent with our own results.
- **LEGOSpec/DFlux (`intake-2965#record`).** The +13.7% (regular) / +34.7% (long) acceptance headlines are scoped: 13.7% is GSM8K on the A3B, 34.7% is against DLite not DFlash2, and matched 80K-sample training shrinks regular gains to about 1.3-7.8%. Nearly all long-context gain comes from the SWA-hybrid plus convolution backbone, not the corrector. Serving numbers are the authors' SGLang port on an unnamed GPU, not comparable to llama.cpp on MI210.

**Operational reading:** none of these changes the draft design on the C21/C22 path. Reusable pieces are the load-adaptive tree-shrinks-to-chain policy (already how we behave) and the matched-data caveat when comparing drafters.

Sources: [S1 Pando dive](../research/deep-dives/intake-kspec-1125/dive-S1-pando-trees.md), [S2 calibration dive](../research/deep-dives/intake-kspec-1125/dive-S2-draft-calibration.md), [S3 LEGOSpec dive](../research/deep-dives/intake-kspec-1125/dive-S3-legospec-gramdelta.md), [kspec Stage-3 plan (draft)](../research/deep-dives/intake-kspec-1125/stage3-plan.md), [digest 2026-11-25](../research/deep-dives/intake-digests/2026-11-25-ids-2956-2981.md).

## Latest source review — 2026-10-07

### Adaptive-width measurement prerequisite — 2026-10-07

Future adaptive-width work must **measure Q38P-1's verify-window expert union before using it** instead of an independent-routing model, and include task-class/depth controls. The local count measurement, flag sweep and controller rebuild remain proposals. External deepest-position acceptance bands are recorded as priors, not locally calibrated thresholds; code-only depth gains do not establish prose gains. The existing copy-spec cap-32 and three-prompt control results are already compiled above and need no new performance headline. See [speculation refresh](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh) and [CPU roofline program](../handoffs/active/cpu-decode-roofline-program.md).

## Source References

- [speculation refresh](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh)
- [CPU roofline program](../handoffs/active/cpu-decode-roofline-program.md)
- [DFlash2 experimental build](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build)

## Summary

Speculative decoding accelerates autoregressive inference by drafting multiple candidate tokens cheaply, then verifying them against the target model in a single batch. The fundamental promise is that verification of N tokens can be cheaper than N sequential decodes -- but on our EPYC 9655 CPU stack, this promise is architecture-dependent: it holds for dense and pure MoE models but breaks catastrophically on hybrid recurrent architectures.

Our production experience spans the full spectrum. Tree speculation on Qwen2.5-Coder-32B (dense, f16) yields +15.8% throughput. External drafting with a 0.75B Qwen3-Coder model gives +55% on dense 32B targets. But every speculative approach tested on Qwen3.5 hybrid models -- MTP-1, tree speculation (Approaches 0, A, C), and DFlash -- results in net-negative throughput (-53% to -66%). The root cause is that 75% of layers in Qwen3.5 are Delta Net recurrent layers that process tokens sequentially regardless of batch size, making multi-token verification O(N) instead of O(1). This "verification wall" is the single most important finding in our speculative decoding research, and it applies equally to all draft-verify paradigms: autoregressive, tree, and block diffusion.

The frontier technique is DFlash (block diffusion speculation), which drafts 16 tokens in a single O(1) forward pass through a 0.5B drafter -- a genuine architectural advance over the linear O(N) cost of EAGLE-style autoregressive drafting. On GPU, DFlash achieves 6.49 accepted tokens per round on Qwen3-8B (greedy). However, our 21-commit llama.cpp C++ port (forward pass verified bit-exact against HuggingFace) closed DFlash for our Q4_K_M stack: per-token acceptance was reported at 27% (no run receipt survives), yielding only 1.4% block acceptance, and the autoregressive drafter won decisively (36.5 vs 13.0 t/s). *(Corrected 2026-09-23: the original text attributed this to quantization noise in hidden-state extraction degrading the conditioning "beyond recovery". That cause is a hypothesis, not established. The 6.49 above is tokens-per-round, a different unit from our per-token rate; Laguna moved only 17.2% → 19.0% from Q4 to Q8; BF16/F16 targets are untested. See the 2026-09-23 section.)* A complementary technique, DART, uses a single-layer drafter with a 100GB n-gram trie from the Dolma corpus to prune draft trees, boosting acceptance by +0.5-0.7 tokens -- feasible on our 768GB+ RAM but with lower base acceptance (3.67-3.76 vs DFlash's 6.49).

A separate line of research addresses reasoning efficiency without touching the draft-verify loop. The short-m@k paper demonstrates that shorter reasoning chains are up to 34.5% more accurate than longer ones within the same question, because correct reasoning proceeds efficiently while incorrect reasoning wanders (95-188 backtracks for correct vs 269-352 for incorrect). This yields a zero-cost "length alarm" heuristic: when a `<think>` block exceeds 1.5x the difficulty band budget, cancel and re-generate with a fresh seed. The full parallel approach (k concurrent streams, take the first m to finish) requires multi-slot infrastructure we currently lack, but the heuristic alone integrates cleanly with our existing difficulty-band system at near-zero implementation cost.

A promising new direction is calibration-based early exit (TIDE, intake-422/423). Unlike LayerSkip/SWIFT which require fine-tuning, TIDE trains tiny MLP routers (~0.5M params) on cosine similarity between hidden states at checkpoint layers -- calibration takes <3 minutes on 2000 samples. On GPU, this yields 6.6-8.1% throughput gains. On CPU at batch_size=1, the gain is projected at 15-25% because (a) there is no batch compaction overhead, (b) layer compute is the dominant cost, and (c) the router check is a trivial matmul. Our fork already has `n_layer_exit` support across 7 model architectures including qwen3moe (production); the deep dive maps a 3-phase implementation path from external router → per-token exit → GGUF-embedded routers. This directly addresses the HSD finding that static layer-skip yields near-zero acceptance -- the learned router prevents quality degradation by only exiting tokens that have genuinely converged.

One adjacent acceleration bet closed definitively in July 2026: the 651GB local code corpus held as a prompt-injection / prospective n-gram-speculation source failed its clean-window A/B (no throughput or quality win on coding roles) and was deleted with operator approval — corpus-augmented prompt lookup is retired, and the draft-model-free ngram path remains a zero-RAM capability with no corpus behind it.

The current state of the art for our stack is not speculative decoding at all -- it is NUMA 4-way parallel serving (4 independent model instances on 48 threads each), which delivers 6.7x aggregate throughput on the frontdoor role. Speculative decoding provides incremental gains on top (+17-21% from draft_max tuning, +2-5% from tree branching on large dense targets) but is no longer the primary acceleration lever. The opening provided by REAP expert pruning is significant, however: REAP-25B is pure MoE (`qwen3moe` arch), meaning speculative decoding works where the hybrid frontdoor previously made it impossible.

### New Findings (2026-07-11 — Gemma onegraph collapses warm-up into the draft graph)

- **The Gemma MTP drafter picked up a small but architectural win: the warm-up pass can be folded into the 7-step drafting loop and replayed as one GPU graph.** The `onegraph` technique is lossless because the drafter is Q-only, KV-shared, and has no cross-position dependency across the warm-up phase, so the multi-position prepass is redundant. That makes the optimization a graph-construction simplification rather than a model-change: one launch, one replay path, same output. Sources: [gemma-challenge-kernel-techniques-v7.md](../handoffs/active/rocm-kernel-authoring.md#track-gemma-challenge-kernel-techniques-v7), [speculative-decoding-mtp-refresh.md](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh), [progress 2026-07-11.md](../progress/2026-07/2026-07-11.md).

### New Findings (2026-07-16 — `ngram-mod` composes with MTP, but quality gates stay task-level)

- **SUPERSEDED 2026-07-31 (`a126e43d`) — production launches `draft-mtp` ALONE; see `speculative_decoding_policy` in the master registry.** (Re-verified 2026-09-14 under SW-4: every `spec_type` in `derived/stack_priors.yaml` is `draft-mtp`, `none` or `baseline`, and `orchestrator_stack.py:407` emits that value verbatim.) Historical text retained: **The v7 worker launch now uses one combined speculative stack (`ngram-mod,draft-mtp`) instead of redundant worker lanes.** Upstream/common speculative code tries n-gram drafting first and falls back to the MTP drafter when no prompt-matching draft is available, so the conservative deployment is one server configuration rather than separate `ngram` and `MTP` pools. This keeps the mechanism invisible to AutoPilot for now: planners do not tune per-request `ngram` switches until the combined lane has task-level acceptance evidence. Sources: [gemma-challenge-kernel-techniques-v7.md](../handoffs/active/rocm-kernel-authoring.md#track-gemma-challenge-kernel-techniques-v7), [progress 2026-07-16.md](../progress/2026-07/2026-07-16.md).
- **The `ngram-mod` speed signal is workload-dependent and not quality-clean enough for default-on claims by itself.** The MI210 quiet-card retest showed Qwen2.5-Coder-0.5B repetitive JSON edit `292.5 -> 347.7 t/s` (+18.9%) and Gemma-4-26B-A4B Q4 with `--reasoning off` `85.7 -> 129.1 t/s` (+50.6%), but Gemma JSON/key correctness was not clean and outputs were not token-identical. Treat this as a speed lever that must be admitted through task acceptance, not a universal speculation win. Sources: [gemma-challenge-kernel-techniques-v7.md](../handoffs/active/rocm-kernel-authoring.md#track-gemma-challenge-kernel-techniques-v7), [progress 2026-07-16.md](../progress/2026-07/2026-07-16.md).
- **K5 quality evidence closes the immediate v7 speculation-risk gate for the refreshed candidate.** The corrected chat-endpoint K5 harness measured v6 and v7 candidate `8e5c555ab` identically on MMLU-Pro (`73/200=36.5%`) and GPQA (`50/195=25.6%`), with `0` query errors and comparator `PASS` at the `-5pp` threshold. The invalid raw `/v1/completions` attempt is explicitly discarded as a protocol error. Sources: [gemma-challenge-kernel-techniques-v7.md](../handoffs/active/rocm-kernel-authoring.md#track-gemma-challenge-kernel-techniques-v7), [progress 2026-07-16.md](../progress/2026-07/2026-07-16.md), `/mnt/raid0/llm/tmp/v7-quality-20260716-chat/v7_quality_gate_report.md`.

### New Findings (2026-07-16 — N5 frontdoor drafter alpha landed on patched experimental v7)

- **The final N5 checkpoint now has real acceptance evidence on the patched experimental v7 tree, not just readiness artifacts.** After the `draft-tree` output-capacity fix in `da1bf5e2f`, the rebuilt `build-hip/bin/llama-server` reports `version: 10077 (da1bf5e2f)` and the strict execute run at `/mnt/raid0/llm/epyc-inference-research/data/specdec_frontdoor_alpha/n5_retest_v7_execute_20260716T190836Z/summary.json` is `decision_grade=true` with `n5_spec_on` `376/376`, `positive_mtp` `355/401`, and `spec_off` `0/0`. This is the load-bearing N5 result: acceptance is now measured on the current candidate rather than inferred from the preflight. Sources: [gpu-drafter-mi200-investigation.md](../handoffs/archived/gpu-drafter-mi200-investigation.md), [Progress 2026-07-16](../progress/2026-07/2026-07-16.md).

### New Findings (2026-07-17 — draft-tree routing proof and hot-path cleanup)

- **K25 is now closed as a route-proof question: CDNA2 Q8_0 verify width `ne11=1` dispatches to MMVQ, while accepted speculative verify widths `ne11=2..9` and `33` dispatch to MMQ.** The path was proven in three layers: source audit showed the selector already uses `ne11 <= 1`; low-level `test-backend-ops` plus `rocprofv2` confirmed `n=1` uses `mul_mat_vec_q` and `n=2..8` uses `mul_mat_q`; and the final accepted external-draft request with `GGML_CUDA_LOG_MMVQ_ROUTE=1` captured real request-time MMVQ/MMQ route logs. The performance conclusion did not change: external draft-tree remains slower than the resident no-spec frontdoor lane, so this closes correctness/routing evidence, not economics. Sources: [gemma-challenge-kernel-techniques-v7.md](../handoffs/active/rocm-kernel-authoring.md#track-gemma-challenge-kernel-techniques-v7), [speculative-decoding-mtp-refresh.md](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh), [progress 2026-07-17](../progress/2026-07/2026-07-17.md).
- **K29 removed the speculative hot-path token-buffer malloc/free churn without changing batch ownership.** Experimental v7 `6b93ca027` replaces the extra draft-token sidecars in `common/speculative.cpp` with `std::vector<llama_token>` ownership and nulls `batch.token` before `llama_batch_free()`, so the batch free path keeps owning the embedding and metadata buffers while the speculative path stops doing manual token-buffer allocation. Sources: [gemma-challenge-kernel-techniques-v7.md](../handoffs/active/rocm-kernel-authoring.md#track-gemma-challenge-kernel-techniques-v7), [progress 2026-07-17](../progress/2026-07/2026-07-17.md).
- **The production-shaped Gemma worker lane re-confirmed `draft_max=2` as the default; deeper drafting over-drafts without paying back in accepted tokens.** The 8K CPU worker sweep on the live composed stack (`ngram-mod,draft-mtp`, assistant v6 Q8 draft, q8 KV, reasoning off) measured depth 2 at `87.76 t/s` with `492/666` accepted, depth 3 at `76.38 t/s` with `492/812` accepted, and depth 4 at `84.40 t/s` with `494/734` accepted. That is a useful constraint on the earlier onegraph discussion: there is no hidden gain from simply drafting deeper on the current worker lane. Sources: [speculative-decoding-mtp-refresh.md](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh), [progress 2026-07-17](../progress/2026-07/2026-07-17.md), [k35-optimized-stack-throughput-context-report-2026-07-17.md](../research/deep-dives/k35-optimized-stack-throughput-context-report-2026-07-17.md).

### New Findings (2026-07-17 — onegraph verify-side reframe, per-decode graph A/B, and two spec-dec correctness fixes)

- **The onegraph single-graph fold is DEFERRED because the measured spec-dec regression is verify-side, not draft-side — the draft loop is already graph-optimal.** K2's MI210 A/B showed per-decode HIP graph capture is net-positive on Q8 (gemma4-26B-A4B external-head spec-dec **+25%**, the production worker regime) but a **−5% regression on the same model at Q4**. K7's source audit localized the thrash: for the single-seq gemma4 `is_mem_shared` drafter every *draft* decode is `n_tokens=1` at a fixed position (shape-stable → the per-decode graph warms up once and replays), while the *target verify* decode is `n_tokens=n_drafted+1` and varies with acceptance every step, so the single pointer-keyed (`nodes[0]`, shape-blind) cache slot keeps resetting `warmup_complete` and verify runs eager. So the on-target fix is a shape-aware cache key (Lever A), NOT onegraph — which fuses the *already-shape-stable draft decodes* and does not touch the verify variability. Lever A was implemented env-gated and measured **NEUTRAL** (Q8 −2% with byte-identical output = correctness-safe but no speedup; Q4 noisy) → not landed, source reverted to a patch. A draft-depth sweep also refuted a deeper-is-faster hypothesis (clean sequential n_max 2 ≈ 4; the earlier "n_max 2→4 +20%" was a load artifact, retracted) — no draft-depth headroom to justify onegraph either. Sources: [gemma-challenge-kernel-techniques-v7.md](../handoffs/active/rocm-kernel-authoring.md#track-gemma-challenge-kernel-techniques-v7), [speculative-decoding-mtp-refresh.md](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh), [progress 2026-07-17](../progress/2026-07/2026-07-17.md).
- **A real onegraph implementation is a speculative+backend co-design, not a local edit — and ROCm 6.2 forecloses the variable-length form.** The draft loop is host-in-the-loop: each iteration does a hard `llama_synchronize`, a host read of the sampled token + h_row, a data-dependent `p_min`/`n_max` early-exit, and a host memcpy of h_row back into the batch. Folding it into one replayable graph requires keeping the sampled token and h_row on-device (bypassing the `get_sampled_token_ith` / `get_embeddings_nextn_ith` host contracts), dropping the data-dependent early-exit for a **fixed-N unroll** (MI210 ROCm 6.2 lacks CUDA-style conditional graph nodes, so variable-length drafting cannot live in-graph), and holding batch shape constant across all N sub-steps. Tensor *content* is not part of graph `node_props`, so a wrong-but-same-shape buffer silently feeds stale state and is NOT caught by re-capture — a correctness risk that makes it high-risk, not merely hard. Sources: [speculative-decoding-mtp-refresh.md](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh), [gemma-challenge-kernel-techniques-v7.md](../handoffs/active/rocm-kernel-authoring.md#track-gemma-challenge-kernel-techniques-v7).
- **Two silent spec-dec correctness bugs were fixed on experimental v7, both invisible to config validation.** (1) `common/speculative.cpp` recorded the draft-model path but then called `llama_model_load_from_file(params.model.path...)`, **silently reloading the TARGET model as the draft** in common/server paths (K32, `96986f5e9`); the fix loads the real draft path with draft-specific device/`n_gpu_layers`/tensor-buffer overrides, and an invalid `-md` path now fails at startup instead of masquerading. (2) `draft-tree` raised `n_seq_max` to 32 but left draft `n_ctx` unchanged, so `8192/32` left only a 256-token per-sequence draft context → long-output requests threw HTTP 500 near `n_tokens=257` (K33); the fix forces unified KV for draft-tree draft contexts, preserving full per-sequence context (`508/508` accepted on the repaired 1024-token run, though the Stage-1 economics gate still failed at `0.915×`). Sources: [gemma-challenge-kernel-techniques-v7.md](../handoffs/active/rocm-kernel-authoring.md#track-gemma-challenge-kernel-techniques-v7), [progress 2026-07-17](../progress/2026-07/2026-07-17.md).
- **Quality gating for any drafter/kernel candidate must be multi-suite downstream, never PPL-only** — the Gemma Challenge's PPL-only gate was gamed (the top *lossy* submission held PPL but lost 15 GPQA-Diamond / 40 MMLU-Pro points), which is why the v7 K5 gate scores MMLU-Pro + GPQA at production sampling. See [Benchmark Methodology](benchmark-methodology.md) for the gate discipline. Sources: [gemma-challenge-kernel-techniques-v7.md](../handoffs/active/rocm-kernel-authoring.md#track-gemma-challenge-kernel-techniques-v7), [speculative-decoding-mtp-refresh.md](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh).

## 2026-07-19 Update — v7 release boundary and repaired GLM-MTP

- The refreshed experimental-v7 tip was promoted as `production-consolidated-v7` on 2026-07-20 after production-role evidence cleared, with the reviewer route explicitly decoupled after GLM failed decision-grade C-CRAB P-REV-1 and the fast RM-2 alternatives also failed to clear the reviewer gate. This changed release sequencing, not the quality bar: future reviewer work remains a separate control-plane track. Sources: [v7 promotion](../handoffs/completed/v7-promotion.md), [GLM reviewer capability gates](../handoffs/active/reviewer-control-plane.md#track-glm52-reviewer-capability-gates), [model-probe scoreboard](../docs/reference/model-probe-scoreboard.md).
- Native GLM-MTP is now a repaired acceleration result rather than a reviewer-admission result. The matched CPU A/B delivered `5.33` decode t/s with `376/403` accepted drafts (`alpha=0.933`) versus `2.49` no-spec, but this does not establish reviewer quality or a GPU deployment path. Sources: [GLM reviewer capability gates](../handoffs/active/reviewer-control-plane.md#track-glm52-reviewer-capability-gates), [tree-draft forward-port plan](../handoffs/completed/tree-draft-forward-port-plan.md), [model-probe scoreboard](../docs/reference/model-probe-scoreboard.md).
- The release scope remains lossless and evidence-gated. `ngram-mod` remains workload-dependent, deeper drafting does not improve the current worker lane, and experimental-v7 GPU numbers remain observations until a production-named kernel is certified under P-GPU-1. Sources: [Gemma v7 kernel techniques](../handoffs/active/rocm-kernel-authoring.md#track-gemma-challenge-kernel-techniques-v7), [P-GPU-1 ratification package](../docs/reference/p-gpu-1-ratification-package-2026-07-18.md), [v7 promotion](../handoffs/completed/v7-promotion.md).

## Key Findings

### 2026-07-06 — VERIFIED protocol-pinned MTP temp→α spec sheet (model-specific, non-monotonic) · reproducibility root-caused · MTP +60.2% on F16 · tree-draft (DySpec) SHELVED — ⚠️ COMPILE-FLAGGED FOR HUMAN REVIEW

> **Review flag (project-wiki writer-evidence policy):** model-compiled from the v7-candidate spec-sheet session; **not adopted until human or measured review**. Every throughput/α number is an **OBSERVATION** — single MI210, serial, seed 42, no P-GPU-1 per MEASUREMENT.md — but each is now protocol-pinned (production temp + seed 42, fixed prompt, server model-identity VERIFIED, reps confirmed byte-identical at fixed temp). Sources: [findings-05c lever × category matrix (⭐ v7-candidate spec sheet)](../handoffs/completed/mi210-serving-program.md#track-fable5-window2-findings-05c-mi210-lever-category-matrix), [tree-draft forward-port plan](../handoffs/completed/tree-draft-forward-port-plan.md), [kernel reconciliation audit](../handoffs/completed/kernel-reconciliation-audit.md), [progress 2026-07-06 v7-candidate + GPU levers](../progress/2026-07/2026-07-06-v7-candidate-and-gpu-levers.md).

- **MTP/NEXTN temp→α is MODEL-SPECIFIC and NON-monotonic — there is NO universal "temp-0 inflates acceptance" rule; every spec-dec number must carry `(temp, α)`.** The verified single-stream curves (Qwen3.6, seed 42, v7-candidate kernel) diverge in *shape*, not just magnitude: **Qwen3.6-27B dense-GDN** is monotone-decreasing (MTP α .69 → .68 → .64 across temp 0 / 0.2 / 0.6); **gemma-4-31B pure-dense** is NON-monotonic and *peaks at temp 0.6* (α .49 → .45 → **.84**); **Qwen3.6-35B-A3B MoE** MTP is net-NEGATIVE at every temp. The generic "greedy decoding is a best-case for acceptance" heuristic holds only for the 27B; gemma inverts it. Consequence: the deployable figure is always the one measured at **production temp 0.1–0.3**, tagged `(temp, α)` — never a high-temp α quoted as the spec.
- **The "non-reproducible bounce" was a temperature-comparison error, not hysteresis.** An apparent non-reproducibility (gemma "45.7" vs a fresh "32") was root-caused: at fixed `(prompt, temp, seed)` reps are **byte-identical** (MMQ FP-drift is the only byte-difference vs plain, and it is deterministic per config). The spread came entirely from the model-specific temp→α curve × prompt-dependent α being compared *across temperatures without pinning*: gemma's old "45.7" was a temp-0.6 / α-.84 figure (deployable temp-0.2 = ~30); the 27B's old "40.4" ≈ the verified 41.4 @ temp-0.2. **α is the SPEED dial only** — MTP/NEXTN is distribution-lossless, so there is no quality tradeoff (coherence PASS at all temps); acceptance moves throughput, never output quality. This hardens the `feedback_production_sampling_seed_not_temp0` discipline: pin temperature, verify server model identity, confirm reps byte-identical, never compare α across temps.
- **Deployable single-stream tops (v7-candidate kernel, production temp), all `(temp, α)`-tagged:** Qwen3.6-27B dense-GDN **~41 t/s MTP** (α .68 @ t0.2, **+31%** over plain 31.7) · gemma-4-31B pure-dense **~30 t/s MTP** (α .45 @ t0.2, **+15%** over ~26) · Qwen3.6-35B-A3B MoE **FRONTDOOR ~101 t/s PLAIN** (MTP *loses*, ~90 < 101). This supersedes the earlier "gemma SS 45.7 / 27B SS 40.4" line, which conflated temperature and prompt. The frontdoor's PLAIN-beats-MTP result is the single-stream analog of the GPU-MoE-decode verdict (plain MoE decode is the bar spec-dec must clear).
- **MTP repays ~4× more on F16 than on Q8 — a BW-bound effect, but F16 is a precision choice, not a throughput one.** On a Qwen3.6-27B Q8→F16 dequant proxy (values preserved so α≈Q8's, isolating the kernel path): plain F16 19.37 → **MTP F16 31.03 t/s = +60.2%** (α 66.9%, mean-accept 3.00/3), vs Q8's +15.6%. Confirmed hypothesis: F16 is 2 bytes/param (more BW-bound), so each accepted draft token avoids a fatter weight read. **But absolute F16-MTP 31.0 < Q8-MTP 33.6 < Q8-MTP+MMQ 40.4** — F16's doubled weight bytes dominate, so F16 is never a throughput choice; MTP just makes the precision far cheaper. A true-fp16 GGUF is needed to confirm the real α; the fp16 download stays DEFERRED (Q8 is quality-lossless here).
- **Tree-draft (DySpec external-drafter tree speculation) is SHELVED — engine ported + validated, then dominated by embedded MTP on every stack target.** The DySpec Phase-1a port (a new `common_speculative_impl_draft_tree` subclass built into the v7-candidate, commit `46f876c12`) is bit-identical to linear draft on draft_n/accepted/α/output (the greedy-path collapse works as designed — engine CORRECT, milestone ACHIEVED). But the A/B on Qwen3.6-27B dense Q8 (external 0.8B qwen35 drafter, temp 0.2 / seed 42) is net-NEGATIVE vs plain: **draft-tree 17.42 ≈ draft-simple 18.60 < plain 31.17 ≪ embedded MTP 41.89** — the 0.8B external-drafter overhead isn't repaid on fast Q8 decode, and the near-free embedded MTP head dominates. Phase-1b's projected +15.8%-over-linear → only ~21.5 t/s, still < plain. **Every stack target ships an MTP head** (qwen 27B/35B/122B, gemma, and GLM-5.2 — which carries a native MTP/NEXTN head, `skip_mtp=False`, though it is an **inert stub on our fork**: the glm4-moe/glm-dsa NEXTN tensors load but are skipped in the forward pass), so no MTP-less niche remains for an external-drafter tree. The validated engine is banked (cheap to revive if a genuinely MTP-less target appears). **The better future GLM-5.2 spec-dec lever is finishing the native GLM MTP forward graph** (~90% scaffolded — a bounded qwen35-style port; gated on GLM-5.2 becoming runnable past the DSA gate, PR#21149), not tree-draft. See [tree-draft-forward-port-plan.md](../handoffs/completed/tree-draft-forward-port-plan.md).

### 2026-07-05 — MTP-on-GPU-MoE converged ~neutral · temp-0 A/B discipline · `-md` fix production-closed · prompt-lookup corpus retired — ⚠️ COMPILE-FLAGGED FOR HUMAN REVIEW

> **Review flag (project-wiki writer-evidence policy):** model-compiled, not adopted until human or measured review. GPU numbers are OBSERVATIONS (single MI210, serial, seed=42, no P-GPU-1); CPU A/B numbers are throwaway-harness observations, not protocol-cited. Sources: [md-double-load fix brief](../handoffs/completed/md-double-load-mtp-fix-brief.md), [corpus prompt-lookup revalidation (completed)](../handoffs/completed/corpus-augmented-prompt-lookup-revalidation.md), [progress 2026-07-05 CoT falsification + MTP](../progress/2026-07/2026-07-05-cot-falsification-and-mtp.md), [MoE aggregate deployment wins brief](../handoffs/completed/moe-aggregate-deployment-wins-brief.md).

- **MTP-on-GPU-MoE CONVERGED: ~neutral at production temperature — the 3-way flip-flop (−12% → +6.5% → −6.8%) is closed.** Root cause of the contradictory readings: each A/B measured a different, arbitrary output temperature instead of the deployed low-temp config. Full curve (Qwen3.6-35B-A3B, seed 42, experimental build with the `de447119f` MTP-verify MMQ dispatch fix): temp 0 (greedy) **+6.5%** at acceptance 0.79; temp 0.2 (**production** — registry intent 0.1–0.3) **−1.6%** at acceptance 0.63 (within single-sample noise); temp 0.6 **−6.8%** at acceptance 0.57. Verdict: **MTP is a WASH on GPU-resident MoE at production temp** — not worth enabling as a speed lever, but no longer a hard no-go; `de447119f` (+17.4% single-stream MTP-verify) is what neutralized the original −12% penalty. Do NOT re-quote "−12% / net-negative / no-go" as current — findings-05c still carries stale −12% cells in secondary tables (flagged there, not swept). The GPU-dense-vs-GPU-MoE substrate split from 2026-07-04 stands otherwise unchanged. Commits `93353884`→`ec2bda8e`→`7369b0ec`.
- **Measurement discipline (new memory `feedback_production_sampling_seed_not_temp0`): never A/B spec-dec at temp 0.** Greedy decoding inflates draft acceptance (best case), so temp-0 A/Bs systematically overstate spec-dec wins — this is what produced the spurious "+6.5% sign-flip" reading, corrected the same session. Literature cross-check: spec-dec is output-distribution-preserving at every temperature, and acceptance falls monotonically as temperature rises (our 0.79→0.63→0.57 curve is textbook). Consequence: low-temp production (0.1–0.3) is the *favorable* spec-dec regime, so ~neutral-at-production is the expected outcome, not an anomaly. Measure sampling-sensitive features at the deployed sampling config (temp + seed 42, per `f4a8a3ca`).
- **The `-md <same-file>` double-load fix is production-closed end-to-end; the CPU decode A/B closed MIXED — memory win, no speed win.** The launcher (`orchestrator_stack.py`, commit `5b4d8147`; legacy `LlamaCppBackend._build_command()` also guarded) now suppresses literal `-md` when `realpath(-md) == realpath(-m)`, keeping Gemma's genuine separate assistant-head `-md`. Live-reloaded 2026-07-03 (frontdoor + 4 quarter replicas + architect); post-reboot audit `same_file_md_count=0`. Post-reload acceptance confirms embedded NEXTN stays active without `-md` (aggregate token α 0.8204 incl. Gemma; frontdoor α 0.6188, architect small-sample 0.5556). Memory: affected-Qwen PSS **−20.8 GiB** (RSS −270 GiB, mostly duplicate mappings); Gemma control flat. But the quiet-window matched `/completion` A/B (Qwen3.6-35B throwaway server, mmap and `--mlock` arms) found the embedded no-`-md` path ~4% *slower* (ratio 0.959/0.962) at *identical* draft acceptance (α 0.791/0.794), while saving ~4.37 GiB load-PSS per instance. Decision: keep no-`-md` for duplicate-load hygiene + memory pressure; do NOT claim a CPU speedup (the +15.6% embedded-path win is GPU-measured only). Narrow rollback documented if production eval-fanout telemetry ever shows a sustained Qwen throughput regression.
- **Corpus-augmented prompt lookup RETIRED; the 651GB corpus is DELETED.** After the wiring/observability/health-probe repairs (retrieval provably worked: 6/6 preflight injection, p50 ~1ms), the clean-window prompt-injection A/B (AutoPilot stopped, `--confirm-clean-window`) failed: `coder_escalation` 28.11→27.86 t/s (−0.25, quality neutral-but-uninformative), `worker_general` 37.16→34.06 t/s (−3.10) with a failed quality gate (−0.55 vs −0.5 threshold). The distinct CPL-4b mechanism — corpus as a **static n-gram speculation source** via `llama-lookup-create/-merge` — was scaffolded and dry-run-validated but retired unexecuted by operator decision; `/mnt/raid0/llm/cache/corpus` was deleted (~651G reclaimed, ~965G now free). Native `--lookup-*` / `--spec-type ngram-*` remains a supported zero-RAM v6 capability but now has no corpus behind a static cache; any recreation requires a fresh handoff + protocol (archived V3 corpus measurements are not current evidence).
- **Drafter-roadmap adjacency: the GPU-reasoner "CoT scaffold" lane closed negative; verifier/selector is the forward GPU-assist mode.** Single-shot CoT-scaffold injection was FALSIFIED in both regimes (generator≈beneficiary: net −9/−2; generator>beneficiary: net −3, 1/21 rescue) — transplanted reasoning does not transplant capability — and the recursive self-debug loop was also weak (4% rescue, RL-ceiling-consistent). The literature-backed forward path for the MI210 reasoner helping CPU models is **verifier/selector best-of-N** (GenRM/GenPRM class), which does its own task rather than feeding the target — mechanically disjoint from draft-verify spec-dec, so the spec-dec drafter roadmap (α-gated external drafters, DFlash-on-HIP, NEXTN self-draft) is unaffected; the GPU-reasoner lane no longer competes for the same "GPU assists CPU decode" slot as a drafting mechanism. Full detail compiled in hardware-optimization.md.
- **MoE-on-GPU aggregate-serving levers (⏸ production HOLD, operator 2026-07-04) reconfirm "plain MoE decode is the bar spec-dec must beat" on GPU.** The zero-code aggregate wins (`-fa 1` at B≥8, bf16-for-aggregate, combined 1548 t/s @B128 on gemma-26B-A4B) raise GPU-MoE plain-decode throughput further and are detailed in hardware-optimization.md; the spec-dec-relevant facts here are that the brief's "MTP for MoE-on-GPU = −12%" cell predates the temperature-curve convergence above (~neutral at production temp), and that forcing MoE experts to MMQ at low batch (`mmid` threshold) is net-negative — MMVQ is the correct low-batch expert kernel, so there is no MTP-verify-style dispatch win to harvest on the expert path.

### 2026-07-04 — MI210 Qwen3.6-27B spec-dec campaign (MTP verify, head choice, substrate-dependence) — ⚠️ COMPILE-FLAGGED FOR HUMAN REVIEW

> **Review flag (project-wiki writer-evidence policy):** this subsection was model-compiled from the MI210 campaign docs and is **not adopted until human or measured review**. Every throughput number is an **OBSERVATION** — single-run, contended MI210 host, no P-GPU-1 per MEASUREMENT.md. Sources: [findings-05b MI210 inference architecture](../handoffs/completed/fable5-window2-findings-05b-mi210-inference-architecture.md), [progress 2026-07-03 MI210 campaign](../progress/2026-07/2026-07-03-mi210-qwen36-27b-speed-campaign.md).

- **The embedded-NEXTN MTP invocation is `--spec-type draft-mtp` with NO `-md`; same-file `-md` was a double-load bug.** `-md <same file>` loads a full second copy of the model as the draft (full forward per draft token) → ~0% MTP speedup; the zero-extra-load self-spec path is reached only when `-md` is ABSENT. GPU-pinned embedded MTP (n_max=3 optimal; n_max=5/7 regress) reaches **+15.6% single-stream on the 27B** (33.6 vs 29.06 t/s). CPU frontdoor/architect were fixed live on 2026-07-03: registries may still record a same-GGUF self-draft path, but the launcher suppresses literal `-md` for same-realpath Qwen NEXTN roles and keeps Gemma's separate assistant-head `-md`.
- **MMVQ→MMQ MTP-verify fix: +17.4%/+31.7% on dense-Q8, kernel-FLAT on MoE.** Small Q8 verify batches dispatch to per-column `mul_mat_vec_q` on CDNA2 instead of batched `mul_mat_q`; routing them to MMQ (experimental `de447119f`) gives +17.4% on Qwen3.6-27B and +31.7% on gemma-31B (both dense-Q8). It does NOT transfer to MoE experts (separate `get_mmvq_mmid_max_batch` dispatch); MMQ is numerically non-bit-exact so it **PERTURBS acceptance** (qwen36 −6pp, gemma-26B +4pp — a per-model coin-flip that dominates the MoE end-to-end delta over kernel speed). Evaluate any `mmid` follow-up on **acceptance-normalized step-rate, not raw t/s**. Kernel detail in hardware-optimization.md.
- **MTP is SUBSTRATE-and-arch-dependent — net-NEGATIVE for MoE on GPU, and head-quant-independent.** GPU-resident MoE plain decode already reads only active-expert bytes at 1.6 TB/s, so MTP draft+verify overhead isn't repaid: gemma-4-26B-A4B plain 96.6 vs MTP 84.5 (−12%); qwen36-35B-A3B frontdoor plain 97.9 vs MTP ~86 (−12%). **Head-quant control (gemma-26B): plain 94.3 vs Q8-head MTP ~89.6 vs f16-head MTP ~81.5 — BOTH heads lose to plain**, so the loss is MoE-verify + GPU-resident overhead, not head dtype. The DENSE 27B is the opposite (plain 29 vs MTP 33.6, +15%). **MoE roles that migrate to GPU should run MTP OFF (plain is faster); MTP stays a CPU/BW-bound and GPU-dense win.** *2026-07-05 supersession: the −12% magnitude is stale. After the MMVQ→MMQ verify fix and a full output-temperature curve, MTP-on-GPU-MoE CONVERGED to ~neutral (−1.6%) at production sampling temp — no longer a reason to avoid MTP on GPU-MoE, but still not a speed win. See the 2026-07-05 subsection below.*
- **EAGLE-3 no-go on qwen35-hybrid-on-GPU; MTP stays the head.** The community `Ex0bit/PRISM-EAGLE3` head loads and survives 900 tokens on our v6/HIP build (upstream #24541 Part-2 >700-token crash does NOT reproduce — a capability finding), but it is slower than MTP: **25.0 vs 33.6 t/s**, acceptance mean 2.34 < MTP 2.99. EAGLE-3 machinery already ships in v6 (`common/speculative.cpp:419-850`); it needs a trained qwen35 head + a relaxed `target_layer_ids_n==3` assert. The slowness is the same arch/substrate effect (MoE/hybrid plain-decode-on-GPU is already fast), NOT head-specific — EAGLE-3 is **untested/unrefuted for dense-transformer and CPU targets** (where it is SOTA).
- **GDN-MFMA verify kernel KILLED for decode; fused-verify was already built; DFlash held.** The qwen35 GDN verify is ALREADY one fused state-resident recurrent op with O(1) snapshot rollback (the "build a fused verify" idea-mine was falsified). rocprofv2 shows GDN decode @B=32 is memory/occupancy-latency-bound (MfmaUtil 0%) → no MFMA win (detail in hardware-optimization.md). DFlash stays **HELD** (v2-era worktree, CPU-only, block-mode never worked; go/no-go gates on a CPU offline block-τ≥4 that the GPU-only directive blocks). Two CPU-era verdicts flagged for GPU re-test: hybrid **tree-drafting** (state-clone cost flips — 149 MB @ 1.6 TB/s ≈ 0.1 ms) and **GPU-draft / CPU-target** (`-devd`/`-ngld`/`-otd`; CPU verify amortizes the weight read so no findings-02 amortization penalty).

### New (2026-07-03, α-measurement-first + DFlash promoted to an MI210 candidate)

- **The first α(drafter→target) measurement is a zero-cost production log read, not a bench, and G0 is now closed for the self-MTP baseline.** Every production text role already runs MTP/NEXTN self-speculation, and the v6 servers print per-position acceptance stats. The 2026-07-03 live parser report (`epyc-orchestrator/orchestration/reports/mtp_acceptance_report_20260703T114323Z.md`) found no failed MTP-configured roles and measured token α: architect_general `0.6854`, frontdoor `0.6582`, worker_general `0.8256`, aggregate `0.7580`. Frontdoor/worker had one quiet replica each with no acceptance lines, so the report marks those role groups `ok_partial_port_traffic`. This reframes the drafter leg: the question is not "can we draft?" but "does an *external* drafter beat the self-MTP α already in production?" Sources: [findings-02 heterogeneous GPU](../handoffs/completed/mi210-serving-program.md#track-fable5-window2-findings-02-heterogeneous-gpu), [completed findings-05](../handoffs/completed/fable5-window2-findings-05-intake-sweep-and-roofline-completed-through-2026-08-13.md), [gpu-drafter-mi200-investigation.md](../handoffs/archived/gpu-drafter-mi200-investigation.md).
- **DFlash is promoted from a "not-viable / same-deployment-wall" comparison to an explicit MI210/HIP candidate.** That wall was a *CPU* wall (recurrent/diffusion draft verification is expensive on CPU); on the MI210 the draft path runs on GPU with parallel scan, so the verification bottleneck disappears — the same reason `gpu-acceleration-path` revives DFlash/DDTree. Two forks: the deep-dive's O(1)-drafting port, and a HIP re-scope of the lucebox `llama.cpp-dflash-ggml` tree (currently CUDA-pinned). Still α-gated (G0 gives the baseline free); our own DFlash C++ forward pass is already verified correct to <0.01, so the algorithm was never the blocker; [unverified] that the reference kernels build on ROCm. Sources: [speculative-decoding-mtp-refresh.md](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh), [dflash deep-dive](../research/deep-dives/dflash-dart-diffusion-speculation.md), [lucebox deep-dive](../research/deep-dives/lucebox-hub-consumer-gpu-dflash.md).
- **A custom gfx90a dequant kernel helps spec-dec only for a batch-1 *latency* drafter.** Per the roofline synthesis (see hardware-optimization.md), the quantized-decode dequant gap is compensated by batched serving for throughput roles; a hand-authored Q4_K dequant-GEMV kernel earns its keep only where a GPU drafter runs at batch-1. Source: [completed findings-05](../handoffs/completed/fable5-window2-findings-05-intake-sweep-and-roofline-completed-through-2026-08-13.md).

### New (2026-07-02, MI210 landing — GPU-side spec-dec verified + MTP refresh + Qwen MTP port)

- **The MI210 hardware gate is OPEN — the fork's HIP build leg works on gfx90a, and GPU-side MTP speculative decoding is demonstrated.** The AMD Instinct MI210 (gfx90a, CDNA2, 64 GB HBM2e) is installed with ROCm 6.2 bind-mounted. An isolated worktree off `production-consolidated-v6` built with `-DGGML_HIP=ON -DAMDGPU_TARGETS=gfx90a` after one fix (bump the OCP-fp8 typedef guard to `HIP_VERSION>=60300000`, committed `0ebf1b4d7`, since ROCm 6.2 ships only `_fnuz` fp8). gemma-4-31B-Q4_K_M target + its 514 MB NEXTN head both offloaded to ROCm0 via `--spec-type draft-mtp -ngl 99 --spec-draft-ngl 99` decode **43.25 t/s = 1.44× over plain 30.01**, draft acceptance 59.7% (163/273), mean accept length 2.79 of n_max=3 (per-position 0.758/0.593/0.440) — direct evidence that head-on-GPU MTP is structurally sound (the per-step hidden-state hop is a ~µs PCIe memcpy, not CPU compute). All numbers are first-pass OBSERVATIONS on a contended host, not decision-gating. [gpu-drafter-mi200-investigation.md](../handoffs/archived/gpu-drafter-mi200-investigation.md), [progress 2026-07-02](../progress/2026-07/2026-07-02-mi210.md)
- **qwen35 (GDN / hybrid-SSM) decodes CLEAN on the GPU HIP path — this localizes the qwen35 speculative-decode wall to the CPU codepath, not the forward pass.** Qwen3.6-27B-Q8_0 (arch `qwen35`, gated-delta-net + full attention) ran at 28.69 t/s with `-ngl 99` and **no M-RoPE/GDN decode failures** — the v6 fork's `ggml-cuda` carries full delta-net/ssm-conv kernels (a strict superset of the `dflash` tree). This is a sharp contrast with the persistent CPU external-draft / tree-spec qwen35 failures in the N5 blocker notes (`invalid seq_id`, M-RoPE decode aborts), and it removes "qwen35 can't decode on our stack" as a GPU-path concern. It does NOT by itself supply the N5 frontdoor-drafter α — that gate is about acceptance, not forward-pass health. [gpu-drafter-mi200-investigation.md](../handoffs/archived/gpu-drafter-mi200-investigation.md), [progress 2026-07-02](../progress/2026-07/2026-07-02-mi210.md)
- **Vulkan is architecturally impossible on the MI210 — use HIP/ROCm.** RADV/AMDVLK/amdgpu-pro all enumerate zero devices for the compute-only Instinct MI200 (CDNA2/Aldebaran) family; only `llvmpipe` (CPU) shows. This complements the earlier GT 1030 falsification: the two non-CPU accelerators in the box are each unusable for a different reason (GT 1030 too BW-poor, MI210 has no Vulkan ICD). [progress 2026-07-02](../progress/2026-07/2026-07-02-mi210.md)
- **gemma-4-31B dense CPU MTP re-benched to ~1.84× on a clean host — the prior single-run 2.98× does not reproduce; on structured/code output it reaches 2.5–3.2×.** Clean 2026-06-22 gate-bench (host quiesced): baseline 9.14 → MTP draft_max=3 16.79 t/s (draft_max 3 > 4 > 2). On checkable code tasks the win is larger (Manacher's 2.55×, primes<100 3.19×) because predictable tokens draft at very high acceptance; generic prose accepts less. MTP output is **distribution-lossless, NOT byte-exact greedy** (batched-verify FP rounding flips greedy near-ties) — this supersedes the earlier "byte-exact under Leviathan verifier" claim as too strong. [speculative-decoding-mtp-refresh.md](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh)
- **Despite the real dense-MTP win, gemma-4-31B is Pareto-dominated by the gemma-4-26B-A4B MoE worker and was NOT promoted.** At equal ~90% suite quality, the A4B MoE reads ~3.8B active params/token vs the dense 31B's 31B, so on BW-bound CPU decode it wins the quality×speed frontier (~44.7 vs 26–32 t/s). Caveat: the "A4B ties dense-31B on quality" reading is a **saturation artifact of our ~90–94% suites** (public dense-Q4 gemma-4-31B evals land above ours, so it is not a Q4 penalty) — the domination is safe for the worker/general role where ~90% suffices, but must not be read as "A4B = 31B in capability." The lasting value of the MTP work is validating dense-CPU-MTP (2.5–3.2×), which justifies the Qwen3.5-9B dense path. [speculative-decoding-mtp-refresh.md](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh)
- **Qwen3.5-9B dense MTP confirms the dense-CPU-MTP thesis on a second (non-gemma) model: 14.90 → 29.30 t/s = 1.97×, 87% draft acceptance (184/211).** Verified via a fresh `origin/master` build (the new `llama_model_base` framework + #22673 MTP), since the cherry-pick into our fork is infeasible (below). Caveat: upstream-master kernels carry none of our fork's NUMA/CPU optimizations, so the verified quantity is the **~2× multiplier and end-to-end runnability**, not the absolute t/s. [qwen-mtp-llamacpp-port.md](../handoffs/active/model-evaluation-queue.md#track-qwen-mtp-llamacpp-port), [speculative-decoding-mtp-refresh.md](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh)
- **Landing Qwen MTP (#22673) in our fork by cherry-pick is INFEASIBLE — a model-framework generation gap, not enum glue.** PR #22400 (GDN partial seq_rm dependency) ported cleanly (`b139eba138`), but #22673's Qwen MTP graph is written against upstream's `struct llama_model_<arch> : public llama_model_base` refactor (nested `load_arch_hparams`/`build_arch_graph`/`graph`), while our fork is ~901 commits behind on the old `struct llm_build_<arch> : public llm_graph_context` pattern. The 25-file cherry-pick built into a structural wall. Realistic options: use a fresh upstream-master build for any Qwen-MTP need (loses our kernels; proven), reimplement the MTP nextn graph in our `llm_build_qwen35*` idiom (moderate, only if a Qwen-MTP model becomes deployable — none is), or rebase the fork ~901 commits (large, separate effort). [qwen-mtp-llamacpp-port.md](../handoffs/active/model-evaluation-queue.md#track-qwen-mtp-llamacpp-port)
- **Per-model MTP verdicts (2026-06-22 refresh): dense wins, MoE is marginal, hybrid is dead.** gemma-4-31B dense = real ~1.84–3.2× (Pareto-dominated, eval-only); Qwen3.5-9B dense = 1.97× (worth pursuing); Qwen3.6-35B-A3B (frontdoor/coder) = worth_investigating but **low EV** (pure MoE-A3B is the worst CPU-MTP case — 26B-A4B measured only 1.06×) and needs the hard #22673 port; Qwen3.5-122B-A10B (architect) = **DEAD** (MTP-1 already measured 0.56× net slowdown, 75% Delta-Net recurrent layers do not batch); Qwen3.5-27B and Qwen3-Next-80B = **DEAD** (same Delta-Net verification wall, only GGUF attempt 0.43×). [speculative-decoding-mtp-refresh.md](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh)
- **FR-Spec draft-vocab trimming reaffirms that verification, not draft quality, is the CPU wall.** Trimming the native-MTP draft LM-head to a frequency-ranked top-32,768 of the 248,320-token vocab is lossless (byte-identical at temp=0) and cuts the draft-head `mul_mat_vec_q` kernel ~85%, yet yields only **+1-3% end-to-end** on bandwidth-bound decode — because the draft head is a small BW slice. This corroborates that expert-verification overhead, not the drafter, governs CPU MTP throughput. [speculative-decoding-mtp-refresh.md](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh), [intake-740](https://github.com/ggml-org/llama.cpp/issues/25187)
- **MoE-Spec is now a proven mechanism with NO live consumer.** The 2026-06-12 portfolio pass corrected the earlier "gate released / integration can proceed" framing: the REAP role (its only B=40-deployable target) has been removed from production, the Coder B=64 result was not robust across builds/cache-states, and the frontdoor runs zero spec-dec today — so there is nowhere to deploy `moe_spec_budget`. Reopen is chained to first enabling frontdoor spec-dec and re-running the B-sweep on its actual verification batches. [moe-spec-cpu-spec-dec-integration.md](../handoffs/active/kernel-champion-and-promotion.md#track-moe-spec-cpu-spec-dec-integration)
- **New GPU-track spec-dec catalog entries (2026-07-02), all observations-only until the MI210 path matures.** DSpark (intake-738): semi-autoregressive draft head + GPU-utilization-keyed adaptive verification depth — a candidate Stage-5 trained-drafter, gated by the same α bins, but its adaptive-depth controller is CPU-inert and gemma4 native MTP is already ~77% saturated (low headroom); DeepSpec (intake-737) is its MIT training/eval pipeline (8-GPU default — single-MI210 retraining unproven). Graft (intake-742): training-free prune-then-graft draft-tree refill, on-topic for tree-native MoE-Spec but EAGLE-3/GPU-adjacency-based (catalog until a CPU n-gram-refill variant is measured). DFlare (intake-741): layer-wise-fusion DFlash draft-capacity scaling (+5-11% over DFlash, GPU) — **distinct from our closed DFlash-on-Q4_K_M** CPU result. TwoTower (intake-751/752): frozen-AR-backbone + trainable diffusion denoiser (2.42× at 98.7% quality, GPU-only) — the "freeze base, train a bolt-on parallel generator" factorization is adjacent to how we train MTP/NEXTN heads. [speculative-decoding-mtp-refresh.md](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh), [moe-spec-cpu-spec-dec-integration.md](../handoffs/active/kernel-champion-and-promotion.md#track-moe-spec-cpu-spec-dec-integration)
- **MI210 kernel roofline: the ~33%/47% ceiling is a quantized-dequant artifact, not general CDNA2 kernel immaturity.** llama.cpp gfx90a decode reaches ~33% (Q4_K) / ~47% (Q8_0) of the ~1.64 TB/s HBM roofline, but at fp16 (no dequant) it reaches 62% — the residual gap is specifically in the quantized MMQ dequant kernels. Flash-attn does not help batch-1 decode (`-fa 0` beats `-fa 1`); default MMQ beats forced rocBLAS. Matched-precision Qwen3-8B fp16: vLLM ~11% faster per-stream (69 vs 62.45 t/s) and +24% batched (1129 vs 910 gen tok/s) — vLLM's decisive edge is continuous-batching serving, motivating the ROCm kernel-authoring track for the quantized decode path. [progress 2026-07-02](../progress/2026-07/2026-07-02-mi210.md), [gpu-drafter-mi200-investigation.md](../handoffs/archived/gpu-drafter-mi200-investigation.md)

### New (2026-06-25, full-stack MTP sweep + draft-head precision + Qwen3.5-122B correction)

- **Full-stack MTP sweep on v6-iqk (tuned n-max, draft-mtp, same chat path, June 2026 — throttled host, relative comparisons valid):**

| Model | Quant | Base t/s | MTP peak t/s | Gain | Opt n-max | Accept |
|-------|-------|-----:|-----:|-----:|:---------:|:------:|
| gemma-4-31B dense | Q4_K_M | 5.2 | 15.4 | +197% | 6 | 0.43 |
| Qwen3.6-27B dense | Q4_K_M | 4.4 | 12.2 | +177% | 4 | 0.81 |
| Qwen3.5-27B hybrid-dense | Q4_K_M | 2.3 | 5.6 | +146% | 4 | 0.70 |
| Qwen3.6-35B-A3B frontdoor | Q8_0 | 20.7 | 41.8 | +103% | 4 | 0.82 |
| Qwen3.5-9B hybrid | Q4_K_M | 23.2 | 41.6 | +79% | 4 | 0.60 |
| gemma-4-26B-A4B MoE | Q4_K_M | 42.1 | 52.8 (f16 head) / 58.0 (Q8 head) | +25–38% | 2 | 0.75–0.80 |

Dense models gain +146–197% because MTP amortizes one weight-read across N tokens. MoE/hybrid models saturate at n2–4 (expert re-reads scale O(N×experts)). Sources: [iqk-port.md](../handoffs/completed/iqk-port.md), [progress 2026-06-25](../progress/2026-06/2026-06-25.md).

- **n-max is model/architecture-specific: dense scales to n6, MoE/hybrid peaks at n2–4.** Dense models (single weight-read per verify batch) benefit from longer drafts. MoE models re-read N×expert-sets per verify step — BW saturation hits earlier. Empirical confirmation: gemma-31B peaks at n6 (+197%); gemma-26B MoE peaks at n2 (+38% with Q8 head); Qwen3.6-35B-A3B MoE peaks at n4 (+103%). Sources: [progress 2026-06-25](../progress/2026-06/2026-06-25.md).
- **iqk kernels are neutral on the MTP verify batch — iqk and MTP compose cleanly.** Same-window A/B on gemma-26B n4: iqk-on 48.2 t/s vs iqk-off 48.1 t/s. No kernel change needed for MTP; iqk gains on prefill and non-verify decode steps stack independently. Sources: [iqk-port.md](../handoffs/completed/iqk-port.md), [progress 2026-06-25](../progress/2026-06/2026-06-25.md).
- **Qwen3.5-122B-A10B MTP feasibility — earlier dismissal was wrong; the arch is `qwen35moe`, same NEXTN loader as the +103% frontdoor.** MTP blocks are dense attention (not recurrent); rollback is supported (`llama-arch.cpp` includes QWEN35MOE). The prior "GDN wall / 0.56× dead end" was measured on the old ik_llama fork with no `draft-mtp` (stale path). NEXTN GGUF artifact download and bench are the next step. Sources: [progress 2026-06-25](../progress/2026-06/2026-06-25.md).
- **Draft head precision lever (gemma-26B specific): f16→Q8 head +28% at same acceptance.** See hardware-optimization.md for full analysis. Only models with a separate f16 vocab-embedding draft head have this lever; Qwen NEXTN heads share token_embd at model quant. Sources: [iqk-port.md](../handoffs/completed/iqk-port.md), [progress 2026-06-25](../progress/2026-06/2026-06-25.md).
- **v6-iqk + Q8 gemma head (42.78 t/s) beats ik_llama (38.63 t/s) by +11% on the worker model.** The consolidation gap is closed. The ik_llama advantage was per-step draft cost (f16 head), not acceptance quality (v6 acceptance 0.796 > ik 0.655). Sources: [progress 2026-06-25](../progress/2026-06/2026-06-25.md).

- **DeepSeek-V4-Flash ships an optional MTP sidecar that extends the self-drafting MoE pattern (2026-05-28).** The 3.6 GiB MTP-only GGUF side-file packages V4's multi-token-prediction head as a drafter for the V4 target, matching the broader "target family plus MTP sidecar" pattern already seen in Gemma4 and DeepSeek-V3-style work. It is a candidate reference only until `deepseek4` target loading and MTP sidecar API parity are verified in llama.cpp/ik_llama.cpp, followed by acceptance-rate measurement on EPYC workloads. Source: [moe-spec-cpu-spec-dec-integration.md](../handoffs/active/kernel-champion-and-promotion.md#track-moe-spec-cpu-spec-dec-integration).
- **Peer-verifier speculation is not draft-target speculative decoding.** The Fortytwo-derived spike concerns same-tier peers scoring partial generations mid-stream, possibly using a Bradley-Terry-style accept/reject loop. That is mechanically distinct from small-drafter/large-target speculation and is currently a scoping spike only; the first gate is whether the backend exposes enough mid-stream control to prototype it without multi-week llama.cpp surgery. Source: [peer-verifier-speculation-spike.md](../handoffs/completed/peer-verifier-speculation-spike.md).

- **Verification wall on hybrid recurrent models**: Multi-token verification on Qwen3.5 (75% Delta Net layers) costs approximately N times single-token decode. MTP-1 measured 0.56x throughput at batch-size 2. Tree speculation measured -53% to -66% across three implementation approaches (frozen multi-path, per-path sequential replay, checkpoint/clone-cell). DFlash projected approximately 0.3x (16 tokens at approximately 16x cost). The root cause is architectural: recurrent layers process tokens sequentially regardless of batch size, while GPU parallel scan hides this cost. [DFlash deep-dive](../research/deep-dives/dflash-dart-diffusion-speculation.md), [Tree speculation handoff](../handoffs/completed/tree-speculation-numa-drafting.md)

- **DFlash O(1) drafting is real, but our quantized-stack acceptance was poor for an unestablished reason**: DFlash generates 16 tokens in one forward pass via a 0.5B drafter conditioned on hidden states from 5 uniformly-sampled target layers. The drafter's cost is constant regardless of draft length -- fundamentally different from EAGLE-3's O(N) autoregressive cost. On GPU (f16), the paper reports 6.49 tokens per round. On our Q4_K_M stack, the March run reported 27% per-token acceptance — a different unit, with no surviving run receipt. *(Corrected 2026-09-23: "because quantized hidden states corrupt the conditioning signal" is a hypothesis, not an established cause. Laguna moved only 17.2% → 19.0% from Q4 to Q8, and BF16 targets are untested; the missing control is filed in speculative-decoding-mtp-refresh.)* The DFlash handoff concluded after 21 commits with verified-correct C++ forward pass: not viable on Q4_K_M, autoregressive wins 36.5 vs 13.0 t/s. [DFlash deep-dive](../research/deep-dives/dflash-dart-diffusion-speculation.md), [DFlash handoff](../handoffs/completed/dflash-block-diffusion-speculation.md)

- **DFlash + tree speculation is composable and multiplicative**: DFlash's parallel logits at all 16 positions can build a tree (take top-k at each position) at O(1) cost -- the same as linear. In standard tree speculation, building the tree requires N sequential draft passes. Projected impact on large architect models: 2-4x base DFlash times 1.15 tree bonus equals 2.3-4.6x. The tree bonus is largest for the architect models (235B, 480B) where verification headroom is greatest. [DFlash deep-dive](../research/deep-dives/dflash-dart-diffusion-speculation.md)

- **DART trades drafter quality for speed + n-gram diversity**: DART uses a single transformer decoder layer (approximately 0.1B params, 3.5ms draft latency including n-gram lookup) conditioned on 3 target layers. Base acceptance is 3.67-3.76, lower than DFlash's 6.49, but the 100GB Dolma 3-gram trie boosts acceptance +0.5-0.7 via tree pruning. The trie is feasible on our 768GB+ system but represents a significant memory commitment for modest acceptance gains. DART's published training recipe is valuable reference for when DFlash publishes theirs. [DFlash deep-dive](../research/deep-dives/dflash-dart-diffusion-speculation.md)

- **Tree speculation is structurally sound but overhead-limited on CPU**: The tree construction and verification infrastructure was implemented across 8 phases. On 32B f16 targets, tree gives +15.8% (5.01 to 5.80 t/s). On Q4_K_M, tree equals or underperforms linear because Q4_K_M verification is 4-5x at N=64 (not near-free like f16 at 1.69x). NUMA 4-way delivers much larger gains (6-7x aggregate). [Tree speculation handoff](../handoffs/completed/tree-speculation-numa-drafting.md)

- **draft_max tuning gives free throughput**: Increasing `--draft-max` from 16 to 24-48 yields +17-21% across all production models with zero code changes. REAP-25B optimal is dm=24 linear (39.62 t/s). This was the single highest-ROI speculative optimization. [REAP handoff](../handoffs/completed/reap-moe-expert-pruning.md)

- **Shorter reasoning chains are more accurate (short-m@k)**: Within any given question, shorter reasoning chains are up to 34.5% more accurate (LN-Super-49B) and use 42-54% fewer tokens. Correct reasoning is concise; incorrect reasoning wanders with compounding per-token error. Deployable without parallelism: short-1@k (take single shortest) gives equal accuracy with 40% fewer thinking tokens and approximately 50% less wall-time. Finetuning on short chains yields +2.8% accuracy and -5.8% tokens. [short-m@k deep-dive](../research/deep-dives/short-mk-parallel-reasoning.md)

- **Frontdoor G5 short-m@k clean-window evidence is packaged (2026-06-20).** The frontdoor run on resident port `8070` is committed in `epyc-inference-research` `7e9f67f` at `benchmarks/results/clean_window/short_mk_voting/frontdoor.json`: `40` questions, `14/40` correct (`0.35` accuracy), GPQA `2/20`, MATH `12/20`, and no completion errors. Treat this as the frontdoor G5 cell only; remaining roles still need clean model-batched windows with affinity/canonical preflight. Sources: [bulk-inference-campaign.md](../handoffs/active/eval-tower-program.md#track-bulk-inference-campaign), [progress 2026-06-20](../progress/2026-06/2026-06-20.md).

- **Length alarm integrates with difficulty bands**: Easy problems benefit most from length-based filtering (wrong/right token ratio 2x vs 1.3x for hard). Our band-adaptive budgets (easy=1,500, medium=3,500, hard=7,000) are well-calibrated. The addition: if generation exceeds 1.5x band budget, treat as failure signal and re-generate. Three-layer stack: conciseness prompting (shifts distribution left) + band budgets (caps right tail) + length alarm (actively selects shorter chains). [short-m@k deep-dive](../research/deep-dives/short-mk-parallel-reasoning.md)

- **NUMA parallelism could reopen hybrid speculation**: If 4 concurrent single-token decodes on separate NUMA nodes achieve >2.5x aggregate throughput, NUMA-parallel verification (N nodes times 1 token each, parallel) could break the sequential recurrent bottleneck. Each node needs its own model copy (approximately 20GB Q4_K_M). The project's existing concurrent execution tests showed aggregate throughput gains. [DFlash deep-dive](../research/deep-dives/dflash-dart-diffusion-speculation.md)

- **REAP-pruned models are speculation-compatible**: REAP-25B is pure MoE (`qwen3moe` arch), so all speculation approaches work. Optimal config: dm=24 linear at 39.62 t/s (101% of base 30B with dm=8). Tree hurts (30.83 t/s, 79%). Lookup is safe but doesn't help on short prompts (37.91 t/s). If the frontdoor shifts from hybrid Qwen3.5 to REAP-25B, speculation becomes viable for the highest-volume role. [REAP handoff](../handoffs/completed/reap-moe-expert-pruning.md)

## Actionable for EPYC

- **Deployed and validated**: NUMA 4-way parallel (6.7x frontdoor), draft_max 32-48 (+17-21%), external drafting with 0.75B Qwen3-Coder (+55% on dense targets), auto freeze-recurrent for hybrid speculation, REAP-25B with dm=24 (39.62 t/s)

- **Implement now**: Reasoning length alarm (Phase 0 of short-m@k). Approximately 80 lines in `src/graph/helpers.py`, integrates with existing `difficulty_signal.py` bands and `detect_think_block_loop()`. Zero infrastructure cost. Expected to improve accuracy on easy problems where the wrong/right token ratio is highest (2x). Estimated effort: 1 day

- **Worth investigating**: NUMA-parallel verification benchmark (2-3 day effort to determine if NUMA isolation can break the hybrid verification wall -- if aggregate/N > 0.6x individual, project DFlash viability with tau=6.49 and N-parallel verification). DFlash tree composition on f16 dense targets (multiplicative benefits for architect models). Sequential short-1@k for math/reasoning tasks (Phase 1, k=2-3 generations keep shortest, 2 days, gated behind feature flag)

- **Blocked/concluded (CPU)**: DFlash on Q4_K_M (concluded: 27% per-token acceptance, AR wins 36.5 vs 13.0 t/s; the cause is a hypothesis, not established — corrected 2026-09-23). All tree/MTP approaches on hybrid models (concluded: -53% to -66%). Full short-m@k parallel generation (requires multi-slot infrastructure on architect models that we lack). DFlash training recipe not yet published

- **GPU reopener — vLLM DDTree+Dflash** (2026-04-15): Community benchmark reports **91 tok/s accepted** on Qwen3.5-27B AWQ with DDTree (tree verification) + Dflash (block diffusion drafting) on DGX Spark GB10, 96.4% acceptance rate. GPU parallel scan handles the Delta Net recurrent state that kills CPU speculation. DFlash paper reports τ=6.49 on Qwen3.5-35B-A3B (GPU). This is vLLM-native, not llama.cpp — the entire pipeline (diffusion drafting, tree verification, KV management) is GPU-optimized. Reproduction plan in [gpu-acceleration-path.md](../handoffs/completed/mi210-serving-program.md#track-gpu-acceleration-path), blocked on DGX Spark acquisition.

- **Priority**: Low-to-medium on CPU (concluded). Potentially HIGH on GPU if DGX Spark is acquired — the 91 t/s community benchmark would make Dflash speculation the single most impactful GPU optimization. NUMA parallelism and KV cache optimization remain the primary CPU acceleration frontiers.

## 2026-04-28 Update — MoE-Spec deployable, MAB selector + slot-promotion reopener

**MoE-Spec verification-budget mechanism gate MET on pure-MoE targets** (Phase 1 prototype, autonomous CPU agent's session): `--moe-spec-budget N` aggregates routing softmax across the verification batch and shrinks the active-expert union. Phase 1 forward-pass measurements: Coder-30B Q4_K_M B=64 +7.3%, REAP-246B Q4_K_M B=40 +15.2% (both 5-rep proper canonical). Phase 2 v5 PGO end-to-end via llama-server attenuates significantly — REAP-246B end-to-end +3%, Coder-30B end-to-end +9% — because spec-dec round = drafter forward + target verification + accept-evaluation, and MoE-Spec only accelerates target verification (Amdahl ceiling). **Final verdict**: REAP-246B B=40 deployable; Coder-30B B=64 NOT deployable (varies wildly across builds + cache states + system noise). Production registry integration queued behind explicit pre-prod gate. Tracked at [`moe-spec-cpu-spec-dec-integration.md`](../handoffs/active/kernel-champion-and-promotion.md#track-moe-spec-cpu-spec-dec-integration).

**MAB tree-shape selector (intake-491, EMNLP'25 §3.2)** — **CLOSED 2026-04-29 with NO-GO** (framing revised 2026-04-29 evening via Remediation Phase C). Tested as drop-in over heap-spec for pure-MoE targets, orthogonal compounding axis to MoE-Spec verification budget. Paper reports sequential 112.69 → MAB-optimized 138.22 t/s on Pythia-6.9B; falsified on Qwen3-Coder-30B + DRAFT-0.75B drafter at v5 PGO build. Original Phase 0'' n=90 ("Coder -3.97% p=0.0125") was poisoned by missing OMP env stack baseline; Remediation Phase C re-tested under canonical at n=180 Coder + n=90 REAP: **Coder -1.34% NS, REAP -8.20% p<0.001**. Disposition unchanged (no-go); framing revised — Coder is actually within noise, not "definitive negative". REAP remains reliably negative. Tracked at [`completed/mab-tree-shape-selector.md`](../handoffs/completed/mab-tree-shape-selector.md).

**Hybrid SSM spec-dec slot-promotion reopener (intake-490, PyTorch SGLang Dec 2025)**: per-candidate state slots via `S_new = S_parent + Δ(k,v,β,g)`; rejected slots discarded, accepted slot promoted. Architecturally compatible with Delta Net. Combined with DFlash-style NUMA-parallel single-token verify (one candidate per NUMA quarter), per-candidate cost drops from 450 MB clone (our prior `clone_cell` failure) to ~KB staged inputs AND verification wall-clock for K candidates drops from `K × single-token` to `1 × single-token` per quarter. Reopens the 6 closed SSM-hybrid handoffs under closure-inflation policy (gates A,B,C met under prior assumption; gate D unmet under per-candidate-slot assumption). Phase 0 research-only falsification queued. Tracked at [`hybrid-ssm-slot-promotion-spec-dec.md`](../handoffs/completed/hybrid-ssm-slot-promotion-spec-dec.md). Cost model projects ~1.4× single-instance per-request latency on Qwen3.5-35B-A3B Q4_K_M if Phase 1 lands.

Together these three handoffs add three orthogonal compounding axes to spec-dec on EPYC: verification budget (MoE-Spec, deployable), tree topology (MAB selector, Phase 0), hybrid state model (slot-promotion, Phase 0).

## Updates — 2026-04-28

### MoE-Spec verification-batch mechanism (Phase 1+2 v5 PGO)

The `--moe-spec-budget N` mechanism — see [`moe-spec-cpu-spec-dec-integration.md`](../handoffs/active/kernel-champion-and-promotion.md#track-moe-spec-cpu-spec-dec-integration) — aggregates routing softmax across the K-token verification batch, takes top-B over the aggregated distribution, and masks out-of-budget experts before `argsort_top_k`. Mechanism rationale: in a verification batch, the union of distinct experts selected across K tokens is a routing-policy-dependent superset of any single token's top-K. Reducing that union directly reduces DRAM expert-weight reads — the dominant decode cost on EPYC per CPU24 attribution.

Phase 1 forward-pass measurements (5-rep canonical, autonomous CPU agent's session):

| Model | Quant | Budget | pp32 baseline | pp32 MoE-Spec | Δ verify |
|-------|-------|--------|---------------|---------------|----------|
| Coder-30B | Q4_K_M | B=64 | 321.35 t/s | 344.70 t/s | +7.3% |
| REAP-246B | Q4_K_M | B=40 | 45.23 t/s | 52.11 t/s | +15.2% |

PPL drift (3-chunk WikiText-2 spot check): Coder-30B +6.7%, REAP-246B +23%. Drift is bounded by the assumption that out-of-budget experts contribute negligibly per-token; larger models have more diffuse routing and larger drift.

Phase 2 end-to-end via llama-server (v5 PGO build, mixed-batch regimen): REAP-246B B=40 +3.3% e2e, Coder-30B B=64 −2.6% e2e (within build/cache-state noise). The end-to-end attenuation is Amdahl-determined: a spec-dec round = drafter forward + target verification + accept-evaluation, and MoE-Spec only accelerates target verification. Drafter and accept-eval are unchanged.

**Final verdict**: REAP-246B B=40 deployable behind explicit env-gate `LLAMA_ARG_MOE_SPEC_BUDGET=40` for the REAP role only. Coder-30B B=64 NOT deployable — the mask-overhead vs total-compute ratio is marginal, and end-to-end measurements vary across builds and cache states beyond the gain margin. Defer Coder-30B to Phase 3 cleaner re-measurement after MAB selector lands.

The cause for the measured-vs-predicted gain is geometric: EPYC's L3 (~32 MB per CCD × 12 = 384 MB) is far below total expert-weight footprint (Coder 17 GB, REAP 138 GB at Q4_K_M). Cutting expert-union size directly reduces DRAM traffic. Larger models therefore have more headroom — REAP at +15.2% vs Coder at +7.3% is consistent with this attribution.

### Hybrid SSM slot-promotion reopener (intake-490) — CLOSED 2026-04-30, mechanism net-negative on Qwen3.6-35B + Qwen3-1.7B drafter

Handoff moved to [`completed/hybrid-ssm-slot-promotion-spec-dec.md`](../handoffs/completed/hybrid-ssm-slot-promotion-spec-dec.md). **Closure-inflation correction (preserved)**: the prior "speculation dead on hybrid SSM" claim was valid under the K-token-batched-verify cost model and is preserved as accurate in [`completed/ssm-hybrid-acceleration.md`](../handoffs/completed/ssm-hybrid-acceleration.md) for all 7 closed approaches (clone_cell, K-token-batch, MoE self-draft, attention-only draft, prefix prefetch, per-token speculation, multi-context replay). The reopener tested a fundamentally different cost model.

New mechanism from SGLang (PyTorch blog, Dec 2025): per-candidate state slots `S_new = S_parent + Δ(k,v,β,g)`, plus DFlash-style NUMA-parallel single-token verify (one candidate per NUMA quarter). The reopener implementation took dispatcher v0 (pass-through) to dispatcher v1 (functional K-parallel candidate verify) in commit `d45126db5` on `feature/cpu-ep-inter-process` (+386 LOC). All 7 sub-slices landed: alt-path selection from `speculation_tree::get_paths()`, one-shot primary→aux state sync at `SLOT_STATE_GENERATING`, sequential pre-decode aux state sync (race-free), parallel aux decode threads, per-ctx sample-and-accept reducer, winner-state commit with `slot.smpl` + `slot.spec_draft` rotation.

**Slice B.5 gate-check PASSED**: state-sync cost is 62.81 MiB/aux ctx (5.3× smaller than the brief's 330 MiB worst-case), 17.5 ms one-shot per request, ~5.8 ms per primary→aux pair on Q8 hybrid — well under per-token gate budget.

**Slice G canonical 3-prompt × 2-rep result on Qwen3.6-35B-A3B-Q8_0 + Qwen3-1.7B-Q8_0 drafter at v5 PGO build**: K=1 = 11.40 t/s mean, K=4 dispatcher v1 = 7.42 t/s mean — **K=4 is 35% slower**. Gate (≥1.3×) NOT MET.

**Slice G divergent-tree sensitivity sweep (4 (p_split, temp) configs × 5 prompts including creative + open-ended)**: dispatcher engages 62 times, but **primary wins 60/62 (97%)**. The 2 aux-winning rounds delivered just +1 marginal accepted token each. Per-round economics: ~22 ms K-parallel overhead vs 0.03 × 83 = 2.5 ms expected savings = **−20 ms/round net loss**.

**Important correction to canonical analysis**: the early "K-parallel verify hit count = 0" claim was an artifact of non-verbose log filter that suppressed DBG-level engagement messages. The dispatcher actively engages on canonical workload — it just loses 97% of the time.

**Why architectural pivot was abandoned**: pre-sweep, the 35% slowdown was attributed to thread-count penalty (primary 24t vs 96t). The sweep falsified that — the deeper issue is that aux paths verify the SAME tokens primary already verifies in 97% of rounds, even at p_split=0.001 + temperature=0.7. Threading reconfiguration would not change aux win-rate.

**Closure scope (per closure-inflation policy)**: mechanism is structurally net-negative for THIS drafter/target/workload class. Does NOT generalize to "K-parallel verify is dead" — different drafter models (larger drafter that produces alt branches more aligned with target sampling), different target models, different K values, and very different workload classes (long-form generation with frequent ambiguity) remain unevaluated.

**Operational disposition**: dispatcher v1 stays in tree as disabled-by-default (`--spec-numa-quarters` defaults to 1; `LLAMA_ARG_SPEC_NUMA_QUARTERS` env equivalent). Re-evaluate on different drafter/target pairs. The 6.10× ceiling probe that motivated this work measured AGGREGATE THROUGHPUT across independent slots (NUMA-quarter splitting for 4× concurrent inference), not per-request K-parallel verify gain — these are two different mechanisms; the aggregate-throughput one is already deployed in production via the orchestrator's 4×24t splits.

CPU20 bundles: [`2026-04-30-state-sync-cost-probe/`](../repos/epyc-inference-research/data/cpu_optimization/2026-04-30-state-sync-cost-probe/) (canonical 3×2 + state-sync probe), [`2026-04-30-divergent-tree-sweep/`](../repos/epyc-inference-research/data/cpu_optimization/2026-04-30-divergent-tree-sweep/) (4 configs × 5 prompts engagement probe).

### MAB tree-shape selector — DEFINITIVE NO-GO (intake-491 §3.2, CLOSED 2026-04-29)

Handoff moved to [`completed/mab-tree-shape-selector.md`](../handoffs/completed/mab-tree-shape-selector.md). Phase progression:

| Phase | Date | n | Verdict |
|---|---|---|---|
| Phase 0 | 2026-04-29 | 3 | NO-GO greedy temp=0 — verifier collapses tree to greedy (byte-identical output linear vs tree) |
| Phase 0' fixed-seed | 2026-04-30 | 9 | NO-GO temp=0.7 — fixed seed makes verifier deterministic (byte-identical output) |
| Phase 0' random-seed | 2026-04-30 | 9 | INCONCLUSIVE — Coder tree +9.6% vs linear, p≈0.23 (NS, low n) |
| Phase 0'' (broken OMP env) | 2026-04-29 morning | 90 paired | NO-GO claimed — Coder tree -3.97% (p=0.0125), REAP tree +0.34% (p=0.87) — *flagged later as poisoned baseline* |
| **Phase 0''-canonical (Remediation Phase C)** | **2026-04-29 evening** | **180 Coder + 90 REAP** | **NO-GO under canonical OMP recipe** — Coder -1.34% NS, REAP -8.20% p<0.001 |

The Phase 0' "+9.6%" was a low-n type-I error. The Phase 0'' "Coder definitive negative -3.97% p=0.0125" was itself an artifact of broken-OMP baseline contamination — under canonical recipe (`OMP_PROC_BIND=spread OMP_PLACES=cores OMP_WAIT_POLICY=active numactl --interleave=all -- taskset ... -fa 1 --mmap 0`), Coder is actually within noise at twice the rep count. REAP regression IS real and highly significant. Phase 1 implementation (~245 LOC) NOT justified on either model.

**Closure scope** does NOT generalize to: different drafter (Pythia uncertainty profile differs), different arm pool (paper-shapes tuned for Pythia), multi-tenant/concurrent-slot workloads, architecturally different targets (dense, hybrid SSM — only MoE Q4_K_M tested at scale).

CPU20 bundles: [`2026-04-29-mab-tree-selector-phase-0/`](../repos/epyc-inference-research/data/cpu_optimization/2026-04-29-mab-tree-selector-phase-0/) (Phase 0 greedy), [`2026-04-30-mab-phase-0-prime-sampling/`](../repos/epyc-inference-research/data/cpu_optimization/2026-04-30-mab-phase-0-prime-sampling/) (Phase 0' fixed + random n=9), [`2026-04-29-mab-phase-0-prime-prime-replication/`](../repos/epyc-inference-research/data/cpu_optimization/2026-04-29-mab-phase-0-prime-prime-replication/) (Phase 0'' n=90, broken-OMP baseline), [`2026-04-29-remediation-phase-C-mab/`](../repos/epyc-inference-research/data/cpu_optimization/2026-04-29-remediation-phase-C-mab/) (Remediation Phase C n=180 Coder + n=90 REAP under canonical OMP recipe).

### Amdahl ceiling for spec-dec end-to-end gain (cross-cutting)

Spec-dec round decomposes as: drafter forward + target verification + accept-evaluation. All three orthogonal axes added in 2026-04-28 (MoE-Spec budget, MAB tree topology, slot-promotion) target the verification step only, and inherit the same Amdahl ceiling. REAP +13.5% pp32 verify → +3% e2e because drafter+accept-eval are unchanged.

This means NUMA-4-way concurrent serving (~6.7× frontdoor aggregate, see [`large-moe-expert-parallelism.md`](../handoffs/active/cpu-decode-roofline-program.md#track-large-moe-expert-parallelism)) remains the primary CPU acceleration lever. Spec-dec axes are stacking incremental gains on top of an already-saturated verification-step budget. To push past the Amdahl ceiling, future work would need to accelerate the drafter forward or accept-evaluation steps independently.

### Mamba Drafters EMNLP'25 Findings (intake-491)

External SSM drafter for Transformer target: Mamba-130M matches/beats much larger Pythia drafters at constant memory vs context length. Memory at 8k context: Mamba 52 GB vs EAGLE 72 GB total. The accompanying tree-based MAB optimizer (the §3.2 result above): sequential 112.69 → MAB-optimized 138.22 t/s on Pythia-6.9B / GSM-8K (paper).

Acceptance limitations (per the paper):
- Hidden-state backtracking: Mamba discards previous hidden states, complicating rejection recovery
- Tree-verification incompatibility: SSM sequential token processing precludes parallel path verification on the drafter side
- Hyperparameter sensitivity

Verdict: worth_investigating. The principle (SSM drafter for Transformer target) generalizes, but Pythia-6.9B / Mistral-7B target+drafter combos in the paper are too small to map directly onto our 30B / 246B stack. Bookmarked for future investigation when a larger SSM drafter checkpoint becomes available.

## Open Questions

- Now that qwen35/GDN decodes clean on the MI210 GPU path, is GPU-side speculative decoding (frontdoor NEXTN self-draft, or an external drafter) viable on qwen35 where it is foreclosed on CPU? The clean forward pass removes the qwen35 GPU concern, but the N5 frontdoor-drafter acceptance α still has no valid evidence on any path.
- Does the GPU-side gemma-4-31B NEXTN result (1.44×, 59.7% accept) justify the MTP head-split (trunk-on-CPU / heads-on-GPU) for the gemma-4-26B-A4B worker, or is the DeepSeek-V3/gemma D=1 single-head constraint (one extra drafted token per main step, not a multi-token chain) too limiting to beat the already-saturated ~77% CPU MTP baseline?
- Is landing Qwen MTP worth a fork rebase (~901 commits to adopt upstream's `llama_model_base` framework), given the cherry-pick is infeasible and no Qwen-MTP model is currently deployable (Qwen3.6-A3B MoE = worst CPU case, dense variants Pareto-dominated)?
- Can the MI210 quantized-MMQ dequant kernels be tuned to close the gap to the fp16-observed 62% roofline (and past vLLM's edge), and does the ROCm agentic kernel-authoring path deliver that?
- Can NUMA-isolated concurrent verification break the sequential recurrent bottleneck on Qwen3.5? If 4 NUMA nodes give >2.5x aggregate throughput, DFlash becomes interesting again on hybrid models
- What is DFlash's acceptance rate on f16 hidden states (no quantization noise)? The Q4_K_M failure may be specific to quantized conditioning -- f16 testing was not attempted before the handoff concluded. *(2026-09-23: still open. It is now filed as the target-precision missing control in speculative-decoding-mtp-refresh, with Qwen3.8-27B + DFlash2 as the cheapest carrier.)*
- Can DFlash + tree composition achieve the projected 2.3-4.6x on architect models (235B, 480B)? These are the highest-value targets due to slow baseline decode (300-800ms per token)
- Will DFlash publish training recipes enabling custom drafter training for our models? DART's published recipe is the interim reference
- Does the length alarm heuristic (Phase 0 short-m@k) interact with speculative decoding? Shorter reasoning chains may improve draft acceptance by reducing distribution shift over long sequences
- Can Qwen3.5 hybrid serving benefit from the Qwen3.5 serving recipe (intake-152) for MoE+Delta Net configuration tips? The recipe may offer incremental non-speculation gains
- Does REAP-25B's speculation compatibility compound with NUMA 4-way (4x15GB instances = 60GB, well within quarter-machine budget)?

## Related Categories

- [KV Cache Optimization](kv-cache.md) -- KV cache size determines context capacity; speculative decoding increases KV pressure (more tokens verified per round). KV compression enables larger speculation budgets and longer effective contexts
- [MoE Optimization](moe-optimization.md) -- REAP-pruned models change speculation viability fundamentally: pure MoE is spec-compatible, hybrid is not. REAP-25B at 15GB fits trivially in quarter-machine for NUMA
- [Quantization](quantization.md) -- Q4_K_M target quantization as the cause of DFlash's low acceptance is a hypothesis, not established (our 27% per-token and the paper's 6.49 tokens-per-round are different units; corrected 2026-09-23). KV quantization (Hadamard+q4_0) interacts with verification batch size. Weight quantization determines verification cost profile (f16: 1.69x at N=64, Q4_K_M: 4-5x). On the MI210, the ~33%/47% roofline ceiling for quantized decode is a dequant-MMQ artifact (fp16 reaches 62%)
- [Hardware Optimization](hardware-optimization.md) -- MI210 (gfx90a) HIP build + GPU-side MTP/NEXTN spec-dec; the gemma-26B f16→Q8 draft-head precision lever (+28%); GPU parallel scan lets qwen35/GDN decode where CPU sequential recurrence forecloses it; ROCm quantized-kernel authoring is the open throughput lever

## Source References

- [DFlash & DART Deep-Dive](../research/deep-dives/dflash-dart-diffusion-speculation.md) -- O(1) block diffusion drafting, DART n-gram pruning, portability assessment (13-20 day implementation), verification wall analysis, DFlash+tree composability, NUMA-parallel reopener
- [short-m@k Deep-Dive](../research/deep-dives/short-mk-parallel-reasoning.md) -- Shorter chains more accurate (+34.5%), length as failure signal, difficulty-stratified data, Phase 0-3 implementation path, cost analysis for single-server architecture
- [DFlash Handoff](../handoffs/completed/dflash-block-diffusion-speculation.md) -- 21-commit C++ implementation, forward pass verified correct, Q4_K_M 27% acceptance, concluded not viable on our quantized stack (36.5 vs 13.0 t/s); the quantization-as-cause attribution is a hypothesis (corrected 2026-09-23)
- [MTP-1 Handoff](../handoffs/completed/mtp-speculative-decoding.md) -- Model-native MTP head, 0.56x on hybrid at batch-size 2, verification cost scales linearly with recurrent layers, CLOSED
- [Tree Speculation Handoff](../handoffs/completed/tree-speculation-numa-drafting.md) -- 8 phases across 12 days, +15.8% on f16 dense, NUMA 4-way discovery (6-7x), 3 hybrid approaches all net-negative, Phase 8B deferred (40% viability)
- [HSD Hierarchical Self-Speculation Handoff](../handoffs/completed/hsd-hierarchical-self-speculation.md) -- External draft +55% on dense 32B, HSD branch resampling +0.8%, freeze-recurrent auto-enable, self-spec not viable
- [REAP Handoff](../handoffs/completed/reap-moe-expert-pruning.md) -- 246B deployed, REAP-25B dm=24 at 39.62 t/s, pure MoE enables speculation
- [gemma-challenge-kernel-techniques-v7.md](../handoffs/active/rocm-kernel-authoring.md#track-gemma-challenge-kernel-techniques-v7) -- `onegraph` lossless warm-up collapse for Gemma MTP drafting
- [speculative-decoding-mtp-refresh.md](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh) -- Gemma MTP / drafter refresh context and current kernel constraints
- [progress 2026-07-11](../progress/2026-07/2026-07-11.md) -- wrap-up note recording the new onegraph finding
- [progress 2026-07-17](../progress/2026-07/2026-07-17.md) -- K2/K7 onegraph verify-side reframe (regression is verify-side, draft loop is graph-optimal); K32 external-draft-path reload bug + K33 draft-tree unified-KV HTTP-500 fix; K29 hot-path malloc removal
- [Inference Acceleration Index](../handoffs/archived/inference-acceleration-index-history-through-2026-06-19.md) -- Master coordination for all inference optimization work
- [intake-016](https://arxiv.org/abs/2211.17192) arXiv:2211.17192 -- Foundational speculative decoding (Leviathan et al.)
- [intake-129](https://arxiv.org/abs/2505.17813) short-m@k paper -- Parallel reasoning, length-accuracy correlation, difficulty-stratified analysis
- [intake-152](https://docs.vllm.ai/projects/recipes/en/latest/Qwen/Qwen3.5.html) Qwen3.5 serving recipe -- Hybrid MoE+Delta Net configuration tips for non-speculation optimization
- [intake-158](https://arxiv.org/abs/2602.06036) DFlash paper (arxiv:2602.06036) -- Block diffusion speculation, O(1) draft cost, tau=6.49
- [intake-159](https://arxiv.org/abs/2601.19278) DART paper (arxiv:2601.19278) -- N-gram-pruned parallel drafting, single-layer drafter, Dolma trie
- [intake-422](https://github.com/RightNow-AI/TIDE) TIDE: Token-Informed Depth Execution -- Calibration-trained MLP routers for per-token early exit without model fine-tuning; deep dive upgraded to adopt_patterns
- [intake-423](https://arxiv.org/abs/2603.21365) TIDE paper (arxiv:2603.21365) -- Post-training early exit, 6.6-8.1% GPU throughput gain, projected 15-25% CPU gain
- [TIDE deep-dive](../research/deep-dives/tide-calibration-router-early-exit.md) -- Implementation roadmap for calibration-router on fork's n_layer_exit infrastructure. **Note (2026-04-23): TIDE track deprecated after projection quality could not be solved with linear or bottleneck-adapter approaches; 1.76× speed confirmed but projection produces garbage on unseen prompts.**
- [Lucebox Hub deep-dive](../research/deep-dives/lucebox-hub-consumer-gpu-dflash.md) -- 2026-04-23: first public GGUF Q4_K_M port of DFlash on consumer RTX 3090 via llama.cpp fork with tree-mode support. 207 tok/s peak, 129.5 tok/s mean HumanEval (5.46× / 3.43× over AR). Resolves the "no llama.cpp / no GGUF" blocker in intake-158 on the GPU side only — CPU spec-dec on hybrid DeltaNet remains not viable (verification cost is sequential recurrence, not kernel-level).
- [Hazy Megakernel deep-dive](../research/deep-dives/hazy-megakernel-llm-inference.md) -- 2026-04-23: methodological parent of Lucebox's megakernel component; establishes 78% memory-bandwidth utilization as the GPU roofline target for any future inference engine.
- [Qwen3.6-27B CPU feasibility deep-dive](../research/deep-dives/qwen36-27b-dense-spec-dec-cpu-feasibility.md) -- 2026-04-24: **architecture clarification** — Qwen3.6-27B (released 2026-04-22) is NOT true dense; it is hybrid Gated-DeltaNet + Gated-Attention (3:1 GDN:attention; 64 layers = 48 GDN + 16 Gated-Attn). "Dense" refers to dense FFN (no MoE). **Same architecture class as Qwen3.5-27B → CPU spec-dec foreclosed by GDN verification wall.** Community 4090 numbers (5.9× over Ollama, 154 t/s peak) are GPU-only and do not transfer; bookmarked at `gpu-acceleration-path.md`. CPU evaluation tracked at `qwen36-27b-cpu-feasibility.md` covers throughput probe + coder A/B only, no spec-dec.
- [intake-455](https://huggingface.co/Qwen/Qwen3.6-27B) Qwen3.6-27B community spec-dec note (RTX 4090, ik_llama.cpp) -- Same-family 1.7B draft beats 4B distilled on net throughput (154 vs 85 t/s) despite lower acceptance — durable heuristic for future GPU spec-dec on dense-FFN models. CPU non-applicable.
- [intake-490](https://pytorch.org/blog/hybrid-models-meet-sglang-more-than-full-attention/) PyTorch SGLang blog (Dec 2025) -- Slot-promotion mechanism for hybrid SSM speculation; per-candidate state slots; the basis for the 2026-04-28 hybrid SSM spec-dec reopener
- [intake-491](https://arxiv.org/abs/2506.01206) Mamba Drafters for Speculative Decoding (EMNLP'25 Findings) -- §3.2 MAB tree-shape selector; +22.65% over sequential, +8.5% over best fixed shape on Pythia-6.9B; basis for the 2026-04-28 MAB selector handoff. Mamba SSM external drafter for Transformer target also documented but blocked on GPU rental for drafter training.
- [MAB tree-shape selector handoff](../handoffs/completed/mab-tree-shape-selector.md) -- intake-491 §3.2 Phase 0/1/2/3 spec; pre-prod gate on MoE-Spec production registry integration
- [Hybrid SSM slot-promotion reopener handoff](../handoffs/completed/hybrid-ssm-slot-promotion-spec-dec.md) -- intake-490 reopener of 6 closed SSM-hybrid handoffs; CLOSED 2026-04-30 (mechanism net-negative on Qwen3.6-35B + Qwen3-1.7B drafter; dispatcher v1 in tree disabled-by-default; canonical 3×2 + 4-config × 5-prompt sweep showed primary wins 60/62 = 97% of K-parallel rounds)
- [MoE-Spec handoff](../handoffs/active/kernel-champion-and-promotion.md#track-moe-spec-cpu-spec-dec-integration) -- Verification-budget mechanism deployable on REAP-246B B=40; Phase 1+2 measured 2026-04-28; **2026-06-12 portfolio pass: proven mechanism with NO live consumer** (REAP role removed, frontdoor runs zero spec-dec) — reopen chained to first enabling frontdoor spec-dec; also carries the 2026-07-02 GPU-track catalog (DSpark, Graft, DFlare); **2026-09-14 INF-40 reconciliation (`:424-436`)**: the GPU `budget=32` −2.92% row is VOID as MoE-Spec evidence (dense target, the flag's subgraph is absent, NS at n=6), so there is no countervailing surface and the only live objection is the CPU arm's thin n=3 evidence
- [2026-09-14 noninf backlog sweep progress](../progress/2026-09/2026-09-14-noninf-backlog.md) -- the zero-inference sweep that established the dense-target structural null (0 of 866 `*exps*`/`ffn_gate_inp` tensors, no `*.expert_count` key) and re-analysed the GPU sample arrays; GPU record `/mnt/raid0/llm/artifacts-df25/champion_anchor_20260828/champion_anchor_validation.json`, champion commit `c7c37a0d9` in epyc-llama, CPU record `epyc-inference-research/data/moe-spec-bsweep-2026-08-25/`
- [GPU-Drafter MI200 investigation](../handoffs/archived/gpu-drafter-mi200-investigation.md) -- Frontdoor-drafter α gating measurement (3-bin decision rule); N5 CPU-testable α still has no valid acceptance evidence (Qwen3-1.7B is tokenizer-incompatible qwen2 vs qwen35; aligned Qwen3.5-0.8B clears compat but hits CPU M-RoPE decode failures); **2026-07-02 MI210 landing: HIP build verified on gfx90a, GPU-side gemma-4-31B NEXTN MTP 1.44×, qwen35 decodes clean on GPU localizing the wall to the CPU codepath**; cross-tokenizer SLEM/SLRS/TLI, MTP head-split, cascade/FastDraft/SpecDec++/DSpark stages
- [Speculative-Decoding / MTP Refresh handoff](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh) -- Per-model MTP verdict table; gemma-4-31B dense gate-bench re-benched to ~1.84× (2.5–3.2× on code, corrects 2.98×), distribution-lossless, Pareto-dominated by 26B-A4B MoE worker; Qwen3.5-9B dense 1.97× via fresh-upstream build; eval-saturation caveat; FR-Spec vocab-trim +1-3% e2e
- [Qwen MTP llama.cpp Port handoff](../handoffs/active/model-evaluation-queue.md#track-qwen-mtp-llamacpp-port) -- #22400 ported (b139eba138); #22673 cherry-pick INFEASIBLE (fork ~901 commits behind the `llama_model_base` refactor); fresh-upstream build runs Qwen3.5-9B dense MTP at 1.97%/87% accept; FR-Spec P7 optional follow-on
- [MI210 first-touch progress log](../progress/2026-07/2026-07-02-mi210.md) -- MI210 install + ROCm 6.2, HIP build (fp8 guard fix 0ebf1b4d7), GPU-only benchmarks, gemma-4-31B+NEXTN MTP 43.25 t/s/1.44×, qwen35 clean decode, Vulkan-impossible falsification, roofline analysis, vLLM gfx90a head-to-head
- [intake-723](https://huggingface.co/unsloth/Qwen3.5-9B-MTP-GGUF) unsloth Qwen3.5-9B-MTP-GGUF -- dense Qwen MTP head; 1.97× CPU verified via fresh-upstream build
- [intake-724](https://huggingface.co/google/gemma-4-31B-it-assistant) google gemma-4-31B-it-assistant -- official dense gemma-4-31B MTP drafter (on disk); powers the ~1.84–3.2× dense gate-bench
- [intake-725#record](../research/intake_index.yaml) — historical MTP/EAGLE-3 intake record. Its frozen-v5 porting premise is obsolete; this reference discusses the corrected record rather than relying on its overturned claim. See the later MTP checkpoint discussion for current state-custody findings.
- [intake-737](https://github.com/deepseek-ai/DeepSpec) DeepSpec -- MIT draft-model train/eval framework (DSpark/DFlash/EAGLE-3); candidate MI210 draft-head training pipeline, 8-GPU default so single-MI210 retraining unproven
- [intake-738](https://github.com/deepseek-ai/DeepSpec/blob/main/DSpark_paper.pdf) DSpark -- semi-AR draft head + utilization-keyed adaptive verification depth; Stage-5 trained-drafter candidate gated by the same α bins; controller CPU-inert; vendor speedups (57-85%) GPU-only, unreproduced
- [intake-740](https://github.com/ggml-org/llama.cpp/issues/25187) FR-Spec draft-vocab trim for native MTP (arXiv 2502.14856) -- lossless@temp0, −85% draft-head kernel → only +1-3% e2e on BW-bound decode; reaffirms verification is the CPU wall
- [intake-741](https://arxiv.org/abs/2606.02091) DFlare -- layer-wise-fusion DFlash draft-capacity scaling (+5-11% over DFlash, GPU); distinct from our closed DFlash-on-Q4_K_M CPU result; MI210-track only
- [intake-742](https://arxiv.org/abs/2605.20104) Graft (Draft Less, Retrieve More) -- training-free prune-then-graft draft-tree refill; tree-native like MoE-Spec but EAGLE-3/GPU-adjacency-based; catalog until a CPU n-gram-refill variant is measured
- [`-md` double-load MTP fix brief](../handoffs/completed/md-double-load-mtp-fix-brief.md) -- same-file `-md` forces a full second model load and locks out the zero-extra-load NEXTN self-spec path; production fix (`5b4d8147`) live + post-reboot-audited (`same_file_md_count=0`); post-reload aggregate token α 0.8204; CPU quiet-window A/B mixed (PSS −20.8 GiB total but decode ~4% slower at identical acceptance); GPU embedded path +15.6%
- [Corpus-augmented prompt lookup revalidation (COMPLETED 2026-07-04)](../handoffs/completed/corpus-augmented-prompt-lookup-revalidation.md) -- prompt-injection A/B failed (coder −0.25 t/s, worker −3.10 t/s + quality-gate fail); static n-gram cache experiment (CPL-4b) retired unexecuted; 651GB corpus deleted with operator approval
- [MoE aggregate deployment wins brief](../handoffs/completed/moe-aggregate-deployment-wins-brief.md) -- ⏸ production HOLD; `-fa 1` at B≥8 + bf16-for-aggregate raise GPU-MoE plain-decode (1548 t/s @B128 gemma-26B-A4B); MTP-for-MoE-on-GPU cell (−12%) superseded by the temperature-curve convergence; low-batch expert `mmid`→MMQ forcing net-negative (MMVQ correct)
- [Progress 2026-07-05 — CoT falsification + MTP convergence](../progress/2026-07/2026-07-05-cot-falsification-and-mtp.md) -- MTP-on-GPU-MoE temp curve (+6.5% / −1.6% / −6.8% at temp 0 / 0.2 / 0.6) → ~neutral at production sampling; temp-0 spec-dec A/B discipline (`feedback_production_sampling_seed_not_temp0`); CoT scaffold-injection falsified both regimes, verifier/selector = forward GPU-reasoner mode
- [findings-05c lever × model-category matrix](../handoffs/completed/mi210-serving-program.md#track-fable5-window2-findings-05c-mi210-lever-category-matrix) -- ⭐ v7-candidate spec sheet: VERIFIED protocol-pinned single-stream MTP temp→α curves (27B monotone↓ .69/.68/.64, gemma peaks t0.6 .49/.45/.84, 35B-A3B MoE net-negative) + aggregate table (frontdoor 408 @B32); deployable tops (27B ~41 MTP +31%, gemma ~30 MTP +15%, frontdoor ~101 PLAIN); L8 MTP-F16 +60.2% proxy; reproducibility = temperature-comparison error, not hysteresis
- [Tree-draft (DySpec) forward-port plan](../handoffs/completed/tree-draft-forward-port-plan.md) -- DySpec external-drafter tree speculation ported to v7-candidate (`common_speculative_impl_draft_tree`); Phase-1a engine bit-identical to linear draft (CORRECT) but net-negative vs plain and dominated by embedded MTP (27B: tree 17.4 ≈ simple 18.6 < plain 31.2 ≪ MTP 41.9); GLM-5.2 ships an MTP head (inert stub on our fork); SHELVED — native GLM MTP forward-graph is the better future lever
- [Kernel reconciliation audit](../handoffs/completed/kernel-reconciliation-audit.md) -- v7-candidate reconciliation: fresh v6+iqk + 4 gfx90a GPU opts + tree-draft, zero merge conflict because ggml-cuda (GPU) and ggml-cpu/iqk + server (CPU) subsystems are disjoint; the 4 GPU opts (`de447119f`/`5dc116130`/`7c28056b7`/`496e2f098`) all resolve to real commits
- [Progress 2026-07-06 — v7-candidate + GPU speed levers](../progress/2026-07/2026-07-06-v7-candidate-and-gpu-levers.md) -- v7-candidate build (`46f876c12`); verified temp→α curves + reproducibility root-cause; MTP-F16 +60.2%; tree-draft Phase-1a validated + SHELVED; GLM-5.2 MTP-head investigation; aggregate spec sheet on the reconciled kernel

## Gemma 4 MTP Drafter — pure-CPU EPYC measured 2026-05-06

> **2026-06-26 v6 cutover note.** This entire section documents the ik_llama.cpp PR #1744 path, which is **SUPERSEDED**. As of the 2026-06-26 v6+iqk cutover, the gemma-4-26B-A4B worker runs its external assistant-head MTP **natively on production-consolidated-v6** — the same single kernel that serves every other role. ik_llama.cpp is fully deprecated (no second binary). The mechanism is unchanged (separate `Gemma4AssistantForCausalLM` assistant head drafting for the target), but the runtime, CLI grammar, and OMP-idle plumbing below no longer apply. See the **"2026-06-26 — v6+iqk production cutover"** section at the end of this page for the replacement CLI grammar (`--spec-type draft-mtp` + `--spec-draft-n-max N`) and per-role MTP/NEXTN map. The PR #1744 measurement tables and the 9-launch-param recipe are preserved verbatim below as the historical decision record.

Google released pre-trained Apache-2.0-licensed MTP drafters for Gemma 4 (31B Dense, 26B-A4B MoE, E4B/E2B). Distinct from in-target NextN MTP (Qwen 3.5, GLM-4.x): the drafter is a **separate small model** of the `Gemma4AssistantForCausalLM` arch (4 layers, 1024 or 256 hidden, sliding+full attention, `num_kv_shared_layers=4` so the drafter's K/V comes from the target's banks). One architecture class spans all variants — they differ only in width.

ik_llama.cpp main does not support `gemma4_mtp` arch. PR #1744 (DRAFT, opened 2026-05-06 by Samuel/Radamanthys11) adds `LLM_ARCH_GEMMA4_MTP` + new `src/graphs/build_gemma4.cpp` + tensor mapping. Two patches were needed to actually run it on EPYC, both posted upstream:

1. **1-line gate fix** in `examples/server/server-context.cpp:35-39` (`params_use_gemma4_external_mtp`) — removed a chicken-and-egg precondition (`params.speculative.type == COMMON_SPECULATIVE_TYPE_MTP`) that's set as a *consequence* of the helper returning true. Without this fix, MTP gets disabled at slot init → NULL deref → segfault on first request. PR #1744 [comment 4388461769](https://github.com/ikawrakow/ik_llama.cpp/pull/1744#issuecomment-4388461769).
2. **4-line cosmetic Oops silencing** in `src/llama.cpp:2504-2515` — special-case the four top-level Gemma4Assistant tensor names (`mtp_pre_proj`, `mtp_post_proj`, `mtp_centroids`, `mtp_token_ordering`) in the size-accounting iteration. Loading is unaffected; warnings only. PR #1744 [comment 4388596615](https://github.com/ikawrakow/ik_llama.cpp/pull/1744#issuecomment-4388596615).

### Measured on EPYC 9655 canonical (96 threads, fa=1, no-mmap, OMP env stack, numactl --interleave=all, taskset -c 0-95)

| Variant | Baseline | + MTP draft-max=3 | Acceptance | Speedup | Verdict |
|---------|----------|-------------------|------------|---------|---------|
| **Gemma 4 31B Dense** Q4_K_M target + Q8_0 drafter | 7.05 t/s | **21.02 t/s** | 84.3% per-token (91/108), 100% per-batch (36/36) | **2.98×** | architect-tier candidate |
| **Gemma 4 26B-A4B MoE** Q4_K_M target + Google official assistant-head Q8_0 drafter (GGUF-converted in-house) | 41.49 t/s | 44.12 t/s | 58.7% per-token (81/138), 73.9% per-batch (34/46) | 1.06× | tier X — slower than existing Coder-30B-A3B 49.1 t/s |
| (PR #1744 author's mixed-CPU/GPU bench, threads=24, ngl=99, batch=128) | 21.7 | 48.6 | 74% | 2.3× | reference |

### Two structural findings

**31B Dense pure-CPU 2.98× exceeds the PR mixed-CPU/GPU 2.3×** because the small ~500 MB drafter amortizes well against the slow BW-bound dense target on CPU; on GPU the target is already fast so the relative drafter cost is larger. **Pure CPU is the most-favorable substrate for MTP on dense models.**

**26B-A4B MoE + MTP only 1.06×** empirically confirms the lilting.ch contradicting-evidence finding (recorded in intake-527 `contradicting_evidence`): MoE batch=1 sees marginal gains because (a) the smaller 16/8-head drafter struggles to predict MoE expert routing (acceptance dropped 84.3% → 58.7%), and (b) the verifier loads up to K×8 distinct experts per K accepted tokens, eroding the bandwidth saving that makes MTP win on dense. **MoE batch=1 is a separate failure mode** from the Qwen 3.5 hybrid recurrent-verify wall (0.56× on Delta-Net) — both are MTP failure modes but with distinct mechanisms.

### Production status

- `gemma4_31b_q4km_mtp` registered in `epyc-inference-research/orchestration/model_registry.yaml` as Tier B (eval phase). Quality benchmark on the standard suite is the immediate open follow-up.
- `gemma4_26b_a4b_q4km_mtp` registered as Tier X (eval-only; not deployable). Drafter GGUF was converted in-house from `google/gemma-4-26B-A4B-it-assistant` HF safetensors (no community GGUF existed) — 840 MB BF16 → 441 MB Q8_0 via PR #1744 `convert_hf_to_gguf.py` + `llama-quantize`.
- Production use gates on PR #1744 merging to ik_llama.cpp main. Until then, runs from the `pr-1744` branch + our two patches; both registry entries pin `runtime_requirements.binary_dir` and `runtime_requirements.ld_library_path` accordingly.
- E4B / E2B multimodal MTP path deferred unless multimodal-pipeline E-series unification proceeds.

### Cross-references

- Handoff: [gemma4-mtp-drafter-evaluation.md](../handoffs/completed/gemma4-mtp-drafter-evaluation.md) — full gate sequence + result tables + follow-up matrix
- Deep dive: [research/deep-dives/gemma4-mtp-drafter-deep-dive.md](../research/deep-dives/gemma4-mtp-drafter-deep-dive.md) — variant matrix, ik_llama.cpp PR table, EPYC implications
- Inference acceleration index: [Research Intake Update — 2026-05-06](../handoffs/archived/inference-acceleration-index-history-through-2026-06-19.md#research-intake-update--2026-05-06)
- Source: [intake-527](https://blog.google/innovation-and-ai/technology/developers-tools/multi-token-prediction-gemma-4/) — Google blog announcement, 2026-05-05

### Production deployment landed (2026-05-08)

**26B-A4B promoted to `worker_general`** despite the marginal 1.06× MoE-batch=1 speedup, on the strength of its quality lift over the prior occupant (Qwen3-Coder-30B-A3B Q4_K_M):

| Axis | gemma4-26B-A4B Q4_K_M MTP | Qwen3-Coder-30B-A3B Q4_K_M | Δ |
|---|---|---|---|
| Full-suite quality (rigorous Claude-as-Judge, /183) | 165 (90%) | 153 (84%) | +6pp |
| Tool_compliance (/27) | **26 (96%)** | 21 (78%) | +18pp |
| Tool_compliance tps | 60.7 | 44.7 | +36% |
| Median completion-token count per response | ~67 | ~120 | ~½ |

The +1.06× MTP alone wouldn't have justified a swap; the orthogonal quality + verbosity lift did. **The corollary**: when MoE-batch=1 cancellation degrades the speedup ratio, evaluate whether the underlying model is also a quality / output-shape upgrade — those two axes can dominate the spec-dec axis for routing decisions.

**Production launch tps measured higher than the original deep-dive bench** (76.5 t/s solo on full canonical instance, vs 44.12 t/s benchmarked at `mtp_speedup: 1.06`). The gap closes when launch params match the canonical recipe — the deep-dive bench used a subset of canonical settings; the production orchestrator now applies all of them.

**Eight launch params required** for ik_llama.cpp PR #1744 + gemma4 MTP — every one surfaced as a root-cause for the same `GGML_ASSERT(buf != NULL && "tensor buffer not set")` failure at `ggml-backend.cpp:236`:

> **2026-06-26 v6 cutover note.** The CLI grammar below is the deprecated ik_llama PR #1744 form. On production-consolidated-v6 the gemma worker engages MTP via **`--spec-type draft-mtp`** plus **`--spec-draft-n-max N`** (NOT `--spec-type mtp` / `--draft-max`); `--kv-hadamard` is removed. The `GGML_*` env-strip + `OMP_DYNAMIC=false` / `KMP_BLOCKTIME` workarounds (items 8–9) were ik_llama-fork-specific and **do not apply on v6** — v6 shares the production OMP integration that releases threads correctly under `OMP_WAIT_POLICY=active`. The remaining functional params (`--jinja`, `-np 1`, context, `--reasoning off`, KV q8_0, `--no-mmap`) still apply. See the page-end v6 cutover section for the canonical per-role grammar.

1. `--spec-type mtp` — engages PR #1744 MTP code path (without it, `-md` is treated as standard spec decode and MTP draft tensors are loaded but never assigned to a backend buffer)
2. `--jinja` — gemma4's custom embedded chat template
3. `-np 1` — MTP fuses draft+target state across slots; `-np 2` ABA's on shared buffers
4. `-c 16384` — match registry `max_context`; smaller values cause MTP buffer mismatches
5. `--reasoning off` — gemma4 thinking-channel default ON; output otherwise lands in `reasoning_content` not `content`
6. `-ctk q8_0 -ctv q8_0` — registry-declared KV types
7. `--no-mmap` — canonical recipe (bulk-read on EPYC NUMA cold-cache)
8. **Strip `GGML_*` env block** + `OMP_DYNAMIC=false` + LLVM-20 libomp on `LD_LIBRARY_PATH` — production llama.cpp's `GGML_CCD_POOLS` / `GGML_CCD_WORK_DIST` / `GGML_BARRIER_LOCAL_BETWEEN_OPS` are tuned against a different ggml fork commit; ik_llama.cpp PR #1744 leaves MTP draft tensors unassigned when these are set. The other two are part of the canonical OMP recipe.

The `epyc-orchestrator/scripts/server/orchestrator_stack.py` worker_pool branch now applies all 8 via per-role `runtime_requirements` plumbing (binary override + LD_LIBRARY_PATH injection); other roles fall through to default. **Reference recipe**: memory `project_gemma4_mtp_launch_recipe`.

**31B Dense remains evaluation-only** despite its 2.98× speedup — the absolute 21 t/s is unviable for production worker workloads (vs 76 t/s on 26B-A4B).

**Cross-references**: [progress/2026-05/2026-05-08.md § session 2](../progress/2026-05/2026-05-08.md), commit `e205309` (epyc-orchestrator), commits `f106b7a`+`a295618` (epyc-inference-research), commit `0d131ea` (epyc-root).

### 2026-05-09 — ik_llama.cpp idle-spin caveat (9th launch-param fix)

After the swap landed and the stack was restarted, observed gemma4 worker_general pinning ~96 cores with **zero in-flight inference** and load average 97. Diagnosed via per-PID `/proc/<pid>/stat` delta sampling (per memory `feedback_ps_cpu_is_cumulative`): worker_general showed 95.13 cores busy in a 5s sample; all other servers at 0.00. User-confirmed via stop-test (`orchestrator_stack.py stop server_8072` → load 97 → ~5).

Root cause: **ik_llama.cpp PR #1744's gemma-mtp branch does NOT release OMP threads during idle slots when `OMP_WAIT_POLICY=active`**. Production llama.cpp's OMP integration releases correctly under `active`; ik_llama.cpp's fork point regresses this. The 96-thread OMP team busy-waits indefinitely between dispatches.

Fix: **9th required launch-param** for ik_llama.cpp PR #1744 + gemma4 MTP — `OMP_WAIT_POLICY=passive`. Wired in `orchestrator_stack.py:start_server` worker_pool branch under the `if binary_override:` guard, so it applies automatically to any future role using the binary_override path (gemma4-31B-MTP if rolled out, gemma4-E-series, etc.). Latency cost: a few µs first-token wakeup per request — negligible vs continuous 96-core idle waste under any non-saturated workload.

This makes the actual launch-param recipe for ik_llama.cpp PR #1744 + gemma4 MTP **9 items**, not 8 (the table above stays at 8 because OMP_WAIT_POLICY belongs in the env layer, not the cmd args). Reference: memory `feedback_ik_llamacpp_omp_idle_spin`.

**Cross-references**: [progress/2026-05/2026-05-09.md](../progress/2026-05/2026-05-09.md), commit `5eafe2f` (epyc-orchestrator).

### 2026-05-16 — passive override REVERTED, KMP_BLOCKTIME=10 is the correct fix

The 2026-05-09 `OMP_WAIT_POLICY=passive` override (commit `5eafe2f`) was reverted after smoke testing revealed passive **breaks MTP first-decode coordination**: every new request hangs forever with `llama_decode: failed to decode, ret = -3`, threads asleep on a futex but never woken by the MTP draft+target dispatch path.

Tried as direct source patches in ik_llama.cpp's `examples/server/server-context.cpp` at the `slots_idle()` transition:
- `omp_pause_resource(omp_pause_soft, omp_get_default_device())` — verified ignored by AOCC 5.0.0 libomp (95+ threads stayed in `R` state with `wchan=0` after the call)
- `omp_pause_resource_all(omp_pause_hard)` — same, ignored

**The correct fix is `KMP_BLOCKTIME=10` in the launch env** (LLVM libomp tunable; AOCC's libomp is LLVM-based and respects it). Workers busy-wait 10 ms before transitioning to a futex sleep — fast enough that MTP request dispatch still finds them warm (no first-token-latency regression), short enough that multi-second idle gaps don't waste cycles. `OMP_WAIT_POLICY=active` stays in the canonical recipe; KMP_BLOCKTIME tunes the idle transition, not the steady-state behavior.

| Metric | active alone (broken) | active + KMP_BLOCKTIME=10 |
|---|---|---|
| gemma4 idle cores busy (5s sample) | 95.05 | **0.00** |
| Threads state distribution | 95R / 5S | **100S** |
| Thread `wchan` | (userspace) | `futex_wait_queue` ✓ |
| gemma4 decode (solo) | ~109 t/s | **112 t/s** (no regression) |

Critically, **the spinning gemma4 OMP team was dragging concurrent inference on other roles** via L3/DRAM bandwidth contention even when renice=19 had been applied to gemma4's threads (renice fixes scheduler priority but not memory-subsystem contention). Post-fix:

| Role | With gemma4 spinning | With gemma4 KMP_BLOCKTIME=10 |
|---|---|---|
| frontdoor decode (thinking mode) | 7.21 t/s | **12.85 t/s** (+78%) |
| coder_escalation decode | 4.02 t/s | 12.34 t/s (+207%) |
| ingest_long_context decode | 10.46 t/s | 28.99 t/s (+177%) |

Wired in `orchestrator_stack.py:start_server` worker_pool branch under the same `if binary_override:` gate. The general pattern (AOCC libomp ignores standard OMP 5.0 pause API; KMP_BLOCKTIME is the supported tunable) applies to any future ik_llama.cpp-based role added via `runtime_requirements.binary_dir`.

**Reference memory**: `feedback_ik_llamacpp_omp_idle_spin` (updated with full resolution path).

### 2026-05-16 — TIDE dynamic early-exit was the inflated bench number (cost of correctness)

Bisect across 62 llama.cpp commits between 2026-04-24 and 2026-05-02 traced a frontdoor "regression" (16.4 → 12.45 t/s on Qwen3.6-35B-A3B Q8) to a single commit: **`2ffbdbbba` "fix: gate TIDE dynamic early exit on explicit --n-layer-exit flag"** (2026-05-02). The commit's rationale, verbatim:

> Commit 0a9e8e5bc unconditionally activated TIDE layer reduction in the server decode loop for all models. After 5 warmup tokens with 3 consecutive >80% confidence tokens, llama_set_n_layer_exit() was called, skipping the last ~5 layers of any model — including qwen35moe (Qwen3.6-35B-A3B) which does not wire n_layer_exit into its layer loop or recurrent state management. **This corrupted GatedDeltaNet state, producing garbage output (TemplateName, TargetException, WidgetItem token sequences)** on non-trivial prompts.

Reproduced verbatim on current binary with `--n-layer-exit 5..56` (re-enables TIDE per the fix's gating). Real bench prompt from `agentic.yaml:t1_q1_sequential` produces output like:

```
[{"tool": "grep_search",arguments {"htagTargetExceptionTargetExceptionTargetException...
TemplateNameTemplateName...lésãoárd可梦obilizedNametoweTemplateName
```

Sweep across `--n-layer-exit ∈ {5, 20, 40, 56}` caps at 16.7-17.6 t/s (always corrupted).

**The bench CSV at `epyc-inference-research/benchmarks/results/reviews/qwen36_q8_0_baseline.csv` (April 24, 25-30 t/s per question) was measured under TIDE-active conditions.** Claude-as-Judge scores were on factual correctness, not token-level integrity; corruption tends to appear in trailing tokens after the model emits a usable answer, so Judge scoring of 3/3 is consistent with corruption being present but tolerable for the leading answer text.

The correctness fix was correct. **Don't re-enable TIDE.** The orchestrator's RegistryLoader-driven launch path never passes `--n-layer-exit` for any production role today; TIDE is fully gated off by design.

**Residual gap**: even on the **April 20 binary (pre-TIDE entirely, head `81df3f7c`)** in total isolation (all other servers killed, 1068 GB free, fresh drop_caches), Qwen3.6-35B-A3B Q8 only delivers 12.13-12.48 t/s — not the 26 t/s recorded in the April 20 bench retest. CPU boost is correct. The 2x gap survives every config and binary lever tested. Most-plausible remaining cause: sustained multi-day uptime + cumulative throttle that `drop_caches` no longer fully restores (per memory `feedback_host_throttle_check`). Reboot test pending.

**Cross-references**: [progress/2026-05/2026-05-16.md](../progress/2026-05/2026-05-16.md), llama.cpp commit `2ffbdbbba`, bench CSV `epyc-inference-research/benchmarks/results/reviews/qwen36_q8_0_retest_fork_fix.json`.

### 2026-05-20 — Unified-model self-speculation (Nemotron-Labs-Diffusion)

NVIDIA released **Nemotron-Labs-Diffusion** (intake-576, no arXiv ID, tech report 2026-05-19, NVIDIA Nemotron Open Model License). Family: 3B/8B/14B (Base + Instruct) + VLM-8B. Backbone is **Ministral3 dense LLaMA-family** — no SSM, no Mamba, no Delta Net. Distinct from every prior block-diffusion-speculation entry in this wiki (DFlash, DART, Lucebox, Luce-Qwen3.6) because the drafter and verifier are **the same set of weights** — mode is selected at inference time by switching the attention pattern (causal → AR, block-bidirectional → diffusion, dual-stream → training).

Headline numbers (8B Instruct, batch=1, paper Fig. 9 + Tab. 10):

| Hardware / quant | AR | Linear SS | Speedup | Eagle3 | SOL |
|---|---|---|---|---|---|
| GB200 FP8 | 256 t/s | **851 t/s** | **3.32×** | 354 (1.38×) | 1471 (5.75×) |
| GB200 FP8 + custom CUDA | – | 1015 t/s | 3.97× | – | – |
| RTX Pro 6000 INT4-AWQ-Marlin | 80 | 525 | 6.56× | 211 (2.64×) | 989 (12.36×) |
| DGX Spark INT4-AWQ-Marlin | 41.8 | **112.5** | **2.69×** (INT4 vs INT4) | 43.2 (1.03×) | 223.1 (5.34×) |

Acceptance length on SPEED-Bench (k=31): **NLD-8B native 5.46 / LoRA-tuned 6.82 vs Qwen3-8B-Eagle3 2.75 / Qwen3-9B-MTP 4.24**. Gap to MTP widens to 8.69 vs 4.73 on the four diffusion-friendly categories (coding, math, reasoning, multilingual). **Quality**: 8B AR mode +0.86% avg over Qwen3-8B AR across 10 benchmarks — first diffusion LM to match AR-class accuracy (LLaDA, Dream, SDAR were 9–26 points below).

CPU portability prerequisites are materially better than DFlash: same-model drafter+verifier eliminates the cross-precision quantization drift that was blamed for our DFlash CPU port's 27% acceptance (that attribution is a hypothesis, not established — corrected 2026-09-23); dense Ministral3 backbone has no recurrent-verify wall. **Port effort estimate: 15–25 days for Linear SS, 10–15 for diffusion-only** — comparable to DFlash but with more favorable architectural starting conditions. Critical unknowns before any port: (a) does Q4_K_M preserve the diffusion sampler's confidence-threshold sweet spot, (b) does Ministral3 load in our v4 llama.cpp fork, (c) does block-wise attention work as a causal-only approximation as a fast first cut. Two cheap pre-port audit tasks: Ministral3 conversion check (~1 h), AR-mode quality re-test on Q4_K_M (~4 h) — the latter validates the paradigm, NOT a worker-role candidacy (our worker_general is gemma4-26B-A4B Q4_K_M MTP; an 8B dense is the wrong size class).

Verdict: `worth_investigating`. Tracked in [`inference-acceleration-index.md`](../handoffs/archived/inference-acceleration-index-history-through-2026-06-19.md) + [`gpu-acceleration-path.md`](../handoffs/completed/mi210-serving-program.md#track-gpu-acceleration-path) (DGX Spark Day-0 candidate alongside DFlash) + [`gemma4-mtp-drafter-evaluation.md`](../handoffs/completed/gemma4-mtp-drafter-evaluation.md) (Tab. 10 is the strongest single-paper evidence that "self-speculation > MTP" at low concurrency on dense models). Full deep dive at [`research/deep-dives/nemotron-labs-diffusion-tri-mode.md`](../research/deep-dives/nemotron-labs-diffusion-tri-mode.md). Tier 2b contradicting-evidence re-run scheduled 2026-06-20. Follow-up intake candidates: Set Block Decoding (arxiv:2509.04185, Meta FAIR — immediate prior art), Efficient-dlm (arxiv:2512.14067), TiDAR (arxiv:2511.08923), Fast-dllm (arxiv:2505.22618).

### New Findings (2026-05-27 — Peer-verifier same-tier speculation: NO-GO on EPYC, re-eval triggers documented)

- **Peer-verifier speculation is NOT draft-target speculation.** The Fortytwo Network's (unpublished) chunk-ranking pitch describes a same-tier mechanism: one leader model emits a chunk (e.g., 64–256 tokens, or up-to-newline/up-to-tool-call boundary); the remaining N−1 peers don't generate, they *score* the prefix+chunk via a single forward pass; if the swarm agrees, commit; on disagreement, switch leadership to the highest-scoring peer's continuation. Distinct mechanism from Medusa / EAGLE / draft-target speculation — there's no small drafter, just same-tier peer cross-verification.
- **NO-GO on current EPYC config — both backend and roofline gates fail.** `peer-verifier-speculation-spike.md` resolved 2026-05-27 by direct inspection of `LlamaServerBackend` + roofline math:
  - **Gate 1 (backend)**: native `/completion` path in `src/backends/llama_server.py:_build_payload` has no prefix-score request mode (no `n_predict=0` + per-prompt-position log-probs); no mid-generation handoff primitive; `save_slot`/`restore_slot` exist but the disk format is NOT portable across heterogeneous GGUFs (per `feedback_same_model_roles_share_server.md`). Adding the scoring half is ~1 day of wrapper work; the swap half is multi-week (likely upstream llama-server territory).
  - **Gate 2 (roofline)**: at N=3 26B verifiers (gemma4-26B-A4B band, leader at 76.5 t/s solo, prefill ~250 t/s), chunk=128: sequential verification = 1.67 + 3×0.51 = 3.20s/chunk → **40 t/s effective = 48% per-stream regression**. Parallel verification (peers share leader's 96-thread CPU) → ~38 t/s effective = 50% regression. Both schedules breach the 30% gate by 20-30 absolute points.
- **Re-evaluation triggers documented in the handoff** (any one flips the NO-GO):
  1. Fortytwo publishes the chunk-ranking method (replaces hypothesis-driven Variant 1 reconstruction with the actual mechanism — possibly cheaper than our roofline).
  2. DGX Spark or other unified-memory hardware arrives (changes prefill-to-decode ratio).
  3. RAO+ReDel substrate work (P#42) adds mid-stream-control primitives for an unrelated reason — drops Gate-1 cost from "multi-week" to "wire it up".
  4. Smaller specialist peers (e.g., 8B from swarm-dataset-distillation) replace the 26B verifiers — N=3 8B prefill at ~400 t/s shrinks per-chunk overhead from 0.51s to ~0.32s; combined with every-other-chunk verification (2× reduction), gets to ~18% regression — under the gate.
- **DAR-6 (request-time swarm-fanout) is NOT blocked by this NO-GO.** That covers the **published** post-hoc full-completion form (intake-615) and is independently buildable; scaffolding landed same session (default-off feature flag, no production routing change).

The spike is preserved in `handoffs/active/` (not archived) as a frozen reference for the four re-evaluation conditions. Negative results with concrete gating numbers and triggers are more useful than verdicts like "not practical" — the next reviewer can compare new evidence against the recorded gate thresholds in O(1).

Sources: [`handoffs/completed/peer-verifier-speculation-spike.md`](../handoffs/completed/peer-verifier-speculation-spike.md) · [`handoffs/active/routing-program.md`](../handoffs/active/routing-program.md) § DAR-6 · `research/intake_index.yaml` intake-614/615 · `epyc-orchestrator/src/backends/llama_server.py` · `progress/2026-05/2026-05-27.md`.

### New Findings (2026-05-27 evening — Cross-tokenizer SD, MTP-split feasibility, FastDraft gating)

Synthesis from 9-paper deep-dive (intake-617..624 + dedup against intake-042) supporting the new `gpu-drafter-mi200-investigation.md` handoff. Full text at [`research/deep-dives/2026-05-27-cross-tokenizer-specdec-and-mtp.md`](../research/deep-dives/2026-05-27-cross-tokenizer-specdec-and-mtp.md).

**Cross-tokenizer speculation is three algorithms, not one.** Timor et al. ICML 2025 (intake-617, arxiv:2502.05202) presents **SLEM** (string-level exact match with look-behind realign), **SLRS** (rejection sampling against $\psi(t) = \sum$ over all draft tokenizations canonicalizing to a target prefix — exponential, reference-only), and **TLI** (token-level intersection — $q'(x) = q(x)/\sum_{x \in T \cap D} q(x)$, masked renorm over shared vocab, no detokenize/retokenize). Headline up to 2.8× on long-context summarization; worst case −57% on matched-architecture pair where heterogeneous machinery is unneeded overhead. **TLI is the operational starting point** for any non-Qwen drafter contingency on our stack — cheapest hot path, integrates into existing rejection-sampling kernels with a single masked renormalization. Reference impl is HuggingFace Transformers PR #35029 (merged); llama.cpp port is critical-path engineering. This **falsifies our existing Chapter 01 § Tokenizer Compatibility Constraints text** (flagged for rewrite).

**MTP head-split for trunk-on-CPU/heads-on-GPU is architecturally bounded by what's shipped.** DeepSeek-V3 (intake-621) ships $D=1$ — per Eq. 21, the first MTP head hard-pins to the trunk's hidden state $h^0_i$, so chained-on-GPU has no chain. Gemma4's MTP (ik_llama.cpp PR #1744) is also $D=1$ — measured 76.9% acceptance on production traffic 2026-05-27 (`worker-explore-8072.log`, 472 release events, gate met). Per-token H2D of trunk hidden state is cheap (~14 KB at $d=7168$), so the split mechanically works, but it produces *one* extra drafted token per main step, not a multi-token chain. Gloeckle 2024 (intake-623, arxiv:2404.19737) is the architecturally correct version — **parallel** MTP heads with no inter-head dependency, $n=4$ → 2.74× speedup on code. But Meta released no checkpoints (500K GPU-hours trained, none shipped) and Llama-2 fine-tuning to add parallel heads "did not yield significant improvements" (their own quote). **Operationally: the architecture is right, the supply side is empty.**

**FastDraft (intake-624, arxiv:2411.11055) is the matched-vocab custom-drafter training pipeline.** ~10B tokens, <24h on 8× Gaudi-2, ~1-3 wall-clock days on modern accelerators (~1-3 weeks on a single dedicated MI210). Headline α=0.65 on HumanEval (code), only 0.31-0.37 on chat/summarization. Matched-vocab only; no Qwen, no MoE, no targets ≥10B in the paper. **Sweet spot for our stack is coder_escalation, not frontdoor.**

**The Gating Measurement — α(off-the-shelf drafter → target) on production traffic gates three independent optimization investments.** A single number — α(Qwen3-1.7B → Qwen3.6) at γ=3 on prod-mix traffic — gates: (a) cascade drafting / intake-042, gate α ≥ 0.7 (need geometric tail to exploit); (b) FastDraft custom training, gate α < 0.55 (off-the-shelf leaves acceptance on the table); (c) SpecDec++ adaptive-K / intake-620, gate optimal fixed K ≥ 4 AND per-position α-variance is high (structurally inapplicable at the gemma4 `--draft-max 2` regime where chunks are too short to truncate). These three are mutually exclusive — the same α value points to at most one as +EV; investing in two simultaneously is wasted effort. Persisted in three places: `gpu-drafter-mi200-investigation.md` § The Gating Measurement (specific thresholds + per-stage gate table), `research/deep-dives/2026-05-27-cross-tokenizer-specdec-and-mtp.md` § Action item #6 (rationale chain), and memory `feedback_measure_alpha_before_specdec_investment.md` (general principle).

**ZeTT (intake-618) and FVT (intake-622) are not realistic drafter sources for us.** Both recover *self-consistency* under tokenizer swap, not target-distribution alignment. Acceptance against a Qwen3.6-35B target after FVT- or ZeTT-ing a non-Qwen 1B would be bounded by the underlying capability gap and the matched-vocab small Qwen drafter beats them off the shelf. Keep on contingency shelf; do not block matched-vocab MI200 work on them.

Sources: [`handoffs/archived/gpu-drafter-mi200-investigation.md`](../handoffs/archived/gpu-drafter-mi200-investigation.md) · [`research/deep-dives/2026-05-27-cross-tokenizer-specdec-and-mtp.md`](../research/deep-dives/2026-05-27-cross-tokenizer-specdec-and-mtp.md) · `research/intake_index.yaml` intake-617..624 · `progress/2026-05/2026-05-27.md`.

## TiDAR CPU-mechanism correction + diffusion-LM port variant question (2026-05-28)

**Correction of an inverted reading.** Initial intake of TiDAR (arxiv:2511.08923, intake-633) scored it `superseded` by Nemotron-Labs-Diffusion (intake-576) and dismissed its "free token slots" mechanism as GPU-compute-slack-driven, therefore inapplicable to CPU. **The deep-dive 2026-05-28 inverted that finding.** TiDAR's plateau exists *because* weight + KV-cache fetch dominates per-step latency at batch=1 decode (paper Fig. 1) — that **is** our EPYC 9655 CPU regime (`project_cpu_decode_bw_bound`), not the inverse of it. The mechanism amortizes one weight-fetch over K drafted tokens per forward pass. On CPU each pass = one full weight scan, so TiDAR's one-pass pattern halves per-cycle weight traffic vs Nemotron Linear-SS (two-pass).

TiDAR is the architectural ancestor of Nemotron's *underperforming* Quad-SS mode. Quad-SS underperforms on GPU because FlexAttention kernels for the quadratic mask are unoptimized; **on CPU we write ggml ops either way, so the FlexAttention blocker does not carry over**. Revised: intake-633 verdict superseded → worth_investigating; novelty low → medium.

**Open question logged in Nemotron deep-dive §10**: evaluate a TiDAR-pattern one-pass variant alongside Nemotron Linear-SS in the §6 CPU port plan. User also proposed split-role hybrids (Variant C1 diffusion-think + AR-generate, C2 inverse). Promotion gate (matches the FLOPS-roofline audit decision rule exactly): **achieved FLOPS < 10% of ~9.2 TFLOPS FP32 socket theoretical AND achieved DRAM BW > 70% of ~614 GB/s socket theoretical** → diffusion variants have FLOPS margin. The roofline measurement that resolves this gate is itself a separate user-gated task ([`handoffs/completed/cpu-decode-flops-roofline-audit.md`](../handoffs/completed/cpu-decode-flops-roofline-audit.md)) which is blocked at DRAFT until Phase 0 calibrates the correct AMD Zen 5 perf counters (the initial draft prescribed Intel `fp_arith_inst_retired.*` events that this host rejects).

Sources: `research/intake_index.yaml` intake-633/634/635 + intake-576 (Nemotron successor) · [`research/deep-dives/nemotron-labs-diffusion-tri-mode.md` §10](../research/deep-dives/nemotron-labs-diffusion-tri-mode.md) · [`handoffs/completed/cpu-decode-flops-roofline-audit.md`](../handoffs/completed/cpu-decode-flops-roofline-audit.md) · `progress/2026-05/2026-05-28.md` §research-intake-batch.

## 2026-06-26 — v6+iqk production cutover (native MTP/NEXTN replaces ik_llama PR #1744)

The production EPYC inference stack was cut from a TWO-kernel setup — v5 llama.cpp for most roles plus a SEPARATE ik_llama.cpp binary used ONLY by the gemma worker — onto ONE kernel: **production-consolidated-v6** (canonical tree `/mnt/raid0/llm/llama.cpp`). v6 = upstream llama.cpp framework + native MTP/NEXTN speculative decoding + our forward-ported CPU kernels + **ik_llama's iqk AVX-512 GEMM kernels** integrated into the fork and runtime-gated by env `GGML_IQK=1`. **ik_llama.cpp is now FULLY DEPRECATED — there is no second binary.** This closes the consolidation gap recorded in the 2026-06-25 sweep (v6+iqk with the Q8 gemma head measured 42.78 t/s vs ik_llama 38.63 t/s, +11%, with higher acceptance 0.796 > 0.655).

**STATUS (use exactly — do NOT claim verified production throughput).** "v6+iqk cutover executed 2026-06-26: registry/launcher/governance config converged (all no-inference gates green, 174 promotion-gate tests pass), canonical binary built; **live throughput + garbage verification PENDING** (operator deploy gate)." Every speedup number elsewhere on this page predates the live v6 deploy gate and must be treated as a v6-candidate / pre-cutover measurement, not certified production throughput. Tracking: [`handoffs/completed/v6-iqk-promotion.md`](../handoffs/completed/v6-iqk-promotion.md).

### v6 spec-decode CLI grammar (replaces the ik PR #1744 grammar)

The v6 framework changed the speculative-decode CLI surface. The old ik_llama / pre-v6 flags are removed:

| Concern | OLD (ik_llama PR #1744 / pre-v6) | NEW (production-consolidated-v6) |
|---|---|---|
| Engage MTP/NEXTN draft path | `--spec-type mtp` | **`--spec-type draft-mtp`** |
| Draft length per step | `--draft-max N` (alias `--spec-draft-max`) | **`--spec-draft-n-max N`** |
| KV Hadamard transform | `--kv-hadamard` | **removed** (no longer a flag) |
| ngram / prompt-lookup draft | (not wired server-side) | **`--spec-type ngram-simple\|ngram-cache\|ngram-map-k\|ngram-mod`** (draft-model-free) |

The functional gemma-worker launch params that are NOT spec-grammar (`--jinja` for the embedded chat template, `-np 1` to keep MTP draft+target state on one slot, context matching the registry `max_context`, `--reasoning off` so output lands in `content`, `-ctk q8_0 -ctv q8_0`, `--no-mmap`) carry over unchanged. The ik-fork-specific OMP idle-spin workarounds (`OMP_WAIT_POLICY=passive` → reverted → `KMP_BLOCKTIME=10`, and the `GGML_*` env-strip) are **not needed on v6**: v6 inherits the production llama.cpp OMP integration that releases the thread team correctly under `OMP_WAIT_POLICY=active`, so the canonical OMP recipe applies to the gemma worker like every other role.

### Per-role MTP / NEXTN map on v6

> **Recipe truth (2026-07-31).** The `--spec-type` values in this section are the
> MTP *mechanism* map, not the launched recipe. Production launches the COMPOSED
> recipe `--spec-type ngram-mod,draft-mtp`. **Canonical source:** the
> `speculative_decoding_policy` block at the top of
> `epyc-inference-research/orchestration/model_registry.yaml`. Do not infer the
> recipe from this table.

The production stack uses two distinct self/external speculative mechanisms, both native to v6, whose MTP component is engaged via `draft-mtp` + `--spec-draft-n-max N` (composed with `ngram-mod` at launch):

| Role(s) | Target model | Draft mechanism | Notes |
|---|---|---|---|
| `worker` (worker_general) | gemma-4-26B-A4B Q4_K_M MoE | **External assistant head** (`Gemma4AssistantForCausalLM`) | The one role that carries a separate small drafter model; the f16→Q8 head precision lever (+28% at equal acceptance) is gemma-specific. Optimal `--spec-draft-n-max 2` (MoE saturates early). |
| `frontdoor`, `coder_escalation`, `worker_summarize` | Qwen3.6-35B-A3B (shared `:8070` process, one GGUF) | **NEXTN self-draft** (in-target head, shares `token_embd` at model quant) | One llama-server process serves all three roles; routing is software role→port. Opt `--spec-draft-n-max 4` (+103% in the v6-iqk sweep, acceptance 0.82). |
| `architect_general` | Qwen3.5-122B (`qwen35moe`) | **NEXTN self-draft** | M-RoPE assertion resolved on v6; same NEXTN loader as frontdoor. Measured +58–89% on v6 (`llama-arch.cpp` includes QWEN35MOE; the earlier "GDN wall / 0.56× dead-end" was a stale ik path with no `draft-mtp`). MTP blocks here are dense attention, not recurrent. |

**Launcher guard (2026-07-05).** Orchestrator `200d6ea` makes the CPU
launcher omit `-md` when a role's draft path resolves to the same GGUF as the
target model, preventing accidental double-load for embedded NEXTN/self-draft
roles such as frontdoor and architect. `worker_general` still keeps `-md`
because its current production MTP path uses a separate assistant-draft GGUF.

**Registry mechanism note (2026-06-26).** The LEAN registry is hand-authoritative for the cutover (`--compile-registry` is OFF); the worker / Qwen3.6 / architect models carry NEW `model_id`s because their base GGUFs changed (ORIG worker base; NEXTN MTP variants for the self-drafting roles). Do not assume the lean registry was recompiled from master for this cutover — it was hand-converged.

### ngram / prompt-lookup decoding (zero-RAM fallback — OFF in prod today, fully supported in v6)

v6 fully supports **draft-model-free** speculative decoding (ngram / prompt-lookup), including **server-side**, via `--spec-type ngram-simple | ngram-cache | ngram-map-k | ngram-mod`. This drafts continuation tokens by matching the recent context against n-grams already present in the prompt/KV (and, for the cache/map variants, a running suffix structure) — no drafter weights, no extra model load, hence **zero additional RAM**. **CORRECTED 2026-07-31 — the previous sentence here ("It is OFF across the production stack today … the n-gram path is not engaged for any live role") was WRONG and directly contradicted this same page's Key Findings.** Production launches the COMPOSED recipe `--spec-type ngram-mod,draft-mtp` on every role with a working draft path, so the n-gram path **is** engaged in production. The composed recipe costs ~−1.6% on ordinary text and that cost is deliberately accepted for the repetitive-context upside. **Canonical source (do not restate, link):** the `speculative_decoding_policy` block at the top of `epyc-inference-research/orchestration/model_registry.yaml`. Its documented role is the **architect's zero-RAM fallback**: when a NEXTN/MTP self-draft head is unavailable or RAM-constrained for a large architect target, ngram/prompt-lookup gives a no-extra-memory speculation path that is especially effective on repetitive / templated / long-context-quoting workloads where the next tokens frequently recur in-context. This is a v6 capability statement, not a measured production result — acceptance on EPYC architect traffic has not yet been benched.

**Timing note (2026-07-31, later the same day):** the composed recipe was in fact **not** what the
launcher emitted between 2026-07-19 and 2026-07-31 — see the "production spec recipe" Compiled
Update at the end of this page for the full reconciliation (the sidecar-key regression, the latent
membership-test bug the naive fix would have hit, and the fix commits).

**2026-07-04 update — the corpus-backed static-cache option is retired.** The one candidate source for a `--lookup-cache-static` build (the 651GB local code corpus) failed its prompt-injection clean-window A/B and was deleted with operator approval before any large static n-gram cache was built; the `build_static_ngram_cache.py` scaffold survives as code history only. The in-context ngram/prompt-lookup fallback described above is unaffected (it needs no corpus), but a corpus-derived static cache would now require recreating a corpus under a fresh handoff + protocol. See [corpus-augmented-prompt-lookup-revalidation.md](../handoffs/completed/corpus-augmented-prompt-lookup-revalidation.md).

**Cross-references**: [`handoffs/completed/v6-iqk-promotion.md`](../handoffs/completed/v6-iqk-promotion.md) (cutover tracking + gate status) · [`handoffs/completed/iqk-port.md`](../handoffs/completed/iqk-port.md) (iqk kernel integration + MTP-composition A/B) · [`progress/2026-06/2026-06-26.md`](../progress/2026-06/2026-06-26.md) · the 2026-06-25 full-stack MTP sweep table near the top of this page (v6-candidate numbers, pre-deploy-gate).


## DFlash: corrected mechanism and production status (2026-07-25)

Two long-standing descriptions of DFlash in this repo were wrong, and both biased the
reopen decision in the same direction — toward *not* revisiting it.

**It is single-pass, not iterative denoising.** Multiple internal documents described the
drafter as "iteratively denoising the block over T steps (typically T=8-16)". Verified from
the published drafter weights: **there are no timestep tensors**; drafting is a single
forward pass over a block of `mask_token_id` embeddings. The wrong model *overstates
drafting cost* — precisely the term that decides whether the technique can pay for itself on
bandwidth-bound CPU decode. One completed handoff carried both the wrong description near the
top and a "CRITICAL CORRECTION" contradicting it further down; a second handoff's tree-builder
rationale rested on harvesting candidates from "different denoising trajectories" that do not
exist.

**The Q4_K_M NO-GO is architecture-general, not SSM-specific.** Chapter 10 attributed it to
"hybrid-SSM targets", but it was measured on **Qwen3-Coder-30B-A3B — a pure MoE with no
recurrence**. The chapter's own authoritative rows say only "quantization noise in
hidden-state extraction is the root cause" and never mention SSM. *(2026-09-23: that
"root cause" is itself only a hypothesis — see the correction in the 2026-09-23 section.)*

**The "no llama.cpp support" blocker is dead** (was true, then wasn't, for five weeks):
upstream merged 2026-06-28 (PR #22105), forward-ported to production `ed4091266` (2026-07-18),
`--spec-type draft-dflash` live on `production-consolidated-v8` (and present in
the v7 rollback lineage), converted GGUF on disk since
2026-07-03. The NO-GO on *acceptance economics* stands; the *availability* framing does not.

**Drafter architecture** (settled, so it stops being re-derived): headless (no `embed_tokens`,
no `lm_head`; 58 tensors), non-causal (`is_causal=False`), and **target-locked** —
`fc.weight` is `[hidden, n_taps*hidden]`, so there is no generic drafter. Inert as
`--model-draft`; live only under `-md` + `--spec-type draft-dflash` after conversion with
`--target-model-dir`.

**Published-speedup provenance** (so the headline numbers stop circulating unqualified):
6.17x MATH-500 / 5.91x AIME24 / 5.85x AIME25 are **Qwen3-8B, greedy temp 0, hardware unstated,
measured against naive autoregressive decode at concurrency 1** — a naive baseline, unusable
against a stack whose incumbent is native MTP. Code and agentic suites are **2.27x-5.43x**,
roughly half the headline.

_Sources: `docs/chapters/10-advanced-speculative-decoding.md` (corrected `aa026750`);
`handoffs/completed/dflash-block-diffusion-speculation.md`;
`handoffs/completed/frontier-lab-automation.md` ID-28..ID-34._

## DFlash2 on MI210: measured, and why the parity failure is not the drafter's (2026-08-28)

**DFlash2 beats the in-file MTP head at every concurrency, with no collapse at 8.** Measured on
the aggregate champion (Qwen3.8-27B-Q8_0, gfx90a, 24 cells, 192 per-slot rows, zero refusals):

| in-flight | none | MTP | DFlash2 | DF2 vs MTP |
|---|---|---|---|---|
| 1 | 26.6 | 54.5 | **70.0** | +28.4% |
| 2 | 31.4 | 78.7 | **117.2** | +48.9% |
| 4 | 54.2 | 104.5 | **153.6** | +47.0% |
| 8 | 58.0 | 104.9 | **155.0** | +47.8% |

**The upstream #27117 concurrency collapse does not reproduce on gfx90a.** Per-slot acceptance is
*flat* across the sweep — DFlash2 0.6205 → 0.6294, MTP 0.4782 → 0.4818 — with no degradation at 8
in-flight, which is where every upstream report places onset. Aggregate throughput cannot show
this; it requires parsing the per-slot `id N` field that the `slot print_timing` line has always
carried and that no parser was reading. The np=1 cell replicates a prior independent campaign
almost exactly (70.0 t/s, acceptance 0.6205 vs 0.62049) on a different binary and a rewritten
harness.

**The `--kv-unified` control came back negative** — DFlash2 is slightly *worse* with it on at 4 and
8 in-flight and acceptance is unmoved. That retires the leading upstream root-cause hypothesis for
the collapse, on the one control nobody upstream had run.

### Greedy parity fails, and the controls show it is not DFlash2's fault

| arm | PASS | FAIL | total `draft_n` |
|---|---|---|---|
| baseline (`--spec-type none`) | — | — | 0 (negative control clean) |
| dflash2 | 7 | 5 | 4012 |
| **draft_simple** | **7** | **5** | 11951 |
| ngram_simple | 11 | 1 | **218** |

`draft-simple` contains **no DFlash code** yet fails at the same rate and at three *identical*
first-differing generation-token indices (34, 216, 238). Two unrelated drafters diverging at the
same token positions locates the divergence in the shared speculative-verify path, reproducing
upstream #27407. **DFlash2 is therefore not bit-exact but is no worse than the generic speculative
path**, which is not a reason to withhold it.

**A caution that cost a retraction here:** the ngram arm looks immune (11/12) but drafted only 218
tokens against draft_simple's 11951 — 55× less, with one prompt drafting nothing at all. Its
kernel-route profile is byte-identical to the no-drafter baseline. A low failure count on an arm
that barely speculates is **exposure, not immunity**; always report `draft_n` per arm beside the
verdict.

### The verify batch takes a different kernel than the greedy baseline

Route capture on all four arms (Q8_0, gfx90a) shows the local `a6b4b5263` rule
(`Q8_0: ne11 <= 1`) firing exactly as written: **every speculative verify batch (`ne11 >= 2`) takes
MMQ while greedy decode (`ne11 = 1`) takes MMVQ** — e.g. dflash2 MMQ 4687 / MMVQ 3. That patch is
"numerically-valid (not bit-exact)" by its own commit message, so it is a *directly evidenced*
candidate cause of the non-parity, not a speculative one. Any future parity claim on this stack has
to account for it.

### Source References (2026-08-28)

- [`dflash2-block-drafter-experimental-build.md`](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build) — DF2-5 grid, DF2-6 per-prompt verdicts, the ngram retraction and DF2-6b-bis
- [`autokernel-champion-aggregate.md`](../handoffs/active/kernel-champion-and-promotion.md#track-autokernel-champion-aggregate) — CH-5 gate closure and the champion the measurements were taken against
- [`autokernel-restart-and-strip.md`](../handoffs/active/autokernel-loop.md#track-autokernel-restart-and-strip) — the route-capture instrument and its verbosity gate


## Under speculation the metric that pays is α, not bytes (2026-09-04/05)

Two INF-70 levers that saved memory both lost throughput, for the same reason: they were priced in bytes
while the speculative loop is priced in acceptance.

**KV-cache quantisation — do NOT quantise under MTP (B9).** The size analysis was correct and irrelevant: 12
of 48 layers carry KV, 24.0 KiB/token = 2.42% of budget, 45–90 MiB saved. The sign was wrong for MTP — plain
decode gains +0.7% to +2.1% as predicted, but **MTP loses 2.5–3.5% because α falls 0.8274 → 0.8166.**
`attn_rot_k/v` flipped to 1 (head dim 256) on both the main and DSA indexer caches, and that never-exercised
path proved clean (96 quantised-KV requests, zero incoherence, no assert). `LLAMA_ATTN_ROT_DISABLE=1` was not
needed as a rescue but was decisive as **attribution**: it recovers 1.9% and lifts α to **0.8329, above
f16's own 0.8274** — so the **Hadamard rotation, not quantisation error, costs the acceptance**. q8_0 still
loses 1.4% with rotation off. **A KV-quant win on a plain decoder does not transfer to a speculative one.**

**Reduced-vocabulary drafting — no-go on this hardware (B10).** Trimming the draft head's output projection
from a 248,320 vocab to 65,536 is an established technique (FR-Spec measures 64k at −2.3% acceptance length;
EAGLE-3 ships a 32k draft vocab against a 128k target by default) and is **output-lossless by construction**:
draft sampling is greedy and verification compares the target's sampled id, so an out-of-slice truth is a
*rejected draft*, never a wrongly accepted token. α is the entire risk surface. It still failed here, because
the draft head runs out of L3 at 260 GB/s and is only ~4–5% of the token, capping the lever at +3.0–3.9%;
and because **Qwen's vocab is not frequency-ordered above 65k** (`'```'` = 71093), a contiguous id-prefix
slice covers only 97.95% of real output, giving Δα ≈ −0.017 — exactly break-even.

**Getting the break-even arithmetic right matters.** With `--spec-draft-n-max N` running autoregressively on
a single head, tokens per step is `Σαⁱ` (≈3.79 at n=4, α=0.827), **not** `1+α`. Sensitivity is ~1.5–2.0%
throughput per 0.01 α.

**And speculation changes the roofline itself.** MTP's plain-equivalent 96.3 GB/s is not what it moves: the
verify batch carries **3.79 tokens per forward**, so real traffic is **1.096 GB/token = 25.4 GB/s, 16.6% of
ceiling**. Speculation takes CPU decode *off* the bandwidth wall, which means the lever is amortising the
weight read across accepted tokens — not raising GB/s.

### Source References (2026-09-05, α economics)

- `handoffs/active/cpu-decode-roofline-program.md` — B9, B10, the ABA and depth closures
- `/mnt/raid0/llm/tmp/inf70/agents/speed-claim/REPORT.md` — the KV-quant arms and the `attn_rot` attribution
- `/mnt/raid0/llm/tmp/inf70/agents/b10/REPORT.md` — the L3 measurement, coverage analysis, break-even correction
- `/mnt/raid0/llm/tmp/inf70/agents/b10-survey/REPORT.md` — FR-Spec, VocabTrim, NanoSpec, EAGLE-3, llama.cpp #25187
- `progress/2026-09/2026-09-05-inf70-audit.md`

## Incremental synthesis — 2026-10-06 root wrap

**Confidence: planned evaluation; no new Copy-Spec performance result.** The post-manifest MTP update proposes a production-shaped CPU comparison of baseline, ngram-mod plus MTP, ngram-only and a second prompt-lookup arm. It will record acceptance, mean draft length and throughput with run digests. A per-implementation `n_max` change is conditional on observed matches and belongs on the champion/v11 path; production recipe changes remain conditional on an operator-approved winner and synchronized registry, launch-manifest and canonical-recipe updates.

The adjacent post-manifest serving and kernel updates do not add Copy-Spec outcome data. They record separate harness cleanup and the v11 requirement to carry #27870 for the DFlash2 FA path. That kernel correctness gate does not establish the efficacy of ngram composition.

Sources: [Speculative-decoding / MTP refresh](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh), [DFlash2 block drafter experimental build](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build), [KV unified stack rollout](../handoffs/active/kv-cache-program.md#track-kv-unified-stack-rollout).

### Supplemental measured and proposed speculation evidence — Oct 3–6

The production-shape Q38-T7 codified-mix result is 60.02 versus 31.07 token-weighted tok/s for DFlash2/no-draft (1.93×), weighted acceptance 0.53, and zero drafting regressions across 24 prompts after correcting a length-biased classifier. The long-context comparison to the Oct 1 MTP table is 1.04/0.99/0.95/1.06× at roughly 2K/16K/50K/80K, but the pool shape differs; the 80K needle is not a drafting failure. Four concurrent streams reached 20.84 aggregate tok/s, with 40–164 s TTFT from prefill/decode interleave. Organic :8083 acceptance remains a separate passive-read task. Separately, production recurrent-state reuse was observed on 179/230 follow-on F12 turns, with 41 checkpoint fallbacks; this establishes that both live continuation and checkpoint restore are exercised, not their speculative speed impact. The updated DFlash2 prior-art screen records context-copy chaining at −8% on chat at default temperature, greedy-only; a point-mass copy can displace the drafter distribution under sampling, so the result does not support a sampled-traffic gain.

The Oct 4 MTP target-precision update is a proposed controlled design: hold backend, binary, verification shape, sampling, prompts and drafter fixed across target precisions; do not compare CPU BF16 to HIP Q4 as a causal precision test. The Oct 6 Copy-Spec comparison likewise remains planned, with no new performance result.

Sources: [Qwen3.8-27B replacement](../handoffs/completed/mi210-serving-program.md#track-qwen38-27b-replace-qwen36), [DFlash2 block-drafter build](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build), [Speculative decoding MTP refresh](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh), [Oct 3 workspace-ec progress](../progress/2026-10/2026-10-03-workspace-ec.md), [Oct 4 workspace-ec progress](../progress/2026-10/2026-10-04-workspace-ec.md), [Oct 6 workspace-ec progress](../progress/2026-10/2026-10-06-workspace-ec.md).

## DF2 retained-artifact recovery — 2026-11-01

The R3 recovery verified retained C5 artifacts and a CPU architecture test, but it is recovery evidence rather than a GPU parity image. The separate byte-parser diagnostic has completed; DF2-12.1 still needs corrected same-source CPU/GPU image proofs and qualification. No GPU parity or decode-cost conclusion follows from R3. ([DF2 handoff](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build); [DF2 progress](../progress/2026-11/2026-11-01-handoff-df2.md); [daily progress](../progress/2026-11/2026-11-01.md))

## MTP build preparation and SR-6 closure — 2026-11-04

- **SR-6:** All three windows were filed inconclusive (W1 retry rc1 with no RESULT; W2 retry and W3 rc0 with native PARTIAL/UNKNOWN DrainError). It was closed by sealed futility with no width or monotonicity conclusion.
- **CAFE-4 loading bug:** Native lifecycle smoke exposed skipped NextN tensors and an `eh_proj` assertion because model parameters omitted `load_mtp=true`. Corrected lifecycle and rollback v2 builds passed four-CPU smoke on freshly compiled objects. Native initialization, rollback and fault sensitivity remain untested.
- **CAFE-4 rollback design (build-only, not executed):** three matched trials (off, observe, fault) with a harness acceptance cap of floor(D/2) that forces suffix rejection, so it is not a native acceptance-rate measurement. The fault zeroes a pending recurrent rollback snapshot index.
- **CAFE-2 design (build-only, not executed):** verify cost for widths 1..9 from one saved target state, restored with byte equality before each width. It has 55 raw timing records, and missing cells are UNKNOWN. The model's E=256/K=8 assumption must still be verified.
- **SR-8:** The source proof shows v10 `ngram-simple` drafts from the request prompt, so full-file text in the request is its lookup source. `draft-simple` is not file-input.
- **G3:** The V4 build passed; runtime R2 failed before inference on missing `libhipblas.so.2` (fixed in the library path). R3 is queued, not passed.

### Source references

- [MTP handoff progress](../progress/2026-11/2026-11-04-handoff-speculative-decoding-mtp.md)
- [CAFE-2 design](../docs/reports/speculative-build-preparation-20261104/cafe2/DESIGN.md)
- [CAFE-4 predeclaration](../docs/reports/speculative-build-preparation-20261104/cafe4/PREDECLARED.md)
- [SR-8 source proof](../docs/reports/speculative-build-preparation-20261104/sr8/SOURCE-PROOF.md)

## Compiled update — 2026-11-04 (wrap-up sweep): SR-6 closed, CAFE-4 MTP lifecycle

- **SR-6** closed as terminated UNKNOWN under its predeclared any-UNKNOWN futility rule (native DrainError despite rc0; SR-7 recorded 0/90 completed per window). No reruns.
- **CAFE-4:** the real-MTP lifecycle build PASSED (build-only). Native lifecycle qualification failed three times (missing `load_mtp=true`, a namespace mismatch, misspelled linker args); the lineage is parked. The rollback build's `-lcommon` link error is fixed to `llama-common` (v3 row READY).
- BRF EXP09: the mechanism did not fire (REVISE). The answer-budget repair row is published.

Sources: [filing drain](../progress/2026-11/2026-11-04-codex-fleet-cleanup-and-filing.md) · [spec-decoding handoff](../handoffs/active/speculative-decoding.md) · [MI210 lever](../progress/2026-11/2026-11-04-handoff-fable5-window2-findings-05c-mi210-lever.md)

## Compile Log

_Generated by `render_wiki.py restructure`: compile history, newest first. The sections above are the current state._

**Last compiled**: 2026-12-06 (intake Dec 5 + Dec 6 dive compile). Earlier: 2026-11-27 (kernel and systems research intake). Earlier: 2026-11-26 (research intake: Target-KV sharing, hidden-state mixing and draft-only exemplars). Earlier: 2026-11-20 (operator wrap-up sweep: DTREE P5 loss). Earlier: 2026-11-20 (autokernel operator wrap-up sweep). Earlier: 2026-11-18 (wrap-up sweep). Earlier: 2026-11-18 (wrap-up sweep: depth inversion artifact, CH-17 MTP depth 4). Earlier: 2026-11-09 (AutoKernel wiki compile, ak-wrap d). Earlier: 2026-11-09 (wrap-up wiki compile, inf22). Earlier: 2026-11-08 (operator wiki sweep, main-inf22). Earlier: 2026-11-01 (intake backfill, IDs ≤2060, workspace-58). Earlier: 2026-11-01 (10-31 intake deep dives, workspace-58). Earlier: 2026-11-01 (operator wiki sweep 2, workspace-58). Earlier: 2026-10-31 (operator wiki sweep, workspace-58): DFlash round profile (4.4x a plain token), GPU-ZOS serial PASS, DF2 recovery, MTP/CAFE/SW-2 preparation without verdicts. Earlier: 2026-10-28 (Q38-T7b cache-free C pair PASS; DF2 native byte readout; GNX split stage 1). Earlier: 2026-10-27 19:06Z (scoped C5 GitNexus sentinels; no fold authority). Earlier: 2026-10-27 (operator full wrap, Codex NI, cutoff 16:26:29Z; C5 r11 scoped caller audit and split preparation). Earlier: 2026-10-27 (operator full wrap-up, Codex NI, cutoff 14:56:35Z). Earlier: 2026-10-27 (operator wiki sweep, workspace-58): DF2-QWOPUS is scoped and estimated, with K1 the next gate, and DFlash2 acceptance is unchanged under rocWMMA OFF. Earlier: 2026-10-24 (wrap-up sweep 21, 3c4ca599 delta): SPEC-RNG.1.2 reads DO-NOT-CARRY. Earlier: 2026-10-24 (wrap-up sweep 9: SPEC-RNG-1.2 runner and build gate; KPF-13.1 drafter restore). Earlier: 2026-10-23 (wrap-up sweep 19, workspace-f8: json_schema keeps MTP grammar state and costs about 2 pp of draft acceptance). Earlier: 2026-10-23 (wrap-up sweep 17, workspace-f8: DFlash2 verify calls rarely fragment (3.47%); the turn-1 grammar never ran on recent orchestrator code). Earlier: 2026-10-22 (wrap-up sweep 15, workspace-58: SPEC-GRAM.2 grammar cost; frontdoor turn-1 grammar is eager). Earlier: 2026-10-22 (wrap-up sweep 10: dense MTP head >64k first, SLQ cannot carry DFlash2). Earlier: 2026-10-22 (wrap-up sweep 7: RNG identity, grammar cost, DSpark runs deferred). Earlier: 2026-10-21 (wrap-up sweep 5: LiLiCorr DFlash on Bolt, 1017 DSpark drafter, Q38-T10.1 PASS). Earlier: 2026-10-21 (wrap-up sweep 3 delta). Earlier: 2026-10-20 (wrap-up sweep 2: DeepInfer intake, DS41 1017 swap). Earlier: 2026-10-20 (delta compile of 18 changed sources). Earlier: 2026-10-20 — verify-width invariance probes AKX-ALL-26/27, DF2-17/18 (2026-10-20 intake). Earlier: 2026-10-07 — reviewed source backlog. Previous compilation metadata: 2026-10-06 (incremental root-wrap synthesis; prior compilation history: 2026-10-03 (wrap-up compile: production :8083 serves DFlash2 since STACKCHG-DFLASH2-20261003 — the 2026-08-27 ruling had never compiled; DRAFT-SEL-1 makes the drafter a compile input; SW-9 exercised on GPU, V6R-4d.2 PASS; the production-shape DFlash2 measurement Q38-T7 is still owed); previous: 2026-09-26 (EXL3 integration gate: codec-only CPU/HIP success precedes DFlash2, recurrent-state and capacity controls are explicit, LiLiCorr remains a monitor); earlier: 2026-09-24 (wrap-up #4, main-ak-seat: depth 4 is live on :8083 but not confirmed on production traffic); earlier: 2026-09-24 (late operator wrap-up compile, TD-21 session: SW-9 FOLDED — champion `8df1b5cf2` → `2b57340bf`, MTP-accepted tokens now carry probabilities 96/96 vs production 2/96, speed-neutral +0.43%, TD-1d.2 native 16/16 at ~11× the JSON arm's speed; DS41 anchor advanced by merge to `5a60152ae`, 9/9 server tests; production v10 still lacks it until v11); earlier: 2026-09-24 (evening wrap-up compile, main-ak-seat: MTP draft depth 4 vs 8 on the 27B GPU — acceptance 0.63–0.66 vs 0.37–0.46, per-request within ±2.5% except one +7.8% cell, 1014 MiB less at production shape, n=1 olympiad workload so production-traffic confirmation first (KVU-1b); the unified pool-full MTP exception reproduces 4/4 while split never errors, a guarded v11 candidate (KVU-7); SW-9 patch ready at 2b57340bf with the operator ADMIT and the fold order champion ff → DS41 port rebase → anchor rebuild → run 9); earlier: 2026-09-24 (operator wrap-up: the frozen production kernel's MTP speculative-accept path never populates per-token probabilities — `server-context.cpp`'s `result.probs` TODO — so ~94% of frontdoor tokens carry no probability readout regardless of request-level flags; found while re-measuring the typed-decision native arm; operator decision: patch on an experimental branch, advance the champion, treat native probability readout as out of reach on the current production kernel meanwhile); earlier: 2026-09-23 (evening wrap-up compile: the recipe layer can express DSpark at last — draft-dspark is its own type, not draft-mtp — and a declared LLAMA_SPEC_EXACT with a process_environ witness must REFUSE rather than fall back to the serial path (that fallback produced the 7.18 t/s reading); a greedy draft-dspark template still could not be a canonical launch until the env-less projection was compared against a stripped template); earlier: 2026-09-23 (DeepSeek-V4.1-Flash DSpark wired and profitable: 17.85 t/s batched greedy verify = 1.56x vs 11.43 no-drafter, serial verify 0.63x, block 2 default, recipe layer cannot yet express DSpark (DS41-C2d); research-intake jev-exl3: the DFlash target-quant cause is a HYPOTHESIS — stale "6.49 vs 27%" causal text corrected throughout this page; 4-bit drafter ≈ −1% acceptance priors; DF2-11..13 and the target-precision missing control filed; vLLM #39273 GDN hazard — our rollback has no structural analog, np>1 untested; EV-CONF-3); earlier: 2026-09-22 (incremental: MTP-27B-1/PROD-BASE-1 denominators (champion 1.319/1.268/1.239/1.088 vs v9 MTP self-draft); bitwise spec-dec identity is not a gate; GLM-5.3 MTP lessons transfer to DeepSeek-V4.1 3-layer MTP); earlier: 2026-09-17 (evening: SL-1/SL-5/DF2-6 evidence resolves on research main at `8146880b`; one-off drivers declined); earlier 2026-09-17 (later pass: DF2-8a filed to make the MMVQ route logger visible under `--verbose`, GPU-hold-gated; earlier incremental: DF2-6 non-parity = 1-row vs multi-row verify numeric split (serial-exact 12/12), DF2-RNG ruled out, SL-1 n-max 8≡7 wins at every in-flight and p-min is a no-op, SL-5 A/A degenerate, SL-2 steps/s estimate only, P-CAL E7c/EV-4c contamination ratifier); earlier: 2026-09-08 (pm): production v9 NEVER ran the DFlash2 lane — dflash_lineup_enabled false, the certification names Qwen3.6-27B not 3.8, and the frozen binary rejects the DFlash2 GGUF (expected 81 tensors, got 58) — so NO champion-vs-production ratio exists for Qwen3.8-27B + DFlash2 and the advantage is partly a CAPABILITY; the honest comparison is the incumbent at ITS own best, never forced through the challenger recipe; measured DFlash2 ceiling 79.25 tok/s np=1 / 179.12 aggregate np=8; earlier: 2026-09-08 (the DFlash2 serving-gate protocol absorbs the rtx6kpro wave — verifier steps/s as the kernel metric with tok/s = steps/s × accepted/step, the n-max × p-min sweep, the sustained-C8 and A/A-losslessness cells, the DF2-RNG shared-verify-path lead, and RULE-RESCOPE: "spec-dec levers are a single-stream story" is re-scoped to the GPU-MoE regime it was measured in; earlier 2026-09-03 note: incremental: MoE-Spec measured on live CPU verification batches for the first time — architect_critic **+10.7%** at B=128 against frontdoor **−11.4%**, so the mechanism's SIGN is role-dependent rather than a property of the mechanism; the registry change stays proposed-not-applied behind the E8-reseed/OP-19 gate, a strict bit-exact guard is enforceable only via the gate-skip control, and the GPU champion's paired `tg128` "no regression" row is uninformative BY CONSTRUCTION because batch-1 decode never reaches `--moe-spec-min-batch 4`; also, #27442 part two is no longer blocked on G1; earlier: 2026-08-23 wave-2 intake pass — greedy parity is now an INSTRUMENT, not an ad-hoc check: `P-PARITY-1`/`P-NONDET-1` are registered in MEASUREMENT.md §2 as Annex D, STAGED; upstream #27407 is re-scoped to "a minimal batched-verify arm reproduced it ONCE, on CUDA" and is subsumed by the uncited #25618, where the defect is drafter-BLIND and is a kernel-SELECTION class, not an fp-associativity class; frozen v9 already contains the only bit-exact reference construction that exists anywhere — `use_serial_speculative_verify` — and its gate excludes every arm DF2-6 will run; and for KV-asymmetric self-speculation **α is not speedup**, because the drafter is the full model; earlier same-day DFlash2 campaign note: np1 sealed against the predeclared 55.46 t/s MTP comparator, np2/4/8 grid + greedy parity still mandatory, production already serves MTP draft_max 8; previously 2026-08-22 (third pass — greedy-parity and concurrency verdicts are control-arm-limited: frozen v9 is deliberately non-bit-exact at verify-batch widths on gfx90a via our own `a6b4b5263` routing patch, batch invariance holds on none of the three compute planes, and the naive DF2-5/DF2-6 protocols would have returned meaningless clean sheets; prior 2026-08-12 pass — the weight-delta geometry probe over ThinkingCap's byte-level MTP identity has now EXECUTED: ThinkingCap's tensor topology (15 extra `blk.64.*` tensors) is name-identical to the MTP checkpoint's, not to plain stock, so it descends from the MTP lineage rather than a plain-stock conversion — see below; earlier same-day note: v9's per-request speculative surface is exactly **one** field wide — `speculative.n_max` — and the other fields present in the source are not wired to the request path; the Qwen3.6-27B DFlash lane is the first case where a **large measured speedup and an ineligible acceptance rate co-exist**, so the lane ships disabled; earlier 2026-08-11 note: DSpark is a decoding variant on a `dflash` sidecar, not a separate GGUF architecture; the pinned standardized Q2_K/Q8_0 comparison drafter is checksum-verified))

### Compiled Update — 2026-11-18 (wrap-up sweep, autokernel): verify-cost steps pick A3B draft length, DF2-12.1 on C10, block-16 DFlash2 search, MoE-Spec drop

**Confidence: observation** for row verdicts (single host, few rounds, no protocol-id); the F32-router cause of the n=3 to 4 step is a source-reading hypothesis.

- **Verify cost is step-shaped, and the step sits at different n per shape (RKA-VERIFY-TILE).** CPU, C13 store, 5 rounds, median CV 3.6%: Q38FN at 96 threads has only a ~5% step at n 4->5, so D=4 stays; A3B at 96 threads is flat for n=2..6 with a +48% step at n 6->7, so D=4 is aligned; A3B on 48-thread half instances at 32k has a +63% step at n 3->4 (91 -> 148 ms per verify step), so D=4 (n=5) sits just past it and D=2 costs about 39% less per step. At 4k no step shows.
- **MI210 A3B: D=2 beats D=4 end to end.** `rka-verify-tile-a3b-gpu-e2e` (Qwen3.6-35B-A3B-MTP Q8_0, np1, 3 rounds, no invalid cells): median ms per generated token D2 9.89 / D4 11.87 / D7 14.42 at 32k and 9.36 / 11.86 / 13.54 at 4k, so D=2 is about 17% faster at 32k and 21% at 4k. Acceptance at 32k is 68% (D2), 51% (D4), 34% (D7). The operator approved D=2 for the A3B MI210 tenant on 2026-11-18 (a control arm, not live serving). The CPU frontdoor recipe stays at D=4: the 48-thread end-to-end row returned NO_RECOMMENDATION and was later judged contaminated (bimodal cells), so a contention-controlled re-measure is queued below GPU work.
- **Why n=3 -> 4 jumps +65% on the MI210 (RKA-A3B-N4-STEP).** Verify cost goes 19.9 -> 32.9 ms at 32k. The `GGML_HIP_MMVQ_Q8_B4_ROWS=2` probe did not move it (ratio 0.988, futility), so the dense Q8_0 MMVQ path is not the cause. Reading C14 source, the only threshold at 3->4 is `ggml_cuda_should_use_mmvf` (`ne11 <= 3` for F32 and BF16 on CDNA); the GGUF carries 40 F32 router tensors plus 1 BF16, which all leave MMVF at n>=4. That is about 9 ms over 41 routers, roughly 0.2 ms each. This is a hypothesis; a default-off `GGML_HIP_MMVF_CDNA_MAX_NE11` knob and an attribution row are prepared. Value if it holds [inferred]: tokens per step are 2.36 (D2), 3.05 (D4), 3.36 (D7), so cheap n=4..8 would put D=4 near 7 ms/token against D=2's 9.9, about +30% A3B GPU decode.
- **DF2-12.1 cross-slot token identity on C10.** 27B DFlash2 np4 (GPU): PASS, 0 real divergences in the spec arms under the near-tie rule (ln(p1/p2) <= 0.25), while the spec-off control `nospec-c4` showed 5 real divergences in 16. The A3B draft-MTP np4 raw-prompt FAIL was a harness artifact (`ignore_eos` ran past the answer into repeated post-EOS text). The chat-format control with EOS honoured: v10 PASS; C10 FAIL by rule on 3 "cross-slot defects", all the same thinking-token variant ('A' vs ' A', gap 0.44, same answer). C10 also has 8 real divergences at np4 with speculation OFF versus 1 for v10, so this is a C10 batched-numerics shift, not a speculation defect; 0 wrong answers, and it belongs with the batch-numerics determinism work.
- **No larger-block DFlash2 exists to download (DF2-BLOCK16 search).** The z-lab DFlash 2 collection has 4 repos, all `block_size=8` for Qwen3.8-27B (Muse-Glimmer is block 16 but a different target); the inference repo has no training code; the one third-party block-16 checkpoint is DFlash v1 style on a modified target, reporting 0.80-0.82 acceptance on Apple MLX only. Verdict: recipe-only through the DF2-FT-1 path. The pipeline is code-complete except the GPU run (research `8798d2612`): C14's libllama already exports `llama_{set,get}_embeddings_layer_inp`, so the feature dump builds out of tree; no per-position parameters exist, so all 81 block-8 tensors load unchanged; the CPU smoke passes 18/18. The real risk is behavioural: slots 0-7 attend non-causally to 8 extra MASK rows, handled by a {8,16} block curriculum. The ROCm venv and NeMo Automodel remain operator-gated.
- **MoE-Spec does not replicate on C12.** The confirm run measured -4.30% decode geomean against a +5% bar (INF-40 DROP), so registry integration does not proceed; it does not reproduce August's +10.7%.

#### Source References (2026-11-18, autokernel sweep)
- [speculative-decoding handoff](../handoffs/active/speculative-decoding.md) - DF2-12.1 C10 results, DF2-BLOCK16 prep
- [rocm-kernel-authoring](../handoffs/active/rocm-kernel-authoring.md) - RKA-VERIFY-TILE, RKA-A3B-N4-STEP, GPU D sweep rows
- [kernel-champion-and-promotion](../handoffs/active/kernel-champion-and-promotion.md) - DF2-BLOCK16 search verdict
- [autokernel progress 2026-11-17](../progress/2026-11/2026-11-17-autokernel.md) - MoE-Spec confirm drop
- [autokernel wrap-up 2026-11-18](../progress/2026-11/2026-11-18-autokernel.md) - A3B48 contamination, n4-step futility

### Compiled Update — 2026-11-18 (wrap-up sweep): A3B CPU depth inversion was contention, CH-17 MTP depth 4 on C13

**Confidence: verified** for the analysis; observation for throughput numbers.

- The A3B CPU 48t "D=2 beats D=4 by 2x at 4k" result is a bimodal measurement artifact (about 24 vs about 50 ms/token for the same cell across rounds). Best-round-per-prompt: D=2 leads D=4 by about 14% at 4k and about 10% at 32k; D3 is worst at 32k because of a verify-cost step at n 3->4. Isolated verify cost n=D+1 at 4k: 49.5 / 56.5 / 64.4 ms for D=2/3/4. Do not adopt depth-adaptive D on this evidence. [analysis](../research/deep-dives/a3b-cpu-d-depth-inversion-20261118.md)
- CH-17: native MTP depth 4 on C13 frontdoor Q8_0 gives a 1.52-1.53 median paired ratio over no speculation with identical token streams and 79.67% draft acceptance (1152/1446). [CH-17](../docs/reports/kernel-promotion/ch17-c13-20261118/NATIVE-FINDINGS.md)
- Measure with round-interleaved repeats and report best-round plus spread; a single round can invert a depth ranking.

#### Source References (2026-11-18)
- [A3B depth inversion](../research/deep-dives/a3b-cpu-d-depth-inversion-20261118.md)
- [CH-17 native findings](../docs/reports/kernel-promotion/ch17-c13-20261118/NATIVE-FINDINGS.md)
- [Measurement sufficiency guide](../docs/guides/agent-workflows/measurement-sufficiency.md) - stop rules

### Compiled Update — 2026-11-09 (AutoKernel wiki compile, ak-wrap d): DF2-13 token-33 divergence unclassified, EXL3 flush explained, tree-lattice arm withdrawn

- **DF2-13 token-33 warm/cold divergence, UNCLASSIFIED** (row `df2-13-classify-r3-20261109`, filed inconclusive): route proven `live_state_continuation` on C9 and v10 (warm cache_n 55, prompt_n 20); B_nocache equals B_cold, B_cold equals B_cold2 (floor 0), B_warm diverges at token 33. Reference margin 0.0234 (C9) / 0.0394 (v10) sits above the 0.01 near-tie bound and below the 0.1 degenerative bound, so the rule leaves it unclassified ([speculative-decoding handoff](../handoffs/active/speculative-decoding.md)).
- **EXL3 MFMA fp16-subnormal flush EXPLAINED** (row `df2-exl3-mfma-flush-diag-r1-20261108`, 44 blocks, MI210 gfx90a): 16896 of 16896 outputs within the derived bound B, 44/44 gemv bit-exact, all 20 kernel descriptors FLOAT_DENORM_16_64=3 ([speculative-decoding handoff](../handoffs/active/speculative-decoding.md)).
- **DF2-LAT-TREE withdrawn before measurement**: with the verify slope of 2.39 ms/row, net at B=8 is tau/((1+2.39/52.5)*1.07), so tau_ratio must be about 1.17 to reach the 1.05 bar against an estimated +2-8% cost; B=16 is worse. Code exists untested at runtime (branch `llama.cpp-experimental-c10-dftree-20261109` @ `84934b297`, replay tests 12/12 on synthetic data). The measured slope is from flat chain batches, not a true tree-masked verify (95% CI 2.26-2.51 at d512, 2 repeats; d32768 2.29 ms/row but CI -0.78..5.36, unresolved), so treat it as an OBSERVATION. Reopen if verify cost per row falls below 0.5 ms or the top-512 head (T2) favors it.
- **SL-2 M1 floor on C9** filed FUTILITY (`HostDegradedDuringCalibration`, 24/24 A/A pairs `gpu_clock_unstable`): no floor; a quiet-host re-run is needed ([speculative-decoding handoff](../handoffs/active/speculative-decoding.md)).

#### Source References (2026-11-09 AutoKernel wiki compile)
- [speculative-decoding handoff](../handoffs/active/speculative-decoding.md), [kernel-champion-and-promotion](../handoffs/active/kernel-champion-and-promotion.md)

### Compiled Update — 2026-11-09 (wrap-up wiki compile, inf22): five tree/refinement drafting papers, and a measured verify slope that closes the hybrid tree port

- **What was dived** (Stage-2 digest: [intake-2664#record](../research/deep-dives/intake-digests/2026-11-09-ids-2664-2668.md), intake-2665#record, intake-2666#record, intake-2667#record, intake-2668#record): TreeFlash, XPress, JetSpec, DDTree and JetSpec++. All five assume a dense or MoE attention target and a single-batch or single-accelerator setting; none tests DFlash2. Only JetSpec++ reports a hybrid (Gated DeltaNet) target, and it verifies a chain, not a tree.
- **DDTree (intake-2667#record)** needs no training: it is a best-first top-B prefix selection over one DFlash pass's per-position marginals ([dive](../research/deep-dives/c10-intake-20261109/ddtree.md)). The paper never runs a budget below 16; at B=16 the digitised gain is about +10.5% tau / +9.6% speedup against the +37.8% / +35.2% headline at B=256-512. At our block-8 cap (depth 7) the dive estimates +2 to +8% tau (estimate, unmeasured). Offline replay on a top-16 lattice is exact only for B <= 16 and needs the full-vocabulary log-normaliser dumped as one extra scalar per position.
- **TreeFlash (intake-2664#record)** ([dive](../research/deep-dives/c10-intake-20261109/treeflash.md)): the chain-to-tree change drives most of the gain over DFlash (+17.1% speedup at B=16 vs DFlash, of which the SwiGLU AR head adds only +3.9% over DDTree; +1.4% / +3.0% on MT-Bench T=1). The abstract's +12% / +9% holds only at B=64. Single-batch GH200, Qwen-family dense only, and the authors' own caption says multi-batch settings favour smaller budgets. DFlash2 already ships a predecessor-conditioned top-16 lattice, so the AR-head benefit is mostly already present in our drafter.
- **JetSpec (intake-2666#record)** ([dive](../research/deep-dives/c10-intake-20261109/jetspec.md)): the paper's "scaling ceiling" has no number; 16x budget buys about 1.4-1.5x tau and 96-98% of verified nodes are discarded. The v1 "branch-wise causal conditioning" claim was rewritten in v4/v5 to per-depth marginals (the arXiv abstract page is stale). Advantage over a tuned bidirectional head is +1.7% (Table 7), not +9.8%. Serving on one H100 at batch 1 gives 4.33x at B=128 versus 9.64x offline, and the best budget falls with load (128 -> 32 at batch 16). The dive estimates 0.83-1.09x against DFlash2 n7 at np1 (estimate).
- **XPress (intake-2665#record)** ([dive](../research/deep-dives/c10-intake-20261109/xpress.md)): a co-trained causal refiner head, about 75 us per Jacobi pass on H200. The +28% tau headline is against plain dFlash; against the Markov head, the closer analogue of DFlash2's selector, it is +5.0% (T=0). It needs retraining, offers no zero-training selector change, and the dive estimates 0.99-1.05x at our regime (central +3%, estimate).
- **JetSpec++ (intake-2668#record)** ([dive](../research/deep-dives/c10-intake-20261109/jetspecpp.md)): pipelined foresight drafting plus Jacobi self-refinement; the 7.45x headline joins two configurations (8B serving B=4 with a 2-GPU split). It is the first result on Qwen3.8-27B, and implies a hybrid verify slope of about 0.72-0.75 ms/token on GB200 (derived) against 0.05 ms for dense 8B. Training the 27B drafter plus adapter was 882 GB200 GPU-hours. On one MI210 with drafting on the critical path the dive estimates 0.66-0.78x vs DFlash2 n7 (estimate).
- **Measured on our hardware** (handoff [speculative-decoding.md](../handoffs/active/speculative-decoding.md), row `c10-verify-slope-20261109`): on the C9 store, 27B Q8_0, q8_0 KV, MI210, flat llama-bench batches of 8-16 rows, the verify cost is **2.39 ms/row** (95% CI 2.26-2.51) at d512 against the 0.5 ms pass value; at d32768 it is 2.29 ms/row but the CI (-0.78 to 5.36) is unresolved. Verdict `FUTILE_CLOSE_HYBRID_TREE_PORT`. Caveats: 2 repeats, flat chain batches rather than a tree-masked verify, and the dense gemma control was skipped by the futility stop.
- **Consequence**: `DF2-LAT-TREE` (offline tree-policy replay on the DFlash2 lattice) was withdrawn before measurement. At s = 2.39 ms/row, B=8 needs tau_ratio of about 1.17 to net +5%, against the estimated +2-8%. The experimental code (branch `llama.cpp-experimental-c10-dftree-20261109` @ `84934b297`, unpushed) is untested at runtime. Reopen only if verify cost per row falls below 0.5 ms or a top-512 trained head makes the tau side credible.
- **Open questions**: does a level-synchronous tree verify on hybrid state cost the same as a flat chain per row (unmeasured; the dives' port estimate is 5-10 agent-days)? Is the DFlash2 selector actually better than plain DFlash (no tau comparison is known to exist)? Does a block-12/16 drafter (DF2-BLOCK16) recover the depth that every one of these papers' headline gains depends on?

#### Source References (2026-11-09 wrap-up compile, inf22)
- `research/deep-dives/c10-intake-20261109/{ddtree,jetspec,jetspecpp,treeflash,xpress}.md`
- `research/deep-dives/intake-digests/2026-11-09-ids-2664-2668.md`
- `handoffs/active/speculative-decoding.md` (DF2-VERIFY-SLOPE, DF2-LAT-TREE rows)

### Compiled Update — 2026-11-08 (operator wiki sweep, main-inf22): np4 DFlash2 garbage traced to a non-sequential split under `--kv-unified`, and the draft-length sweep

- **np4 DFlash2 degeneration** (row `c8-np4-parity-20261108`, pre-registered verdict FAIL): Qwen3.8-27B q8_0 DFlash2 at np4 produced garbage on 16/40 requests on C7r and 19/40 on fold5, none at np4 without a draft, and it persisted with the C8-1 path off, so the cause is speculation-dependent. Root trigger: a non-sequential split under `--kv-unified`. Fix `1bda248e3` gives 0/40 garbage. This is DF2-12.1-shaped evidence and makes CH-37 the priority before promotion. Open: np1 repeats at temp 0 disagreed (10/40 on C7r, 24/40 on fold5), source unexplained (C8-NP1-REF-INSTABILITY), and `LLAMA_SPEC_EXACT=serial` asserts on np4 (C8-SPEC-SERIAL-ASSERT).
- **Draft length** (row `c8-decode-x-sweep-20261107-r3`): DFlash2 block_size 8 caps the draft at 7 tokens; at np1 throughput rises monotonically to X=7 (105 tok/s, acceptance 0.80), at np4 X=3 and X=7 tie. A block-12-16 drafter is the derived lever (DF2-BLOCK16). Separately, n_q=1 decode routed through the GQA-verify kernel is a LEVER (1.08x / 1.25x on q8_0 KV).

#### Source References (2026-11-08 main-inf22 operator wiki sweep)
- `progress/2026-11/2026-11-08-main-inf22.md`
- `handoffs/active/kernel-champion-and-promotion.md` (C8 package boxes; rows filed with their RESULT.json paths)
- `handoffs/active/long-context-program.md` (YARN-NATIVE-WINDOW-GATE)

### Compiled Update — 2026-11-04 (operator wiki sweep, main-inf22): SR-6/SR-7/SR-8 close UNKNOWN, CAFE-4 rewind is a one-failure lineage, and a missing `load_mtp=true` was the root of three native failures

**Confidence: verified** for filings; none of these rows yields a routing, width or rollback verdict.

- **SR-6 closed by futility.** Every SR-6 window (W1 rc1, W2, W3 rc0 with a `DrainError`) ended UNKNOWN, and SR-7 W1-W3 completed 0/90 per window. The sealed any-UNKNOWN rule closed SR-6 as terminated UNKNOWN with no reruns, registry or width claim.
- **SR-8 edit-lookup is UNKNOWN twice.** The sealed GPU packet was corrected from a filed science FAIL to inconclusive (rc1, one request completed, speculation statistics missing). The independent held-out row (five fresh-server blocks on t3/t4/t5/t3/t4, t2 excluded as exposed) stopped after 3 observations under its futility rule: block 2 lacked both native draft counters and the server-log acceptance line. Round counts are only derived when the inclusive printed-mean interval contains exactly one positive integer. The 1.5x paired-geomean threshold remains only a candidate signal.
- **CAFE-4 real-MTP rollback.** Native lifecycle qualification failed three times for three distinct defects (missing `load_mtp=true` hit the graph assertion; namespace mismatch; misspelled linker args), then the draft context was found to sit at position 13 while verify catch-up began at 11; the fix trims the draft suffix to `prompt.size()` as the v10 server does. The one-prompt native diagnostic then returned UNKNOWN (rc2): nonfault max error 1.78499 exceeded the predeclared tolerance 1.63499, and the launcher did not pin the transitive runtime manifest. A frozen-input V5/V6 successor (nine token arrays prepared outside grants, three independent cold references including a checkpoint-replay reference) is built but unexecuted.
- **CAFE-2.** Verify-cost r2 and frozen-input expert-union builds filed PASS (build-only), a state-digest build PASS, and the first scheduled verify-cost build stopped at the disk floor at 49/251 units. The expert-union proposal reads the actual `ffn_moe_topk-<layer>` selected-expert tensor through a separate census arm because a callback changes graph evaluation boundaries; it must not be fused with the timing arm. The 55-cell denominator and futility rules stay visible; a COMPLETE census is not a cost fit or floor.
- **G3 verify-trace.** R4 and R5 (four cells each, rc0) are UNKNOWN: no independent negative controls, and hundreds of per-dispatch correlations are unresolved. The scope classifier now keeps uncorrelated callbacks outside target intervals and rejects in-scope ambiguity; a per-PID KFD/sysfs sampler bound to PID birth and mapped HIP library replaces coarse device-wide VRAM sampling. An earlier coarse-sample rationale for rejecting R4 was corrected.

Sources: [df2 progress](../progress/2026-11/2026-11-04-handoff-df2.md) · [speculative-decoding-mtp progress](../progress/2026-11/2026-11-04-handoff-speculative-decoding-mtp.md) · [expert-union proof](../docs/reports/cafe2-expert-union-build-20261104/SOURCE-PROOF.md) · [draft-rewind predeclaration](../docs/reports/cafe4-rollback-preparation/draft-rewind-v4-20261104/PREDECLARED.md) · [SR-8 predeclaration](../docs/reports/sr8-heldout-exact-rounds-preparation-20261104/PREDECLARED.md) · [G3 scope repair](../docs/reports/g3-mi210-verify-instrumentation/scope-sampling-repair-20261104.md) · [speculative-decoding handoff](../handoffs/active/speculative-decoding.md)

### Compiled Update — 2026-11-01 (intake backfill, IDs ≤2060)

Verified research-intake findings (dive-verified entries not previously compiled into the wiki). Each bullet carries its anchored claim or `#record` citation; EPYC relevance is stated per entry.

- **1D ordered tokens for test-time search** (intake-440#01) Coarse-to-fine 1D tokenization gives AR image models better test-time scaling than 2D grids, enabling verifier-guided search. Worth investigating only as a search-over-tokens analogy; image-generation testbed.
- **Nemotron-Labs-Diffusion collection** (intake-578#record) Seven diffusion-LM variants with ar_generate and other decoding modes, BF16 only at intake. Superseded; dive correction notes a local nemotron-diffusion-14b-Q8_0.gguf is on this host, so the "no GGUF" statement is stale.
- **Qwen3.8-27B-DFlash2-Q2_K drafter** (intake-1256#record) Repo holds exactly three files and the GGUF is only the DFlash-2 drafter; requires llama.cpp built from PR #27342, and standalone llama-imatrix fails (dflash requires ctx_other). Dive overturned the zero-loss framing; relevant to our DFlash2 27B serving path.
- **llama.cpp PR #27342 DFlash2 support** (intake-1264#00) Open, unmerged PR adding grouped dynamic depthwise convolution and a candidate selector; backend-agnostic by grep over the changes. Maintainer asks why np > 1 support is needed; four downstream recommendations were overturned by the dive and a new hazard added. Matters for our 27B DFlash2 drafter on MI210.
- **CIRU Qwen3.8 EXL3 SGLang runner** (intake-1564#00) The runner registers EXL3 as an SGLang quant method and delegates to a pinned ExLlamaV3 extension (intake-1564#00); launch profile DFlash2 block 8, max eight requests, CUDA graphs. Recomputed raw medians match 405.6 single-request tok/s and 826.2 concurrency-8 aggregate tok/s; the c84 manifests do not bind the launcher environment, so optional-kernel attribution is narrowed. Reproducible reference for DFlash2 serving design.
- **r0b0tlab Qwen3.8-27B DFlash2 EXL3 4.00-bpw draft** (intake-1566#00) Five-layer block-diffusion draft, EXL3 1.5.0 mul1 at 4.00 bpw, block size 8, 2048-token window, target layers 5/19/33/47/61 (intake-1566#00). The card reports near-equal EXL3/BF16 acceptance and 162.9 prompt-inclusive tok/s on an RTX 3090 stack; narrowed to a descriptive n=40 mean with no equivalence test. Candidate draft for our 27B DFlash2 lane.
- **Qwen3.8-27B EXL3 + native DFlash2 RTX 3090 package** (intake-1567#01) Self-reported GSM8K (ctx 8192, 512 new tokens): DFlash2 n=40 mean acceptance length 5.657 and 162.9 tok/s, MTP n=20 4.120 and 116.3 (intake-1567#01; the 4.420 prose typo corrected). Long-context cq3: 150000-token prefill and 25.3 tok/s decode at acceptance 1.82 (intake-1567#02). Corrected: the m8 gain comes from the CUDA drafter plus GDN rewind, not the dense M32/M64 tiles, and the result is a full-package number, not a codec or kernel isolate.
- **SGLang #36010: NVFP4 KV speculative verify on SM120** (intake-1569#01) NVFP4 KV plus speculative verification reaches FlashInfer's dequant workspace with extend_prefix_lens_cpu unset; a host copy unblocks eager mode but not CUDA graph replay, and open fixes route verify through the decode backend (intake-1569#01). A separate FP8-KV reproduction served NEXTN with acceptance rate 0.00 and length 1.00 silently. NVIDIA SM120 only; the lesson is to check acceptance counters since boot and HTTP succeed.
- **fast-long-context: patched SGLang NVFP4-KV + DFlash2 at 262K** (intake-1570#00) Hash-checked four-file patch on SGLang 0.5.20 with a single-request RTX 5090 profile (intake-1570#00); published generation-only means are 302.68 tok/s at 8192 prompt tokens, 340.67 at 32768, 292.05 at 122000, 291.85 at 196608 and 239.20 at 260000. Narrowed to concurrency 1 and a small synthetic quality suite; NVIDIA-only reference for long-context DFlash2.
- **DFlash 2 pair scoring and acceptance evidence** (intake-1571#02) The drafter keeps 16 candidates per position and scores adjacent pairs in parallel, but the final path walk is sequential (intake-1571#00); a two-tap dynamic convolution wraps each sublayer (intake-1571#01). Qwen3.8-27B mean acceptance length is 4.80 for DFlash2 vs 4.28 native MTP and 3.62 DSpark across five datasets (intake-1571#02). No GDN rollback test is given, so recurrent-target state restoration is not established.
- **SGLang #39087: quantized DFlash2 drafts silently collapse** (intake-1572#00) A W4A16 DFlash2 draft loaded and served but accepted only 1.03 tokens (rate 0.004) across 422 batches versus 3.71 for BF16 (intake-1572#00), and a second reproduction showed 1.05 vs 5.25 median acceptance on code (intake-1572#01). Smoke checks all passed because the target masks rejected drafts. Reattributed to silently skipped pack-quantized fc tensors; gate quantized drafts on acceptance counters.
- **DGX Spark Qwen3.8 serving benchmarks** (intake-1574#01) One GB10 box, batch-1 decode: DSpark acceptance spans 2.80-5.42 on repo probes but falls to 1.25-1.52 on German prose while MTP stays 4.35-4.77 (intake-1574#01). Concurrency cells (135-148 aggregate tok/s at c8, 258 at c32) have no committed raw rows. A correction marks the earlier losslessness study suspect because GDN rollback never ran (0% CLEAN/66% BROKEN with rollback off vs 100% CLEAN on, n=60).
- **Qwen3.8-27B EXL3 on buun-llama.cpp (RTX 3090 + CPU EXL3 donor)** (intake-1575#01) Pinned engine and image; final-image results: GSM8K n=40 mean 149.19 tok/s with AL 5.917, mixed n=6 aggregate 107.95 tok/s, and 150000+200 prefill/decode at 525.30/27.84 tok/s (intake-1575#01). A 160-request same-process study shows prompt serialization and reasoning materially change acceptance (intake-1575#02). The engine pin holds a dense and grouped CPU EXL3 executor for K1-K8 and cb0/MCG/mul1, the strongest direct CPU donor for our llama.cpp stack.
- **SGLang PR 36038 NVFP4 spec verification** (intake-1709#00) SM120 repair routes TARGET_VERIFY and DRAFT_EXTEND_V2 through the decode backend with a 32-bit-aligned uint16 causal mask (intake-1709#01) so speculative verify can read packed NVFP4 KV. NVIDIA-only; design reference for verify-phase KV contracts.
- **SGLang packed-fc DFlash2 loader fix** (intake-1713#00) Pack-quantized DFlash2 checkpoints' fc.weight_packed tensors were silently skipped because fc was a plain nn.Linear; PR 39254 makes fc quantization-aware. Check that quantized drafters actually load every tensor.
- **SGLang fail-closed DFlash checkpoint repair** (intake-1714#00) Empty layer prefixes made quantization ignore rules (e.g. q_proj regexes) never apply and fused modules silently drop tensors; PR 40884 adds prefixes, packed_modules_mapping and fail-closed tensor accounting. Same silent-skip class of bug applies to any GGUF drafter conversion.
- **Official Qwen3.8-27B DFlash2 BF16 drafter** (intake-1715#00) Non-standalone five-layer BF16 draft: block 8, selector top-k 16 rank 256, group-16 conv kernel 2; 3,848,817,896-byte safetensors with 81 BF16 tensors and dense fc [5120,25600] (intake-1715#01). Direct reference for the 27B DFlash2 drafter port.
- **Qwen3.8-27B DGX Spark DFlash2 package** (intake-1716#01) Interleaved A/B runs (n=6, warmup discarded) report DFlash2 vs MTP at 54.56 vs 24.20 tok/s on code; GB10 NVFP4, headline narrowed by the dive. Methodology pattern; hardware not comparable to MI210.
- **Spark Arena DFlash2 recipes** (intake-1717#00) Self-contained, digest-pinned TP1/TP2 recipes for NVFP4 Qwen3.8-27B with a revision-pinned unquantized DFlash2 draft (k=8); fixed envelope includes 8192-token chunked prefill and decode graph cap 8. Recipe-pinning example.
- **SGLang packed lm_head sharing** (intake-1722#00) Pack-quantized target lm_heads lack a dense .weight, so NEXTN failed at startup while the target ran alone; PR 40883 routes packed heads through quant_method.apply and shares the module with drafts. Relevant if a quantized target head is paired with a drafter.
- **vLLM DFlash2 merged PR 52816** (intake-1723#01) Adds DFlash2DraftModel with grouped dynamic convolutions and a top-k selector; on one H200 GSM8K reports 224.6 tok/s at c1 and 2,759.4 at c32 (2.20x autoregressive). Reference numbers for the DFlash2 architecture; GPU differs from MI210.
- **RadixArk Qwen3.8-27B DSpark v2 drafter** (intake-1725#00) 1.86B-parameter five-layer BF16 draft (62 tensors, rank-256 Markov embeddings, confidence head); card reports acceptance length 3.428567 versus v1 2.721143 (+26.00%) over 64,675 requests on GB300 (intake-1725#01). Candidate drafter family to compare against DFlash2.
- **DGX Spark 71.4 tok/s package** (intake-1727#01) Self-reported 71.4 tok/s batch-1 greedy median net of TTFT for NVFP4 target plus quantized depth-16 DFlash2, GB10-specific with digest-pinned SGLang image; the dive reattributed part of the headline. Self-reported single-lane number.
- **Qwen3.8 SGLang SM121 evidence pack** (intake-1728#01) Matched-protocol (same node, image, target, harness) receipts give DFlash2 28.40 tok/s c1 median versus DSpark on a single GB10. Strong comparison methodology for drafter A/B.
- **SGLang quantized lm_head in DFlash2 selector** (intake-1733#00) Merged PR 35496 makes the selector project candidates via quant_method.apply for admitted quantized heads, keeping the older static-matmul sampler dense-only. Selector-with-quantized-head design reference.
- **vLLM PR 52883 unquantized LM head (superseded)** (intake-1734#00) Correctly identified a class-taxonomy bug (an unquantized ParallelLMHead under a quantized model can use UnquantizedLinearMethod), but is obsolete since merged 52816 delegates projection to LogitsProcessor.get_top_k_tokens; correction overturned any current-fix reading. Historical only.
- **vLLM PR 53122 draft quant mapping** (intake-1735#00) Fixes a real gap by calling configure_quant_config with the draft model class, but catches every exception and silently returns; branch grew into a format-aware load-time K/V materializer (intake-1735#01). Silent-fallback hazard for quantized drafters.
- **vLLM DFlash2 load fix (PR 53435)** (intake-1736#00) Merged two-line repair restoring DFlashQwen3Model.decoder_layer_cls after a merge regression; test checks topology on the meta device only, not end-to-end. Minor.
- **Graph-free FP8 DFlash2 drafter quantization** (intake-1737#00) Standard decoder projections become compressed-tensors FP8 while DFlash conv/selector tensors stay high precision; only receipt is the partial-FP8 c8 run: 24/24 requests, 10,607 tokens in 53.9 s, 196.9 aggregate tok/s (intake-1737#01). Narrowed: full-FP8 and production claims unsupported.
- **Calibrated NVFP4 DFlash2 draft** (intake-1741#01) Five-layer ModelOpt NVFP4 group-16 drafter with exclusions for fc and conv projections; Hub reports 1,550,153,248 bytes with 799,539,200 U8 plus 325,326,080 BF16 elements. Mixed-format drafter inventory reference.
- **Qwen3.8 DFlash2 concurrency corruption** (intake-1746#00) Opening report is anecdotal and unpinned; a DGX Spark commenter pins revisions and reports DFlash8 0/100 wrong serial vs 7/100 at c8 and 111/304 in an expanded run. Concurrency, not serial, exposes the defect.
- **vLLM issue 53116 draft quant mapping** (intake-1749#00) In vLLM 0.27.1 get_draft_quant_config builds a separate draft config but does not pass it through, and after the mapping fix DFlash context-KV fusion slices qkv_proj.weight directly regardless of quantized storage (intake-1749#01). Two stacked loader defects.
- **vLLM LiLiCorr drafter (PR 57934)** (intake-1750#00) Merged LiLiCorrDraftModel on the MRV2 DFlash path with plain and grouped-convolution checkpoints and local-to-global quantization exclusion aliases (intake-1750#01). Another drafter family beyond DFlash2.
- **TechPrototyper DFlash2 FP8 drafter** (intake-1751#00) Pinned artifact is a 2,250,767,144-byte safetensors with 1,599,078,400 FP8-E4M3 plus 325,326,080 BF16 elements, compressed-tensors FP8 per-channel static weights. Card's about 2.1 GB is consistent in GiB.
- **GLM-5.3-Flash DFlash2 draft artifact** (intake-1755#01) Standalone all-BF16 draft: 81 tensors, 1,171,080,448 BF16 elements, five layers, block 8, selector rank 256/top-k 16, two-tap grouped convolutions. Reference for a GLM drafter port.
- **SGLang PR 35541 failed DSpark parity repair** (intake-1761#00) Identified beta-precision and attention-routing differences but its own routing-only control still diverges with all drafts rejected and the combined patch fails the packed-decode oracle at token 6; superseded.
- **SGLang issue 38009 thinking-path DFlash2 divergence** (intake-1765#00) A/B on four RTX 3090s shows target-only repeat equality, DFlash divergence at output token 30 in thinking mode and equality without thinking; not localized to GDN state, verifier or thinking semantics.
- **DFlash issue 159 MLX greedy divergence** (intake-1766#00) Under pinned MLX revisions target and DFlash first differ at output index 29 at temperature zero; the source separates verifier-argmax-per-step from whole-sequence equality with pure autoregression. Define which parity contract we test.
- **SGLang PR 36708 GLM mHC contraction adapter** (intake-1769#00) Merged adapter contracts GLM's hc_mult-times-hidden captured state to hidden_size for the DFlash draft and maps target layer k to capture point k+1 while leaving EAGLE untouched. Needed for any GLM-5.x drafter port.
- **vLLM issue 55800 sliding-window drafter allocation** (intake-1771#00) Capping admission alone turns a wait-queue wedge into an execution allocation crash; proposed invariant caps both at ceil(window/block_size)+2, with smoke completion through 256,388 prompt tokens (intake-1771#01). Memory-accounting lesson for windowed drafters.
- **LiLiCorr candidate-lattice correction** (intake-1773#00) Reranks a DFlash candidate lattice with a small learned head; abstract reports 7-19% acceptance gain at ~3% extra cost, but the matched study uses Qwen3 4B/8B on one H100 where speedups compress from 2.1-3.8x at c1 to 1.3-1.8x at c32. Worth testing on our drafter stack.
- **SGLang PR 37462 graph-folded LiLiCorr** (intake-1774#01) Open PR runs the correction head inside the draft CUDA graph; the author reports moving it outside costs 8.4%, and tensor-parallel above one declines graph folding. No checkpoint shipped.
- **Canada Quant DFlash2-G drafter** (intake-1778#01) Eight-layer, nine-tap, block-8 DFlash2 trained against the W4A16 target; on a B300 holdout of 500 prompts it slightly improves K7 acceptance over the Inco reference but lowers output throughput. Higher acceptance does not guarantee higher throughput.
- **Qwen3.8-27B DSpark NVFP4 drafter** (intake-1780#01) Mixed NVFP4 for MLP/attn-out with BF16 Q/K/V, fc, norms and heads; on an RTX 5090 at c1 reports 155.75 tok/s versus 81.58 without speculation (240 held-out prompts, FP8 KV). Whole-stack NVIDIA result.
- **HyperQwen 3090 lookup stack** (intake-1827#00) One RTX 3090 at 250 W serves Qwen3.8-27B at 127 tok/s single-stream and 381 tok/s when the answer quotes its prompt (25k context, greedy); lookup raises DFlash2 from 4.72 to 7.83 tok/step (intake-1827#01). Context-copy workloads only.
- **dflash2-ngram-vllm patches (superseded)** (intake-1828#01) Self-reported TP=2 on 2x RTX 3090, verify k=5, greedy: prose 149.1 tok/s (31.8% acceptance) up to code 205.2 (x1.38) and verbatim 231.2; correction overturned the claimed independence (byte-identical LABD patch). Superseded by 1827.
- **r/LocalLLaMA Dflash2 134 tps post** (intake-1829#01) LABD v1 Triton kernel scans the request's own history for the last 6-12 generated tokens: +29% tokens/step and 105 to 131 tps on reproduce-every-command work, +5% on ordinary chat. Source of the essay's LABD numbers; superseded.
- **DFLASH_TOKENS=15 post** (intake-1830#01) 16-token verification reaches 260 to 382 tps reproducing a 25k-token document (+53% where the model reproduces context), about 2:1 behind plain MTP elsewhere with twice the TTFT. Superseded by 1827.
- **X post restating 381 tok/s** (intake-1831#00) Restates HyperQwen/iamMess figures (82, 114, 138, then ~382 tok/s) from other intake entries; labelled a restatement with numbers traced to 1829/1830. No new evidence.
- **Context-Lookup Verification essay** (intake-1832#00) Headline ~381 tok/s is a context-reproduction result while ordinary chat is ~133 tok/s; overturned as a source of record because it attributes numbers to an "independent" DFlash2+lookup that is not independent. Use the underlying repo entries instead.
- **llama.cpp DFlash2 fork (lukaLLM)** (intake-1833#01) On build b10498 (PR 27342 first commit) with Q4_K_M target and drafter, adding ngram-mod/ngram-map-k4v to draft-dflash lifts code-editing turns 1-9 from 181.89 to 245.84 tok/s (+35%). Directly on the llama.cpp path; numbers are the repo's own, not the vLLM port's.
- **AgSpec retrieval-based SD for agents** (intake-1834#00) Reaches 2.27-4.37x autoregressive throughput at batch 1; the session corpus (cross-call reuse) raises accepted length 1.6-2.1x over a per-call corpus (intake-1834#01). Self-reported; the hoped-for model-drafter variant was not found.
- **SuffixDecoding** (intake-1835#00) On SWE-Bench accepts 7.8 tokens per step vs 3.2 for PLD (Llama-3.1-8B, H100, bs1), 2.5x on SWE-Bench and 5.3x on AgenticSQL; EAGLE-3 hybrid is a whole-draft switch on a score threshold. Temperature above 0 not found in source.
- **Hybrid Verified Decoding** (intake-1836#00) Small MLP predicts cache-draft accepted length; cache draft used when prediction >= 6, else EAGLE-3; 2.73x average speedup on agentic work (intake-1836#01) narrowed as inflated by a weak EAGLE-3 baseline. Whole-draft gate pattern.
- **AsymSpec context-asymmetric SD** (intake-1837#01) Drafter reads full context while verifier reads a compressed view, ~90% of full-context accuracy at 1.3-1.7x throughput, but does not preserve the target distribution (greedy-calibrated). Verdict not applicable for lossless serving.
- **Retrieval-enhanced SD (When, What, How)** (intake-1838#00) Retrieval triggered only when target minimum entropy over the key suffix <= 1.5; candidate positions scored by EMA of past acceptance, top 3 form a draft tree. Entropy-gated lookup is a cheap trigger design for llama.cpp ngram drafting.
- **vLLM PR 25784 SuffixDecoding integration** (intake-1840#record) Merged suffix-tree speculator (prompt plus prior responses, FIFO eviction) beating the ngram speculator on Spec-Bench and Blazedit on H200; a comment reports ~1.5 ms speculate plus 0.4 ms update CPU overhead per step at concurrency 64. Temperature above 0 not claimed.
- **r/LocalLLaMA DFlash2 benchmark post** (intake-1842#00) 2.26x (67.97 to 153.91 tok/s) for DFlash2 on 100 LiveCodeBench prompts at temperature 0 on a Blackwell card; the 4.68x ngram-map-k4v figure is one copy-heavy session (n=1, narrowed). Self-reported, superseded.
- **llama.cpp PR 22546 chains of speculators** (intake-1843#01) Best-draft-wins scoring (p_acc x length) closed as superseded by merged PR 22838, which shipped --spec-type chaining as first-non-empty-in-order (ngram before draft). Tells us the chaining semantics actually present in llama.cpp.
- **Speculative Decoding: Performance or Illusion?** (intake-1845#01) At temperature 0 on H100 (vLLM 0.10.1.1), EAGLE speedup falls from 1.73x to 1.21x as batch grows 1 to 128; verification is 42-95% of time. "Production" framing narrowed: no sampled acceptance data.
- **WhiFlash token-level router** (intake-1846#01) Per-round router picks EAGLE-3 or DFlash; WhiFlash-Neural mean acceptance length 6.26 on Qwen3-8B (+22.3% vs EAGLE-3, +18.5% vs DFlash). Correction: it routes between two model drafters, not model versus retrieval. Routing idea transferable to drafter selection.
- **AngelSpec production replay** (intake-1848#01) Replaying Hunyuan production traffic on Hy3-295B-A21B (TP=8, 8x H20) gives mean acceptance length 2.50 (DFly) / 2.46 (D-cut), roughly 48% below the ~4.79 benchmark figure at temperature 1. Benchmark acceptance overstates production.
- **TensorFold row-invariant GEMV and exact spec-dec** (intake-1924#01) Swapping the attention-partials grid to (rows, key heads, chunks) cuts the partials kernel from 7.62 to 4.67 ms at 16 rows (32k keys, L2 flushed, GB10, author-measured), bit-identical output (intake-1924#00). Verifying 17-32 rows in one weight pass costs 17.8 ms vs 22.3 ms for two 16-row tiles on an RTX 5090 (intake-1924#05). Correction: tensor-core attention is row-invariant but changes outputs (~0.16% RMS), not bit-equal (intake-1924#03). EPYC: verify-window weight-pass sharing is the same lever for MI210 verification kernels.
- **EVICT adaptive MoE verification** (intake-1926#00) Chooses verification prefix k* = argmax E[A]/C(k) using draft probability as acceptance proxy. On Qwen3-30B-A3B and two other MoEs (SGLang, single request): 1.21x over EAGLE-3 on average, up to 2.35x over autoregressive, 74.7% fewer verified tokens (intake-1926#02). Needs CUDA-graph fusion, else eager mode underperforms EAGLE-3 (intake-1926#01). Correction: utility ratio follows Saxena et al. (intake-1926#00 reattributed).
- **Cascade utility-driven spec-dec for MoE** (intake-1932#00) Speculation utility U = ETR_spec / (t_spec/t_base), measured online (t=4 trial iterations, S=16) with no offline profiling (intake-1932#01); K=0 is not absorbing because the test phase restarts with back-off (intake-1932#02). Evaluated single-batch on RTX 6000 Ada only, no CPU or MI210 (intake-1932#record).
- **MoE-Spec expert budgeting** (intake-1933#00) Lossy training-free cap of B experts per layer over the whole draft tree; a 127-token tree activates 54 of 64 experts per layer on OLMoE (A100) (intake-1933#01). Reports 10-30% over EAGLE-3 with tree 63, budget tuned per benchmark; chain drafts, 256-expert models, CPU experts and batching untested (intake-1933#03).
- **Strata draft-window controller** (intake-1934#00) Layer A controller (per-position EMA, k=0 gate with early return, so no recovery) is the ancestor of the cafe-llama window; Layer B measures round time per window online (EMA alpha 0.1) and probes each unmeasured window kProbes=3 times (intake-1934#01). Cost-model defaults come from the author's RTX 5070 measurements, whose result files are not in the repo (intake-1934#02).
- **Strata PR #1010 multi-lane MTP** (intake-1936#01) Closed unmerged (auto-closed by a maintainer force-push); only author-reported number is 2 lanes x 256K code 71.6 -> 84.3 tok/s (+17.7% vs 1-draft batch path). Correction: MTP-only, does not combine lookup and MTP drafts (intake-1936#record). Verdict not applicable to EPYC.
- **Q38FN NVFP4 Spark lanes (1/2/4 node)** (intake-1949#01) Eager floor without MTP or graphs is 15.4 tok/s; single-Spark default reaches 43.9 median (intake-1949#00). Scaling 1->2->4 nodes is weak (32.5 -> 35.8 -> 40.5 tok/s single stream) (intake-1949#03); 4096-token prefill chunk raised TP2 28.4 -> 45.1 median, but chunk plus torch.compile collapsed decode to 8-15 tok/s (intake-1949#04).
- **Q38FN dual-Spark TP2+EP+MTP3** (intake-1950#00) MTP off 24.5 vs MTP3 52.1 tok/s (2.13x), acceptance 72.8% (89/74.5/60% by position). Part of the jump is config: bandwidth model reads ~9.2 GiB per GPU per step (intake-1950#01); roofline of 36 ms/step at 273 GB/s is analytical, not a benchmark (intake-1950#02). Reduced draft vocab saves lm_head bytes (1.18 GiB full) (intake-1950#03); 65,536-id vocab dropped acceptance 56.5% -> 47.8% (intake-1950#05).
- **Q38FN NVFP4 41.7 tok/s Spark recipe** (intake-1952#00) Single Spark TP1, stock vLLM nightly plus 9 overlay files, MTP=3: 41.7 tok/s median over 40 prompts (27.4 on prose). Without MTP it decodes 16.6-17.0 tok/s, ~154-158 GiB/s or ~60% of the 273 GB/s spec (intake-1952#01); 2.93 tokens/step, with acceptance 93/78/67% on code vs 65/39/22% on prose (intake-1952#02). The PLE table stays on NVMe, 2,560 B per token (intake-1952#03).
- **FR-Spec frequency-ranked drafting** (intake-1955#00) Restricts the draft LM head to a frequency-ranked vocabulary subset while verification uses the full vocab; LM head is 49% of draft-step time in EAGLE-2 on Llama-3-8B (intake-1955#01). 32k subset gives +1.12x over EAGLE-2 (intake-1955#02) and keeps 93.3% of accept length (3.63 of 3.89) (intake-1955#03). Lossless by construction (intake-1955#04); rare tokens cannot be drafted (intake-1955#05). EPYC: cheap lever for large-vocab drafters.
- **Q38FN one Spark reduced-vocab MTP** (intake-1956#00) TP=1, MTP3: 48.7 tok/s at x1 (61.5 ms/step, 3.00 tok/step), 162.9 aggregate at x8. A 65,536-id draft vocab gives +25.5% at x1 (46.3 vs 36.9) by saving 2.61 GiB/step of lm_head reads (intake-1956#01). Depth sweep: K=3 best everywhere, K=0 loses 32-46% (intake-1956#record); counting streams are MTP's best case, ~35% above prose (intake-1956#05).
- **Q38FN two Sparks 51.9 to 72.0** (intake-1958#01) +38.7% median of 3 runs (51.7/51.9/56.6 then 71.2/72.0/77.9), ~9% run-to-run; five bundled changes over 16 days are not individually attributed (intake-1958#02). Per-kernel effective bandwidth GDN QKVZ 219 GB/s (80%), lm_head 237 GB/s (87%) of 273 (intake-1958#03). Costs: KV pool -69% (intake-1958#04).
- **Qwen3.8-27B MTP on RTX 3090** (intake-2004#00) Preregistered llama.cpp run (UD-Q4_K_XL, greedy): MTP n-max 2 reaches 66.39 tok/s, +59.8% [+57.0,+62.8]. DFlash2 n-max 7 is negative on prose (-11.1%), chat (-4.3%), Chinese (-28.7%) but +91.8% on code (intake-2004#01). Not bit-exact: 92-100% of prompt-passes diverge from non-speculative greedy at a 1600-token cap (intake-2004#02). A 0.8B external drafter lost 29.8% (intake-2004#03).
- **llama.cpp spec-dec greedy divergence #25618** (intake-2021#record) Issue open at 2026-10-18 with 31 comments; speculative greedy output differs from vanilla on quantized targets. Root cause is batch-invariance violation, not quantization or drafter (intake-2021#record); raw logits flip argmax on a 24.3196 vs 24.2953 margin (intake-2021#02). Correction: the six-defect analysis is Vulkan-only (intake-2021#01). CUDA/HIP mechanism: mmvq.cu calc_nwarps groups by verification width (intake-2021#05), shared with our gfx90a build.
- **CUDA quantized FA batch-invariance fix** (intake-2038#00) Single commit on a personal fork touching fattn-common.cuh, fattn-vec.cuh and fattn.cu. On NVIDIA Ada+ with quantized K/V, VEC kernel is chosen for Q->ne[1] <= 4 instead of <= 2 (intake-2038#01), always cols_per_block=1 (intake-2038#02), and parallel_blocks is not clamped (intake-2038#03). Gated to NVIDIA Ada+, no stated performance cost (intake-2038#04); same invariance principle applies to HIP.

### Compiled Update — 2026-10-27 19:06Z: split GitNexus C5 qualification passed its scoped sentinels

**Confidence: verified for the recorded scope only.** Stage 1 completed; stage 2 R2 completed the resolve and C72 sentinel phases at rc 0. The accepted result is `SCOPED_C72_SENTINELS_PASS_REVIEW_ONLY`, with `fold_authority=false` and sentinel SHA `27bce819e23e54db57c5d3aaf1db35f27ca7f5a43760aedd3735cdc5b6eef7a7`. It qualifies six sampler source sites and five caller functions, both init overloads, and the reported LOW/MEDIUM impacts within that audit. The R1 comma-range guard refusal remains a failed attempt. This does not establish full C5 graph coverage, INF-50 completion, source application, fold authority or production behavior.

Sources: [speculative-decoding/MTP handoff](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh), [16:26Z full-wrap record](../progress/2026-10/2026-10-27-codex-ni-full-wrap-1625.md), [split preparation and result record](../progress/2026-10/2026-10-27-gnx-split-prep.md), [accepted-scope record](../progress/2026-10/2026-10-27-full-wrap-1850.md).

### Compiled Update — 2026-10-24 (wrap-up sweep 21, 3c4ca599 delta): SPEC-RNG.1.2 reads DO-NOT-CARRY, and the DS41 draft-timing pricing step stays gated

**Confidence: verified** (predeclared rule `0af228a0…`; ticked).

- **SPEC-RNG.1.2: DO-NOT-CARRY.** Seeded sampling is distribution-invariant under speculation (the primary invariance test passed at the V1 floor), but there is no reproducibility gain: probe net_gain 0 of 48 paired seeds against the >= 6 CARRY bar. The drive was cut at N = 300 per cell by the window deadline; that cut bounds only the primary power statement at N = 600. DO-NOT-CARRY rests on the N-independent probe, so a full N = 600 re-run could only give DO-NOT-CARRY or POSKEY-BIASED, never CARRY; none is owed. Reopen only if a consumer needs seeded cross-batch reproducibility.
- **DS41 draft-timing pricing is not a log task.** No log carries `draft timing draft-dspark` or `t_draft_us`, so no DS41 run on the timing patch has happened; pricing needs DS41-T7.1a (one profiled decode run), which sits behind the operator's 2026-10-22 hold on DS41 tests other than the noise floor.

Sources: [speculative-decoding-mtp-refresh](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh), [deepseek-v41-flash-evaluation](../handoffs/active/deepseek-v41-flash-evaluation.md), [workspace-f8 progress](../progress/2026-10/2026-10-24-workspace-f8.md).
### Compiled Update — 2026-10-24 (wrap-up sweep 21, workspace-f8 delta): position-keyed spec RNG is not carried

- **SPEC-RNG.1.2 verdict `DO-NOT-CARRY`: distribution-invariant, but no reproducibility gain.** Primary invariance passed at the V1 floor (all 18 cells ok, depth 3/7 drafted on 100% of requests with 82-85% of drafted tokens rejected, controls pass, acceptance unchanged), but the 48-pair probe gave `net_gain` 0 of 48 against a CARRY bar of >= 6. Position keying is therefore not folded into a champion; reopen only if a consumer needs seeded cross-batch reproducibility.
- **The N=300 cut does not weaken the verdict.** The drive stopped at the window deadline (rule allows N <= 600); that bounds only the primary invariance power statement. DO-NOT-CARRY rests on the N-independent probe, so a full N=600 re-run can only repeat it. Grade INDICATIVE for correctness; no speed claim.

Sources: [Speculative decoding and MTP refresh](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh)

### Compiled Update — 2026-10-23 (wrap-up sweep 19, workspace-f8): json_schema survives MTP mid-draft rejections and costs about 2 pp of acceptance

**Confidence: verified** for R1 and R2 (128/128 cells under a predeclared rule, sha256 `523d6ab3…`). The speedup figure is **indicative only**: one CPU quarter on a host that was not quiet.

- **Grammar state after a mid-draft rejection is correct on draft-mtp (R1).** Setup: Qwen3.6-35B-A3B-MTP-Q8_0 on one CPU quarter, an experimental build carrying grammar counters and `draft_n_steps` in the server response (`experimental/spec-gram-bench-20261023` @ `ecd0d822c`).
  - 0 schema-invalid constrained draft-mtp outputs.
  - T=0 token identity mtp vs plain: 14/16 on schema (the predeclared drop allowance is 2) and 15/16 on free.
  - The rejection path was exercised: 12 partial-reject requests at T=0 schema, against a validity floor of 8.
- **json_schema barely moves MTP draft acceptance (R2).** The difference is -1.95 pp (95% CI -7.86 to +3.52), against a 10 pp threshold. Acceptance with schema is 0.857 / 0.853 at T=0 / T=0.8, against 0.876 / 0.864 free; tokens per verify step are about 4.4 either way.
  - So the MTP-lane half of SPEC-GRAM.7 (draft-side grammar masking) closes: nothing measurable to buy there. The MI210 HIP mask-overlap half and the DSpark lane are untouched by this result.
  - The draft-dspark arm is BLOCKED by the operator's DS41-1017 ruling.
- **Grammar resample rate** is about 1.2% on plain and about 3% on draft-mtp. Indicative T=0 throughput is 35.6 vs 24.7 tok/s (1.44x schema, 1.46x free); this is not a speed claim.

#### Source References (2026-10-23 wrap-up sweep 19, workspace-f8)

- [speculative-decoding-mtp-refresh](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh) (SPEC-GRAM.1 part 2, SPEC-GRAM.7)
- [hardware-optimization wiki, sweep 19](hardware-optimization.md) (instrumentation branches behind default-OFF options)
- [workspace-f8 progress, 2026-10-23 afternoon](../progress/2026-10/2026-10-23-workspace-f8.md)

---

### Compiled Update — 2026-10-23 (wrap-up sweep 17, workspace-f8): DFlash2 verify calls rarely fragment, and the turn-1 grammar sweep 15 described never ran on recent code

**Confidence: verified** for the census counts (VERDICT / census.json) and the orchestrator defect (fix commit plus regression test). **Observation** for what the census means for production: it used a synthetic M-4 np4 trace.

- **DF2-LB1 ubatch census: FRAGMENTS_RARELY.** The trace was replayed on the production :8083 shape (np 4, -b/-ub 512, kv-unified, q8_0 KV, DFlash2 n-max 7), 12 streams of 384 tokens.
  - Of 3,783 decode calls, 953 were target calls. Of the 721 qualifying verify calls, **25 fragment (3.47%)**: below the 10% FRAGMENTS line and above 0.
  - The 25 cost 43 extra ubatches, i.e. extra full weight sweeps. The ubatch-count histogram is {1: 696, 2: 14, 3: 4, 4: 7}, and the typical split is 8-token ubatches plus a short remainder.
  - The backend-sampling A/B half stays open ([dflash2-block-drafter-experimental-build](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build)).
- **Correction to sweep 15's "the frontdoor runs an eager turn-1 grammar".** That is the intended path. On orchestrator code from `517e24d4` to `a498ffba`, no turn-1 grammar applied at all: a function-local `import os` made the `os.environ.get` raise, and a blanket `except` swallowed it (UFH14-LB3.2).
  - The live API ran neither build, so production is unaffected.
  - The 4-arm run (`off`, `legacy`, `call`, `lazy-legacy`) on fixed code is armed for 2026-10-23 and answers GRAM-LAZY-1 step (2) and UFH14-LB3.1b together ([speculative-decoding-mtp-refresh](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh), [agentic-serving-harness-fixes](../handoffs/active/harness-program.md#track-agentic-serving-harness-fixes)).

#### Source References (2026-10-23 wrap-up sweep 17)

- [dflash2-block-drafter-experimental-build](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build) (DF2-LB1 census)
- [speculative-decoding-mtp-refresh](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh) (GRAM-LAZY-1 caveat)
- [agentic-serving-harness-fixes](../handoffs/active/harness-program.md#track-agentic-serving-harness-fixes) (UFH14-LB3.2, UFH14-LB3.1b)
- [workspace-f8 progress, 2026-10-23 morning](../progress/2026-10/2026-10-23-workspace-f8.md)


### Compiled Update — 2026-10-22 (wrap-up sweep 10): the dense MTP head above 64k is now the first open check, and the SLQ 27B variant cannot carry DFlash2

**Confidence: verified** for the recorded decisions and the served-lineup figure; **inferred** for MTP behaviour above 64k, which has not been measured.

- **MTP acceptance above 64k on the architect moved to the top of its queue (CPU-FA-VKQ-3).** The dense F16 MTP head is the one consumer whose visible window is not bounded by the indexer; production v10 has no fix and the architect declares 262144 context. The probe replays a > 64k architect conversation on a scratch port, `GGML_FA_VKQ_F16=1` vs default, comparing acceptance and first-divergence token; it is done when the delta is recorded or `acc_peak` stays far below FP16 range. Not run.
- **The SLQ-quantized Qwen3.8-27B was declined partly because DFlash2 cannot pair with it as shipped.** The other reasons: vLLM/CUDA-only, no smaller than our Q8_0, and a quality edge only against FP8, which we do not run. The served artifact stays Qwen3.8-27B-Q8_0 + DFlash2-Q8_0 at about 79 tok/s (workspace-58 record of the operator's intake decision).
- **Two spec-related jobs are armed, nothing run.** A specgram2 window and a DFlash2 ubatch census filler each have a predeclaration; neither has produced a number.

#### Source References (2026-10-22 wrap-up sweep 10)

- [handoffs/active/kv-cache-program.md](../handoffs/active/kv-cache-program.md#track-kv-unified-stack-rollout) — CPU-FA-VKQ-3 priority change
- [progress/2026-10/2026-10-22-workspace-58.md](../progress/2026-10/2026-10-22-workspace-58.md) — SLQ intake decision and the served 27B + DFlash2 figure
- [handoffs/active/speculative-decoding.md](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh) — specgram2 window armed
- [handoffs/active/speculative-decoding.md](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build) — DF2-LB1 ubatch census armed

### Compiled Update — 2026-10-22 (wrap-up sweep 7): spec RNG identity fails on CPU batch-shape drift, grammar cost opens XGrammar, DSpark runs deferred
**Confidence: verified** for SPEC-RNG.1 and SPEC-GRAM.1(1) (recorded runs, named output dirs; n = 8 prompts for RNG, so small-n); **inferred** for DF2-LB1 and SPEC-GRAM.2 (filed, unrun).

- **np1==np4 and depth0==depth3 greedy identity FAILED** (7/8 and 6/8 differ) on `experimental/spec-rng-argv-20261022` (e3bf8dac8) even with the argv/request RNG switch landed. Diagnosis: CPU batch-shape logit drift, not the RNG: the stateful control drifts identically (6/8), the two switches agree 0/8, same-shape repeats agree 0/8.
- `draft-mtp` never fills `spec_dists`, so its exact-match verify does one draw per emitted token and poskey alignment is neutral there; poskey changes behaviour only on the DFlash2 rejection path. Acceptance was amended: np4 serial == np1 (8/8) and every divergence low-margin. SPEC-RNG.1.2 asks whether poskey is worth carrying into a champion fold (measure DFlash2 distribution-level depth-invariance).
- **Grammar cost (SPEC-GRAM.1(1), done):** peaked per-step grammar cost is frontdoor schema-eager 1.77 ms = 7.07% of an assumed 25 ms step (B5 1.53 ms / 6.1%); toolcall-eager 0.99%, lazy 0.27%, DS41 0.44%, gemma4-31B 1.9%. The cost is all tail: median 0.248 ms vs 0.178 ms baseline, but 4.5% of steps fall back to a full-vocab apply over 248k tokens (mean 27.5 ms, p95 71.5). Verdict OPENS_DI110 (>=5% arm), flipping to <5% if the step exceeds 35.3 ms; XGRAMMAR-A2 (token-mask cache) is now a task. The grammar x draft-mtp/dspark smoke is unrun.
- DSpark/1017 drafter work (W6.1 card-sampling alpha, W6.2 drafter pairs, CONF.1 confidence-head reliability) was deferred with runs cancelled on 2026-10-22; no alpha figure from them exists.
- New filed probe DF2-LB1: census ubatches per target decode at np 4, draft n-max 7 (hybrid split_equal may turn ragged slots into extra weight sweeps) and A/B the target backend-sampling flag.

#### Source References (2026-10-22 sweep 7)
- [handoffs/active/speculative-decoding.md](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh)
- [handoffs/active/speculative-decoding.md](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build)
- [handoffs/active/deepseek-v41-flash-evaluation.md](../handoffs/active/deepseek-v41-flash-evaluation.md)

### Compiled Update — 2026-10-20 (wrap-up sweep 2): DeepInfer intake turns speculative decoding on DeepSeek-V4.1 into four bounded probes, none yet run

**Confidence: inferred.** Every item below is a filed, unchecked task from the 2026-10-20 DeepInfer research intake (operator-approved). No measurement from this intake exists yet; vendor figures stay vendor-reported and are not restated here.

#### Key findings

- **The drafter's own confidence is the open question, not a feature to adopt.** DeepSeek's DeepInfer framework truncates a DSpark draft by cumulative confidence. Our two probes ask whether that signal predicts acceptance at all on our traffic: `DS41-CONF.1` (DSpark confidence head, at least 500 verify rounds) and `SPEC-CONF.1` (the DFlash2 selector's top-1 probability, np4 prompt sets). Both use one predeclared rule: the cumulative-confidence AUC must beat position-index alone by at least 0.05, otherwise the decline is recorded. Only if that passes, and only if the np4 verify step time is not flat (max/min at least 1.25), does a cross-request verify-budget arm get timed against `n-max` 4 and 7. Source: intake-2116#record.
- **Adaptive width is gated by a distribution test, not by throughput.** `SPEC-PIT.1` exposes the summed smaller-token probability per token and runs a PIT/KS test over at least 128 trajectories of 1024 tokens at temperatures 1.0 and 4.0 for plain versus MTP, DFlash2 and DSpark arms; an arm fails at KS p at most 1e-5. Exactness gates stay at fixed width until this passes. `SPEC-RNG.1` (experimental branch only) replaces stateful mt19937 draws with a counter RNG keyed by seed, absolute position and role, accepted when seeded output is identical across np 1 vs 4 and speculative depth 0 vs 3.
- **Grammar x verify is unpriced.** `SPEC-GRAM.1` times grammar application and the full sampler step (eager vs lazy tool-call GBNF, JSON schema) at 1 and 5 tokens per step, then runs one schema class through plain, MTP and DSpark to see acceptance and grammar state after a mid-draft rejection. Rule: under 2% of the step closes the engine question; 5% or more at the frontdoor opens a token-mask-cache trigger (XGrammar-style, intake-2132#record, intake-2137#record).
- **Verify exactness on DS41 gets two tasks.** `DS41-T4.1` forces one fixed token sequence through batched-with-DSpark and single-plain serving and diffs token, logprob and top-5 at zero tolerance (observation grade until a unit and noise floor are named); `DS41-T5.1` ranks which op classes (MoE gemv/gemm, attention, compressor, indexer) change bits with verify-batch rows n = 1, 2, 4, 6. This extends the same 1-row vs multi-row numeric split already documented for DFlash2 below.
- **The 1017 weight swap invalidates the DSpark drafter.** The finetune changed the MTP shards, so the September drafter no longer matches the target (`DS41-W6`). Unsloth's 1017 drafter does not load as is (arch `dflash`, missing embedding/output and `dspark_*` KVs) but is convertible with gguf-py; the original converter is lost. `DS41-W6.1` then measures alpha and block-2/3 speedup at the model card's sampling (temperature 1.0, top_p 1.0) beside the 0.7 and greedy arms, stating the sampling triple in each claim tuple.
- **Pricing the drafter on the MI210 starts from logs.** `DS41-T7.1` extracts draft ms per step from existing timing logs; a share of 5% or more scopes a drafter-only HIP placement (about 7-9 GiB), otherwise it closes.

#### DFlash2 build handoff: what the measured record already fixes (verified for the cited measurements)

- **DFlash2 won the serving comparison on the 27B.** Concurrency grid DF2-5 (24 of 24 cells, zero refusals) on the champion: in-flight 1/2/4/8 gives DFlash2 70.0/117.2/153.6/155.0 t/s against MTP 54.5/78.7/104.5/104.9, about +28% to +49%. The decision rule that it must beat the single-stream MTP baseline and hold at np 8 was met; the operator ruled it into the champion and production (selected per server by the registry's drafter list).
- **Not bit-exact, but not a DFlash2 defect.** DF2-6: DFlash2 and the draft-model-free `draft-simple` arm fail greedy parity at the same rate (5 of 12) and at identical first-differing token indices, so the cause is the shared speculative-verify path (cf. upstream #27407). The ngram arm's 1 of 12 was retracted as a comparison: it drafted 18x less. The route-logging instrument never saw MoE expert matmuls, so the attribution question is only indirectly addressed.
- **Drafters do not transfer to fine-tunes.** A base-trained DFlash2 head on Qwopus3.8-27B reached acceptance 0.356 against 0.590 for its native MTP head, so both gave about 1.5x; each served model needs its own head (`DF2-QWOPUS` scopes training as a small distillation, an estimate of days on the MI210, not yet done).
- **Lookup composition is closed for now.** n-gram chaining in llama.cpp is whole-draft fallback in a fixed priority (order on `--spec-type` is ignored), and `ngram-mod` shares one pool across requests, the mechanism behind the earlier retracted claim. DF2-14 replayed our own agentic transcripts: lookup coverage 8.0%, implied gain between -2.6% and +2.4%, so the serving A/B (DF2-15) was not run; DF2-19 (corpus-table n-gram replay) returned STOP on 2026-10-20 under its predeclared rule. Per-position merge (DF2-16) stays gated.
- **Known AMD negative datapoint:** one upstream report of DFlash at 0.48x baseline on an APU with a quantized MoE target; not our dense-target discrete-GPU case, but DF2-2/DF2-5 are the checks that would catch it.

#### Decisions and rationale

- A draft-width or truncation change is not adopted on a vendor claim: the retained note is that the vendor's low-concurrency result was slightly negative and its gain is an estimate on a GPU expert-parallel setup, so it bounds citation only.
- Dormant triggers (grammar at least 5% of the decode step, or over 100 tools in a request) create no task until observed.

#### Open questions

- Does confidence beat position-only AUC at all on our traffic?
- Does the 1017 DSpark drafter, once converted, keep the September acceptance?

#### Related

[quantization](quantization.md) (1017 MXFP4 swap), [kv-cache](kv-cache.md) (CED prefill and KV type A/B), [chat-templates](chat-templates.md) (DS41 renderer parity).

#### Source References

- [DeepSeek-V4.1-Flash evaluation](../handoffs/active/deepseek-v41-flash-evaluation.md) — DS41-CONF.1, T4.1, T5.1, W6, W6.1, T7.1.
- [Speculative-decoding / MTP refresh](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh) — SPEC-CONF.1, SPEC-PIT.1, SPEC-RNG.1, SPEC-GRAM.1.
- [DFlash2 experimental build](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build) — selector and np4 context; DFlash2 is the champion's spec path for the 27B.
- [llama.cpp DSA contribution](../handoffs/active/rocm-kernel-authoring.md#track-llama-cpp-dsa-contribution) — sparse-attention decode context.

### Compiled Update — 2026-09-26: EXL3 speculative serving is downstream of codec-only correctness

**Confidence: verified** for the filed sequencing and controls. This update records no EXL3 speculative-serving measurement.

#### Key findings

- **DFlash2 integration waits for the native target.** `DF2-EXL3` starts only after EXL3 passes codec-only CPU and HIP gates. Target and drafter revisions remain independently pinned, their quantization methods remain separate, and tensor or sidecar ambiguity refuses rather than falling back.
- **Recurrent state is its own correctness proposition.** Qwen GDN requires direct ReplaySSM commit tests across short, long, concurrent, reject-heavy, cache-reuse, uniform, and nonuniform paths. A packed GDN step is checked against an independent FP32 sigmoid-beta oracle and a long recurrence; verifier agreement cannot substitute for recurrent-state equality.
- **Capacity and throughput remain separable.** Sliding-window drafters cap both admission and execution allocation. Reports keep acceptance, verifier cost, target throughput, context/request capacity, and concurrency distinct. GLM hidden-plus-residual contraction is admitted only on the DFlash path with explicit `k→k+1` capture mapping.
- **LiLiCorr remains trigger-gated monitor prose.** Candidate-lattice correction gains no active checkbox until the native EXL3 target is stable and ordinary DFlash/DSpark serving has passed correctness and throughput qualification. The current H100 paper and open SGLang implementation add no CPU/gfx90a evidence.

#### Source References (2026-09-26)

- [DFlash2 experimental build](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build) — `DF2-EXL3`, GDN/GLM obligations, capacity controls, and LiLiCorr trigger.
- [EXL3 CPU and MI210 implementation](../handoffs/active/quantization-and-low-bit.md) — codec-only oracles, full-stack proposition boundaries, and c1/c8/c16 qualification.
- [EXL3 Stage-4 integration record](../progress/2026-09/2026-09-25.md) — applied research dispositions and validation record.
- [EXL3 full-session wrap-up](../progress/2026-09/2026-09-26-inference.md) — research closure, validation, commit lineage, and implementation start point.

### Compiled Update — 2026-09-24 (wrap-up #4): MTP depth 4 went live with OP-54 before production traffic confirmed it

**Confidence: inferred** for the projection (a model over the depth-8 log, not a measured depth-4 arm);
**measured** for the depth-8 production arm.

- :8083 now serves `--spec-draft-n-max 4` (OP-54, orch `0a564a1f`). The bench said depth 4 was neutral
  (acceptance 0.63–0.66 vs 0.37–0.46, per-request within ±2.5% except one +7.8% cell, −1.0 GiB VRAM).
- **M-3 (log-only, research `m3_depth_production.md`, `07060eaa`): NOT confirmed.** Depth-8 production arm
  n = 240, median context 63.5k, mean accepted 4.86, acceptance 0.483, 38.2 tok/s. Depth-4 arm: 0 organic
  requests at read time.
- **Production uses deep draft positions more than the bench:** positions 5–8 carry 27.5% of accepted tokens.
  A truncation projection puts depth 4 at 0.93× depth 8 for the median request and 1.01× aggregate.
- Resolving it needs ~175 organic depth-4 requests (resolves ~8%) and, if the gap is inside 8%, a same-window
  depth-8/depth-4 A/B for the ~2.5% effect — RTG-57 KVU-1b / M-3b.
- DS41's run-9 anchor `5a60152ae` carries the SW-9 probs fix (champion `2b57340bf`); `tests/test_speculative.py`
  9/9 PASS on its CPU build.

#### Source References (2026-09-24, wrap-up #4)

- [`kv-unified-stack-rollout.md`](../handoffs/active/kv-cache-program.md#track-kv-unified-stack-rollout) — KVU-1b, M-3b.
- [`deepseek-v41-flash-evaluation.md`](../handoffs/active/deepseek-v41-flash-evaluation.md) — C25.4.
- [`2026-09-24-main-ak-seat.md`](../progress/2026-09/2026-09-24-main-ak-seat.md) — *Measurements*.

### Compiled Update — 2026-09-24 (late): SW-9 folded into the champion — accepted MTP drafts now carry probabilities

**Confidence: verified** — measured on the candidate CPU build (champion recipe, version 10306, own-lib linkage
verified) against a production-binary copy with identical frontdoor args on spare ports. The DS41 anchor numbers are
the DS41 session's report, cross-checked by ancestry and binary hash.

- **The defect, closed.** The spec-accept path in `tools/server/server-context.cpp` left `// TODO: set result.probs`,
  so every token that came from an accepted MTP draft, ~94% of frontdoor output, carried no probability. The fix
  captures the target-model distribution at accept time. It lives in `common/sampling.{h,cpp}` and
  `server-context.cpp`, and is gated on `n_probs>0` / `post_sampling_probs`. The champion
  `ak/champion/llama-cpp-ffc1bac82eec` was fast-forwarded `8df1b5cf2` → **`2b57340bf`**.
- **What was measured (draft-mtp, `n_probs=8`):**
  - Probabilities: production had **2/96** tokens with probs, the candidate **96/96**, both raw and post-sampling.
  - Output and acceptance: byte-identical, 68/104 drafts accepted on both.
  - The greedy token equals the top-1 candidate on 48/48.
- **It costs no speed.** At `n_probs=0`, interleaved 6+6, the candidate ran 29.34 vs 29.22 t/s (+0.43%). The ranges
  overlap, so this is neutral.
- **What it unlocks: TD-1d.2's native arm.** id_only went 0/16 → 16/16 and full 1/16 → 16/16. It agrees with JSON on
  14/16, at 7.1 s vs 80.4 s. Native typed decisions work on the champion. They remain out of reach in production
  (v10) until a v11 promotion, which is a separate operator gate.
- **The test harness on this host has two traps.**
  - The llama.cpp server suite defaults to port 8080, where a production worker lives. A failed test server's
    health check then passes against production, so run it with `PORT≠8080`.
  - The no-TLS builds cannot download test models. Seed `tools/server/tests/tmp/` first, and run pytest from
    `tools/server/tests`, because `LLAMA_CACHE="tmp"` is relative.
  - With both handled, the baseline passed 7/7 and the candidate 9/9 (the 2 new n_probs tests).
- **DS41 took the fix by merge, not rebase.** The new anchor **`5a60152ae`** merges champion `2b57340bf` into the port
  `ebb68dc55`, cleanly, on `experimental/deepseek41-port-20260924`. The champion→anchor diff touches no spec-accept
  lines. The anchor build reports version 10313, and its libggml linkage checks out. `test_speculative.py` passed
  9/9, and the campaign is re-resolved onto target `ds41-5a60152ae-cpu-t48-dspark-b2`.
- **Still out of scope:** `sample_and_accept_dspark_serial` captures no probabilities. It is not on the draft-mtp path.

#### Source References (2026-09-24 late)

- [speculative-decoding-mtp-refresh.md](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh) SW-9 (fold record,
  validation numbers, DS41 anchor record)
- [typed-decision-plane.md](../handoffs/active/routing-program.md#track-typed-decision-plane) TD-1d.2 / TD-1d.5 (native-arm re-bench,
  consumer-side closure)
- [progress/2026-09/2026-09-24-td21.md](../progress/2026-09/2026-09-24-td21.md) (session log)

### Compiled Update — 2026-09-24 (evening): MTP draft depth 4 vs 8 on the 27B GPU; the pool-full MTP exception; SW-9 fold order

**Confidence: verified** for the numbers as committed: research `artifacts/np_context_kvu_study_20260924/` on research
main `21cf444c`, read against `summary.tsv` / `server.stderr`. Every cell is n=1 on an olympiad-style workload.
**Depth 4 is therefore a direction, not a recipe change.** The SW-9 fix was patch-ready but not yet built or validated
at this compile (superseded: folded and validated — see the late section above).

#### Key findings

- **At depth 4 the drafter is accepted far more often than at depth 8, and per-request speed does not change.**
  Setup: Qwen3.8-27B Q8_0, v10 GPU binary, MTP draft.
  - **Acceptance:** 0.63–0.66 at depth 4 vs 0.37–0.46 across all depth-8 cells. KVU-1 quotes 0.40–0.46 for the
    depth-8 side of the paired comparison.
  - **Per-request decode, depth 4 vs depth 8:**
    - 40.0 vs 37.1 tok/s at np2 2k (+7.8%);
    - 40.3 vs 41.3 tok/s at np2 8k (−2.4%);
    - 29.7 vs 29.0 tok/s at np4 8k (+2.4%).

    That is within ±2.5% except the one +7.8% cell.
  - **Memory:** depth 4 uses **1014 MiB less** at production shape (`-np 2 -c 196608 -kvu`, whole-device VRAM at load: 64,582 vs 63,568 MiB).

  The depth change rides in the `-kvu` package as an optional item (KVU-1). The workload was olympiad-style, so before
  `--spec-draft-n-max` changes, KVU-1b compares `mean len` and t/s on real planner traffic at equal prompt length,
  against the package's §6 rollback thresholds. Qwen3.6-35B showed the same direction, a smaller draft budget with
  higher acceptance, at n=3 (SR-6 below). Neither result is decisive on its own.
  ([kv-unified-stack-rollout](../handoffs/active/kv-cache-program.md#track-kv-unified-stack-rollout) Measured block, KVU-1, KVU-1b;
  [2026-09-24 main-ak-seat progress](../progress/2026-09/2026-09-24-main-ak-seat.md) §"GPU sweeps")
- **When the unified pool is full, the MTP path throws instead of refusing cleanly (KVU-7).** The repro is v10
  `ffc1bac82` with `-np 2 -c 4096 --kv-unified` and two 2048-token generations.
  - **Unified:** exactly one request fails with `speculative batch index 8 is not inside the current sub-batch
    [0, 8)` instead of the clean `Context size has been exceeded.` This reproduced in **4/4** runs:
    `q38_27b_q8/unified/np2_L2048/server.stderr` plus `q38_27b_q8_h/unified_poolfull_r{1,2,3}/`.
  - **Split:** the `split_poolfull_r{1,2,3}` controls never error. They silently truncate at the slot instead, which
    is its own hazard.
  - **Status:** this is a v11 experimental-kernel candidate. The plan is to locate it in the frozen source
    read-only, then file it on a `llama.cpp-experimental` branch together with the upstream "evict one slot" TODO
    (`server-context.cpp:3760`, audit T4b).
  - **Guarded** by the standing no-kernel-research-until-the-champion-is-consolidated rule, which only the operator
    lifts.
  - Meanwhile the orchestrator overflow branch (`feat/context-overflow-handling-20260924` @ `8bbe2a3c`, pushed, not
    merged) already classifies the error as `pool_exhausted` (KVU-0e).

  ([kv-unified-stack-rollout](../handoffs/active/kv-cache-program.md#track-kv-unified-stack-rollout) KVU-7, Measured block)
- **SW-9 (the spec-accept `result.probs` defect, compiled in the section below): the patch is ready, the ADMIT is
  given, and the fold order is agreed.**
  - **The patch:** `experimental/mtp-spec-probs-fix-20260924` @ `2b57340bf`, pushed to `fork`. It is the champion tip
    `ak/champion/llama-cpp-ffc1bac82eec` @ `8df1b5cf2` + 1 commit, touching `common/sampling.{h,cpp}` and
    `tools/server/server-context.cpp`. The commit captures the target-model distribution at accept time, is gated on
    `n_probs>0` / `post_sampling_probs`, and adds 2 server tests.
  - **The ADMIT:** the operator admitted it for folding into the ONE champion, as a commit onto its tip. It never
    goes onto bare production, into a second lineage, or into the frozen tree. v11 promotion stays separately
    operator-gated.
  - **The order:**
    1. The OP-52 CPU window, after DS41's STT/TTS and Flash-Next measurements. C1 was done at 17:10Z, and the matrix
       was skipped at 17:25Z.
    2. In that window: build, `test_speculative.py` n_probs tests, a live MTP n_probs check, a speed-neutrality A/B
       against the champion tip (n_probs=0), and the TD-1d.2 native re-bench.
    3. Fast-forward the champion (`ak-loop-tree` is idle).
    4. DS41 rebases its port (`ebb68dc55`, a clean descendant, +6) and rebuilds its anchor.
    5. DS41 run 9.
  - **Why the fold must come first:** DS41 floors are bound to the anchor, and an anchor advance costs ~4 h of floor
    recalibration per scope. So the fold must land before run 9's first full-target calibration (DS41-C25).
  - **Out of scope:** `sample_and_accept_dspark_serial`, which is not on the draft-mtp path.
  - **Closes when** the fix lands on a new champion and TD-1d.2's native arm is re-benched with non-null probs on
    MTP-accepted tokens. TD-1d.5 stays the consumer-side row and is closed by SW-9.

  ([speculative-decoding-mtp-refresh](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh) SW-9;
  [typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane) TD-1d.5;
  [deepseek-v41-flash-evaluation](../handoffs/active/deepseek-v41-flash-evaluation.md) DS41-C25)

#### Source References (2026-09-24 evening)

- [kv-unified-stack-rollout.md](../handoffs/active/kv-cache-program.md#track-kv-unified-stack-rollout) (RTG-57): Measured block (MTP depth,
  pool-full exception), KVU-1, KVU-1b, KVU-7.
- [speculative-decoding-mtp-refresh.md](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh): SW-9 (patch ready,
  ADMIT, sequence), SR-6.
- [typed-decision-plane.md](../handoffs/active/routing-program.md#track-typed-decision-plane): TD-1d.5 (pointer to SW-9).
- [deepseek-v41-flash-evaluation.md](../handoffs/active/deepseek-v41-flash-evaluation.md): DS41-C25 (run-9 order).
- [2026-09-24-main-ak-seat.md](../progress/2026-09/2026-09-24-main-ak-seat.md): §"GPU sweeps", §"TD-21 coordination".

### Compiled Update — 2026-09-24 (operator wrap-up): the MTP speculative-accept path never fills token probabilities, blocking any consumer of per-token confidence

**Confidence: verified** for the source-level defect and its blast radius; the fix itself is not yet built (kernel work in flight on an experimental branch as of this compile). **Evening update:** the patch is ready at `experimental/mtp-spec-probs-fix-20260924` @ `2b57340bf`, the operator gave the ADMIT to fold it into the champion, and the fold order is agreed. It is still unbuilt and unvalidated pending the OP-52 CPU window. See the section above (SW-9).

#### Key findings

- **The frozen production kernel's MTP speculative-accept path never populates `result.probs`.** Found while re-measuring the typed-decision plane's native arm through `LLMPrimitives` on frontdoor: raising the JSON arm's token budget fixed that arm (24/24 decisions, 23/24 vs labels), but the native arm stayed broken even after the request set `post_sampling_probs` (orch `71be6ed3`). Root cause is not the request flag: `tools/server/server-context.cpp` has a standing `// TODO: set result.probs` on the code path that accepts an MTP-drafted token, so accepted-draft tokens carry no probability data regardless of what the caller asks for. On frontdoor, **~94% of served tokens come from accepted MTP drafts** — so this is not an edge case, it silently starves nearly every token of probability data for any consumer that wants it (native typed decisions, calibration, confidence-gated routing). ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane) TD-1d.2, TD-1d.5; [speculative-decoding-mtp-refresh](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh) SW-9)
- **Operator decision (2026-09-24 ~15:45Z): patch it in kernel research, not by disabling MTP.** The two alternatives considered — disabling MTP for frontdoor, or reworking the request-flag path further — were both declined in favor of fixing the actual defect: patch the spec-accept path on a fresh `llama.cpp-experimental` branch pulled from current production (never the frozen tree in place, per the standing four-step kernel workflow), validate, and advance the AutoKernel champion so campaigns pick up the fix. Until that lands, native-mode typed decisions are **explicitly out of reach on the current production kernel** — a named, dated operator disposition, not an open question.
- **Generalisable shape**: a request-level flag (`post_sampling_probs`) can be entirely correct and still read as broken, because the field it is supposed to gate was never wired on the code path that actually produces most of the tokens. Diagnosing "the flag isn't reaching the server" without checking whether the *token's origin* (drafted-and-accepted vs. verified-from-scratch) even has the field wired would have cost another cycle chasing the wrong layer.

#### Source References (2026-09-24 operator wrap-up)

- [typed-decision-plane.md](../handoffs/active/routing-program.md#track-typed-decision-plane) — TD-1d.2 (native-arm re-measurement, root cause), TD-1d.5 (kernel-work tracking row).
- [speculative-decoding-mtp-refresh.md](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh) — SW-9 (kernel-side owner, patch plan).

### Compiled Update — 2026-09-23 (evening wrap-up compile): the recipe layer can express DSpark at last, and a declared exactness key must REFUSE rather than fall back

**Confidence: verified** for the code changes, their tests and the refusal semantics. No new serving measurement is reported here.

#### Key findings

- **`draft-dspark` is a speculation type of its own, not `draft-mtp`.** The earlier assumption (recorded as suspect in DS41-C3) was wrong. Research `3d1bf4b2` adds the type, its argv mapping, and a `--parallel 1` refusal; the DS41 target declares `speculation: external_draft` with `drafter_ref local:ds41:drafter-dspark`, and the CPU drafter carries `--device-draft none`. Until this landed, `loop/resolved_recipe.py`'s `SPECULATION_TYPES = {"none", "draft-dflash", "draft-mtp"}` silently forced the prepared recipe to `spec_decode: {"type": "none"}` — i.e. the campaign would have optimised the **no-drafter** surface that DSpark already beats by 1.56x. ([deepseek-v41-flash-evaluation](../handoffs/active/deepseek-v41-flash-evaluation.md) DS41-C2d, DS41-C3)
- **A declared measurement key must refuse when its witness is absent, not fall back.** `LLAMA_SPEC_EXACT` is now mandatory for the greedy path and carries a `process_environ` witness. The rule exists because the silent fallback to the serial verify path is exactly what produced the misleading 7.18 t/s reading: an arm that quietly changes into a different arm reports a number for a configuration nobody ran. ([deepseek-v41-flash-evaluation](../handoffs/active/deepseek-v41-flash-evaluation.md) DS41-C2d)
- **Two correct guards can compose into an unsatisfiable one.** Even after `3d1bf4b2`, a greedy draft-dspark template could not be frozen as a **canonical** launch: `canonical_recipe_projection` is env-less by construction, while the consistency check compared it against the template *with* env — and `3d1bf4b2` had just made a declared `LLAMA_SPEC_EXACT` mandatory. Research `5125f7ab` resolves it by stripping env from the compare and checking the **frozen launch env** instead; two tests. The generalisable shape: when one component defines an identity as env-less and another requires a declared env, the identity must be projected before, not after, the comparison. ([deepseek-v41-flash-evaluation](../handoffs/active/deepseek-v41-flash-evaluation.md) DS41-C2d, [2026-09-23 main-dsv41](../progress/2026-09/2026-09-23-main-dsv41.md))
- **Under speculation, a per-token profiler number is per graph eval.** `llama-host-prof` counts one batched verify call as `n_eval=1`, so with DSpark on, `decode_us_per_token` is measured per graph eval and cannot be read as a per-token cost. It is carried as an explicit limitation string; stating the ratio requires a no-drafter cross-check. ([deepseek-v41-flash-evaluation](../handoffs/active/deepseek-v41-flash-evaluation.md) DS41-C15)

#### Open questions

- What is the per-eval / per-token ratio under DSpark, and does any earlier `decode_us_per_token` figure in the record need re-labelling (DS41-C15)?

#### Source References (2026-09-23 evening wrap-up compile)

- [deepseek-v41-flash-evaluation.md](../handoffs/active/deepseek-v41-flash-evaluation.md) — DS41-C2d (recipe type, `LLAMA_SPEC_EXACT`, the canonical-launch fix), C3 (target declaration), C15.
- [2026-09-23-main-dsv41.md](../progress/2026-09/2026-09-23-main-dsv41.md) — the `5125f7ab` env-projection rationale.

### Compiled Update — 2026-09-23: DSpark pays on DeepSeek-V4.1-Flash only through a batched verify, and the DFlash "target quantization" verdict is demoted to a hypothesis

**Confidence: verified** for the DSpark serving-class measurements (same server config throughout, -t 48 -tb 96; observation-grade: single model, np 1, no protocol id). **External / prior-only** for the drafter-precision figures, which are published numbers that we have not reproduced. The DFlash correction below is a correction to *our own* record, backed by our run history.

#### Key findings

- **DS41-B13: the DeepSeek-V4.1-Flash DSpark drafter is wired, measured and profitable.** The drafter GGUF is 9.32 GiB with 83 tensors (arch `deepseek41-dspark`) and passed 16/16 conversion checks, including a bit-exact expert round-trip. The port tree already had a V4 DSpark driver, so the runtime work was four V4.1 deltas. Serving-class decode:

  | arm | decode t/s | vs control |
  |---|---|---|
  | no drafter | 11.43 | — |
  | greedy, serial verify | 7.18 | 0.63x |
  | **greedy, batched verify** | **17.85 median** | **1.56x** |
  | low-entropy prompts, batched | 18.79-22.08 | up to 1.75x |

  ([deepseek-v41-flash-evaluation](../handoffs/active/deepseek-v41-flash-evaluation.md) DS41-B13)
- **A serial verify can never beat no-drafter.** The serial path is forced for DSpark at temp ≤ 0. It decodes each accepted token in its own `llama_decode`, so it yields exactly one token per target decode, and adding a drafter only adds cost. The operator adopted batched greedy, and the recipe default is `greedy-batched` at block 2 (research `89e7f210`). ([2026-09-23 main-dsv41](../progress/2026-09/2026-09-23-main-dsv41.md))
- **Block width matters more than the drafter (DS41-B13b).** At temp 0.7:

  | block | t/s | acceptance |
  |---|---|---|
  | 5 | 8.24 (break-even) | 31.3% |
  | 3 | 10.26 | 44.4% |
  | 2 | 10.48 | 51.6% |

  Verify costs ~86 ms plus ~23 ms per block token. Break-even therefore needs ~1.7 accepted tokens at block 5 but only ~1.1 at block 3. ([deepseek-v41-flash-evaluation](../handoffs/active/deepseek-v41-flash-evaluation.md))
- **A crash fix that would have bought silent corruption.** The first crash was a graph input constructed at width 5120 while being fed 15360. It was not the "missing target_hidden_size" warnings: both paths had independently computed 15360 correctly. Fixing only the graph input would have been wrong, because `llama_decode` strides an embd batch at `n_embd_inp()` before the graph is built. The width is now derived from the drafter's own `main_proj` weight. A drafter distilled onto a differently sized target is therefore rejected rather than mis-strided. ([deepseek-v41-flash-evaluation](../handoffs/active/deepseek-v41-flash-evaluation.md))
- **Divergence under the batched verify tracks near-ties, not entropy class.** A first reading confined the divergence to high-entropy prompts. But the "low-entropy" prompts had returned one token and then EOS in every arm: they were instruction-phrased, and this model ships no chat template. Their silence was not evidence. Re-run as continuations:
  - the arithmetic chain forks into a synonym with every number preserved;
  - the table and the counting sequence are identical over 160 tokens.

  ([2026-09-23 main-dsv41](../progress/2026-09/2026-09-23-main-dsv41.md))
- **Launch blocker DS41-C2d: the recipe layer cannot express DSpark.** `loop/resolved_recipe.py:27` has `SPECULATION_TYPES = {"none", "draft-dflash", "draft-mtp"}`. So a prepared campaign recipe is forced to `spec_decode: none` and would optimise the no-drafter surface that the drafter already beats by 1.56x. The patch in preparation carries:
  - the new type;
  - the `--parallel 1` refusal;
  - the drafter in the recipe identity;
  - `LLAMA_SPEC_EXACT` as a declared measurement key whose absence must **refuse**. The silent fallback to the serial path is what produced the 7.18 t/s reading.

  ([deepseek-v41-flash-evaluation](../handoffs/active/deepseek-v41-flash-evaluation.md))
- **Correction to this page: DFlash's collapse on quantized targets is a hypothesis, not an established cause.** The March CPU NO-GO attributed its 27% per-token acceptance to quantization noise in the target's conditioning hidden states. The record does not support that:
  - The often-quoted 6.49 is the DFlash paper's tokens-per-round on f16, a different unit from our per-token rate.
  - The March 27% has no surviving run receipt.
  - Laguna on CPU moved only 17.2% (Q4) → 19.0% (Q8).
  - BF16/F16 targets were never run.
  - The one published two-stage retrain against a quantized target recovers only ~1%, and its BF16-trained drafter was never run on the quantized target (intake-1505#02, intake-1505#07).

  [quantization](quantization.md) was corrected the same way, and laguna-s21 carries a dated correction. The older paragraphs below are annotated rather than deleted. ([speculative-decoding-mtp-refresh](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh) causal correction 2026-07-29, [laguna-s21-cpu-port](../handoffs/active/kernel-champion-and-promotion.md#track-laguna-s21-cpu-port), [2026-09-23 intake-jev-exl3](../progress/2026-09/2026-09-23-intake-jev-exl3.md))
- **The missing control is now filed.** It uses one BF16-trained DFlash-family drafter against targets {BF16/F16, Q8_0, Q4_K_M}. The cheapest carrier is Qwen3.8-27B + DFlash2, whose Q8_0 arm already exists (0.6205 weighted acceptance at n-max 8). The plan adds a Q4_K_M arm on the MI210 under the DF2-4 protocol and a BF16 arm on CPU only (~54 GB). Laguna BF16 (~236 GB) is impractical. ([speculative-decoding-mtp-refresh](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh))
- **Drafter-side precision: the priors say 4-bit costs about 1% acceptance, and they are weak priors.**
  - One paper reports GPTQ INT4 on a ~537M DFlash drafter moving mean acceptance length only 5.03 → 4.98, which is SELF-REPORTED (intake-1505#00).
  - A second reports that INT4 on the FFN layers of a 3-layer EAGLE drafter moves TPC by −0.03 to +0.01 (intake-1512#00). That is below the paper's own table-to-table disagreement of up to 0.06 on its BF16 baselines (intake-1512#02).

  DF2-11 is the sweep that would settle it on our stack: a fixed Qwen3.8-27B Q8_0 target, with BF16 / Q8_0 / Q4_K_M / Q2_K / FFN-only-Q4 / fc-at-Q8_0 drafter arms, in alternating pairs. The expected decode upside is small by projection (~2 GB drafter vs ~28 GB target per block). Its value is VRAM headroom. ([dflash2-block-drafter-experimental-build](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build))
- **The GDN rollback hazard from vLLM does not map structurally onto ours, but np>1 is untested.** vLLM #39273 (ngram spec-decode corrupts output on hybrid GDN Qwen3.5) is still open. Its fix PRs are unmerged (intake-1513#04), and it reports silent corruption *with healthy acceptance*. Our recurrent rollback (`llama-memory-recurrent.cpp:1293-1310`) has no structural analog of the defect, but no run has exercised np>1 with speculative and non-speculative steps interleaving across slots. Two tasks are filed:
  - **DF2-12:** np=4 with mixed prompts, with every divergence classified as near-tie vs degenerative.
  - **DF2-13:** checkpoint + prompt-reuse on a GDN target, B extending A against a cold-cache B. The context-checkpoint path carries an upstream TODO at `server-context.cpp:2398-2400`.

  The DF2-6b-bis parity re-run gets the same classification for each FAIL's first divergence, and it counts partial-acceptance rounds. The 6/12 unset-arm failures had top-2 margins of 0.0046-0.079, which is the near-tie signature. ([dflash2-block-drafter-experimental-build](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build))
- **DF2-QWOPUS gains a reference point.** In the same paper, serving-quant features trained fine (direct INT4 4.97 ≈ BF16 4.92). Its Stage-2 hyperparameters are:
  - taps [1,8,15,22,29];
  - CE with exp(−(k−1)/7) position decay;
  - lr 1e-3, 2 epochs.

  Its trainer is online-HF, so it does not replace offline llama.cpp feature capture (intake-1505#05, intake-1505#06). ([dflash2-block-drafter-experimental-build](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build))
- **EV-CONF-3: per-token probabilities are missing for draft-accepted tokens.** v10 leaves `result.prob/probs` unpopulated for draft-accepted tokens (TODO at `server-context.cpp:4238-4244`). Any confidence signal read from a speculative server is therefore partial. There are two paths:
  - Populate the values from verify-batch logits on llama.cpp-experimental for v11. This is never patched into v10.
  - First test whether a per-request `"speculative.n_max": 0` on the live v10 server gives fully populated probs.

  ([autopilot-decision-plane-audit](../handoffs/active/autopilot-program.md#track-autopilot-decision-plane-audit-2026-07-22), intake-1521#record)

#### Open questions

- Does the batched-verify gain survive a claim-grade protocol (unit = launch, n ≥ 3, noise floor with its unit, np sweep), and once DS41-C2d lets the campaign optimise the drafter-on surface?
- Does a Q4_K_M target collapse DFlash2 acceptance relative to Q8_0 on the 27B? This is the first run that could make the target-precision hypothesis falsifiable.
- Is np>1 DFlash2 on a GDN target divergence-free beyond near-ties (DF2-12)?

#### Source References (2026-09-23)

- [deepseek-v41-flash-evaluation.md](../handoffs/active/deepseek-v41-flash-evaluation.md) — DS41-B13 / B13b results and the stride trap, DS41-C2d, the superseded "DSpark not an option" scope.
- [2026-09-23-main-dsv41.md](../progress/2026-09/2026-09-23-main-dsv41.md) — serial-verify ceiling, the operator's batched-greedy adoption, near-tie divergence and the self-corrections.
- [dflash2-block-drafter-experimental-build.md](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build) — DF2-11..13, DF2-6b-bis near-tie classification, DF2-QWOPUS note.
- [speculative-decoding-mtp-refresh.md](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh) — the 2026-07-29 causal correction and the target-precision missing control.
- [laguna-s21-cpu-port.md](../handoffs/active/kernel-champion-and-promotion.md#track-laguna-s21-cpu-port) — dated correction to "roots in TARGET-side quant noise".
- [autopilot-decision-plane-audit-2026-07-22.md](../handoffs/active/autopilot-program.md#track-autopilot-decision-plane-audit-2026-07-22) — EV-CONF-3 and the `n_max: 0` probe.
- [2026-09-23-intake-jev-exl3.md](../progress/2026-09/2026-09-23-intake-jev-exl3.md) — the DFlash record correction.
- intake-1505#00/#02/#05/#06/#07, intake-1512#00/#02, intake-1513#04 — dive-verified external priors.

### Compiled Update — 2026-09-21/22: production's best on the 27B is MTP self-draft, and the MTP gate contract moves from GLM-5.3 to DeepSeek-V4.1

**Confidence: verified** for the 27B denominators and the GLM parity counters; **plan-only** for V4.1.

- **MTP-27B-1 / PROD-BASE-1 closed.** Production v9 at its own best on the Qwen3.8-27B is MTP
  self-draft (`mtp-Qwen3.8-27B-Q8_0.gguf`, recipe `qwen3.8-27b-q8-gpu-mtp`, ctx 65536). It measures
  **61.32 / 85.76 / 136.06 / 169.63** tok/s across np 1/2/4/8. The champion on DFlash2 gives
  80.87 / 108.75 / 168.64 / 184.48, so the ratios are **1.319 / 1.268 / 1.239 / 1.088**. The comparison
  is recipe to recipe, each kernel at the best configuration it can run, per the operator ruling that
  only max-performance numbers count. These are the v10 GPU qualification figures
  ([champion aggregate](../handoffs/active/kernel-champion-and-promotion.md#track-autokernel-champion-aggregate),
  [2026-09-21](../progress/2026-09/2026-09-21.md)).
- **Bitwise spec-dec identity is not a promotion gate.** Frozen v9 fails it too. A verify batch has
  `ne11 ≥ 2` and the baseline has `ne11 = 1`, and on gfx90a v9 deliberately routes Q8_0 to a
  different MMVQ kernel at `ne11 ≥ 2` (`a6b4b5263`, +17.4% single-stream MTP). The runbook gate is
  now the quality eval against the incumbent, plus one narrow, labelled exact-token spot check.
  Bitwise divergence is reportable, never blocking
  ([kernel-freeze-runbook](../docs/reference/kernel-freeze-runbook.md)).
- **GLM-5.3 native-MTP evidence (history; the subject was deleted 2026-09-22).** Champion-core parity
  was 31/31 plain/MTP trajectory pairs exact, with 2,804 verification events and 5,419 accepted /
  2,949 rejected draft tokens. The lessons that transfer: verification must be row-exact
  (`LLAMA_SPEC_EXACT=row`), per-depth parity must be measured per depth, and multi-ubatch prefill needs
  its own MTP selection-width regression (`7c78663de`)
  ([GLM-5.3 source handoff](../docs/reference/models/glm53-autokernel-handoff.md)).
- **DeepSeek-V4.1-Flash carries 3 native MTP layers** in the antirez GGUF. The operator requires
  speculative decoding. DS41-T4/T5 translate the gate: forced rejection at every draft position,
  rollback against replay, depths 1/2/3 measured separately, and rollback restoring every stateful
  surface (KV, compressor, indexer, cross-layer shared KV/index, hyper-connection streams). The
  config's `dspark_*` fields have no shipped weights, so DSpark is not an option
  ([INF-77](../handoffs/active/deepseek-v41-flash-evaluation.md)).
  *Superseded 2026-09-23:* DSpark does exist for this model. The official checkpoint ships 2,401
  `mtp.*` tensors in shards 44-46; only the antirez artifact lacks them. The drafter has since been
  converted, wired and measured. See the 2026-09-23 section above.

#### Source References (2026-09-21/22)

- [`autokernel-champion-aggregate.md`](../handoffs/active/kernel-champion-and-promotion.md#track-autokernel-champion-aggregate) — MTP-27B-1 and PROD-BASE-1 closure
- [`progress/2026-09/2026-09-21.md`](../progress/2026-09/2026-09-21.md) — v10 GPU gate ratios
- [`kernel-freeze-runbook.md`](../docs/reference/kernel-freeze-runbook.md) — eval-not-bitwise correctness gate
- [`glm53-autokernel-handoff.md`](../docs/reference/models/glm53-autokernel-handoff.md) — T15b parity counters, transferable MTP lessons
- [`deepseek-v41-flash-evaluation.md`](../handoffs/active/deepseek-v41-flash-evaluation.md) — DS41-T4/T5 MTP gates

### Compiled Update — 2026-09-17 (evening): the SL-1, SL-5 and DF2-6 evidence is on research main, with completions digested

**Confidence: verified**: blob-level comparison against research `origin/main` recorded by the landing audit.
No verdict on this page changes.

#### Key findings

- **The 2026-09-16 GPU evidence cited above now resolves on research main at `8146880b`.**
  - **SL-1** (`6b585b58`): 4/4 blobs identical.
  - **SL-5 A/A** (`416cd853`): 18/24 blobs identical.
  - **DF2-6 serial-exact confirmation** (`7a876f23`): 20/26 blobs identical.
  - **The files that differ.** In each case they are `records.json` files, stored on main as
    `records.digest.json`. The raw files hold model completions over OlympiadBench prompts, up to 1.06 MB
    each, and were deliberately kept out of git.
  - **Annotations.** Root citations of these SHAs now carry "(on main as `8146880b`)".
  - [sub-land-evidence](../progress/2026-09/2026-09-17-sub-land-evidence.md),
    [dflash2-block-drafter-experimental-build](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build)
- **The one-off drivers were declined, not landed.** `sl1_dflash2_nmax_pmin_sweep`,
  `sl5_df26_aa_control`, `df26_serial_exact_confirmation` and `occ1_gpu_driver.py` each hard-code a
  `/mnt/raid0/llm/tmp` build or a per-run worktree. They are preserved on research origin as
  `preserve/2026-09-17/gpu-runner-20260916`. Their evidence is on main. The SL-2 steps/s change (`5368766b`)
  is AutoKernel-owned and on no remote.
  [sub-gpu-runner](../progress/2026-09/2026-09-16-sub-gpu-runner.md),
  [main-handoff-sweep](../progress/2026-09/2026-09-17-main-handoff-sweep.md)

#### Source References (2026-09-17 evening)

- [sub-land-evidence](../progress/2026-09/2026-09-17-sub-land-evidence.md): classification and declines.
- [dflash2-block-drafter-experimental-build](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build): annotated SL-1/SL-5/DF2-6/DF2-8 evidence lines.
- [sub-gpu-runner](../progress/2026-09/2026-09-16-sub-gpu-runner.md): annotated run log.
- [main-handoff-sweep](../progress/2026-09/2026-09-17-main-handoff-sweep.md): landing audit table.

### Compiled Update — 2026-09-17: the DF2-6 greedy non-parity is the 1-row vs multi-row numeric split, not a DFlash2 defect — and the canonical block length wins at every concurrency

**Confidence: verified** for the SL-1/SL-5/DF2-8 GPU runs (champion `ef81196d5` or its descendant, unit = launch, residency proven on every launch) and for the P-CAL ratifier tests; **inferred** for the DF2-RNG/DF2-2 source reading (no run backs it alone), which DF2-8 then confirmed on hardware.

Four of the 2026-09-08 rtx6kpro-wave rows (see the 09-08 section below) are now closed. Together they settle the DF2-6 question. The greedy-parity failures shared by DFlash2 and `draft_simple` are **deterministic**, **not RNG**, and they **disappear under a 1-row serial verify**. They come from batched verification taking different kernels (MMQ instead of MMVQ, chunked GDN instead of autoregressive GDN, rocWMMA FA instead of vec FA) whose logits differ by a few thousandths. DFlash2 itself is lossless up to that numeric split. **This supersedes the 09-08 section's DF2-RNG lead** ("draft RNG entangled with acceptance RNG"), which is ruled out.

#### Key findings

- **SL-1: the longest block wins, and p-min is a no-op for DFlash2.** The drafter's `dflash.block_size` is 8, so n_draft_max is 7 and `--spec-draft-n-max 8` is **clamped to 7**. The `is_dflash2` draft branch never reads `p_min`. The 8 swept arms were therefore only 3 distinct configs, and tokens/step came out bit-identical across n7/n8/p0/p0.5 at np1 and np2 (5.803 and 4.848). 160/160 launches ran across 5 interleaved rounds. Pooled median tok/s for n4 → n7≡n8: np1 59.3 → **77.0** (+30%), np2 93.5 → **113.4** (+21%), np4 138.8 → **160.7** (+16%), np8 168.2 → **177.2** (+5%, inside the 7.9% launch floor, so unresolved). Estimated verifier steps/s falls as the block grows (np8 44.9 → 36.2, −19%), which is the external "BW-bound verifier does more work per step" effect, but accepted tokens per step grow faster. **Decision: keep the canonical n-max 8 (≡7).** The n7-vs-n8 A/A medians differ by 0.4–2.5%. The 09-08 premise "n-max 7 makes the np1 verify batch exactly 8" describes the canonical config itself, not a separate test. ([dflash2 handoff](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build))
- **SL-5: the A/A distribution is degenerate.** Across fresh processes at temp 0, baseline, dflash2 and draft_simple each reproduce themselves **12/12 byte-for-byte**, with identical draft volumes (dflash2 draft_n 3912 / 2490 accepted; draft_simple 11948 / 1542). The external "95.24 vs 90.69 on an identical checkpoint" noise does not exist on this stack at temp 0. Pass counts are properties of (build, arm, prompt). On `ef81196d5` they are dflash2 **6/12** and draft_simple **5/12**, so the earlier 7/12 (on `5c278648a`) → 6/12 change is a build difference, not sampling noise. ([dflash2 handoff](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build))
- **DF2-RNG ruled out from source (at `ef81196d5`).** The drafters own separate samplers and always take `cur_p->data[0]`. The DFlash2 selector RNG is private and used only at temp > 0. Verify at temp > 0 uses a separate `speculative_rng`. DF2-6 ran at temp 0 / top_k 1, where the dist sampler draws nothing. ([sub-akfix](../progress/2026-09/2026-09-16-sub-akfix.md))
- **DF2-2: the `a6b4b5263` MMQ patch does not decide a block verify's route.** A verify at n_max 8 has 9 rows, and 9 > `MMVQ_MAX_BATCH_SIZE` = 8, so the batch goes to MMQ with or without the patch, while plain 1-row decode goes to MMVQ. At `ef81196d5` the patch rule reads `ne11 <= 4` (`b0eb4fab4`), and the old `ne11<=1` citation holds only at `5c278648a`. Two further 1-row vs multi-row splits exist: GDN autoregressive vs chunked, and FA vec vs rocWMMA. The damage scales with draft volume: ngram 218 drafted tokens, dflash2 4012, draft_simple 11951. In the original DF2-6 run (on `5c278648a`), ngram's single failure fell at the same place as one of dflash2's (prompt 2127, index 183). ([sub-akfix](../progress/2026-09/2026-09-16-sub-akfix.md))
- **DF2-8 confirmed this on hardware without widening anything.** The run used build `build-champion-c463f601b-hip-20260909` (a descendant of `ef81196d5`, identical in mmvq/mmq/fattn/sampling), which carries `LLAMA_SPEC_EXACT`. **Under `LLAMA_SPEC_EXACT=serial`, draft-simple and draft-dflash are both 12/12 bit-exact** with `draft_n` > 0 on every prompt. The unset arms reproduce 5/12 and 6/12, and none-vs-none is 12/12. At all 6 dflash first-differing tokens, the 8-row verify row held the baseline token as its top-2, with a top-1/top-2 logit margin of **0.005–0.079**. Research evidence commit `7a876f23` (on main as `8146880b`). ([dflash2 handoff](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build))
- **Instrument gap.** `GGML_CUDA_LOG_MMVQ_ROUTE=2` was set and is compiled in, yet it emitted **0** route lines, while `LLAMA_SPEC_DIAG_ACCEPT` (plain `fprintf`) emitted thousands. The route logger writes through `GGML_LOG_INFO`, which the server most likely filters. A silent logger is therefore not evidence about routing. **DF2-8a is filed (2026-09-17)** to rerun one serial-exact arm with `--verbose` and `GGML_CUDA_LOG_MMVQ_ROUTE=2`, which would turn the 1-row vs multi-row attribution from inferred to observed; it is GPU work and waits for the operator to lift the 2026-09-17 GPU hold. ([dflash2 handoff](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build))
- **SL-2 is only partially done: the exact steps/s counter is not exported.** The champion server counts `n_draft_verif_steps` (`server-context.cpp:343/4216` at `ef81196d5`, not `:295` as the 09-08 section cites for an older tree) but leaves it out of `timings`. `loop/serving.py` now reports an **estimate**, `target_sample_steps_est = predicted_n − draft_n_accepted` (verify steps plus plain steps), per arm and as an A/A floor. It is reporting only, and the gate is unchanged (research `5368766b`, unmerged, to integrate at a run boundary). The exact metric needs the counter added to `result_timings` in the champion tree. ([sub-gpu-prep](../progress/2026-09/2026-09-16-sub-gpu-prep.md), [sub-gpuprep-port](../progress/2026-09/2026-09-16-sub-gpuprep-port.md))
- **The P-CAL spec-dec contamination ratifier is built.** The operator chose option (a) on 2026-09-16: caveat the E7c and EV-4c calibration numbers now. E7c math is **CONTAMINATED and INVALID**; 1528/1684 and 1485/1628 rows sit at confidence ≥ 0.999999. EV-4c code is **CONTAMINATED, size unmeasured** (0/820 and 2/817 rows saturated) and is demoted to a prior. RLVR code calibration, EV-5/EV-7 verifier promotion and the math ECE stability check are suspended until EV-CONF-2 reports. The standing re-baseline rule is spec-off runs only, or runs with placeholder tokens excluded. No historical number is edited. The operator applies it through `run_pcal_ratify_20260916.sh`; `CURRENT-CAMPAIGN` already marks EV-4c SUSPENDED. ([sub-pcal-ratify](../progress/2026-09/2026-09-16-sub-pcal-ratify.md), [CURRENT-CAMPAIGN](../handoffs/active/CURRENT-CAMPAIGN.md))
- **The MoE-spec `moe_spec_budget: 128` proposal lost its E8 gate.** The "E8-reseed/OP-19 gate" on the architect_critic registry proposal is resolved by operator ruling `ruling_op19_e8_chain_20260827` (root `1ee8bd7c`). The ruling retires the E8 chain and binds the reseed gate only at promotion. Registry integration is still not done. ([moe-spec handoff](../handoffs/active/kernel-champion-and-promotion.md#track-moe-spec-cpu-spec-dec-integration))
- **Batched MTP serving may not share the single-stream n-max optimum.** The Qwen3.8 np×depth grid re-collected at MTP n-max 8 on v9 comes out *below* the withdrawn n-max 4 grid at np≥2. Example: np8/2k 112.3 vs 157.3 t/s. This is a cross-session observation, and a same-window ABA is required before any cell ships. See [Inference Serving](inference-serving.md). ([gpu-candidates](../handoffs/active/model-evaluation-queue.md#track-gpu-candidates-surface-qwen38-update))

#### Open questions

- SL-4 (a ~32k long-context cell plus a sustained-C8 cell) is still unrun, so the external "DFlash2 −19% at sustained C8" contradiction is not yet adjudicated on our stack.
- Is multi-column MMVQ bit-identical to single-column? This cannot be determined from source, and there is no runtime MMQ/MMVQ switch (`GGML_CUDA_FORCE_MMQ` is compile-time only).
- Does the MTP n-max 8 < n-max 4 reversal at np≥2 survive a same-window ABA?

#### Sources

- [dflash2-block-drafter-experimental-build.md](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build): SL-1, SL-5 and DF2-8 run records, the DF2-RNG/DF2-2 ticks, and the SL-2 partial.
- [2026-09-16-sub-akfix.md](../progress/2026-09/2026-09-16-sub-akfix.md): the source-reading citations and the serial-exact confirmation protocol.
- [2026-09-16-sub-gpu-prep.md](../progress/2026-09/2026-09-16-sub-gpu-prep.md): the SL-2 estimator design and the finding that the counter is not exported.
- [2026-09-16-sub-gpuprep-port.md](../progress/2026-09/2026-09-16-sub-gpuprep-port.md): SL-2 excluded from the port because it touches loop code; GPU runner scripts not ported because they hardcode tmp builds.
- [2026-09-16-sub-pcal-ratify.md](../progress/2026-09/2026-09-16-sub-pcal-ratify.md): the E7c/EV-4c contamination amendment and the ratifier and wrapper tests.
- [CURRENT-CAMPAIGN.md](../handoffs/active/CURRENT-CAMPAIGN.md): the EV-4c suspension pointer.
- [moe-spec-cpu-spec-dec-integration.md](../handoffs/active/kernel-champion-and-promotion.md#track-moe-spec-cpu-spec-dec-integration): the OP-19 ruling note on the budget proposal.
- [gpu-candidates-surface-qwen38-update.md](../handoffs/active/model-evaluation-queue.md#track-gpu-candidates-surface-qwen38-update): the MTP n-max 8 grid observation.

### Compiled Update — 2026-09-08 (pm): production never ran the DFlash2 lane, so the champion's advantage here is partly a CAPABILITY and NO ratio exists — plus the measured DFlash2 serving ceiling

**Confidence: verified** — from the ratification artifact and the v9 qualification summary, cross-checked
against the frozen binary's own refusal to load the drafter.

#### There is no champion-vs-production ratio for Qwen3.8-27B + DFlash2, and there never was one

`artifacts/operator/ratify_v9_final_freeze_20260811.json` → `production_certification` records:

| field | value |
|---|---|
| `qwen36_27b_q8_dflash` | `lane_ineligible_acceptance_below_floor` |
| `dflash_kernel_capability` | `certified` |
| `dflash_lineup_enabled` | **`false`** |

Production v9 was frozen with the DFlash drafter **compiled in but deliberately NOT enabled** for the 27B —
acceptance was below floor at the time. This is the same lane compiled here on 2026-08-12 as *"the first case
where a large measured speedup and an ineligible acceptance rate co-exist, so the lane ships disabled"*; what
is new is the **downstream consequence for every comparison anyone will want to make**.

The v9 qualification summary (`gates.gpu_candidate_functional_observation`, itself stamped
`decision_grade: false`) carries GPU decode for **other roles only** — architect native MTP **53.359** tok/s,
coder (request_cap 0, no draft activity) **30.268**, worker vision **96.671**. None of them is this lane.

**Three independent reasons the denominator does not exist:**

1. **Different model.** The certification key names **Qwen3.6**-27B. Qwen3.8-27B replaced Qwen3.6-27B-MTP-Q8_0
   in production on 2026-08-20/21 — **nine days after** the 2026-08-11 freeze. The freeze's DFlash data
   predates Qwen3.8-27B's existence in production and cannot describe it.
2. **The frozen binary cannot load the drafter.** v9 rejects the DFlash2 GGUF outright —
   `wrong number of tensors; expected 81, got 58`. Production's ceiling for Qwen3.8-27B is **MTP self-draft**,
   not DFlash2. This is not a configuration difference; it is an architectural incompatibility.
3. **The lane was disabled by decision**, not omission — `dflash_lineup_enabled: false`.

> **The champion's advantage on this surface is partly a CAPABILITY, not a speed delta.** Anyone quoting a
> champion-vs-production ratio for Qwen3.8-27B + DFlash2 is quoting a number that was never measured, because
> production **cannot produce the denominator**.

**The generalisable rule.** When a challenger runs a lane the incumbent does not have, the honest comparison is
**incumbent at ITS own best** — its own concurrency sweep, its own supported speculative configuration — never
the incumbent forced through the challenger's recipe. Forcing it reports a **capability gap as a speed gap**,
which inflates the number and misdescribes what changed. Until such a measurement exists, the champion headline
stands **alone, as an absolute number, with no ratio attached**.

#### The measured DFlash2 serving ceiling, for the record

Champion `ef81196d5`, Qwen3.8-27B-Q8_0, MI210, DFlash2 (`draft_n_max=8`), canonical recipe, 3 launches per
point, residency proven on all 12: **79.25 tok/s at np=1**, 109.41 at np=2, 167.76 at np=4, **179.12
aggregate at np=8** (per-slot 79.25 / 54.70 / 41.94 / 22.39). **np=4 is the operating point** — 93.7% of peak
aggregate at ~42 tok/s per user. Detail, recipe and residency evidence:
[`docs/design/champion-max-performance-20260908.md`](../docs/design/champion-max-performance-20260908.md).

**Do not compare any of these to a `tg128` figure.** `llama-bench` cannot do speculative decoding at all, so
`tg128` understates this path by ~2.5× (31.0 vs 79.25 tok/s at np=1) — it is a valid kernel-vs-kernel A/B
surface and never an absolute rate. See [benchmark-methodology](benchmark-methodology.md).

#### Source References

- [autokernel-champion-aggregate.md](../handoffs/active/kernel-champion-and-promotion.md#track-autokernel-champion-aggregate) — the ratification fields as read, the three reasons, and PROD-BASE-1
- [champion-max-performance-20260908.md](../docs/design/champion-max-performance-20260908.md) — the measured DFlash2 serving table with its exact recipe
- [qwen38-27b-replace-qwen36.md](../handoffs/completed/mi210-serving-program.md#track-qwen38-27b-replace-qwen36) — the 2026-08-20/21 production swap that post-dates the freeze
- [dflash2-block-drafter-experimental-build.md](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build) — DFlash2's experimental-runtime contract and open gates

### Compiled Update — 2026-09-08: the DFlash2 serving-gate protocol absorbs the rtx6kpro wave — steps/s is the kernel metric, and two standing rules are re-scoped

**Confidence: verified** for the local rows and measured floors; `external` for the rtx6kpro-sourced datapoints, each flagged as the intake flags them (its own qualified tables and retracted anecdotes are kept distinct).

#### The metric first: verifier steps/s is the kernel property; tok/s is the product

- **SL-2 — put verifier steps/s in the serving keep gate.** `tok/s = steps/s × accepted/step`; only steps/s is a kernel property (already counted at `server-context.cpp:295` as `n_draft_verif_steps`). The keep gate (`loop/serving.py`) should emit sum-over-slots steps/wall beside `aggregate_tok_s`; our np4 floor 3.536% vs tg128 0.638% is mostly acceptance-trajectory variance — re-calibrate the floor on both; **keep the gate on steps/s, headline on tok/s**. Lands at a run boundary (it changes the calibrated metric).
- Mechanistic support from the same wave: the rtx6kpro intake's own observation that **serving verify forward-runs MMQ at M = 9..36 — a shape the loop never tunes** is the first mechanistic explanation of bench≠serving on our side (filed AK-H-SV-1/SV-2, live in run 29); seed 19's premise (verify runs MMQ at ne11 9..36) is the same shape measured on our GPU path. See [Hardware Optimization](hardware-optimization.md).
- **SL-1 — the unrun knob sweep.** `--spec-draft-n-max` {4,6,7,8} × `--spec-draft-p-min` {0,0.5} under the canonical np4 recipe, 1/2/4/8 in-flight, ≥5 alternating pairs, temp 0.6/seed 42; report `aggregate_tok_s` AND verifier steps/s. `p-min` has never been set on any GPU arm; external per-position acceptance decay says positions 6–8 carry 10–30%, and external S6 says a bandwidth-bound verifier LOSES tokens with shorter blocks — either answer is decision-grade. **n-max 7 makes the np1 verify batch exactly 8 = a confound-free test of seed 19's premise.**
- **SL-4 — serving-gate hygiene**: add one long-context cell (~32k prompt) and randomise arm order after any prefill-heavy arm (external: cc64 reads −15–20% after a 128k sweep; spec gain can collapse with context for some quants). Doubles as the **sustained-C8 cell** confronting the external "DFlash2 −19% at sustained C8 on Qwen3.8-27B" one-liner, which contradicts our DF2-5 +47.8% at 8 in-flight (external number is a different quant/engine/K — the cell adjudicates on our stack).
- **SL-5 — A/A control on the DF2-6 losslessness gate**: run the 12-prompt suite twice on the identical build and report the A/A pass distribution before 7/12 vs 5/12 is read (external identical-checkpoint control: 95.24 vs 90.69).

#### DF2-RNG: a shared verify-path cause, not a drafter defect

DF2-6's non-parity is drafter-blind — DFlash2 AND `draft_simple` fail at the SAME first-differing generation-token indices (34/216/238) — which points at the shared speculative-verify path. The external lead names exactly this shape: **"draft RNG entangled with acceptance RNG."** Check whether the drafter's sampling advances the target's RNG stream under `--spec-type draft-dflash`/`draft-simple` at temp 0.6. If confirmed it also explains the external "DFlash only valid at temp=0" claim: losslessness at temp>0 is a verify-path property on our stack, not a drafter-specific one.

#### RULE-RESCOPE: "spec-dec levers are a single-stream story" re-scoped to a three-regime concurrency rule (updated 2026-12-01)

The unqualified `fable5` lever-category rule (`handoffs/completed/mi210-serving-program.md:1129`, derived on GPU-MoE/gemma4-MTP) is contradicted outside GPU-MoE by external MTP (`+51.5%` at C1 → `+52.3%` at C32, flat), our own `DF2-5` (`+28.4% → +48.9% → +47.0% → +47.8%` over MTP across `1 → 2 → 4 → 8` in-flight with flat per-slot acceptance `0.6205 → 0.6294`), and retained `C27` serving evidence (`Q8-MULTICOL-GEMV-1`: `np=4` `71.03 → 77.82 agg t/s`, `+9.56%`; `pp16` `212.46 → 302.16 t/s`, `548.6 GB/s`). Replace the blanket single-stream claim with three explicit regimes (detail in [`rule-rescope-specdec-concurrency-20261201.md`](../repos/epyc-inference-research/docs/reports/rule-rescope-specdec-concurrency-20261201.md)):

- **(a) GPU-MoE / gemma4 & A3B MTP:** Single-stream / neutral-to-degrading at batch (`fable5` rule holds here) because verifying `np * (1 + X)` tokens widens the routed active-expert union across slots and saturates expert-MMQ/compute, while plain MoE aggregate scales directly (`408.3 t/s` @ `B=32`, `1548 t/s` @ `B=128`).
- **(b) Dense GPU block drafters (`Qwen3.8-27B Q8_0 + DFlash2`, `Inkling-2-Mini + DSpark`):** Weight-reuse arithmetic intensity scales cleanly across `np=1..8` when verify `M = np * (1 + X)` stays on multi-column/MFMA16 paths (`q8wv_multicol` removing the `M>8` cliff) and drafter/KV-copy overhead stays bounded (`Q8-MULTICOL-GEMV-1` `np=4 +9.56%`; `INK2` `np=4 n_max=3` `91.56 t/s` with `GGML_CUDA_AK_CPY_BATCH=1` vs `n_max=5` drop).
- **(c) CPU multi-stream MTP / DSpark (`E22` DDR5-5600):** Single-instance `np=1` MTP pays strongly on `E22` (`117.8–539.3 GB/s`; `Q38FN` 48T `+63.4%/+95.6%` at `d4k/d16k`), while multi-stream (`np > 1`, e.g. `DS41F np=4` `47.36 sum_slot`) hits a dual NUMA-bandwidth and MoE active-expert-union ceiling earlier than dense GPU weight-reuse.

#### The generalisation: a drafter is a per-model capability

DF2-QWOPUS (09-05 section below) measured that a base-trained DFlash2 drafter does not transfer to a fine-tune; the rtx6kpro qualified table independently shows DFlash2-7 SLOWER than MTP3 on GLM-5.3 despite its own digest claiming ≈2×. Both point the same way: **each model served at champion speed needs its own DFlash2-class drafter.** These are small (~2 GB) distillation heads from the frozen target — not pretrains — so the pipeline is a reusable capability (DF2-DRAFTER-CAPABILITY), and each new serving candidate gets its own scoping pass (DF2-QWOPUS: ~2–5 card-days on the single MI210, weighed against the free 1.5× the native MTP already gives).

#### Source References (2026-09-08, DFlash2 protocol)

- [`dflash2-block-drafter-experimental-build.md`](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build) — DF2-QWOPUS, SL-1/2/4/5, DF2-RNG, RULE-RESCOPE, DF2-DRAFTER-CAPABILITY; the DF2-5/DF2-6 measured record these ride on.
- [`docs/research-intake/rtx6kpro-20260907.md`](../docs/research-intake/rtx6kpro-20260907.md) — the §4.2/4.3/4.9/4.10 filings, §6.4 (RNG), §6.1 (single-stream rule), and the qualified-table contradictions.

### Compiled Update — 2026-09-05: a spec-decode drafter is model-specific — a base-trained DFlash2 head does NOT transfer to a fine-tune

**Confidence: verified** — single-stream llama-server measurements on the champion build (Q8_0, GPU),
draft acceptance read from the server's own slot timing.

Benchmarking **Qwopus3.8-27B-Flash** (a Qwen3.8-27B fine-tune, same `qwen35` arch, multimodal, ships a
native MTP head `blk.64.nextn.*`) against our champion's DFlash2 drafter produced a clean, generalizable
spec-decode lesson: **the drafter is bound to the target's output distribution, so a drafter trained on the
BASE model loses most of its acceptance on a FINE-TUNE of that base.**

| target + drafter | decode t/s | speedup | draft acceptance |
|---|---|---|---|
| Qwopus + its own native MTP | 45.5 | 1.50× | 0.590 |
| Qwopus + our base-trained DFlash2 drafter | 45.7 | 1.51× | **0.356 (does not transfer)** |
| (ref) Qwen3.8-27B + its DFlash2 | ~72 | 2.38× | high |

The DFlash2 drafter only matched MTP's throughput because a deeper draft (n-max 8) offset the higher miss
rate — the acceptance itself collapsed (0.356 vs the base's high). **Implication for production:** every
model we want to serve at champion speed needs its OWN DFlash2-class drafter; a base drafter is not a
shortcut for its fine-tunes. Raw (no-drafter) speed and coherence were identical to the champion, so the
gap is purely drafter quality, not the kernel. DFlash2/EAGLE drafters are trainable by distillation of a
small (~2 GB) head from the frozen target (tractable, ~card-days), tracked as DF2-QWOPUS in the DFlash2
handoff.

**Source**: [dflash2 block drafter experimental build](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build) (DF2-QWOPUS), [ak-rebuild progress 2026-09-04](../progress/2026-09/2026-09-04-ak-rebuild-20260828.md).

### Compiled Update — 2026-09-04: DFlash2 serving decode is set by the drafter and acceptance, not the target verify — kernel keeps on the verify path do not move it

**Confidence: verified** for the DFlash2 decode measurements and the np-concurrency aggregate;
observation-grade under the serving recipe, not a promotion.

The AutoKernel loop landed two kernel keeps that were decisively positive on batched-forward bench
surfaces (`+23.3%` and `+10.1%` on `dec-b4`) and measured their effect on the live DFlash2 serving
decode path: **71.22 t/s, acceptance 0.6427, 2.35× boost** on champion `445e93a8` — essentially
unchanged from 72.65 t/s on the prior champion and the 70.0 t/s DF2-5 baseline. **The kernel wins
on the target verify path did not move DFlash2 decode**, because DFlash2 decode throughput is set by
the drafter model plus per-round acceptance, not by the target verify GEMM the keeps optimized. A
speculative-decode gain must be measured on the spec-decode loop itself; a llama-bench surface
cannot drive it.

#### np4 aggregate throughput is the champion's DFlash2 operating point

The champion's canonical serving recipe pins DFlash2 on the 27B at **np4**, matching the DF2-5
concurrency grid (DFlash2 beats MTP at every in-flight count — +28.4% / +48.9% / +47.0% / +47.8% at
1/2/4/8, per-slot acceptance flat 0.62→0.66). Under the corrected per-request serving metric (sum of
each slot's own `predicted_per_second`), np4 aggregate throughput is **~157.8 agg-tok/s** — the
number that reproduces the DF2-5 np4 grid (~155) and that a serving keep must now beat. See
[Benchmark Methodology](benchmark-methodology.md) for why wall-clock aggregate understated this by
~30% and why the per-request metric is both tighter (A/A floor 3.5%) and accurate.

#### Source References (2026-09-04 DFlash2 serving decode)

- [AutoKernel rebuild program](../handoffs/active/autokernel-loop.md#track-autokernel-rebuild-program) — R23-42 (dec-b4
  keeps do not move DFlash2 decode), R23-43 (the serving recipe pins DFlash2 at np4).
- [DFlash2 decode measurement and the tg128 pivot](../progress/2026-09/2026-09-03-ak-rebuild-20260828.md).
- [Per-request np4 serving metric](../progress/2026-09/2026-09-04-ak-rebuild-20260828.md).
- [AutoKernel champion aggregate](../handoffs/active/kernel-champion-and-promotion.md#track-autokernel-champion-aggregate) — the DF2-5
  np-concurrency grid and the champion's DFlash2 serving standing (2.38× at acceptance 0.6501).
- [DFlash2 block drafter build](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build) — DF2-5/DF2-6 gate detail.


### Compiled Update — 2026-08-12: the per-request surface is one field wide, and a 2.458× lane can still be ineligible

**Confidence: verified** — read from the v9 qualification evidence map and the DFlash lineup-gate ratification, not from source-file presence. Where a field exists in the kernel source but is not reachable from a request, that is recorded as *unexposed*, not as available.

#### One knob, and the rule that produced that answer

Frozen `production-consolidated-v9` exposes exactly one request-local speculative parameter:
`speculative.n_max`. Its contract is fully specified — `0` disables drafting for that request, a
positive value caps the launch-configured maximum, an over-large value clamps rather than raises,
omission restores the launch default, and slot reuse does not leak the previous request's cap.
Every other speculative field (`n_min`, `p_min`, `type`, and the n-gram parameters) is **present in
the source and not wired to the request path**.

The generalisable rule is the one the audit had to apply to get that answer: *a field's presence in
the kernel source is not evidence that a request can set it.* The check that settles it is whether
the request parser writes the field, not whether the struct declares it. Anything written on the
assumption that the other fields are per-request tunable is wrong on v9.
([`v9-kernel-per-request-speculative-params.md`](../handoffs/active/kernel-champion-and-promotion.md#track-v9-kernel-per-request-speculative-params))

**Provenance amendment (2026-09-14, noninf sweep).** *Confidence: verified* — re-read at the frozen v9 tip
`0db32c06e3e5`: the parse is `server-schema.cpp:205-207`, the clamp `server-schema.cpp:542-547`, and a second
`min` at `server-context.cpp:437`; the fact is registry-pinned under
`speculative_decoding_policy.runtime_switchability` (`d28ab833` / `a1d36daf`). SW-4 confirmed the statement
above needs no correction, but it falsified the **v8-era half** of SW-1 for a reason worth stating once: the
`#if 0` boundary that made a field unreachable **moved between v8 and v9**, so a switchability claim is a
property of a specific kernel hash and **must never be restated without one**. Sources:
[`speculative-decoding-mtp-refresh.md`](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh) (SW-1/SW-4),
[`progress/2026-09/2026-09-14-noninf-backlog.md`](../progress/2026-09/2026-09-14-noninf-backlog.md), and the
frozen kernel tip `0db32c06e3e550065b78311a6031ef3dd2c4f27c`.

#### A lane can be capability-certified, materially faster, and still ineligible

The Qwen3.6-27B Q8 DFlash lane is the sharpest case the v9 freeze produced. It is
capability-functional, and it is **2.458× faster overall with every prompt class at ≥2.149×** — and
it is **disabled in production**, because pooled acceptance measured **35.954%** against a ratified
**60%** floor (`P-DFLASH-LINEUP-1`). The gate is on acceptance, not on throughput, so the speedup
does not buy an exemption; the lane's exclusion also did not block the v9 release itself.

This is worth holding next to the DSpark result on the same kernel, which is the inverse shape:
DSpark's Q8 `-np 1` lane passes exact cap-0/cap-3 parity (cap 3: **18 drafted / 9 accepted**, α ≈
0.50) and is *certified but slower* in preliminary observation, while the IQ3_XXS pair reaches
**59.70% acceptance** (67 drafted / 40 accepted) — just under the same 60% floor — and still decodes
**−4.52%** slower than cap 0 (4.61014 vs 4.82846 t/s, one dirty-host repetition). Across three lanes
on one kernel, acceptance rate and end-to-end speed do not co-vary in a way that would let either
one stand in for the other.
([`v9-kernel-per-request-speculative-params.md`](../handoffs/active/kernel-champion-and-promotion.md#track-v9-kernel-per-request-speculative-params),
[`deepseek-v4-flash-0731-dspark.md`](../handoffs/completed/deepseek-v4-flash-0731-dspark.md))

#### RETRACTED, and carried here because this page still cited the pre-retraction reading: the `ngram-mod` 2.80×

The **2.80× CPU-decode gain attributed to `ngram-mod`** (Qwen3.6-35B-A3B, 24.92 → 69.89 t/s at 14,059 tokens, acceptance .505 → .755) is a **measurement artifact and the real gain is approximately zero**. The mechanism is worth stating precisely because it generalises to every context-drafter: the benchmark replayed *the same prompt* against a *warm server*, so `ngram-mod` was copying its own previous answer back out of retained context — draft length inflated 3.58 → 15.88 and acceptance went to **1.000**, which is the tell. A confirmatory re-run with **three distinct prompts per repetition** measures **−4.2% to +1.3%**, and `ngram-mod` *alone* costs **23–31%**.

The rule: **never bench a context-drafter by repeating one prompt.** An acceptance rate that approaches 1.0 is not a good result, it is a self-copy alarm. The recurrence is logged as `INC-20260731-warm-server-repeat-prompt-recurrence`.

Two consequences must not be conflated, because the sources are explicit that they are independent:

- The instruction to *fold the ngram result into the production recipe* is **cancelled**; no `acceleration.spec_type` field is to be added.
- **Retracting the speedup does not retract the recipe.** The composed `ngram-mod,draft-mtp` lane remains production by standing operator decision, carried for its repetitive-context upside at an accepted **≈ −1.6%** ordinary-text cost — not because of the 2.80×.

This page's 2026-07-16 subsection below still reports the pre-retraction `ngram-mod` speed signals (+18.9% on repetitive JSON, +50.6% on Gemma-4 with reasoning off) with only a quality caveat. **Read those numbers through this retraction**: they share the repeated-prompt exposure, and the corrected reading is the three-distinct-prompt one. The single source of truth for the deployed recipe is the `speculative_decoding_policy` block at the top of `epyc-inference-research/orchestration/model_registry.yaml` — link to it, do not restate it (this paragraph included).
([`numa-placement-defect-20260730.md`](../handoffs/active/numa-placement-and-contention.md#track-numa-placement-defect-20260730),
[`numa-topology-cutover-resume-20260730.md`](../handoffs/active/numa-placement-and-contention.md))

#### Still not measured

The matched comparison that would have settled the standardized 6.97 GB Q2_K/Q8_0 sidecar against
the 10.9 GB control — same target, prompts, request shape and host, reporting throughput, acceptance
and exact token parity — **was never run**. The operator retired DeepSeek V4 Flash local testing on
2026-08-26 and the 265 GiB model directory was deleted, so this is a historical unmeasured fork, not
an open experiment. The wiki should not infer a preference between its old sidecar arms.
([`deepseek-v4-flash-0731-dspark.md`](../handoffs/completed/deepseek-v4-flash-0731-dspark.md))

#### Source References (2026-08-12)

- [`v9-kernel-per-request-speculative-params.md`](../handoffs/active/kernel-champion-and-promotion.md#track-v9-kernel-per-request-speculative-params) — the one-field surface, its clamp/reset/slot-isolation contract, and the unexposed-field list.
- [`deepseek-v4-flash-0731-dspark.md`](../handoffs/completed/deepseek-v4-flash-0731-dspark.md) — DSpark Q8 and IQ3_XXS acceptance/throughput pairs, and the retired matched sidecar comparison.
- [`progress/2026-08/2026-08-11.md`](../progress/2026-08/2026-08-11.md) — the DFlash lineup-gate certification numbers in their promotion context.
- [`numa-placement-defect-20260730.md`](../handoffs/active/numa-placement-and-contention.md#track-numa-placement-defect-20260730) — the `ngram-mod` 2.80× retraction, its self-copy mechanism, and the corrected three-distinct-prompt figures.
- [`numa-topology-cutover-resume-20260730.md`](../handoffs/active/numa-placement-and-contention.md) — the cancelled P2-5 fold-into-production instruction and the recipe-survives-the-retraction distinction.

### Compiled Update — 2026-08-11

#### DSpark is production-safe on the validated serial lane, not yet a throughput win

**Identity correction.** `draft-dspark` is the speculation mode, while `dflash` is the sidecar's
GGUF architecture and shared model backbone. DSpark specializes that backbone with an anchor-first
block layout and a semi-autoregressive Markov head; it does not introduce a `dspark` GGUF
architecture. It remains distinct from the target's MTP/NextN tensors and still requires a separate
target-locked sidecar.

The 2026-08-09 pre-port assessment below is now historical. Upstream had already merged the generic
DSpark speculator, the DeepSeek-V4 graph, and two required quantized-reshape fixes. EPYC therefore
performed a dependency-aware manual forward-port onto exact frozen v8 rather than implementing a
new architecture or blindly cherry-picking conflict-heavy patches. The repaired candidate passed
the complete CPU/HIP promotion procedure and is frozen as `production-consolidated-v9` at
`0db32c06e3e550065b78311a6031ef3dd2c4f27c` (binary 10125); v8 remains the rollback anchor.

The validated boundary is deliberately narrow. A production-named Q8 target run at `-np 1` emitted
the same 16 token ids with request-local cap 0 and cap 3. Cap 0 drafted nothing; cap 3 drafted 18 and
accepted 9. The candidate uses a serial target verifier for greedy recurrent targets because the
parallel verifier reproduced the upstream quantized-target parity defect. Multi-slot DSpark remains
rejected at launch pending the separate speculative-cache defect. The serial correctness fallback
was slightly slower in preliminary observations, so v9 establishes capability and parity, not a
DSpark speed claim.

The lower `UD-IQ3_XXS` target is present as a four-shard, checksum-verified research artifact
(104,207,848,032 bytes). Its routed experts are materially requantized, unlike the Q8 artifact's
MXFP4-preserving expert tensors. A bounded production-v9 CPU pair at `-np 1`, nominal 2,048 context
and 64 completion tokens preserved exact cap-0/cap-3 token parity. Cap 3 drafted 67 and accepted 40
(59.70%) but decoded at 4.61014 t/s versus 4.82846 t/s with cap 0, or 0.95478× (−4.52%). This is
one dirty-host repetition with the resident stack online: useful preliminary evidence that DSpark is
active and parity-safe on IQ3, but not a claim-grade throughput or quality result.

A standardized comparison sidecar was acquired from
[`alessandrobologna/DeepSeek-V4-Flash-DSpark-Drafter-GGUF`](https://huggingface.co/alessandrobologna/DeepSeek-V4-Flash-DSpark-Drafter-GGUF)
at pinned revision `0c8f204aa30677da13c234b4e929212d5d5a0b8c`. The selected
`DeepSeek-V4-Flash-DSpark-Drafter-Q2_K-Q8_0-dflash.gguf` is expected to be 6,971,242,976 bytes with
publisher SHA-256 `232dd3c3dc3f7082d242e8700940feedc85f6b65cf2991fd35be0a66dad3efa0`.
Its manifest reports 81 tensors (F32 45 / F16 2 / Q8_0 25 / Q2_K 9), block size 5 and target layers
`[41,42,43]`. The local file is exactly 6,971,242,976 bytes and its SHA-256 matches the publisher
value; no incomplete transfer remains.

The existing 10,896,057,440-byte control also has 81 tensors, block size 5 and the same target
layers, but its actual composition is MXFP4 9 / F32 41 / Q8_0 25 / BF16 6. Thus the filename
shorthand “Q8_0” does not make it a uniform Q8 drafter. Its useful next test is a matched
target/prompt/request/host comparison reporting
throughput, acceptance and exact token parity against this existing control.

#### Source References (2026-08-11)

- [`deepseek-v4-flash-0731-dspark.md`](../handoffs/completed/deepseek-v4-flash-0731-dspark.md) — historical dependency closure, production boundary, Q8 parity and IQ3 artifact identity.
- [`v9-kernel-per-request-speculative-params.md`](../handoffs/active/kernel-champion-and-promotion.md#track-v9-kernel-per-request-speculative-params) — request-local cap contract, qualification gates and frozen v9 evidence map.
- [`progress/2026-08/2026-08-11.md`](../progress/2026-08/2026-08-11.md) — session-level promotion, certification, stack-restoration and acquisition record.
- [`ratify_v9_final_freeze_20260811.json`](../artifacts/operator/ratify_v9_final_freeze_20260811.json) — operator-ratified production identity and rollback boundary.
- [`IQ3 DSpark quick-pair receipt`](https://github.com/pestopoppa/epyc-inference-research/blob/main/data/deepseek-v4-flash/iq3-dspark-quick-20260811T063729Z/summary.json) — exact tokens, throughput, acceptance, host caveat and cleanup proof.

### Compiled Update — 2026-08-09

#### DSpark is a distinct draft type, not an MTP variant — and the framework already fits it

DeepSeek shipped **DSpark** with DeepSeek-V4-Flash-0731, replacing naive MTP. Three facts,
each verified directly against the frozen production tree on 2026-08-09:

1. **The `deepseek4` architecture is already in production.** `LLM_ARCH_DEEPSEEK4` sits at
   `src/llama-arch.cpp:81` in `production-consolidated-v8`, landed by **upstream PR #24162**
   (`8c146a836`), not by our out-of-tree port. Verified with
   `git log -S"LLM_ARCH_DEEPSEEK4" -- src/llama-arch.cpp`.
2. **The spec-decode framework has ten types and DSpark is not among them.**
   `common/common.h:170-181` enumerates `DRAFT_SIMPLE`, `DRAFT_EAGLE3`, `DRAFT_MTP`,
   `DRAFT_DFLASH`, four NGRAM variants, and `DRAFT_TREE`. `--spec-type` and `--spec-draft-n-max`
   already exist as CLI args (`common/arg.cpp:3861,3935`). The delta to support DSpark is one
   enum member plus loader and verify path — the `DRAFT_DFLASH` integration (`d1b34251b`,
   PR #22105) is the closest precedent.
3. **DSpark ≠ MTP/NextN, and the distinction is load-bearing.** DSpark ships as a **separate
   sidecar GGUF** (~10.9 GB at Q8_0), not as tensors inside the quant. A V4 GGUF carrying
   `deepseek4.nextn_predict_layers` metadata therefore provides *no* DSpark capability. Reading
   NextN metadata as "MTP present, so the newer drafter is available" is the trap here.

> **Superseded scope note (2026-08-11):** upstream DSpark and DeepSeek-V4 support already existed;
> the final work was a dependency-aware forward-port, and the result is summarized above.

**Generalizable lesson**: when a vendor renames or replaces its drafting algorithm, check the
engine's *draft-type enumeration*, not the model's architecture support. Arch support and drafter
support are independent axes — we had the first and lacked the second, and the handoff that
tracked them as one thing scoped a multi-thousand-line port for what is a small integration.

Vendor-claimed uplift is ~1.9× decode at `--spec-draft-n-max 3` with ~10 GB extra residency.
Unverified locally; per `feedback_measure_alpha_before_specdec_investment`, acceptance rate α must
be measured before any conclusion, and the n-max default must be swept rather than accepted.

#### Source References (2026-08-09)

- [`deepseek-v4-flash-0731-dspark.md`](../handoffs/completed/deepseek-v4-flash-0731-dspark.md) — retired successor handoff; historical Phase 2 scope for `DRAFT_DSPARK`
- [`deepseek-v4-flash-cpu-port.md`](../handoffs/completed/deepseek-v4-flash-cpu-port.md) — closed predecessor; §"CLOSURE — 2026-08-09" records the upstream supersession
- [`progress/2026-08/2026-08-09.md`](../progress/2026-08/2026-08-09.md) — the disk-reclaim session that surfaced the finding
- Direct source reads in `/mnt/raid0/llm/llama.cpp` @ `67a433bf4`: `src/llama-arch.cpp:81`, `common/common.h:170-181`, `common/arg.cpp:3861,3935`
- [Quantization](quantization.md) — the MXFP4-expert quant behaviour that makes V4 Q8 only 7 GB larger than Q4

### Compiled Update — 2026-07-24

#### GPU spec-dec depth per architect candidate + batching interaction (2026-07-20→24)

**Per-model MTP draft depth reconfirms the "MoE saturates early, dense goes deeper" pattern from a fourth data point (GPU, MI210, v7).** The architect-candidate GPU bench swept `{spec none, draft-mtp n-max 1..4}` for the three GPU-fitting architect candidates and pinned each to its measured optimum: **Qwen3.5-122B-A10B UD-IQ2_M (large-active MoE) → n-max 2**; **Qwen3.6-27B-dense Q8 → n-max 4**; **Qwen3.6-35B-A3B Q8 (small-active MoE) → n-max 4**. Inheriting one model's setting onto another cost ~29% throughput — reconfirming the standing invariant that spec-dec depth (like reasoning-effort levels and repetition-penalty fences, see [Cost-Aware Routing](cost-aware-routing.md) and [Quantization](quantization.md)) must be certified **per (model, quant)**, never inherited or applied at the role level. MTP itself is a clean, unconditional **+32% at single-stream** for the 122B-IQ2 arm (58 vs 44 t/s) — never omit it; run it at max-opt before probing any other lever. [architect-model-selection-bench](../handoffs/active/model-evaluation-queue.md) §Run protocol, [architect-bench-runbook](../docs/reference/architect-bench-runbook.md) §3

**Batching (`-np`) and spec-dec depth interact, and the interaction is architecture-dependent, not universal — the "don't batch long-context" rule from the 122B-IQ2 arm does NOT transfer to the other two candidates.** Extending the initial 122B-IQ2-only np×context sweep to all three architect candidates (each at its own max-opt MTP depth) found throughput ranking **A4 (35B-A3B small-MoE) ≫ A3 (27B-dense) > A1 (122B-IQ2 large-MoE)** at every batched operating point, and that **A1 alone** shows both a universal np=2 dip and a long-context batching collapse (net-negative at a 32k-token budget). A3 and A4 both batch robustly (2.2–3.4×) across every measured budget up to 32k. A spec-dec+batching router rule tuned on one model — even the architect candidate — therefore cannot be assumed to generalize to sibling models on the same kernel; see [Hardware Optimization](hardware-optimization.md) for the full cross-architecture surface and per-arm router rules. [reasoning-effort-levels](../handoffs/active/context-and-token-economy.md#track-reasoning-effort-levels) §TB-6-exec

### Compiled Update — 2026-07-20

The dominant new result: **every production target already ships a near-free embedded/native MTP head that beats any separate-drafter scheme**, so the straightforward external GPU-drafter lanes are measured dead. The surviving redesign is a *quant-asymmetric same-model* self-spec (aggressive-IQ GPU drafter + high-quant CPU verifier). Confidence: `verified`/measured for the drafter economics and DR-0 self-spec numbers (observation-grade under `P-GPU-1`); `inferred` for the K28 kernel design.

#### Key Findings (2026-07-20)

- **v7 banks correctness-verified, runtime-gated-off spec-dec wins** (observation-grade): HIP per-decode graph capture **+25%** worker spec-dec (A4B MoE) / +4–14% base decode, and MMVQ→MMQ small-batch verify-dispatch **+17.4%** MTP-verify / **+31.7%** gemma-31B. K7 root-caused the Q4 spec-dec graph regression to **VERIFY-side thrash** (verify batch = n_drafted+1 varies with acceptance → warmup resets), NOT the draft loop; the Lever-A shape-aware graph key measured NEUTRAL and was not landed. The onegraph single-graph fold is DEFERRED (K1: the gemma4 `is_mem_shared` drafter warm-up is already zero-drafter-compute → no CPU win). Worker default is one combined `ngram-mod,draft-mtp` server. ([gemma-challenge-kernel-techniques-v7](../handoffs/active/rocm-kernel-authoring.md#track-gemma-challenge-kernel-techniques-v7))
- **External GPU-drafter lanes are measured dead; native MTP dominates.** Stage-1 (CPU target + MI210 external drafter) = 0.915× decode despite usable acceptance; Stage-2 co-resident = 0.355× (external) / 0.948× (native MTP) vs GPU no-spec. The DR-1 break-even model shows external lanes failed even at α=1.0 → the blocker is **overhead/control cost, not acceptance**; any future lane must satisfy `E(α,K) > F(K)+H(K)` on paper first. ([gpu-drafter-control-redesign](../handoffs/completed/gpu-drafter-control-redesign.md), [mi210-big-model-and-acceleration-roadmap](../handoffs/completed/mi210-serving-program.md#track-mi210-big-model-and-acceleration-roadmap))
- **Quant-asymmetric same-model self-spec is the surviving redesign.** Aggressive-IQ drafter on GPU + high-quant verifier on CPU is N5-free (identical vocab/M-RoPE/GDN) and the CPU verify launders quality. DR-0e.2 (observation-grade): 122B Q4-CPU verifier + 122B-IQ2-MI210 drafter, **K2 = 1.61× (alpha 0.90)**, 28/28 quality, output byte-stable vs CPU baseline; K2 chosen over K4 (only +3.85%, alpha 0.787). New server telemetry now separates `F(K)` verify work (K2: 33.7s) from `H(K)` coordination (0.66s). Default-off research lane, `P-GPU-1`-gated. ([quant-asymmetric-self-spec-serving-design](../docs/reference/quant-asymmetric-self-spec-serving-design-2026-07-20.md), [gpu-drafter-control-redesign](../handoffs/completed/gpu-drafter-control-redesign.md))
- **GLM native-MTP repaired** (post-candidate `12a292f0c`): 5.33 t/s vs 2.49 no-spec, alpha 0.933 (376/403 accepted) — available-not-required, since the reviewer route is decoupled from v7 finalization. ([v7-promotion](../handoffs/completed/v7-promotion.md))
- **K28 GDN long-prefill fused-chunked kernel — CLOSED NO-GO 2026-08-11:** governed direct attribution measured GDN at 15.40% / 14.65% / 12.18% of summed kernel time at 2K/8K/32K; even an optimistic 4× op speedup caps full-model gain at 11.55% / 10.99% / 9.14%. That fails the requirement to materially beat higher-EV alternatives, so no prototype is warranted. The design and K>1 snapshot invariants remain reference material. ([K28 closeout](../handoffs/completed/k28-fused-chunked-gdn-kernel-research.md), [progress 2026-07-20-k28](../progress/2026-07/2026-07-20-k28-fused-gdn-kernel-research.md))

#### Open Questions (2026-07-20)

- Is there any external / adaptive-K / cascade drafter *control* design that beats native MTP, or is native MTP the terminal answer on this stack?
- Does the K2 quant-asymmetric self-spec lane survive broader task-class admission + a production-named `P-GPU-1` certification?
- Does a real fused GDN chunked-recurrence kernel raise the K28 full-model ceiling (needs direct ROCm profiler attribution, currently unavailable)?

#### Source References (2026-07-20)

- [gemma-challenge-kernel-techniques-v7.md](../handoffs/active/rocm-kernel-authoring.md#track-gemma-challenge-kernel-techniques-v7) — HIP-graph spec-dec wins, K7 verify-side thrash, onegraph deferral.
- [gpu-drafter-control-redesign.md](../handoffs/completed/gpu-drafter-control-redesign.md) — external-drafter lanes dead; quant-asymmetric self-spec redesign + DR-0/DR-1.
- [quant-asymmetric-self-spec-serving-design-2026-07-20.md](../docs/reference/quant-asymmetric-self-spec-serving-design-2026-07-20.md) — K2 lane design + F(K)/H(K) telemetry.
- [mi210-big-model-and-acceleration-roadmap.md](../handoffs/completed/mi210-serving-program.md#track-mi210-big-model-and-acceleration-roadmap) — Axis-B drafter economics, native-MTP dominance.
- [k28-fused-chunked-gdn-kernel-research.md](../handoffs/completed/k28-fused-chunked-gdn-kernel-research.md) + [progress 2026-07-20-k28](../progress/2026-07/2026-07-20-k28-fused-gdn-kernel-research.md) — fused GDN design and measured no-go closeout.
- [gpu-acceleration-path.md](../handoffs/completed/mi210-serving-program.md#track-gpu-acceleration-path) — GPU as the natural habitat for recurrent-model speculation (DFlash/DDTree).


> **2026-06-26 v6 cutover note (top-of-page banner).** The production EPYC inference stack was cut from a TWO-kernel setup (v5 llama.cpp + a SEPARATE ik_llama.cpp binary used ONLY by the gemma worker) onto ONE kernel: **production-consolidated-v6** (canonical tree `/mnt/raid0/llm/llama.cpp`). v6 = upstream llama.cpp framework + native MTP/NEXTN speculative decoding + our forward-ported CPU kernels + **ik_llama's iqk AVX-512 GEMM kernels** integrated into the fork (runtime-gated by env `GGML_IQK=1`). **ik_llama.cpp is FULLY DEPRECATED — no second binary.** The historical "Gemma 4 MTP Drafter" sections below (2026-05-06 → 2026-05-16) describe the now-superseded ik_llama PR #1744 path; they are preserved verbatim as the measurement/decision record and carry inline `2026-06-26 v6 cutover` notes pointing to the replacement mechanism. Cutover STATUS: "v6+iqk cutover executed 2026-06-26: registry/launcher/governance config converged (all no-inference gates green, 174 promotion-gate tests pass), canonical binary built; **live throughput + garbage verification PENDING** (operator deploy gate)." Do NOT read any number below as verified v6 production throughput. Tracking: [`handoffs/completed/v6-iqk-promotion.md`](../handoffs/completed/v6-iqk-promotion.md).

### Compiled Update — 2026-07-29: verifying a draft/MTP head is a weight-map question, never a config question

**Confidence**: verified — every claim below is a direct artifact read (weight
maps, tensor counts, byte-level hashes) rather than a reported number.

#### `config.json` is UNSOUND for verifying a fine-tune's architecture

One checkpoint retains `"mtp_num_hidden_layers": 1` while shipping **zero** `mtp.*`
weights. A config-level check therefore reports the MTP head "preserved" and is
**wrong**. A second checkpoint in the same sweep is missing **785 `mtp.*`
tensors** relative to upstream while its config still declares the head. The
reusable rule: **any capability claim about an HF fine-tune** — MTP head, draft
head, vision tower, tied embeddings — **must be verified against
`model.safetensors.index.json`** (or GGUF tensor counts), never against
`config.json` alone. This is the same failure family as the standing
tensor-count-not-file-size rule below: a declared property is not a shipped
property.
[`speculative-decoding-mtp-refresh.md`](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh) §2026-07-29 Stage-4

#### The two durable artifact facts for the KAT-Coder-V2.5-Dev candidate

- **Tokenizer is byte-identical to the deployed frontdoor** — `sha256
  5f9e4d49…cb42` on `tokenizer.json`, with matching `vocab.json` / `merges.txt`.
  The **exact-tokenizer precondition for speculative decoding is therefore
  SATISFIED** and needs no re-derivation.
- **The MTP head is REMOVED**: `mtp_num_hidden_layers` 1→0 and **zero**
  `nextn`/`mtp` tensors across **31,333 weight-map entries**. That is a
  **regression versus our live frontdoor GGUF**, which carries `blk.40.nextn.*`.
  Adopting this checkpoint in the frontdoor lane would silently drop the
  native-MTP path — a spec-dec loss **no quality bench would surface**.

[`speculative-decoding-mtp-refresh.md`](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh) §2026-07-29 Stage-4

#### The GGUF header gate, restated

For the Qwen3.6-27B family the MTP presence test is a **24-byte ranged header
read**: tensor count **851 = no MTP, 866 = MTP** (the +15 being the
`blk.64.nextn.*` block), corroborated by the KV key
`qwen35.nextn_predict_layers`. **File-size reasoning is unsound** — one
fine-tune's Q4_K_M is 722 MB *smaller* than our non-MTP Q4_K_M and still has MTP.

#### MTP is not a fine-tune feature — hold it constant across arms

At byte level, one fine-tune's entire 451 MB layer-64 block is **identical** to
our local MTP Q8_0 artifact, as are `token_embd.weight`, `output.weight` and
`output_norm.weight`; the differing set is exactly the **256 LoRA target
modules** (r=64, α=128, merged scaling 2.0), and a control tensor genuinely
differs, so the offset arithmetic is sound. Consequences: MTP must be held
constant across arms rather than credited to the fine-tune; the mismatch is a
genuine **co-trained-head versus modified-trunk** problem, predicted worst on
exactly the early tokens the fine-tune targets; and the reported accept-lengths
are statistically indistinguishable from base. A related hazard: our two local
Q4_K_M artifacts are **not a clean pair** (different quantizer recipes, the MTP
one being the *smaller* file), so any MTP-vs-non-MTP benchmark on those two is
confounded.

The zero-delta half of that byte-level result is independently useful: ~600
non-LoRA tensors are **exactly** zero-delta, which makes them a free measurement
of the Q8 dequant noise floor for any GGUF weight-delta geometry probe — the
quantity that decides whether such a probe is trustworthy at all.
[`architect-model-selection-bench.md`](../handoffs/active/model-evaluation-queue.md) §zero-inference weight-delta geometry

**✅ 2026-08-12 — the probe executed, and ThinkingCap's tensor topology names its own lineage.**
Auditor-verified against the raw 401-row tensor JSONL, the noise-floor control above resolved to a
**~3,150× signal/noise separation** (256 real LoRA-delta tensors vs a ≤2.7e-9 RMS/element residual
on the rest), confirming GGUF delta-geometry is trustworthy at Q8 for this class of probe. The
lineage statistic drifted as flagged as a risk above: `p(L)` sits at ~0.45 rather than near 0, but
this is a scale artifact (`p(L) = cos(L)·r(L)`, and `r(L)` runs 43–145× because Fable-Fusion's edit
dwarfs ThinkingCap's LoRA) — `cos(L)` stays ≤0.011 and flat across all 64 layers, confirming
ThinkingCap and Fable-Fusion are genuinely independent edits off stock. **`cos(L)` is the lineage
discriminator; `p(L)` is not safe to read standalone.** A second finding is specifically MTP-relevant:
ThinkingCap carries 15 extra `blk.64.*` tensors that are name-identical to the MTP checkpoint's
rather than to plain stock, so **ThinkingCap's tensor topology descends from the MTP checkpoint
lineage**, not from a plain-stock conversion. Observation-grade; does not itself authorize any
model/role action.
[`architect-model-selection-bench.md`](../handoffs/active/model-evaluation-queue.md) §zero-inference weight-delta geometry, [`progress/2026-08/2026-08-12.md`](../progress/2026-08/2026-08-12.md) §Weight-delta geometry probe EXECUTED

#### Do not bundle a spec-dec variant into a quality A/B

If a coder-role quality A/B is ever authorized, the MTP variant of the candidate
must be **excluded**: a base-trunk MTP head on a fine-tuned trunk is a separate,
unmeasured question, and including it confounds the quality axis with a spec-dec
axis.
[`multi-file-coding-completion-capability.md`](../handoffs/active/benchmark-suites.md#track-multi-file-coding-completion-capability) §2026-07-29 rider

#### Relevance is asymmetric between planes

For the hybrid-attention family in this sweep, MTP is real on the MI210
(measured optimum **53.1 t/s at `--spec-draft-n-max 4`, 1.82×**) while the CPU
plane is **architecturally foreclosed** (48 of 64 layers are Gated DeltaNet;
0.56× measured on the sibling). "MTP" appearing in a filename must never read as
a reopen trigger for the parked CPU handoff.

#### Source References

- [`speculative-decoding-mtp-refresh.md`](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh) — the `config.json`-is-unsound rule; KAT-Coder tokenizer hash and removed MTP head; GGUF header gate (tensor count, not file size); byte-level ThinkingCap MTP identity; CPU/GPU relevance asymmetry
- [`architect-model-selection-bench.md`](../handoffs/active/model-evaluation-queue.md) — the zero-delta non-LoRA tensor set as a dequant noise-floor control for weight-delta geometry; MTP held constant across bench arms; the EXECUTED probe's ~3,150× signal/noise separation, `cos(L)` vs scale-confounded `p(L)`, and ThinkingCap's MTP-lineage tensor topology
- [`multi-file-coding-completion-capability.md`](../handoffs/active/benchmark-suites.md#track-multi-file-coding-completion-capability) — the exclusion of the MTP variant from any authorized quality A/B

### Compiled Update — 2026-07-31: production was NOT running the operator's composed recipe, and the naive fix would have been worse than the bug

**Confidence: verified** — every commit, tensor/config fact, and sweep number below is a direct
artifact read or a measured run with a persisted summary file.

#### The gap: a sidecar key nothing read

**The operator's standing decision is the composed recipe `--spec-type ngram-mod,draft-mtp`** (see
the "Timing note" above this section). Since epyc-inference-research commit `2370025f`
(2026-07-19), the launcher instead emitted `--spec-type draft-mtp` **alone**: that commit reverted
`spec_type` and moved the composed value into a sidecar key, `ngram_candidate_spec_type`, that
nothing in the launch path read. An earlier audit pass had already fixed the *research* registry —
but the stack does not compile from that file. The real source is the **lean**
`epyc-orchestrator/orchestration/model_registry.yaml`, which still carried `draft-mtp` on six
entries, both sidecar keys, and a stray, undiscussed fourth variant, `spec_type: ngram-simple`, on
`qwen36_q8_0` — the model backing **both** `frontdoor` and `coder_escalation`.

#### The naive fix would have made things strictly worse

`stack_priors.py` tested `spec_type_prior == "draft-mtp"` by **exact string equality**. Simply
writing the composed value `"ngram-mod,draft-mtp"` into the registry — without touching that test —
would have **failed** the equality check and fallen through to the **DISABLED** speculation branch:
`frontdoor` and `architect_general` would have launched with **no speculation at all**, strictly
worse than the `draft-mtp`-alone status quo the fix was meant to repair. This is the second
compounding fault; the first pass to fix production would have introduced a regression, not a
repair. Fixed with a membership test (epyc-orchestrator `2874ed73`); the registry data itself was
corrected in `6390b871`. **Verified after both fixes**: the launcher emits `ngram-mod,draft-mtp` for
`frontdoor` / `worker_general` / `architect_general`, and `enabled=False` for
`ingest_long_context`. `stack_change_pipeline check` went from **42 errors → 2**, both remaining
errors being live-process drift (orchestrator API :8000, whisper :9000), not configuration.

#### Mechanism findings that generalize past this one incident

- **`--spec-draft-n-max` is a soft budget, not a cap, under a composed recipe.** Mean accepted run
  length measured **2.36–2.67 at `n_max=2`** — i.e. the composed recipe routinely accepts *more*
  tokens per round than the configured max, because `ngram-mod` and `draft-mtp` are two independent
  proposers feeding one acceptance loop. Any policy written on the assumption that `n_max` bounds the
  draft is wrong under composition.
- **`ngram_mod_n_max` is a separate, independent knob**, untouched by the `--spec-draft-n-max` sweep
  below — the two proposers' depth budgets do not share a control.
- **Acceptance-rate dilution under a composed recipe is expected, not a fault.** `draft_n` counts
  proposals from **both** proposers, so the reported acceptance rate is mechanically lower than a
  `draft-mtp`-alone run of the same model. An acceptance gate calibrated on draft-mtp-alone numbers
  will wrongly reject a correctly-configured composed setup; any such gate must declare which recipe
  it was calibrated against. See [Benchmark Methodology](benchmark-methodology.md) for the sibling
  finding that a model with no draft path running unaccelerated is at its OPTIMUM, not a BASELINE —
  the same "what looks like a regression is actually the correct reading" shape.

#### Draft-max sweep (half A, composed recipe, production sampling)

| model | verdict | evidence |
|---|---|---|
| gemma | keep `n_max=2` | unchanged from the existing default |
| **Qwen3.6-35B** | `n_max` 4→3 gives **+9.8%** | 3/3 paired prompts, acceptance **0.470→0.538** — directional (n=3), wants confirmation before a registry edit |
| 122B (architect) | keep `n_max=4` | — |
| all models | `n_max` 6 and 8 are clearly bad | — |

**The 122B violates the expected acceptance-falls-with-n_max relation** — its acceptance *rises* at
`n_max=6` instead of falling, the opposite of the single-proposer monotonicity assumption. Working
explanation: a composed recipe shifts the branch mix between the two proposers as the budget grows,
so a rule tuned on a single-proposer (`draft-mtp`-alone) sweep does not survive composition. This
matters because that monotonicity assumption is load-bearing for any future autopilot search over
`n_max`.

#### Source References

- [`speculative-decoding-mtp-refresh.md`](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh) — tasks SR-1 through SR-7: the sidecar-key regression, the membership-test fix, the soft-budget/independent-knob/acceptance-dilution mechanism findings, and the draft-max sweep table
- [`progress/2026-07/2026-07-31.md`](../progress/2026-07/2026-07-31.md) — §16 (the reconciliation narrative and the `stack_change_pipeline check` 42→2 figure) and §18 (the draft-max sweep and the 122B monotonicity violation)
- `epyc-orchestrator` commits `2874ed73` (membership-test fix) and `6390b871` (lean-registry data fix) — direct commit reads
- [Benchmark Methodology](benchmark-methodology.md) — the OPTIMUM/BASELINE/CANDIDATE grammar that the acceptance-dilution finding parallels

### Compiled Update — 2026-08-20: draft depth is a per-ARTIFACT measurement, and a stack-template override can silently beat it

**`draft_max` does not survive a model swap.** When `architect_general`/`coder_escalation` moved from
Qwen3.6-27B-MTP-Q8_0 to Qwen3.8-27B-Q8_0, the inherited `draft_max: 4` was *correct for the artifact it
described* and wrong for the new one. Re-measured on Qwen3.8-27B (np=1, 12 real olympiadbench prompts,
2048-token cap, v9 `0db32c06e`/build 10125, one flag varied):

| `--spec-draft-n-max` | 2 | 3 | 4 | 6 | **8** | 12 |
|---|---|---|---|---|---|---|
| decode t/s | 39.77 | 46.61 | 51.03 | 55.22 | **55.46** | 51.14 |
| draft acceptance | 0.842 | 0.773 | 0.702 | 0.579 | 0.482 | — |

The optimum is **6–8** (n6 vs n8 inside noise), and the curve turns over by 12. Speculation is worth
**2.00×** over spec-off on this model at n-max 8.

**This reconciles with — rather than contradicts — the earlier "n_max 6 and 8 are clearly bad" row above.**
That verdict was measured on the Qwen3.6-35B / 122B era artifacts. Depth optimum is a property of the
*drafter/target pair*, so a depth verdict is only ever valid for the artifact it was measured on. The
single-proposer monotonicity assumption (acceptance falls as depth grows) **held cleanly here**
(0.842 → 0.482), which is the expected shape; the 122B's rising-acceptance violation remains the
composed-recipe exception, not the rule.

**Suffix decay is real and quantified on our own drafter.** Acceptance nearly halving from depth 2 to 8
is precisely the effect block-diffusion drafters (DFlash2) claim to fix — so the headroom a block drafter
can claim on our hardware is bounded by that decay, not by vendor headline ratios.

**A `spec_overrides` entry in the stack template silently outranks the registry's measured optimum.**
`epyc-orchestrator/stack_templates/default.yaml` carried `spec_overrides.draft_max: 24` for
`architect_general` while the master registry carried the measured `4` for the same artifact. The
override wins at stack-assembly time, so the assembled stack drafted at 24 against a measured-4 model.
Two sources of truth for one knob, and the *unmeasured* one was winning. Keep the template override in
step with `speculative_decoding_policy.draft_max`, or do not carry one.

**`model_role` is load-bearing when swapping a served artifact.** `model_descriptors.py:1233-1244`
substitutes the `model_role` role's config when an alias's model id differs from its `server_mode` entry
(recording `ignored_model_id`). Swapping `model_path` while leaving a stale `model_role` therefore
**serves the OLD artifact while the registry reads as swapped** — a `live != config` failure that no
YAML check catches.

**DFlash2 challenger, np1 only (2026-08-20).** A forward-port of llama.cpp PR #27342 onto an isolated
experimental branch measured **70.0 decode t/s** at matched np=1 versus a same-campaign MTP n-max-8 arm at
**55.2** (+26.81%), mean acceptance **0.628 vs 0.482**, 12/12 prompts per arm, zero errors. The matched
MTP arm reproduces the 55.46 figure above to within 0.5%, which cross-validates both campaigns. It is
**not selectable**: np2/4/8 scaling, exact greedy parity, and the block-verify dispatch path are all
unproven, and it needs a non-production binary. Frozen v9 cannot load DFlash2 weights at all — v9's loader
is DFlash1 and expects 81 tensors plus a `target_hidden_size` key the DFlash2 GGUF does not carry (got 58).

#### Source References

- [`qwen38-27b-replace-qwen36.md`](../handoffs/completed/mi210-serving-program.md#track-qwen38-27b-replace-qwen36) — the registry swap, the `model_role` trap, and the re-measured `draft_max`
- [`dflash2-block-drafter-experimental-build.md`](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build) — DF2-1…DF2-6, the v9 loader incompatibility, and the decision rule
- [`progress/2026-08/2026-08-20.md`](../progress/2026-08/2026-08-20.md) — the depth sweep, the swap, and the DFlash2 np1 campaign
- `epyc-inference-research` commits `b376dadd` (swap + draft_max), `bd40ca94` (DFlash2 decision context) — direct commit reads
- [`speculative-decoding-mtp-refresh.md`](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh) — the earlier per-model draft-max sweep this update reconciles with
### Compiled Update — 2026-08-22: a parity or concurrency verdict is only as strong as its control arms — and batch invariance holds on none of our three compute planes

**Confidence: verified** — everything below is a source read at exact lines of frozen v9 or the
experimental candidate, an upstream control matrix, or a peer-reviewed reference, landed 2026-08-21/22.
The DFlash2 np2/4/8 grid, the greedy-parity run itself, and the promotion decision have **NOT** landed;
nothing here changes the 2026-08-20 "not selectable" status above. What landed is the discovery that the
naive versions of both remaining DFlash2 gates would have produced verdicts that mean nothing, plus the
code-level facts that force their redesign.

#### A greedy-parity failure on gfx90a is not attributable to the drafter — our own patch guarantees that

**Frozen v9 is deliberately non-batch-invariant at `ne11 >= 2`, by a patch we knowingly accepted for
speed.** EPYC-local commit `a6b4b5263` (`ggml/src/ggml-cuda/mmvq.cu:341-344`, verified absent upstream)
routes Q8_0 to batched MMQ at `ne11 >= 2` (`case GGML_TYPE_Q8_0: return log_decision(ne11 <= 1);`), and
its own commit message calls the result **"numerically-valid (not bit-exact)"** — the price of the
+17.4% single-stream MTP win on MI210. A speculative verify batch is `ne11 = n_max+1 >= 2`; the
non-speculative baseline is `ne11 = 1`. So a token-level divergence between `--spec-type none` and ANY
speculative arm may be entirely attributable to a performance patch of our own, and no drafter-vs-drafter
arm can tell the difference. Two mandatory consequences for any parity test on this hardware: capture
`GGML_CUDA_LOG_MMVQ_ROUTE=1` on every arm (a runtime env var — `ggml-cuda.cu:1812-1814` — no rebuild
needed) and report which kernel each verify batch actually took; and **`--spec-draft-n-max 1` is NOT a
safe bit-exact reference** — it still produces a 2-column batch, and the local rule splits at exactly
`ne11 >= 2`.

**Reconciliation with earlier sections**: this does not contradict the K25 route-proof closure
("`ne11=1` → MMVQ, `ne11=2..9` → MMQ", proven three ways) or the "MMQ is numerically non-bit-exact so it
PERTURBS acceptance" finding — it is their previously-unstated consequence for parity *testing*. It also
refines the June gemma finding that MTP output is "distribution-lossless, NOT byte-exact greedy …
because batched verification has different FP rounding": on gfx90a the divergence source is not only
generic FP-accumulation-order noise but includes a deliberate, *logged*, per-width kernel switch that can
and must be instrumented per arm.

**"Fall back to CPU for a bit-exact reference" is not available either.** The same `N==1` vs `N>1`
dispatch split exists on both CPU paths — `llamafile_sgemm`'s `mnpack` register blocking and iqk's
`funcs[ny-1]` dispatch — so batch invariance is not a property any of our three compute planes holds.

#### Upstream proves multi-token verify alone can break greedy parity — and that ngram arms do not

**Batched speculative verification ALONE deterministically diverges from the greedy baseline at
near-ties** (upstream #27407): it reproduces with `draft-simple` and no DFlash code involved, so a
DFlash2 non-parity result is not automatically a DFlash2 defect and a `draft-simple` control arm is
mandatory. **But a five-week-older, better-diagnosed thread — #25618, 15 comments, reproduced on
Vulkan/Metal/ROCm, never cited by #27407 — reports `ngram-simple`/`ngram-mod` staying byte-identical on
the same quantized target even with accepts**, through the same `common_sampler_sample_and_accept_n`
path, while `draft-dspark` diverges. If a multi-token verify batch were *sufficient* to break parity,
ngram should break too. An ngram arm (v9 supports both spec types) is therefore the discriminator:
ngram-clean plus draft-simple-divergent would localise the defect to the **external-drafter verify
path** rather than multi-token verify as such — and overturn #27407's headline for our stack.

**A parity protocol that can actually attribute** — each element fixes a failure mode measured upstream:

| protocol element | failure it prevents |
|---|---|
| ≥ 5 prompts, per-prompt PASS/FAIL, never an aggregate verdict | #27407's own `draft-simple` arm was byte-identical on one workload and divergent on the other; a third-party run went 0/5 → 4/5 depending on patch — a single-prompt check returns a false clean sheet at a rate near 50% |
| fresh server process per phase | one reporter measured 1/5 divergent with a reused server vs 4/5 with fresh processes, *despite* `cache_prompt=false` |
| `-ctk f16 -ctv f16`, or a dedicated spec-off baseline per KV quant | quantized KV alone moves greedy output even with `--spec-type none`, so a q8_0-KV arm's non-parity is unattributable without its own non-speculative baseline |
| stripped-output hash **plus** first-differing generation-token index via same-vocab `llama-tokenize` | hash-only comparison says *that* arms diverge, never *where*, which is what attribution needs |
| `GGML_CUDA_LOG_MMVQ_ROUTE=1` on every arm | separates our own `ne11`-routing patch from drafter defects (previous subsection) |

#### A concurrency sweep that varies `-np` under serial load measures nothing

**Upstream #27117's own control matrix establishes that `-np` alone is inert: a `-np 16` server carrying
only 4 concurrent requests is bit-identical to `-np 4`.** The concurrency variable is **in-flight
requests**, so a grid that raises `-np` while issuing serially sits entirely in the healthy region and
returns a clean sheet that means nothing. The redesigned DFlash2 concurrency gate (DF2-5) therefore:
sweeps in-flight requests 1/2/4/8 with `-np` held at or above the request count; instruments **per-slot**
draft acceptance and mean accepted length (aggregate throughput cannot separate a scheduling cost from a
correctness defect); runs three arms — none / MTP / DFlash2 — at every point, because #27117 is
DFlash-**1** and predates PR #27342 by three days, so an unattributed regression would blame DFlash-2 for
a defect that is not its own; extends to 8 concurrent, because the reported onset is at 8 and 4 is
healthy in every upstream report — a sweep stopping at 4 cannot see the phenomenon at all, and the
production role runs np up to 8; and pairs every cell with and without `--kv-unified` — the single
discriminating control nobody upstream has ever run, on any backend, for any drafter (the flag
correlation behind the leading root-cause hypothesis is 3-point, has a counter-example, and is fully
confounded with CUDA-vs-AMD, while a `split_equal` row-permutation defect would be backend-agnostic by
construction; a defect found here would be present verbatim in frozen v9).

**Acceptance ratios are structurally n_max-dependent, so `n_max` must be held fixed across any sweep** —
measured upstream on the same drafter and a single slot:

| `--spec-draft-n-max` | accepted/generated | per-position acceptance |
|---|---:|---|
| 1 | 0.708 | 0.719 |
| 3 | 0.523 | 0.719 / 0.496 / 0.353 |

Comparing acceptance across cells with different `n_max` compares the knob, not the drafter — the
single-proposer analogue of the SR-4 composed-recipe dilution finding above: an acceptance number is
meaningful only against the recipe AND budget it was measured under. If `n_max` varies at all, mean
accepted length must be reported beside the ratio.

**An asymmetric guard exposure, recorded not fixed**: v9's server hard-refuses `draft-dspark` above
`--parallel 1` (citing #26741) but carries **no equivalent guard for `draft-dflash`**, whose code is
present in v9 (24 files). Not an incident — we serve no DFlash-1 today — and if DF2-5 reproduces #27117
on gfx90a, the symmetric guard goes to the experimental branch only, never to frozen v9.

#### Quantized-KV × speculation: the HIP verify path pays a full-cache dequant the CPU path never pays

**On the CUDA/HIP backend, only the VEC flash-attention kernel reads quantized KV natively, and VEC is
selected for quantized KV only at `Q->ne[1] <= 2`** (frozen v9 `0db32c06e`:
`ggml/src/ggml-cuda/fattn-vec.cuh:540-543`). MMA/TILE/WMMA set `need_f16_K/need_f16_V = true`, and
`launch_fattn` then dequantizes the **entire K and V tensors** to F16 scratch — `ggml_nelements(K)`,
i.e. the whole cache — on every call (`fattn-common.cuh:1022-1080`). A speculative verify batch has
`q_len = gamma+1`, so at `gamma >= 2` it leaves the VEC regime and pays a full-cache dequant on every
verify step. **Scope corrections landed 2026-08-22, before the measurement was mis-aimed**: (a) this is
a **CUDA/HIP-backend property ONLY** — the CPU serving path has no cliff at all
(`ggml-cpu/ops.cpp:8635` consumes K in quantized form at any q_len via the type-traits `kq_vec_dot`;
`:8739` dequantizes V one DV-length row at a time into a stack temp) — do not generalise the cliff to
the frontdoor; (b) the first-cited locator (`fattn.cu:472-495`) sits in the **NVIDIA-Turing-only**
branch and never executes on gfx90a — CDNA2's operative sites are `fattn.cu:522-536` (AMD MFMA) and
`:543-557` (the fallback returning VEC at `<= 2`, else TILE, which also forces f16); note also that
without `GGML_CUDA_FA_ALL_QUANTS`, only Q4_0/Q8_0/F16/BF16/F32 are FA-eligible KV types. **The runtime
gate is still open**: if one instrumented run confirms this read, quantized-KV speculative decoding is
bandwidth-positive on the MI210 only at `draft_max = 1` — that would reframe every quantized-KV spec-dec
result we hold or plan, but it is today a conditional on a static read, not a result. It already demotes
the one first-party spec-dec × quantized-KV datapoint (Coder-32B, risk R9: t/s only, no acceptance rate,
no named correctness instrument) to supportive-not-probative; its re-measurement is deliberately blocked
on the instrumented run, because re-measuring first risks reporting a full-cache dequant as a KV-quant
result.

**The premise itself is settled and may no longer absorb blame.** Verifying speculative tokens against a
quantized KV cache is a sound, peer-reviewed design (ICML 2025) — at **INT8**, with a 4-bit draft view
over the same physical cache — so a quantized-KV speculative failure needs a *specific mechanism* and
cannot be attributed to "quantized verify is unsound". This does **NOT** license 4-bit verification,
which remains unestablished. A useful harness invariant travels with it: at `gamma = 1`, acceptance
**is** the single-token draft/target agreement rate; the peer-reviewed 4-bit-draft/8-bit-verify
reference band is 91.88–96.58% — a third-party sanity band on different hardware, never a baseline
(MEASUREMENT.md).

#### Source References

- [`dflash2-block-drafter-experimental-build.md`](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build) — the `a6b4b5263` parity confounder and route-log requirement (DF2-6 third finding), the ngram discriminator and five-point parity protocol (DF2-6b/6c), the five-point DF2-5 concurrency redesign with the upstream `-np`-inert control matrix and n_max-dependence numbers, and the `draft-dflash` guard asymmetry (DF2-7)
- [`speculative-decoding-mtp-refresh.md`](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh) — the G3 quantized-KV VEC/TILE static read with its 2026-08-22 CPU-path and CDNA2-locator scope corrections, the settled INT8-verify premise, and the `gamma=1` agreement-rate invariant (intake-1274/1277 Stage-2b)
- [`kv-cache-quantization.md`](../handoffs/completed/kv-cache-quantization.md) — risk R9, the Coder-32B spec+quantized-KV datapoint this update demotes to supportive-not-probative pending the instrumented G3 run
- [`kv-cache.md`](kv-cache.md) — the KV-quantization production context (Hadamard+q4_0, `-ctk`/`-ctv` configs) that the full-cache-dequant finding scopes to the CPU plane only

### Compiled Update — 2026-08-23: DFlash2 experimental campaign — np1 sealed against the predeclared comparator, grid + parity remain; MTP draft_max 4→8 is live

**Confidence: verified** for the np1 campaign state (36/36 error-free, receipts hash-pinned) and
the live serving flags; the concurrency grid and the parity run are explicitly un-run.

Sources: `handoffs/active/speculative-decoding.md`,
`handoffs/completed/mi210-serving-program.md`,
`progress/2026-08/2026-08-21-operator.md`, `progress/2026-08/2026-08-21-research-intake.md`,
`progress/2026-08/2026-08-21.md`.

#### The DFlash2 np1 campaign is sealed; the grid and the parity run are the standing gates

The experimental build (PR #27342 forward-port on `ak/dflash2-qwen38-20260820` @ `2046c64e`,
frozen v9 unmodified; full Release/gfx90a HIP build; CPU + real-model GPU smoke passed) completed
build, no-regression validation (GPU + CPU) and the matched np1 comparison: 36/36 requests
error-free, same 12 olympiadbench prompts / 2048-token cap / seed 42 / temp 0.6 / top-p 0.95 /
top-k 20 / no-thinking envelope for all arms; campaign summary + 59-file manifest SHA-256 pinned;
GPU claims released, VRAM returned to the 13,094,912-byte idle baseline. The headline figures are
compiled in the 2026-08-20 section above (70.0 t/s / α 0.62804 vs matched MTP 55.2 / α 0.48246 vs
plain 29.4). What the 2026-08-23 state adds:

- **55.46 t/s at MTP n-max 8 is the PREDECLARED single-stream comparator.** The decision rule
  ("if dFlash2 does not beat 55.46 t/s single-stream *and* hold up at np=8, it does not displace
  MTP") was written into the campaign before the np1 run, with the plain-vs-MTP baseline measured
  first (2026-08-19: plain 27.78 → n8 55.46 = 2.00×; acceptance 0.842 → 0.482 across depth 2→8 —
  the suffix decay the block drafter claims to fix, so the headroom is real but ~12%, not the
  vendor's 2.7–4.6× vs plain). The np1 result clears the single-stream half only; a ~12%
  acceptance gain bought with a 2.0 GB extra resident model and its KV-injection overhead is not
  obviously worth it, and the campaign is contractually required to say so plainly if the grid
  fails it.
- **Remaining gates, both mandatory, both deliberately redesigned after the 2026-08-22 pass**
  (see the compiled DF2-5 redesign above): the np2/4/8 concurrency grid and exact greedy parity at
  temp 0 — plus the DF2-2 block-verify dispatch proof (`a6b4b5263` is MTP-verify-shaped with
  `ne11<=1`; a DFlash2 block verify lands at `ne11≈8` and may sit on a less-tuned path — the
  single most likely cause of a disappointing number, to be confirmed before attribution, not
  after).
- **The AMD-specific negative stays on the table**: upstream #25117 reports DFlash at 0.48×
  baseline on gfx1151 (APU, Q4_K MoE target) — not our discrete MI210 dense Q8_0, but the checks
  designed to catch the same failure mode here are exactly DF2-2 and DF2-5.
- **Campaign boundary**: this is the replacement campaign's `experimental_runtime` sibling under
  the AutoKernel loop — fixed resumable receipt chain (`experimental_build` → `cpu_gpu_regression`
  → `matched_np1` → `concurrency_grid` → `greedy_parity` → `decision`); **no DFlash2 result may
  enter the kernel-source champion frontier**; a stopped campaign resumes at the first missing or
  invalid receipt and never reruns a sealed cell.

#### MTP draft_max 4→8: per-model depth, now SERVED

The Qwen3.8 swap campaign closed with the depth change live: `draft_max` 4→8 was **re-measured,
not inherited** (4 was Qwen3.6-27B's own measured optimum; Qwen3.8's n-max sweep turns over past
8 — n8 55.46 vs n12 51.14), the stack-template override 24 was corrected (it had been silently
beating the registry value at stack-assembly time), and the 2026-08-21 22:00Z stack start verified
`--spec-draft-n-max 8` live on :8083 (Q38-T5 checklist, gate passed at launch). The standing
invariant holds its sharpest example: draft depth is certified per (model, quant) — the pre-swap
state (registry 4, template 24) was a self-consistent old world, not a mistuned one.

#### Source References (2026-08-23 DFlash2 campaign + draft_max)

- [`dflash2-block-drafter-experimental-build.md`](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build) — campaign state, predeclared comparator + decision rule, DF2-1..6, #25117 negative, receipt chain
- [`qwen38-27b-replace-qwen36.md`](../handoffs/completed/mi210-serving-program.md#track-qwen38-27b-replace-qwen36) — the n-max sweep table, draft_max 4→8 re-measurement, Q38-T5 live verification
- [`progress/2026-08/2026-08-21-research-intake.md`](../progress/2026-08/2026-08-21-research-intake.md) — ratification execution, dFlash2 `challenger_under_evaluation` carried through the recompile, per-model draft_max answer
- [`progress/2026-08/2026-08-21-operator.md`](../progress/2026-08/2026-08-21-operator.md) — the executed ratification (`7483d7fb`) and derived-layer verification context
- [`progress/2026-08/2026-08-21.md`](../progress/2026-08/2026-08-21.md) — the AutoKernel lifecycle workstream the experimental_runtime contract routes through

---

### Compiled Update — 2026-08-23 (evening): the DF2-5/DF2-6 protocol redesign, the F6 #27442 post, and the G3 VEC-FA boundary

**Confidence: verified** — the protocol facts are read from upstream threads (#27117, #27342, #27407, #25618) and our own frozen source (`a6b4b5263` at `ggml/src/ggml-cuda/mmvq.cu:341-344`, verified absent upstream); the #27442 part-one post went out 2026-08-23 under the operator's account; the G3 scope correction is a static read of frozen v9 with a live-verified `/proc` cross-check.

#### The concurrency and parity questions were unanswerable with the naive protocols — both were redesigned against specific upstream failures

DF2-5 (concurrency) was **compute-gated and redesigned 2026-08-21** (intake-1277). Five design changes each fix a specific way the naive version fails:

1. **Sweep in-flight requests 1/2/4/8, not `-np`.** Upstream #27117 establishes with its own control matrix that `-np` alone is inert — a `-np 16` server carrying 4 concurrent requests is bit-identical to `-np 4`. A grid that varies `-np` while issuing serially sits entirely in the healthy region.
2. **Instrument per-slot draft acceptance and mean accepted length**, not aggregate throughput — throughput cannot separate a scheduling cost from a correctness defect.
3. **Three arms at every point (none / MTP / DFlash2).** #27117 is DFlash-1 and predates #27342 by three days, so an unattributed result would blame DFlash-2 for a defect that is not its own.
4. **Hold `--spec-draft-n-max` fixed** — `accepted/generated` is structurally n_max-dependent (measured upstream 0.708 at n-max 1 vs 0.523 at n-max 3).
5. **Run every cell twice, with and without `--kv-unified`** — the paired `--kv-unified` arm is the single discriminating control nobody upstream has ever run for any drafter (the #27117 reporter demonstrably never used it, verified three ways). Reported onset is at **8 concurrent**, and 4 is healthy in every report — a sweep stopping at 4 cannot see the phenomenon.

DF2-6 (greedy parity) gained a **THIRD FINDING 2026-08-22**: frozen v9 carries EPYC-local commit `a6b4b5263` that deliberately routes Q8_0 to a different kernel at `ne11 >= 2` ("MMVQ->MMQ campaign", numerically-valid **not** bit-exact, taken for +17.4% single-stream MTP on MI210). A verify batch is `ne11 = n_max+1 >= 2`; the non-speculative baseline is `ne11 = 1`. **So on gfx90a a parity failure may be entirely attributable to a performance patch we knowingly accepted**, and `--spec-draft-n-max 1` is NOT a safe bit-exact reference (it still produces a 2-column batch). Two mandatory consequences: capture `GGML_CUDA_LOG_MMVQ_ROUTE=1` on every arm, and never assume batch invariance — the same `N==1` vs `N>1` split exists on both CPU paths (`llamafile_sgemm` mnpack register blocking; iqk `funcs[ny-1]` dispatch), so **none of our three compute planes is batch-invariant**. DF2-6b (2026-08-22) adds an `ngram` arm: upstream #25618 (five weeks older, far better diagnosed, 15 comments, reproductions on Vulkan/Metal/ROCm) reports ngram-simple and ngram-mod **byte-identical on the same quantized target even with accepts**, through the same `common_sampler_sample_and_accept_n` path — if ngram stays byte-identical while `draft-simple` diverges on our identical target, the defect localises to the **external-drafter verify path** and overturns #27407's headline for our stack. DF2-6c adds protocol fixes that decide whether DF2-6 means anything: **≥5 prompts** (not 1 — a single-prompt parity check returns a false clean sheet near 50% of the time), fresh process per phase, `-ctk f16 -ctv f16` (quantized KV alone moves greedy output), and per-prompt PASS/FAIL with first-differing generation-token index rather than an aggregate verdict. DF2-7 (a `draft-dflash` multi-slot guard, experimental branch only — v9 has a guard for `draft-dspark` citing #26741 but none for `draft-dflash`) is blocked on DF2-5; DF2-8 (widen `use_serial_speculative_verify` on the experimental branch) is conditional — if parity holds across ≥5 prompts once DF2-6b/6c land, DF2-8 should be **CLOSED, not carried**.

#### F6 part one is posted — upstream llama.cpp issue #27442, first reply on an open zero-comment issue

The correction half of the #27442 analysis went out 2026-08-23 (operator-approved, under the operator's account). It explicitly says *"We have not reproduced the bug… this is analysis of your artifacts, not a second data point"* — the split is that **corrections to the reporter's own artifacts need no measurement of ours**, while our boundary-sweep numbers do. Every claim was re-derived from the attachments: `n_prompt_tokens_cache` occurs 14×, all zero; token `248046` = `<|im_end|>`; both `_noflash` logs contain `flash_attn = enabled`; sampler at `temp = 0.300` (so intermittency may be the sampler, not stale state); build `70aff2525` is ~19h older than the reporter's newest. #27450 is ruled out (it touches only the `mpp::tensor_ops` path gated on `has_tensor = supportsFamily:MTLGPUFamilyMetal4_GGML`, which an M4 does not report). **Part two (our own greedy sweep) remains blocked on G1.** (The full exposure analysis — cache localization refuted by the reporter's own log, the `llama-bench` control blind by construction — is compiled in [Benchmark Methodology](benchmark-methodology.md); the recurrent-state precision angle lives in [SSM & Hybrid](ssm-hybrid.md).)

#### G3 — the quantized-KV × VEC-FA boundary, scope-corrected twice

The G3 row asked whether the MI210 verify pass ever lands in the VEC flash-attention kernel. The 2026-08-22 VeriCache dive corrected it in two ways that change the target:

- **(a) This is a CUDA/HIP-backend property only.** The primary CPU serving path has no cliff: `ggml/src/ggml-cpu/ops.cpp:8635` consumes K in quantized form at any `q_len`, and `:8739` dequantizes V one DV-length row at a time. Do not generalise the cliff to the frontdoor.
- **(b) The locator was NVIDIA-only.** `fattn.cu:472-495` sits inside the Turing-only branch and never executes on gfx90a; our operative sites are `fattn.cu:522-536` (AMD MFMA) and `:543-557` (the fallback returning VEC at `Q->ne[1] <= 2`, else TILE which forces `need_f16`). A **speculative verify batch is `q_len = gamma+1`**, so at `gamma >= 2` it leaves the VEC regime and pays a **full-cache K/V dequant to F16 into scratch on every verify step** (`fattn-common.cuh:1022-1080`, covering `ggml_nelements(K)`).

**Gate:** if the reading holds under one instrumented run, **quantized-KV speculative decoding is bandwidth-positive on our MI210 only at `draft_max = 1`** — which reframes every quantized-KV spec-dec result we hold or plan. B5 (re-measure the spec-dec × quantized-KV risk row with acceptance + a named correctness instrument — the existing R9 datapoint logged t/s only) is blocked on G3 precisely so it does not measure a full-cache dequant and report it as a KV-quant result. Two durable (Z) premises also landed: acceptance at `gamma = 1` IS the single-token draft/target agreement rate (peer-reviewed 4-bit-draft/8-bit-verify reference band 91.88–96.58%, sanity band never a baseline), and verifying spec tokens against a **quantized** KV cache is sound at INT8 per ICML 2025 — a quantized-KV failure needs a *specific mechanism* and may not be attributed to the premise (which does NOT license 4-bit verification).

#### G8 — KV-asymmetric self-speculation: measure α, the like-for-like number neither paper provides

Same GGUF as target and drafter (self-speculation — the only difference between the two views is the KV type). Target `-ctk f16 -ctv f16`; draft `-ctkd q4_0` plus a `q8_0`-draft arm; sweep `--draft-max` over {4, 8, 16}; report mean accepted length and per-token agreement. **The drafter is the full model, so this measures α, not speedup** — the win, if any, is KV-traffic only (SC50 caveat (c)); a tuple omitting that invites a throughput reading of an acceptance measurement. Gate: opens if q8_0-draft agreement ≥ ~95% at `--draft-max 8` (VeriCache's premise confirmed first-party, algorithm reachable at zero implementation cost); closes if q4_0-draft agreement < 90%. **Porting VeriCache is declined** (8K LoC of vLLM `AsyncScheduler` subclassing + LMCache tiering; we do not serve on vLLM; its systems contribution is exactly what our PCIe4 link erodes) — this row is how we get its algorithmic content for free.

#### Source References (2026-08-23 evening)

- [`dflash2-block-drafter-experimental-build.md`](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build) — the DF2-5 five-point redesign, DF2-6 third finding (`a6b4b5263`), DF2-6b ngram arm, DF2-6c protocol fixes, DF2-7/DF2-8, all with their gates
- [`frontier-f6-upstream-publication.md`](../handoffs/active/rocm-kernel-authoring.md#track-frontier-f6-upstream-publication) — part-one post on #27442 (2026-08-23), the artifact-re-derived claim list, part two still blocked on G1
- [`speculative-decoding-mtp-refresh.md`](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh) — G3 scope correction (CPU vs CUDA/HIP, NVIDIA-only locator), the `draft_max = 1` bandwidth reframe, B5, the gamma=1 acceptance identity, G8 VeriCache α measurement
- [`kv-cache-quantization.md`](../handoffs/completed/kv-cache-quantization.md) — R9 warrant repair (the +3.3% figure never evidenced "no degradation"; the clearing warrant is the NIAH + PPL pair, not throughput) — cross-listed with [KV Cache](kv-cache.md)

### Compiled Update — 2026-08-23 (wave-2 intake): the parity protocol became an instrument, the upstream evidence is re-scoped, and α is not speedup

**Confidence: verified** — the protocol text is the ratified Annex D
(`measurement/protocols/determinism-parity.md`, 2026-08-23T08:28:26Z); the frozen-tree facts are
read-only reads at `production-consolidated-v9` `0db32c06e3e5`; the upstream facts are the
`dive-verified` `intake-1288#record` / `intake-1282#record` / `intake-1284#record` entries read
against primary artifacts on 2026-08-22. **Every upstream number below is third-party and gates
nothing** (MEASUREMENT.md). The DFlash2 concurrency grid and the greedy-parity run itself are
still **un-run**; nothing here changes the "not selectable" status recorded above.

#### The 2026-08-22 parity protocol is now Annex D of the measurement constitution

The five-element protocol table compiled in the 2026-08-22 section above is no longer a
handoff-local checklist. It is `P-PARITY-1` in
[`measurement/protocols/determinism-parity.md`](../measurement/protocols/determinism-parity.md),
with `P-NONDET-1` beside it, both registered in MEASUREMENT.md §2 and both **STAGED, not
ratified** — no measurement has been taken under either and none may be quoted as ratified until
one has. Three consequences that change how this page's future entries must be written:

- **A parity result is a verdict, not a rate, and it may not be quoted beside a throughput
  figure.** Metric direction is *not applicable*. `"4/5 passed"` is not a P-PARITY-1 result; five
  per-prompt PASS/FAIL rows with the first-differing **generation-token** index on each FAIL is.
- **A 1-prompt parity check is not a P-PARITY-1 result and may not be labelled as one.** Every
  historical single-prompt parity claim on this page — including the v9 DSpark Q8 `-np 1` cap-0/cap-3
  "same 16 token ids" boundary compiled 2026-08-11 — is a durable negative of exactly its own
  scope and no wider. Those claims are not retracted; they are simply not P-PARITY-1 claims.
- **Every arm must first pass `P-NONDET-1`.** An arm that is not self-identical across N ≥ 10
  identical calls in one process cannot be compared to anything, and a parity failure measured
  against a non-deterministic arm is uninterpretable. The measurement-methodology derivation of
  each clause is compiled on [Benchmark Methodology](benchmark-methodology.md).

DF2-6/6b/6c and DF2-8 are the first consumers.

#### #27407 is the weaker of two sources, and its headline must be cited narrowly

The 2026-08-22 section above cites upstream #27407 for "batched speculative verification ALONE
deterministically diverges from the greedy baseline at near-ties." **That reading is now narrowed
by the dive, and the narrowing is load-bearing for how a DF2-6 result gets attributed.**

- **Scope.** The `draft-simple` arm is genuinely run and genuinely diverges — but on **1 of the 2
  workloads tested**. The issue's own table: short (n=256) diverges at generation token ~109;
  coding (n=512) is **identical 512/512**. Single backend, single build, single reporter, zero
  independent reproduction (0 comments, empty timeline, no inbound references). Cite it as *"a
  minimal batched-verify arm reproduced it once, on CUDA"* — **never** as *"batched verification is
  sufficient."*
- **The mechanism class is dispatch, not associativity — and that distinction decides whether the
  problem is testable.** #27407 never cites its own five-week-older parent #25618, where the root
  cause is enumerated as six concrete kernel-*selection* defects, all the same shape: **a different
  kernel is selected for `N==1` than for `N>1`**. An associativity story is unfixable and
  untestable; a dispatch story is both. Anyone citing #27407 as authority for "this is just fp
  non-associativity, document and move on" is citing the weaker of two sources for a position the
  stronger one contradicts.
- **Batch *size* is the axis; prompt batch *shape* is not.** The decisive negative control #27407
  lacks was run in #25618: with speculation OFF, a 4× change in prompt micro-batch (`-ub 2048` vs
  `-ub 512`) is byte-identical on both prompts that diverge under speculation. So this is not
  "batch-shape numerics" generally — it is the multi-token **decode/verify** path specifically.
- **"Acceptance is unaffected" is an assertion with no instrument** — #27407 is a `llama-cli`
  output-comparison study containing no accept/draft counter anywhere. It is independently
  corroborated elsewhere (62–91% acceptance measured *while diverging*), so it narrows rather than
  falls. But **"coherent" does not mean "equivalent"**: a single early near-tie flip was shown to
  bifurcate an entire reasoning trace.
- **Do not carry #27407's "Metal validation" inference at all — it is overturned.** The cited
  z-lab artifact is an open, unmerged PR fixing a *different* bug (mtmd draft-cache holes), its
  byte-identical claims are on a **BF16** target — the one condition under which every backend
  already matches — and z-lab is the fork PR #27342 is submitted from, so it is not third-party.
  Target precision is confounded with platform and no platform-numeric conclusion follows.

Combined with our own `a6b4b5263` confounder recorded above, the attribution rule for MI210 is
now unambiguous: **a DF2-6 non-parity result on gfx90a is not automatically an upstream defect, and
is not automatically a DFlash2 defect either.** ([`intake-1288#record`](../research/intake_index.yaml))

#### The defect is drafter-blind — which sharpens the ngram puzzle rather than resolving it

The strongest control in the entire primary literature is one nobody upstream has revisited.
Holding everything else fixed and varying **only the drafter** — `draft-mtp` (in-checkpoint head),
`draft-dflash` at Q4_K_M, Q8_0 and BF16 (external 2B model) — all four arms diverge at the
**identical byte 204** on the same prompt, across two context sizes and two builds, and the three
DFlash2 quantizations produce byte-identical outputs with **identical acceptance
(draft=347 / accepted=283)**. Whatever drifts is on the **target/verify** side; the drafter is not
a variable in it.

That makes the ngram counter-evidence compiled above *harder*, not easier, to explain away:
`ngram-simple` and `ngram-mod` stay byte-identical on the same quantized target **with accepts**,
through the same `common_sampler_sample_and_accept_n` path, while `draft-dspark`/`draft-mtp`
diverge. If the drafter is not a variable and a multi-token verify batch were sufficient, ngram
should break too — and it does not. The two results are in tension in the primary literature, the
tension is unresolved across 15 comments, and DF2-6b's ngram arm is the cheapest experiment that
can break it. The gate is unchanged and worth restating in its sharpened form: **ngram-clean plus
`draft-simple`-divergent, on our identical target and prompts, would localise the defect to the
external-drafter verify path rather than to multi-token verify as such** — and would overturn
#27407's headline for our stack.

Quantitative bound for anyone tempted to attribute an acceptance collapse to this mechanism: the
near-tie flip rate is bounded at roughly **1 per 768 generated tokens** for `draft-simple` (derived
from #27407's own two workloads — nobody has measured it as a rate), worst case ~1 per 24–339 in a
separate instrumented pre-patch run, and a flip at verify position *k* costs at most the remainder
of that one block — so the acceptance impact is bounded near **2 pp**. That is two to three orders
of magnitude too small to explain a 0.49 → 0.053 acceptance collapse.
([`intake-1288#record`](../research/intake_index.yaml))

#### We already own the only bit-exact reference construction — and it is gated out of every arm DF2-6 will run

#27407 asks upstream whether any supported way exists to force the sequential target-decode path for
bit-exact comparison. **Upstream has none. We wrote one on 2026-08-10 and it is in frozen v9.**

`use_serial_speculative_verify()` (`tools/server/server-context.cpp:2900-2909`) and
`sample_and_accept_dspark_serial()` (`:3773-3800`) were introduced by commit
`2ac4b32a01a6d97af1c85889443472fbd4a1e12e`, *"server: preserve greedy DSpark parity on recurrent
targets"*, verified an ancestor of `0db32c06e3e5`. Its in-code comment cites #25618 by number. It is
absent from upstream (`search/code` for the symbol in `ggml-org/llama.cpp` returns `total_count: 0`).

**But its gate is narrow and excludes everything DF2-6 measures**: it fires only when
`ctx_tgt_seq_rm_type == COMMON_CONTEXT_SEQ_RM_TYPE_RS` **and** `temp == 0` **and** the spec-type
list contains `COMMON_SPECULATIVE_TYPE_DRAFT_DSPARK`. `draft-dflash`, `draft-mtp` and `draft-simple`
all take the parallel path at `server-context.cpp:3969`. So DF2-6 currently has **no arm that is
guaranteed bit-exact**, which is why a divergence cannot be localised — and why
`--spec-draft-n-max 1` cannot substitute: it still yields a 2-column batch and our local Q8_0 rule
splits at exactly `ne11 >= 2`, so the "reference" would take the same MMQ route as the arms under
test. DF2-8 (drop the `DRAFT_DSPARK` clause, **experimental branch only**, explicitly not a v9
change) is filed and correctly blocked on DF2-6b/6c producing a non-parity result at all — if
parity holds across ≥5 prompts, the work is unnecessary and closes.

One third-party corroboration that the "dequantize the whole KV to F16 and run the F16 kernels"
behaviour described in the 2026-08-22 HIP section is a deliberate engine design point and not an
accident: upstream Metal PR #27390 adds exactly that as a **performance** change — neither the PR
body, its nine commit messages, nor its thread alleges any defect in the pre-existing in-kernel
quantized-KV FA path. It is strictly Metal-local (every non-test file either PR touches is under
`ggml/src/ggml-metal/`) and was gated back to `ne01 >= 32` within hours, so it does **not** reach
our HIP verify cliff and must not be read as a fix for it.
([`intake-1284#record`](../research/intake_index.yaml))

#### KV-asymmetric self-speculation: α is not speedup, and the experiment is already runnable on the frozen tree

VeriCache (arXiv 2605.17613) verifies drafted tokens against the **full** KV cache, so the target
distribution is the real FP16 model rather than a quantized surrogate. That architecture — and only
that architecture — fits llama.cpp's existing flash-attention envelope: drafting at `q_len 1` on a
quantized cache takes the VEC path natively, while verifying at `q_len 26–41` on an F16 cache needs
no dequantization at all. The QuantSpec-style split lands in the single worst cell of our GPU
backend. **Treat the architecture as validated and every number as untransferable.**

Carry none of the paper's headline language:

- "Lossless" is **greedy-only** (footnote 1, not the abstract), the sampling extension is asserted
  and never evaluated, and the measured residual is **KL < 0.01 nats — not zero**, attributed to
  hardware nondeterminism. Exactness holds by construction of the target, not by measurement.
- The **4×** is a composition with an EAGLE3 drafter. VeriCache **alone** is 1.92–2.73× on
  long-context decoding and 1.33–2.11× on remote prefix caching; 4.35× is an *ideal* from the
  paper's own analytic model; 3.82× is a best sweep point.
- **The quantization arm — the arm matching our lever — is the weak arm at 1.4–1.9×.** Every
  acceptance number in the paper is for KVzip token-dropping at 4× compaction (~19 accepted at
  draft length 30 on Qwen-32B, ~23 on Llama-70B, versus ~1–2 for Eagle). There is **no acceptance
  figure for any quantization compressor** and no bit-width sweep.
- The hardware sweep places our card at the worst end: speedup rises 1.92× → 3.01× as the
  HBM-to-interconnect ratio falls 60 → 10, because a faster interconnect makes each full-KV reload
  cheap. Our ratio is **56.7 spec / 35.5 attained**, so **the paper's own sweep predicts ~1.9–2.4×
  on this card, not 4×** (derived from their Figure 13, not measured by us). Total memory also goes
  *up* — the full cache is kept on CPU **in addition to** the compressed cache on GPU.
- "First" is contradicted by TriForce (2404.11912, 2024) and Vegas (2602.07223, Feb 2026), the
  latter describing the mechanism as established prior work three months earlier; VeriCache cites
  neither.

**The actionable output is not a port** — porting is declined (8K LoC of vLLM `AsyncScheduler`
subclassing plus LMCache tiering, we do not serve on vLLM, and its systems contribution is exactly
the part our PCIe4 link erodes). The frozen tree can already run the experiment that matters:
`--spec-draft-type-k`/`-ctkd` and `--spec-draft-type-v`/`-ctvd` (`common/arg.cpp:3806-3830`) with
**the model as its own drafter**, and nobody has. That is G8 on the MTP-refresh handoff: same GGUF
both sides, target `-ctk f16 -ctv f16`, draft `-ctkd q4_0` plus a `q8_0` arm, `--draft-max` over
{4, 8, 16}, reporting mean accepted length and per-token agreement.

**The caveat that must ride with every number G8 produces: the drafter is the full model, so this
measures α, not speedup.** The win, if any, is **KV traffic only** — there is no cheap-drafter
compute saving available, because there is no cheap drafter. A tuple or a summary that omits this
invites a throughput reading of an acceptance measurement, which is the same failure class as the
retracted `ngram-mod` 2.80× compiled above. Gate: opens at ≥ ~95% q8_0-draft agreement at
`--draft-max 8`; closes below 90% q4_0-draft agreement. The third-party sanity band for a
4-bit-draft / 8-bit-verify design over one shared cache is 91.88–96.58% at `gamma = 1` — different
hardware, a band and never a baseline. ([`intake-1282#record`](../research/intake_index.yaml))

#### Source References (2026-08-23 wave-2 intake)

- [`measurement/protocols/determinism-parity.md`](../measurement/protocols/determinism-parity.md) — Annex D: `P-PARITY-1` and `P-NONDET-1`, their preconditions, the route-capture requirement and the verdict-not-a-rate reporting rule (ratified 2026-08-23; both protocols STAGED).
- [`MEASUREMENT.md`](../MEASUREMENT.md) §2 + CHANGELOG 2026-08-23 — the two staged registry rows and the amendment record naming the load-bearing clauses.
- [`research/intake_index.yaml`](../research/intake_index.yaml) `intake-1288#record` — llama.cpp #27407 dive: the narrowed `draft-simple` scope, the overturned z-lab inference, the drafter-blindness and `-ub` controls from the uncited #25618, and the frozen-v9 `use_serial_speculative_verify` locators.
- [`research/intake_index.yaml`](../research/intake_index.yaml) `intake-1282#record` — VeriCache dive: full-KV-verify architecture, the decomposed headline, the greedy-only losslessness scoping, the hardware-ratio sweep, and the prior art the paper omits.
- [`research/intake_index.yaml`](../research/intake_index.yaml) `intake-1284#record` — Metal PRs 27390/27450: the dequant-to-F16 FA path as a deliberate *performance* change, Metal-local and gated at `ne01 >= 32`.
- [`dflash2-block-drafter-experimental-build.md`](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build) — DF2-6/6b/6c as amended, and DF2-8 (widen `use_serial_speculative_verify`, experimental branch only, blocked on a non-parity result).
- [`speculative-decoding-mtp-refresh.md`](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh) — G8, the KV-asymmetric self-speculation α measurement, its α-not-speedup caveat and its two-sided gate.
- [`progress/2026-08/2026-08-23-research-intake.md`](../progress/2026-08/2026-08-23-research-intake.md) — wave-2 session record: 15 Stage-2b dives, ten of which corrected one of our own records.

- [Determinism & output-parity protocols (Annex D)](../measurement/protocols/determinism-parity.md) -- `P-PARITY-1` (greedy-output parity between two decode configurations) and `P-NONDET-1` (run-to-run non-determinism detector); the instrument every future parity claim on this page must cite. STAGED 2026-08-23.
- [`intake-1288#record`](../research/intake_index.yaml) -- llama.cpp #27407 (batched-verify greedy divergence), dive-verified; the narrowing of "batched verification alone", the drafter-blindness control from #25618, and the frozen-v9 serial-verify escape hatch.
- [`intake-1282#record`](../research/intake_index.yaml) -- VeriCache (arXiv 2605.17613); full-KV verification architecture, decomposed headline, and the α-not-speedup shape of same-model KV-asymmetric self-speculation.
- [`intake-1284#record`](../research/intake_index.yaml) -- llama.cpp Metal PRs 27390/27450; the dequantize-quantized-KV-to-F16-before-FA path as a deliberate performance design point, strictly Metal-local.

---

---

### Compiled Update — 2026-09-01 (incremental): MTP depth on datacenter silicon — n-max 8 wins where consumer cards lose

**Confidence: verified** (own measurement, attested binary, unmodified third-party instrument; published as sudoingX/qwen38-mtp PR #70 with full disclosure).

First MTP speculative-decoding characterization on our MI210 (CDNA2/gfx90a) against a 63-row
community corpus of consumer cards. Qwen3.8-27B Q8_0 (unsloth), f16 KV, `-c 32768`, `--parallel 1`,
champion tip `9e18beb0`, `probe.py` @ `431bf8a821` unmodified, 3 prompts x 3 runs.

| arm | overall median | vs baseline | acceptance | mean accepted draft len |
|---|---|---|---|---|
| spec off | 30.4 t/s | — | — | — |
| draft-mtp n-max 2 | 40.3 | +32.6% | 0.880 | 2.76 |
| **draft-mtp n-max 8** | **46.8** | **+54.0%** | 0.375 | 3.99 |
| draft-dflash n-max 8 (fork-only path) | 61.1 | 2.0x | 0.537 | 4.75 |

Key findings:

- **Draft depth optimum is capacity-tiered, and 64 GB HBM2e sits a tier above the published range.**
  The community corpus records n-max 8 as a loser nearly everywhere it was swept (5090 NVFP4
  "confirmed worst setting"; b10680 5090 "turns down"; 2x9070 30.0-36.7 vs 42.9 at n-max 4; the
  A5000 pair measured it faster and *declined* it on spread). On MI210 n-max 8 beats n-max 2 by
  **16%**. The community's rule ("24 GB cards peak at 2, bigger/faster at 3-4") extends rather than
  breaks — but it means depth must be swept per capacity class, never inherited.
- **Acceptance rate is a vanity metric; accepted LENGTH is the throughput driver.** Acceptance falls
  0.880 → 0.375 from n-max 2 to 8 while mean accepted draft length rises 2.76 → 3.99 and throughput
  rises 16%. Deep drafting wins on tokens-per-verify, not on being right more often. Optimizing a
  serving recipe toward acceptance would have selected the slower arm.
- **Speculative gain is strongly prompt-class dependent, and the dependence GROWS with depth.**
  At n-max 2 the three prompts span 1.3x; at n-max 8 they span **2.4x**: python +145%, bash +54%,
  **prose +0% — dead even with baseline**. For prose-shaped workloads the flag's value on this card
  rounds to zero at every depth tested. Any single-prompt headline is uninformative in either
  direction.
- **Serving config appears to move draft acceptance materially** — 0.537 vs 0.371 on identical
  model, drafter, prompts and depth, with only context length / `--no-kv-unified` / CPU pinning
  differing. Unresolved (three factors were bundled), filed as a one-factor sweep; if real it is
  worth more than most kernel-level work.
- **Client-side and server-side instruments disagree by ~13%, directionally** (client pessimistic,
  it counts per-token delivery). Cross-instrument speculative-decoding comparisons must name the
  instrument or they are not comparable.
- **Kernel gains screened at `ne11=1` need not reach a speculative serving path.** A champion
  measuring +16.180% vs frozen production on llama-bench's tg path — which is source-proven unable
  to express `ne11>1` — delivered **+0.57%** on the DFlash c1 serving cell. Speculative verification
  IS the `ne11>1` regime, so an ne11=1 objective can select kernels for a regime production does not
  occupy. Filed as hypothesis H1 to the autokernel planner with an `ne11 ∈ {1,2,4,8}` falsifier.

#### Source References (2026-09-01)

- [`2026-09-01-adhoc-audit.md`](../progress/2026-09/2026-09-01-adhoc-audit.md) — measurement record,
  all arms, VRAM, acceptance, and the two corrected false alarms.
- sudoingX/qwen38-mtp PR #70 and `sweeps/instinct-cdna.md` — the public artifact and its caveats.
- [`gpu-candidates-surface-qwen38-update.md`](../handoffs/active/model-evaluation-queue.md#track-gpu-candidates-surface-qwen38-update)
  — INF-61, the prior server-side n-max 8 optimum this independently corroborates on a second instrument.

### Compiled Update — 2026-09-09 (incremental): a concurrency sweep confounds itself if the prompt set moves with `np`

**Confidence: verified** (source-read of the harness; the affected sweep is our own).

PR #70 merged upstream 2026-09-09 (`3097ca3`). Two follow-ups submitted the same day:
**PR #75** (MI210 `-np` sweep, supplementary section — not a table row) and **PR #76** (a `Quant`
column for the community table). The champion tip behind #75, `ef81196d5`, is **public and
rebuildable** at `pestopoppa/llama.cpp` branch `ak/champion/llama-cpp-0db32c06e3e5` — unlike #70's
`9e18beb0`, so the "not stock upstream" caveat now costs a reader a build, not a black box.

**The transferable finding is about the instrument, not the card.**
`autokernel/loop/serving.py` fires **one request per slot** from a fixed prompt list
(`_PROMPTS[i % len(_PROMPTS)]` over `range(recipe.np)`). The prompts are deliberately distinct so
the slots do not share a KV prefix — correct for measuring real per-request work — but it means:

> **`np=1` measures one prompt and `np=8` measures eight. Any comparison ACROSS `np` is confounded
> with the prompt mix.**

Scope it precisely, because the harness is not broken: a kernel A/B at a **fixed** `np` fires the
identical prompt set in both arms and the mix cancels exactly. The confound exists only when `np`
is itself the swept variable. That matters here because prompt dependence on this hardware is
large — PR #70 measured a **2.4x span across three prompts** at n-max 8 on the same card, with the
prose prompt gaining nothing at all.

**Rule: a concurrency sweep must hold the prompt set fixed across slot counts, or state that it
did not.** The 2026-09-08 maximum-performance sweep did not; the turnover it reports between np=4
and np=8 is large and monotone across every launch, so it is unlikely to be a pure artifact, but
the sweep cannot separate the two effects. A prompt-matched sweep is the experiment that settles
it.

Two smaller carries from the same review:
- **"Aggregate tok/s" needs its definition attached.** Ours is the sum of the concurrent slots'
  own `timings.predicted_per_second`, which deliberately excludes scheduling-tail jitter — so it
  reads *higher* than a client-side wall-clock aggregate of the same run. Cross-instrument
  comparison without stating which is which is meaningless.
- **Dispersion is not monotone in slot count**: p95 deviation over launches ran 0.44% (np=1),
  1.60% (np=2), 3.33% (np=4), 1.82% (np=8). np=4 is the least stable point measured; there is no
  trend to quote from four points at n=3.

- [`2026-09-09-adhoc-qwen38mtp.md`](../progress/2026-09/2026-09-09-adhoc-qwen38mtp.md) — the two
  PRs, the four defects caught in pre-submission review, and the number reconciliation
  (np=4 is 167.76, n=3; the 167.117 figure is R23-58's THP OFF arm, n=24).

### Compiled Update — 2026-09-03 (INF-70 Axis E): eliminating the rollback checkpoint, and why acceptance rate is not evidence of exactness

#### E2b-2: 44.7 GiB of memcpy removed, +3.09% decode

Qwen3.8-Flash-Next MTP on CPU was paying a **112.571 MiB speculative checkpoint per verification round**, created and
restored to support rejection rollback: measured **407 created / 113 restored over 9 requests = 44.7 GiB, 4.97 GiB per
request, ~39.8 MiB per token** — on a model that streams 4.16 GB/token. Porting upstream's in-place rewind trio
(`1692f9e50` #26623 ggml `ssm_scan` snapshots, `0eadefebd` #28123 qwen4exp rollback, `9d817213a` #28159 hparam load
order) took it to **0 / 0** and lifted MTP decode 17.582 → 18.125 t/s (+3.09%), multiplier over trunk 1.391× → 1.442×.

The port needed a companion fix this tree could not do without: `n_layer_nextn` must load **before** `n_layer()` is
called, or the per-layer arrays are read over 48 layers instead of 49 and `n_head_kv_arr[48] = 0` — which surfaces as
two apparently unrelated failures, a NULL K/V allocation with a shared head and a `ggml_set_rows` shape assert in the
server's no-alloc memory-measurement dry run. One defect, two symptoms, trunk-side perf-neutral once fixed.

#### Acceptance rate is not evidence of exactness on a hybrid

The single most transferable finding. On this architecture MTP reported **acceptance 1.00 on a prompt whose greedy
output nonetheless diverged from the trunk**. The reason: the target's logits at rows ≥ 1 of a multi-token decode
differ from the same position decoded singly, so the "verified" tokens are being checked against slightly non-exact
logits. Acceptance measures agreement with a reference that is itself wrong. **Never accept a high acceptance rate as
a correctness argument** — construct an exactness oracle (here `LLAMA_SPEC_EXACT=serial`, re-decoding every token
single-token) and compare byte-for-byte.

Both driver-side attempts to recover exactness failed for the same reason: the divergence is at *verified* rows, not
at the bonus token, so neither dropping nor re-decoding the bonus token helps. The oracle is byte-identical but runs
at **11.69 t/s — slower than plain trunk decode at 12.57** — so at the time of writing **no exact-and-fast
configuration exists** for this model.

#### Scope your multiplier to the regime you measured it in

The 1.442× was measured entirely at a **12-token prompt**, because everything longer was corrupted by an unrelated
kernel defect (see `hardware-optimization`, the iqk IQ4_XS repack). Speculative acceptance depends on how predictable
the continuation is, which varies with context length and content, so the production-length multiplier is **unknown,
not assumed**. State such a figure as "1.442× on short prompts, production-length pending" rather than as the model's
speedup.

A related trap, avoided here: after the fix, the MTP arm's long-prompt output *looked* better on a degeneracy metric
than the plain arm's (unique-4gram 0.185 vs 0.038). It was not evidence MTP helps — both streams were degenerate, and
speculation merely perturbs which attractor corrupt logits fall into. **A less-degenerate garbage stream is still
garbage**, and the speed figure attached to it must not be quoted.

#### The model's own n-gram table is not a drafter

Qwen3.8-Flash-Next carries a 51B-parameter PLE n-gram table, which invites the idea of drafting from it for free. It
does not work: `per_layer_token_embd` maps an n-gram hash to a 160-wide **embedding** mixed into each layer, not a
next-token distribution — there is nothing to read a continuation out of. llama.cpp's `ngram-mod` is unrelated (it
mines the current context for repeats, which is why its once-recorded 2.8× turned out to be a warm-context self-copy
artifact).

#### Source References (2026-09-03, Axis E)

- `handoffs/active/cpu-decode-roofline-program.md` — Axis E (E2, E2a, E2b, E2b-2, E3, E4, E-GATE)
- `/mnt/raid0/llm/tmp/inf70/agents/mtp-tip/REPORT.md` — the rebase, the trio port, checkpoint counts, all five gates
- `/mnt/raid0/llm/tmp/inf70/agents/mtp-exact/REPORT.md` — the serial oracle and the failed driver-side fixes
- `/mnt/raid0/llm/tmp/inf70/agents/e3-alpha/REPORT.md` — α harness; blocked on the kernel defect
- `progress/2026-09/2026-09-03-inf70-audit.md`

### Compiled Update — 2026-09-03: MoE-Spec on live CPU verification batches is role-dependent, not universally positive — and the GPU decode arm was never capable of showing a result

**Confidence: verified** — decision-grade record with run receipts and a pinned binary; the caveats below
are the handoff's own, carried rather than smoothed over.

#### The "no live consumer" framing is now partly stale

The 2026-06-12 portfolio verdict — "proven mechanism, NO live consumer; the REAP role was removed and the
frontdoor runs zero spec-dec" — assumed there was nowhere left to measure this. On 2026-08-27 a B-sweep ran
`--moe-spec-budget` against **actual current-role live-MTP verification batches** (region lock q0–q3, binary
v10126 `c7c37a0d9` = MoE-Spec `6b2cbf539` on v9 `0db32c06e`, MTP posture, greedy, 3 reps/cell):

| role | B | Δ t/s vs B=0 | Δ acceptance |
|---|---|---|---|
| architect_critic (122B Q4_K_M, `n_expert=256`) | 128 | **+10.7%** | −2.4 pp |
| frontdoor (35B-A3B Q8, 256) | 128 | **−11.4%** | −6.0 pp |
| worker (gemma4-26B Q4, 128) | ≤96 | −2.6% to −10.5% (noisy) | −2.2 to −10.9 pp |

The shape is mechanism-consistent: **the heaviest DRAM-bound role wins and lighter roles regress** — the
same memory-tier lever that governs plain CPU decode, now confirmed on live verification traffic rather than
synthetic forward passes.

Three caveats bound the win, and all three are load-bearing. n=3/cell, so the architect win is only ≈2.9σ
and the operator declined the 5-rep confirm. Acceptance drops 2.4 pp on the winning arm. And a strict
bit-exact guard is **not enforceable on the production arm at all**: budgeted arms differ from B=0 by
construction, and cross-run MTP non-determinism means same-seed B=0 reps differ across runs on every role —
so correctness is checkable only through the gate-skip control (worker at `B = n_expert` reproduced B=0
bit-exactly, 3/3). The registry change is **proposed, not applied** (`architect_critic` →
`moe_spec_budget: 128`, frontdoor and worker stay 0), gated behind the E8-reseed / OP-19 decision.

#### Two contemporaneous numbers do not conflict — because only one of them measures the mechanism

The same week produced an apparently contradictory result: Qwen3.8-27B-Q8_0 pp512 at `budget=32` on the GPU
champion measured **−2.92%**, reported as a regression. **Premise corrected 2026-09-14 (INF-40): they do not
disagree because the GPU row is not a measurement of MoE-Spec at all — not because CPU and GPU are different
surfaces.** That arm ran on Qwen3.8-27B-Q8_0, a **dense** model (`general.architecture qwen35`, **0 of 866**
tensors matching `*exps*`/`ffn_gate_inp`, no `*.expert_count` key in the GGUF), while `--moe-spec-budget`
masks inside `build_moe_ffn` (`src/llama-graph.cpp:1985`, champion `c7c37a0d9`) — a subgraph a dense graph
never builds — so **both** GPU arms executed identical code. The figure is also non-significant on its own six
samples (medians 768.83 → 746.38 = −2.92%, but means 758.63 ± 27.80 → 745.37 ± 25.07 = −1.75%, Welch
t = −0.87, ranges fully overlapping), so it is usable only as a ±3.7% same-window noise reading for that GPU
surface. **There is no countervailing surface**: the one live objection to the CPU +10.7% is its own thinness
(n=3, Δ ≈ 2.9σ, below the ≥5-rep bar for a ≥5% claim). The surface-dependence lesson below still holds on its
own evidence (heavy DRAM-bound role wins, light roles negative, measured on the same CPU run) — it is simply
not what this pair of numbers shows. The champion's paired `tg128` row (−0.06%,
reported as "no regression") is **uninformative by construction rather than by measurement**: batch-1 decode
never reaches `--moe-spec-min-batch 4`, so that arm executes the *identical code path* as B=0. Reporting it
as a clean decode result mistakes a design gate for an empirical finding.

**Transferable lesson:** a verification-budget mechanism's sign is not a property of the mechanism alone. It
flips with which serving surface and role you measure against — DRAM-bound heavy role versus light role,
live MTP batch versus synthetic `llama-bench` sweep — and with whether that role's batch shape ever crosses
the kernel's own internal gate. Before quoting a batched-kernel number as "no regression" or "no effect",
confirm the measured batch actually reaches the gate the flag is conditioned on; otherwise the flat number
is a null *test*, not a null *finding*.

(Related: the #27442 part-two boundary sweep recorded above as "blocked on G1" is no longer blocked — G1
executed 2026-08-27 and returned a scoped negative on our CPU path; see
[SSM & Hybrid](ssm-hybrid.md).)

#### A dense-model null is not a MoE-specific counter-result — the structural precondition test (2026-09-14, noninf sweep)

**Confidence: verified** — established structurally (GGUF tensor inventory, metadata keys, source-level gate
inspection at champion `c7c37a0d9`) plus re-analysis of the run's own sample arrays. Zero inference, zero builds.

The premise correction above generalizes into a test that belongs in front of every architecture-conditional
kernel flag, not just this one. `--moe-spec-budget` is gated three ways —
`budget > 0 && budget < n_expert && n_tokens >= moe_spec_min_batch` — but all three clauses sit *inside*
`build_moe_ffn`, so on a dense target the flag's code is **absent from the graph**, not merely unreached. That
distinction is what separates the two voided GPU arms: `tg128` failed one clause of the gate (batch-1 never
reaches `min_batch 4`), while `pp512` failed the model-class precondition of the entire mechanism. The record
had already retired the weaker arm; the stronger one survived only because nobody checked the model class.

Three rules follow:

1. **Prove the flag's code is in the measured model's graph before quoting its delta.** For an
   architecture-conditional flag that is a structural check — tensor inventory, metadata key — not "the flag
   was on the command line". Naming a flag is not evidence it fired. A **mechanism-fire control** is: the CPU
   B-sweep's `B = n_expert` gate-skip arm, which reproduced B=0 bit-exactly 3/3, is the right shape.
2. **An inert-arm measurement is evidence about the host and the harness, never about the mechanism.** It is
   publishable as exactly one thing: a same-window noise bound for that surface (here, ±3.7% on the GPU
   `llama-bench` path).
3. **A null on model class A is never a counter-result to a positive on model class B.** Reconciliation asks
   first whether the two rows are even measuring the same mechanism, *before* appealing to surface (CPU vs
   GPU), harness (`llama-bench` vs live serving) or era.

The cost of skipping rule 1 was not academic: the dense null was carried forward as "the countervailing
surface" and became the stated reason not to act on the CPU result, propagating into
[`autokernel-champion-aggregate.md`](../handoffs/active/kernel-champion-and-promotion.md#track-autokernel-champion-aggregate) CH-4 as "MoE-Spec
has NOT earned its keep … a regression, not a win … fail[s] to reproduce on the surface that matters" and from
there into two wiki pages. Reproduction on that surface was structurally impossible. **The genuine open
objection to the CPU +10.7% was always its thinness** — n=3/cell, Δ ≈ 2.9σ, below
[`MEASUREMENT_POLICY.md`](../agents/shared/MEASUREMENT_POLICY.md)'s ≥5 reps for a ≥5% claim, with the 5-rep
confirm declined — and the dense row obscured that objection rather than supporting it.

##### Source References (2026-09-14 INF-40 reconciliation)

- [`moe-spec-cpu-spec-dec-integration.md`](../handoffs/active/kernel-champion-and-promotion.md#track-moe-spec-cpu-spec-dec-integration) — the
  INF-40 reconciliation block (`:424-436`): the voided GPU row, the corrected surface-reconciliation premise,
  and the thin-evidence objection that remains the live one.
- [`progress/2026-09/2026-09-14-noninf-backlog.md`](../progress/2026-09/2026-09-14-noninf-backlog.md) — the
  zero-inference sweep that ran the structural checks and the sample-array re-analysis.
- `/mnt/raid0/llm/artifacts-df25/champion_anchor_20260828/champion_anchor_validation.json` — the GPU record
  behind the −2.92% `pp512` and −0.06% `tg128` rows (champion `c7c37a0d9` in epyc-llama, where
  `--moe-spec-budget` masks at `src/llama-graph.cpp:1985` inside `build_moe_ffn`).
- `epyc-inference-research/data/moe-spec-bsweep-2026-08-25/` — the CPU B-sweep receipts, including the
  `B = n_expert` gate-skip control that is the mechanism-fire proof the GPU arms lacked.

#### Source References (2026-08-27 MoE-Spec B-sweep)

- [`moe-spec-cpu-spec-dec-integration.md`](../handoffs/active/kernel-champion-and-promotion.md#track-moe-spec-cpu-spec-dec-integration) — the
  2026-08-27 B-sweep table with its three caveats, the surface-reconciliation table, and the proposed
  registry patch (`registry_patch_proposal.yaml`).
- [`autokernel-champion-aggregate.md`](../handoffs/active/kernel-champion-and-promotion.md#track-autokernel-champion-aggregate) — CH-4
  (`c7c37a0d9`): the −2.92% pp512 row — **annotated VOID as MoE-Spec evidence 2026-09-14 (INF-40): dense
  model, the flag's subgraph is absent, and NS at n=6** — and the `tg128` uninformative-by-construction
  finding (2026-08-28).
- `epyc-inference-research/data/moe-spec-bsweep-2026-08-25/` — `findings.md`, `summary.json` and
  `summary_receipt.json`: the canonical run receipts and the pinned binary identity.

### Compiled Update — 2026-09-04 (INF-70 Axis E): α measured on real prompts, and three assumptions that inverted

Qwen3.8-Flash-Next MTP, measured on 24 production prompts (59–682 tokens, chat path, greedy), shared-Q8_0 head,
linear drafting, against a 12.591 t/s plain baseline (pre-2026-09-07 cold scale; hot/cold scale offset `+4.36%`):

| n-max | α | mean accepted len | ×all | ×coding | ×reasoning | ×general | paired min |
|---|---|---|---|---|---|---|---|
| 1 | 0.924 | 1.92 | 1.307 | 1.321 | 1.318 | 1.267 | 1.218 |
| 2 | 0.870 | 2.74 | 1.607 | 1.660 | 1.649 | 1.471 | 1.265 |
| 3 | 0.812 | 3.42 | 1.786 | 1.880 | 1.865 | 1.556 | **1.271** |
| 4 | 0.752 | 3.99 | 1.799 | **1.967** | 1.900 | 1.467 | 1.136 |

#### Three findings that inverted the working assumptions

**1. Toy-prompt measurements UNDERSTATED the deployable gain.** The multiplier measured at a 12-token prompt was
1.44×; at production prompt length, in the very same n-max 2 configuration, it is **1.607×**. The team had spent
effort warning that the short-prompt figure was optimistic. It was pessimistic.

**2. Long prompts accept BETTER than short ones**, monotonically at every depth — at n-max 4, α 0.862 versus 0.707
and 1.98× versus 1.72×. The intuition that a longer context makes the draft head's job harder is wrong here; more
context evidently constrains the continuation. **A speculative multiplier measured on toy prompts is sampling the
worst case, not a representative one.**

**3. Position-1 acceptance is flat at ≈0.91 regardless of draft depth.** Asking the head for four tokens does not
degrade its first prediction; each additional position simply costs ~0.10 of acceptance. So depth is a pure
tail-versus-throughput trade, not a quality trade on the tokens you were getting anyway.

#### Choose the operating point from the tail, not the mean

Aggregate speed peaks at n-max 4 (1.799×) but the **paired minimum** — the worst per-prompt ratio — peaks at n-max 3
(1.271 versus 1.136), and the weakest prompt class does better there too (general 1.556 versus 1.467). The knee is
between 3 and 4: +0.7% aggregate for a materially worse tail. Adopted: **n-max 3 fleet-wide, n-max 4 for
coding-heavy roles**, which is viable precisely because α-by-class is measured and can be a static per-role setting.

α spread by class widens sharply with depth — 9pp at n-max 1 to 27pp at n-max 4 (coding 0.846, reasoning 0.805,
general 0.572). **Draft depth should follow the workload, not a single fleet constant.**

#### Tree drafting is not reachable from an MTP head — an architectural limit, not a tuning gap

A production 122B on the same host achieves 2.12× with `k: 4` **tree** drafting, against 1.80× here. That gap is
**not tunable**: `draft-mtp` and `draft-tree` are separate implementation classes selected from an ordered priority
list and do not compose. The tree drafter's contract requires a *standalone draft model* — vocab compatibility
check, its own sampler on `ctx_dft`, drafts produced via `llama_decode(ctx_dft, batch)`. An MTP head is a single
block with no independent forward, and no `k`/tree-width parameter exists on the MTP path. Against the **linear**
ceiling, 1.967× on coding is near the practical maximum. *Before treating a competitor's multiplier as a target,
check that the mechanism producing it is reachable from your architecture.*

#### Approximate speculation is a policy choice, and it needs its own two gates

MTP on this model is **not lossless**: it diverges from the trunk on the same 11 of 24 prompts at every depth,
deterministically. The operator's ruling — *"approximate MTP isn't an issue as long as it has a decent acceptance
rate and doesn't lead to garbage outputs"* — replaced exactness with two measurable criteria: **no garbage** (120/120 [`INVALID METHOD`: per-prompt sum]
coherent — synthetic-id `COHERENT`/`SHORT` labels per CLS-RECT-1 via INF-70 `classify.py` [words/ascii rules only; replaced by `coherence_gate`] across five arms, classified by reason) and **decent acceptance** (α above). That is a better gate pair than
bit-exactness for a serving decision, but it carries one permanent consequence: **an MTP run is not token-comparable
to a plain run**, so no A/B may have MTP on one arm and off the other, and no greedy-identity gate may run through
the MTP path.

#### Controls that make a multiplier trustworthy

Two cheap controls turned these ratios from suggestive into usable: an **A-B-A that closed at −0.08% drift** with
identical NUMA placement, and a **repeat plain arm 45 minutes later that was 24/24 byte-identical** to the first.
The second is what licenses attributing MTP's divergence to MTP rather than to nondeterminism — without it, "MTP
changes the output" is unfalsifiable.

#### Source References (2026-09-04, Axis E)

- `handoffs/active/cpu-decode-roofline-program.md` — Axis E (E1–E4, E-GATE), B8, BATCH-ENVELOPE
- `/mnt/raid0/llm/tmp/inf70/agents/e3-run/REPORT-FINAL.md` + `tables.md` — the α sweep, six arms, Addenda A/B
- `/mnt/raid0/llm/tmp/inf70/agents/mtp-tip2/{REPORT.md,FINDING-lossless.md}` — the lossless gate and its exonerations
- `progress/2026-09/2026-09-03-inf70-audit.md`

### Compiled Update — 2026-09-09: Qwen3.8 community submissions preserve the DFlash2 scope and expose an `np`-sweep confound

Two community follow-ups were submitted without rerunning inference. PR #75 adds the existing MI210
Qwen3.8-27B DFlash2 concurrency sweep as a supplementary section rather than a main-table row, because
the repository's main table uses a different client instrument, speculative path and kernel identity.
The submitted values are 79.2, 109.4, 167.8 and 179.1 aggregate tokens/s at `np=1/2/4/8`; aggregate here
means the sum of per-slot server-reported rates and excludes client-side scheduling tail. The submission
also records context 16,384, warmup/sampling details, the unstable-clock launch at `np=8`, and that
dispersion is not monotone: `np=4`, rather than `np=8`, was the least stable measured point.

A source audit found that `calibrate_floor` changes the prompt set when `np` changes: it maps one distinct
prompt to each slot, so `np=1` sees prompt 1 while `np=8` sees all eight. Fixed-`np` kernel A/Bs remain
properly prompt-matched because both arms receive the same set. A sweep whose independent variable is
`np` cannot separate concurrency from prompt mix. The observed 4-to-8 turnover is consistent across its
three launches, but the causal concurrency claim stays bounded until a prompt-matched sweep is authorized.
No live run or pending process was created by this follow-up.

PR #76 adds a quantization column and sorts the community table by bits per weight. Footnote review
resolved 66 of 68 rows; the two unresolved early rows remain marked unknown. A mechanical multiset check
preserved every pre-existing Baseline, With-flag, n-max, Acceptance and Contributor cell through the
reorder. The resulting distribution shows that 45 of 68 rows are in the 4-bit tier, including 22
UD-Q4_K_XL and 17 Q4_K_M rows. Both PR outcomes remain pending external maintainer review. A future
prompt-matched `np` sweep and a separate MTP-path concurrency sweep require a GPU measurement window and
explicit authorization; neither is represented as completed work.

#### Source References (2026-09-09 community follow-up)

- [`2026-09-09-adhoc-qwen38mtp.md`](../progress/2026-09/2026-09-09-adhoc-qwen38mtp.md) — source audit,
  submitted values, integrity checks, scope limits and pending follow-ups.
- [sudoingX/qwen38-mtp PR #75](https://github.com/sudoingX/qwen38-mtp/pull/75) — supplementary MI210
  DFlash2 concurrency section.
- [sudoingX/qwen38-mtp PR #76](https://github.com/sudoingX/qwen38-mtp/pull/76) — quantization column and
  quant-ordered table.


### Compiled Update — 2026-10-03: the 27B serves DFlash2, and drafter selection is now a compile input

**Confidence: verified** for the production state: the signed receipt, the stack-launched argv, the load log, the
promotion-gate check and the VRAM sampled during the reload. SW-9 on GPU is also verified, by a P C P A/B with
residency proven on every arm. The 91.7 tok/s single-stream figure is **one request, not a measurement**. The
production-shape measurement (Q38-T7) is still owed.

- **:8083 runs DFlash2 from 2026-10-03.** On 2026-10-01 the operator found the production 27B (Qwen3.8-27B-Q8_0,
  serving `architect_critic`, `coder_escalation` and `ingest_long_context`) on `--spec-type draft-mtp
  --spec-draft-n-max 4`. That was five weeks after the 2026-08-27 ruling made DFlash2 its spec-decode path.
  - The operator signed `RATIFY-STACKCHG-DFLASH2-20261003` at 2026-10-03T04:39:55Z.
  - `reload architect_critic` gave PID 3793153 with `-md Qwen3.8-27B-DFlash2-Q8_0.gguf -ngld 99 --spec-type
    draft-dflash --spec-draft-n-max 8`. The kernel clamps that to 7. The shape is np 4, `-c 196608`, q8_0 KV and
    kv-unified.
  - `check --run-promotion-gate` reported runtime_attestation, serving_shape_capacity and promotion_gate ok.
- **Why it took five weeks: the ruling never compiled.** It lived only as prose in two handoffs. Its one checkbox
  belonged to INF-62, a lane with no write path into the registry, and nothing structural could carry it:
  - the master had no drafter field;
  - `compile_lean` had no selection input;
  - `stack_priors` enabled speculation only for `draft-mtp`;
  - the launcher could not emit `-ngld`.

  The 2026-07-31 `production_recipe: draft-mtp` had been hand-copied into each role. The 27B swap re-inherited it,
  and so did ARCHSWAP. So did the v10 freeze, although that freeze was qualified on DFlash2 vs MTP (np4 ratio 1.239).
- **DRAFT-SEL-1 (orch `d3233170`, research `be2cc414`).**
  - The master lists every acceptable drafter per model (`roles.<model_role>.drafters`).
  - `stack_topology.yaml` `drafter_selection:` picks one per launching server (`{architect_critic: dflash2}`).
  - Compile fails on an unlisted or alias-keyed selection, on a hand-carried drafter field, and on a model with more
    than one drafter and no selection. There is deliberately no default, because a default is how :8083
    re-inherited MTP.
  - `stack_priors` now enables speculation for `draft-dflash`, `draft-simple` and `draft-eagle3`.
  - The global `production_recipe: draft-mtp` became `default_spec_type`, scoped to n-gram composition.
- **Rules fed by the incident:**
  - An operator recipe ruling becomes a registry field plus a compile check, never handoff prose
    (SCG-RULING-TO-FIELD).
  - Every kernel freeze re-selects each role's spec-decode recipe. If the selection does not change, the promotion
    receipt records why (CH-17).
  - The other served roles still compile with a `LEGACY drafter` warning (DRAFT-SEL-2):
    - the Qwen3.6-27B rollback anchor;
    - `architect_general`'s `spec_overrides: {draft_max: 4}`, a second argv writer after compile;
    - the 35B-A3B MTP aliases;
    - the top-level `dflash_drafters:`;
    - an MTP research recipe that measures the sidecar `mtp-Qwen3.8-27B-Q8_0.gguf`. Production self-drafts from
      the model file, so AutoKernel's MTP denominator is not the production argv.
- **Fast path first.** At 04:30:01Z an operator-terminal relaunch with the target argv (PID 3737649) gave 91.7 tok/s
  single-stream decode, with draft acceptance 450/490. workspace-76's MTP probe gave about 37–41 tok/s at the same
  shape. This is one request, not a measurement.
- **VRAM.**
  - The master records `vram_non_kv_gib: 37.92` as MEASURED for DFlash2: KFD on PID 3737649 minus 6.38 GiB of KV.
  - The process holds 44.30 GiB at runtime.
  - A sampler armed before the reload read a new-process load-time peak of 43.49 GiB. The peak is below the runtime
    figure, so the runtime-derived 37.92 stays the conservative number (Q38-T8).
  - n-max 7 instead of 8 should save about 0.58 GiB of GDN state, because the ring is sized from the unclamped value.
    That rides KVU-16.
- **Still owed (Q38-T7).** DFlash2 has never been measured at np 4 / `-c 196608` / q8_0 / kv-unified. The recipe
  runs used ctx 16384 f16, 65536 f16 and DF2-5 at 4096×np. Owed:
  - coherence at production prompt length;
  - MTP vs DFlash2 decode, paired with a correctness check at production context;
  - acceptance on organic traffic;
  - n-max 7 vs 8.
- **Do not pool across the swap.** Every 27B-role latency or decode figure taken before 2026-10-03 04:44Z ran on
  `draft-mtp` n-max 4.
  - Weights and template are unchanged, so answer quality is unaffected by construction: speculation is lossless,
    apart from the DF2-6 near-tie caveat.
  - KVU-1b / M-3b (MTP depth 4 vs 8) no longer have a production arm.
- **SW-9 exercised on GPU (V6R-4d.2 PASS, 2026-10-01).**
  - Setup: production Qwen3.8-27B Q8_0 with its MTP draft, arms P C P on :8197.
  - The champion `gpu-20260929-90c12df42` (b10308) returns probs on every draft-mtp token at `n_probs>0`. v10
    (b10303) still lacks them.
  - Identity: C==P.
  - pp/tg tok/s: P 886.9/39.01, C 884.4/38.83, P 875.1/39.00. That is pp +0.39% and tg −0.46%, against a 2% floor.
  - The GPU side of the champion is no-regression vs v10. A v11 candidate built from a descendant tip reruns the A/B
    on its own full GPU build.

#### Source References

- [Qwen3.8-27B replaces Qwen3.6](../handoffs/completed/mi210-serving-program.md#track-qwen38-27b-replace-qwen36) — the DFlash2 selection box, Q38-T7 (owed) and Q38-T8 (load-time VRAM peak).
- [DFlash2 block-drafter build](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build) — the IN PRODUCTION banner and how the ruling stayed prose.
- [Stack-change governance pipeline](../handoffs/active/stack-lifecycle-program.md) — STACKCHG-DFLASH2, DRAFT-SEL-1, DRAFT-SEL-2, SCG-RULING-TO-FIELD.
- [Incident log](../docs/reference/agent-config/INCIDENT_LOG.md) — INC-20261003-dflash2-ruling-never-compiled, INC-20261003-urgent-fix-slowed-by-bundling.
- [2026-10-03 workspace-ec progress](../progress/2026-10/2026-10-03-workspace-ec.md) — the fast path, the bring-up and the VRAM sampler.
- [AutoKernel champion aggregate](../handoffs/active/kernel-champion-and-promotion.md#track-autokernel-champion-aggregate) — V6R-4d.2; CH-17 moved 2026-11-07 to [v11-promotion-checklist.md](../handoffs/active/v11-promotion-checklist.md).
- [Speculative decoding MTP refresh](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh) — SW-9 on GPU; SR-5 is next.
- [KV unified stack rollout](../handoffs/active/kv-cache-program.md#track-kv-unified-stack-rollout) — KVU-1b / M-3b superseded; the n-max 7 saving rides KVU-16.

### Compiled Update — 2026-10-06 (evening): copy-spec is a measured win on code edits, the ngram cap sweep picks 32, and the "divergence" was the n_rs_seq=0 numeric regime

**Confidence: verified for the measured rows (CPU frontdoor Qwen3.6-35B-A3B-MTP Q8_0, greedy, one request per prompt per arm, server restarted between arms); inferred for the divergence explanation (3 prompts, offline log analysis); source-read only for the cafe-llama verdicts.** The 2026-07-30 ngram retraction stands for non-copy prompts; this section is the first measured re-grade on prompts where copying can happen.

- **COPYSPEC-P1 (canonical :8070, full host).** ngram-mod (n-min 4, cap 4) plus MTP against production MTP-only: code edits +5.25% (noise floor 0.40%), RAG +0.84%, all +3.22%; the ngram+MTP arm was byte-identical to production on 85/85 prompts. Only prompts that actually repeat text gain; prose and MCQ do not. The "general" set was MCQ, so the prose control is invalid there (COPYSPEC-SWEEP). Evidence: [p1-summary](../artifacts/copyspec-20261006/p1-summary.md).
- **Cap sweep (trimmed window: debugbench 40 + prose 15, arms P, W32, W64, repeat of P as the floor).** Raising the ngram draft cap (`--spec-ngram-mod-n-max`) from 4 to 32 gave +20.66% on debugbench and +17.01% on ALL (floor 0.12%), identical to P on 55/55 prompts; cap 64 gave +14.07% / +11.73%. Mean generated ngram draft length was 99% of the cap at both settings (drafts saturate), but accepted length rose only from 15.8 (cap 32) to 20.2 (cap 64) while acceptance fell from 0.510 to 0.444, so width past 32 buys verify cost and no net speed. Cap 32 is the working value for the v11 champion candidate; the earlier width run (cap 8 +14.06%, cap 16 +20.50% on code edits, floor 3.26%, a failed GPU job overlapped its start) is a different set and floor, so 16 versus 32 is not ranked here. Prose gained +1.7% with only 1 to 3 ngram drafts, i.e. there is nothing to copy. Evidence: [capsweep-summary](../artifacts/copyspec-20261006/capsweep-summary.md), [width-summary](../artifacts/copyspec-20261006/width-summary.md), [FOLD](../artifacts/copyspec-20261006/FOLD.md).
- **The ngram-only control diverging on 32/85 prompts was a numeric regime, not a spec bug.** The ngram-only arm (NO) runs with `n_rs_seq=0` (graph 3587 nodes, 251 MiB recurrent buffer) while P and the ngram+MTP arm (NM) run `n_rs_seq=4` (3947 nodes, 1256 MiB); NO therefore uses checkpoint restore plus re-decode (220 restore lines against 0 in P and NM). Running production with `--spec-type none` on the three NO-diverging no-draft prompts reproduced NO byte-for-byte on 3/3 and differed from P, and the token at the first difference was a near-tie in two of three (top-2 gaps 0.0225, 0.1097, and 0.2268 nats; the third is larger than the "near-tie" bar, and requesting logprobs could itself move numerics). Reading: single-row `n_rs_seq=0` decode is a different floating-point path from the multi-row verify path, the same 1-row versus multi-row split already recorded for DFlash2 (2026-09-17). Consequence: the NM and W arms share P's graph, so their 85/85 and 55/55 identity is meaningful; NO is not a valid identity reference for them. Limit: 3 prompts, the checkpoint-restore path itself is not proven correct. Evidence: [NO_DIVERGENCE](../artifacts/copyspec-20261006/NO_DIVERGENCE.md), [nospec-check](../artifacts/copyspec-20261006/nospec-check.md).
- **cafe-llama.cpp intake verdicts (kozmic-labs fork, intake-1925 with dives 1926/1932 to 1936; read from disk at `0ae77ef49`, nothing run).** `--spec-adaptive` is a simplified copy of Strata Layer A with an absorbing zero window (`common/speculative.cpp:2974-2984`), so Cascade and Strata Layer B re-probe instead (NARROWED). The rs-rollback harness covers single-token autoregressive decodes only, not an MTP verify batch, and hard-codes `n_gpu_layers=99` (CONFIRMED with limits; CAFE-4 builds the verify-batch mode). GDN raw-gate fusion and CPU rows mode are real but wired for `qwen35` only, not `qwen35moe`, and rows mode is CPU/Metal only (PARTIAL). K-mean-centering is softmax-invariant for qwen35 and its only measurement is Q4_0 on one unnamed model (KNOWLEDGE). The CUDA MoE expert cache is a conditional rebuild (CAFE-7, gated on skew measurement) and moe-direct is a hypothesis with no data. TurboQuant types, DFly, Strata PR #1010 and MoE-Spec budgeting were declined with reasons recorded in the progress log. COPYSPEC-WIDTH (`defa269af`) may overlap CAFE-1..4 after the next upstream pull.

Sources: [speculative-decoding-mtp-refresh handoff](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh), [Oct 6 workspace-ec progress](../progress/2026-10/2026-10-06-workspace-ec.md), [p1-summary](../artifacts/copyspec-20261006/p1-summary.md), [capsweep-summary](../artifacts/copyspec-20261006/capsweep-summary.md), [NO_DIVERGENCE](../artifacts/copyspec-20261006/NO_DIVERGENCE.md).


#### Registry source and override attestation — 2026-10-07

[Published source and original97/97](../artifacts/ni08/registry-banner-override-source-20261007/README.md) accept truthful canonical/noncanonical compiler banners and expired/wrong-PID undeclared override refusal. A wider edit-master documentation sweep remains independent; synthetic controls grant no live environment, capacity or serving warrant.


#### Ratified one-drafter source prose — 2026-10-07

The [INF50 checkpoint](../artifacts/ni08/inf50-retired-policy-source-acceptance-20261007/README.md) publishes Researchc49729505b6b85bcc2ef68255168014b4ae6a84d: one retired-field historical prose scalar, with operative YAML semantics and ratification receipt bytes unchanged. The [speculative-decoding owner](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh) now records the ratified one-drafter contract: model-role drafter eligibility and per-server selection govern; the earlier composed recipe is historical. Exactly SR-5 closes. NG5 and runtime parents remain open.

The generated APP lean remains stale and unaccepted. New SR5-LEAN-DOC-PROJECTION and VB-INF50-LEAN-DOC-PROJECTION prospectively bind actual registry_compiler --dry-run full YAML delta and immutable source/cache identity as UNGRADED document/artifact dependencies through VB-NI07-DOC-DEPS. Any operative delta refuses publication. There is no fabricated JUnit/native TRUE gate, new grading ladder or compiler/runtime acceptance at this source checkpoint.

### Compiled Update — 2026-10-20: verify-width invariance is an open observation task on gfx90a, not a settled property

**Confidence: inferred** (source-level synthesis of the 2026-10-20 intake; no gfx90a measurement exists yet).

The 2026-10-20 intake (records `intake-2037#record`, `intake-2039#record`, `intake-2044#record`, `intake-2045#record`, `intake-2046#record`) collected llama.cpp reports that multi-row speculative verification can differ numerically from single-token decode depending on batch width. None of the eight sources contains a gfx90a/CDNA measurement: the one ROCm report was gfx1151 and was retracted by its author, the AMD data point is gfx1201 only, two reports are NVIDIA and one is Vulkan. MI210 behaviour must therefore be cited only from the project's own probe output: AKX-ALL-26 (first failing verify width per op, type and backend on CPU and gfx90a HIP, with an optional Vulkan-on-MI210 column) or DF2-18 (the champion's multi-row verify forward versus single-token decode, `rowexact` on HIP per width, plus a width-gate inventory). AKX-ALL-27 then carries width invariance as an observe-only keep dimension with a fixed reporting recipe, and DF2-17 is the 1600-token parity replay. A design principle retained from the stalled upstream PR (kernel-path selection should not depend on batch size; serial N=1 is the specification) is context only. An invariant-variant prototype and an exact-argument-role speculation A/B stay monitor items (M6) with no checkbox until a probe attributes a first failing cell to a pinnable route AND DF2-17 shows a spec-arm failure.

#### Source References (2026-10-20 verify numerics)

- [AutoKernel all-devices handoff](../handoffs/active/autokernel-akx-program.md#track-autokernel-all-devices-all-dimensions) — AKX-ALL-26/27 and the claim-hygiene rule.
- [DFlash2 experimental build handoff](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build) — DF2-17/18 and the M6 exactness monitor.
- [AutoKernel cross-workload keep gate](../handoffs/active/autokernel-akx-program.md#track-autokernel-cross-workload-keep-gate) — refuse-mode width-invariance keep gating (monitor).
- [2026-10-20 progress note](../progress/2026-10/2026-10-20.md) — batch scope and second-reader corrections.

### Compiled Update — 2026-10-20 (second pass): two open tasks on the DFlash2 serving contract

**Confidence: verified** for the banked DF2-6/DF2-8 parity numbers as the handoff states them; the per-class question is open.

The Qwen3.8-27B handoff filed two tasks from the same intake. Q38-T9 is a no-inference per-class replay of the banked Q38-T7 phase A (24 prompts by 2 arms) to ask where DFlash2 at n-max 7 loses to no-draft. Its rule is pre-declared: a class with at least three qualifying prompts and a token-weighted decode ratio below 1.0 files a paired class-stratified live A/B (n-max 7, 4 and 0); otherwise the note records that the 24-prompt mix cannot refute a prose or chat sign flip. Prompts with fewer than 50 predicted tokens are listed and excluded, never silently dropped. Q38-T10 states where the selection decision is recorded that speculative serving is not bit-identical to non-speculative greedy on this stack: in DF2-6/DF2-8 (12 prompts, 256 tokens) six prompts differ for DFlash, all six first divergences at top1-top2 margins of 0.005-0.079, and draft-simple fails too; it is exact only under `LLAMA_SPEC_EXACT=serial`, which gives no speedup. Parity-gated and eval-reproducibility runs must therefore use spec off or serial-exact, so "parity was attributed away from DFlash2" cannot be misread as "parity holds".

#### Source References (2026-10-20 second pass)

- [Qwen3.8-27B replace Qwen3.6](../handoffs/completed/mi210-serving-program.md#track-qwen38-27b-replace-qwen36) — Q38-T9 and Q38-T10.
- [GPU serving tie-in program](../handoffs/completed/mi210-serving-program.md) — current serving posture for the 27B.
- [DeepSeek-V4.1-Flash evaluation](../handoffs/active/deepseek-v41-flash-evaluation.md) — DSpark drafter replacement (W6) as the other speculative surface in flux.

### Compiled Update — 2026-10-21: the Q38-T10.1 control arm passed, the serving-gate rule is predeclared, and SPEC-RNG.1 has only sampler-level evidence

**Confidence: verified for the control arm and the predeclared rule; the serving gate has NOT reported, so there is no second verdict.**

- **Control arm passed (2026-10-20, MI210, champion `4348de400`, 20 prompts).** Token identity: A/A 20/20 identical; per-request `speculative.n_max: 0` vs a spec-off server 20/20 identical; the same beside a speculating background 20/20 identical (every prompt overlapped drafting requests); default speculation drafted 1343 tokens and differed on 1/20. The staged judge first printed VOID_GUARDS: a guard-semantics bug, because llama-server OMITS `timings.draft_n` when nothing was drafted (`tools/server/server-task.cpp:261`; upstream asserts it in `test_speculative.py:104`). The guard now treats a missing `draft_n` as 0, and it is not vacuous since arm (iv) reported 1343 drafted tokens. Prod flag flipped ON (spec-off-judges). Evidence `artifacts/gpu-queue-20261020/q38-t10-1/`.
- **Serving-gate half staged, not run.** An 80-prompt frozen corpus from the local question pool (sha256 `224e7d92...`), cap n_predict 512, truncated pairs counted and listed, fewer than 59 clean gives INSUFFICIENT_N, not a pass.
- **Decision rule predeclared by the operator before any result existed (2026-10-21T09:08:36Z).** "Net, paired": R = prompts that pass spec-off and fail spec-on, G = the reverse; FAIL iff a one-sided exact McNemar/sign test of R vs G gives p < 0.05, else PASS. The strict reading and the Clopper-Pearson bounds are informational only. This replaces the 5% upper-bound gate for the second verdict (distributional parity); the control verdict is unchanged. The runner must report R, G and the exact p (Q38-T10.1a; record `serving-gate/PREDECLARED_RULE.md`, sha256 `350a2a20...`).
- **SPEC-RNG.1 (position-keyed RNG) is gated by an env var and has only sampler-level evidence.** `LLAMA_RNG_POSKEY` on `experimental/intake-fixes-20261020` (`9154bb28f`); `test-spec-rng-poskey` fail=0 covers sampler-level determinism and distribution only. Server-level acceptance (np 1 vs 4, speculative depth 0 vs 3 giving identical seeded output) is open (SPEC-RNG.1.1), and under the ONE-champion rule the env gate must become an argv/request switch before any fold; env only as a diagnostic kill switch.

#### Source References (2026-10-21)

- [Qwen3.8-27B replace Qwen3.6](../handoffs/completed/mi210-serving-program.md#track-qwen38-27b-replace-qwen36) — Q38-T10.1 control arm, staged gate, predeclared rule.
- [Speculative decoding MTP refresh](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh) — SPEC-RNG.1 notes.
- [Benchmark analyst guide](../docs/guides/agent-workflows/benchmark-analyst.md) — gate-rule predeclaration context.

### Compiled Update — 2026-10-21 (sweep 5): LiLiCorr DFlash on Nemotron Bolt is no net win yet, the 1017 DSpark drafter, and the serving gate passes

**Confidence: verified** for the recorded runs. The LiLiCorr speed run is **indicative** (NEMO-LILI-1).

- **NEMO-LILI-1: the LiLiCorr DFlash drafter for Nemotron 3.5 Bolt on the MI210** (build `gpu-20261021-58a98f088-c-nemotron-dflash`, NVIDIA recipe flags, host threads 72-79).
  - **Without the drafter.** tg 52.0 to 52.6 t/s, pp 939 t/s.
  - **With LiLiCorr.** tg 32.4 / 52.1 / 34.8 / 59.1 t/s on 4 greedy prompts. Acceptance is 49% (36 to 78%) and pp is 744 t/s. At temperature 1.0 it gives 33 to 66 t/s.
  - **Net.** It wins only on high-acceptance prompts and is about 35% slower on prose, because a round costs about 97 ms against 19 ms per plain token.
  - **Exactness.** `LLAMA_SPEC_EXACT=serial` output is identical to the no-drafter run. Batched verify diverges, which is a target-numerics effect.
  - **Open (NEMO-LILI-2).** Profile one round (target batched 7-token verify against drafter encode, inject and draft decodes). Also: the drafter-on-CPU control aborts at reserve, because the drafter shares the target's ROCm-resident `output.weight`. That affects any DFlash drafter.
- **DS41-W6: a DSpark drafter for the 1017 target** (`DeepSeek-V4.1-Flash-1017-DSpark.gguf`, research `c11c512f2`). The 1017 MTP shards changed, so the Sept drafter no longer matches.
  - **Result.** The new drafter passes the B13 conversion checks and spec-decodes on 1017. Its alpha is 0.582 / 0.476 against Sept's 0.609 / 0.486 (blocks 2 / 3, 16 prompts).
  - **W6.2, partial.** Block 2 shows A−B −1.9 pp, CI [−4.2, −0.0], from n=2 pairs; block 3 shows −0.9 pp from n=1 (research `37cc352cc`).
  - **Remaining.** At least 3 more pairs, one server at a time (two concurrent DS41 servers caused the earlyoom kills), plus a greedy identity pass. The Sept drafter is kept until then.
- **Q38-T10.1: DFlash2 distributional parity holds for the 27B serving role at this n.** Both phases passed the predeclared Net-paired rule: R=0, G=0 over 160 pairs, A/A 80/80 in each phase, and 2 GPU prompts excluded as 512-token truncations that fail in both arms. This closes the "no gate result yet" line of the 2026-10-21 update above. The per-request `speculative.n_max: 0` control arm had already passed (see that update).

Sources: [AutoKernel champion aggregate](../handoffs/active/kernel-champion-and-promotion.md#track-autokernel-champion-aggregate), [DeepSeek V4.1-Flash evaluation](../handoffs/active/deepseek-v41-flash-evaluation.md), [Qwen3.8-27B replace Qwen3.6](../handoffs/completed/mi210-serving-program.md#track-qwen38-27b-replace-qwen36), [Progress sg-verdict](../progress/2026-10/2026-10-21.md), [Progress workspace-58](../progress/2026-10/2026-10-21-workspace-58.md), [Progress nemotron-bolt](../progress/2026-10/2026-10-21-nemotron-bolt.md)

### Compiled Update — 2026-10-22 (wrap-up sweep 15, workspace-58): grammar cost is reject-resample, and the frontdoor runs its turn-1 grammar eager

**Confidence: verified** for the window measurement (real Qwen3.6-35B-A3B-MTP-Q8_0 frontdoor logits, verdict `OPENS_DI110`) and the offline replay (5,450 tool calls, two tokenizer families). The code-path answer is a static read with file:line evidence. The lazy-versus-eager validity A/B is **open**.

- **The eager tool-call grammar costs about 8x the lazy one.** At T=0.3, eager takes 17.2% of the step (4.27 ms/token at B1, 15.8% at B5) and lazy takes 2.1% (0.52 ms). Rejection rates are 14.5% and 2.8%. Nearly all of the cost is reject-resample: slow steps take ~29 ms against ~0.28 ms for fast ones. The schema-eager cells are small (≤ 0.2% at T=0.3).
- **Forced-span drafting has little to give.** The trimmed forced share is 8.34% on the Qwen XML tool-call format (ceiling 1.09x) and 2-4% on JSON (ceiling 1.02-1.04x). Compact whitespace raises the JSON share from 2.07% to 3.84%.
- **The canonical-trim guard over-trims and never under-trims.** At most 2 trailing tokens ever differ, against a 4-token guard.
- **The gate opened on its cost clause, not its share clause.** That opened SPEC-GRAM.3, the llguidance-ON arm that removes reject-resample. SPEC-GRAM.4-7 depend on it.
- **The production frontdoor is EAGER on its only live grammar path (GRAM-LAZY-1 step 1).** The REPL turn-1 GBNF is sent as a raw `grammar` field with no `grammar_lazy` and no triggers, so it masks from token 0. The chat `tools` path would be lazy for `auto`, but the frontdoor REPL never sends tools.
- **Next step.** Step 2 merges with UFH14-LB3.1b into one 4-arm A/B, `off|legacy|call|lazy-legacy`. Its predeclared rule: adopt lazy iff the paired validity CI lower bound is ≥ −1 pp and median step time falls ≥ 5%.

#### Source References (2026-10-22 wrap-up sweep 15)

- [handoffs/active/speculative-decoding.md](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh) — SPEC-GRAM.2 results and gate evaluation, SPEC-GRAM.3-7, GRAM-LAZY-1

### Compiled Update — 2026-10-24 (wrap-up sweep 9, delta over 2026-10-23)

- **SPEC-RNG-1.2 runner built and GPU build gate passed 9/9.** Six arms (stateful vs poskey RNG at depth 0/3/7 via per-request `rng_poskey` and `speculative.n_max`) on one :8083-shaped np4 DFlash2 server, 3 prompts x up to 600 disjoint seeds x 12 tokens, chi-square homogeneity of per-position token marginals (index 0 as null control) plus an acceptance Welch test and a 48-seed alone-vs-batch reproducibility probe. A Python mirror of the rejection path shows poskey preserves the target at depth 0/3/7 and detects a reused-uniform defect. The rule was predeclared before any run; `spec-rng-1-2-gpu-build` passed at 16:55Z and the measurement row is booked for the early hours of 10-24. No result yet.
- **KPF-13.1 restore result bears on drafters.** DFlash2 (SWA drafter) restore fails the v3 rule only on 4 deterministic near-tie token divergences with acceptance inside the interval; plain-MTP CPU passes 12/12 on every arm. Skipping `load_dft` for plain drafters is not shown output-equivalent (keep it). See [kv-cache.md](kv-cache.md).

Sources: [speculative-decoding-mtp-refresh](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh), [kv-prefix-fork-and-paged-attention](../handoffs/active/kv-cache-program.md#track-kv-prefix-fork-and-paged-attention)

### Compiled Update — 2026-10-27 (operator wiki sweep, workspace-58)

**Confidence: inferred** for the estimates (planning figures, unmeasured); **verified** for the acceptance reading.

- **DF2-QWOPUS (train a DFlash2 head for Qwopus) is scoped, not decided.** Planning estimates: a pilot of 0.5-1 MI210 card-day, a 20-50M warm-start of about 3-8 card-days, and 8-15 engineer-days (+/-50%, conditional on K1). The INF-62 audit adds the data/checkpoint contract: target Q8_0 GGUF plus tokenizer/template, per-position taps at layers [6,20,34,48,62], width 5120, bf16 = 51,200 B/token, hard next-token labels, and a resumable training state of about 30 GB (estimate). ([dflash2-block-drafter-experimental-build](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build) DF2-QWOPUS; [2026-10-27 harvest](../progress/2026-10/2026-10-27-workspace-58.md); `/mnt/raid0/llm/tmp/codex-ni-20261027-inf62-scope-audit/INF-62-REPORT.md`)
- **K1 (<= 4 GPU-h) gates any training card-days.** It needs the Qwopus GGUF located or re-acquired first, because `/mnt/raid0/llm/models/Qwopus3.8-27B-Flash.Q8_0.gguf` is currently absent, and it also needs the feature dumper and ROCm/NeMo environment. The protocol is unchanged: the DF2-4 12-prompt set, none / MTP n-max {2,4,6,8} / base DFlash2 n8, plus a no-think role A/B against Qwen3.8-27B. ([dflash2-block-drafter-experimental-build](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build) DF2-QWOPUS-K1; [2026-10-27 harvest](../progress/2026-10/2026-10-27-workspace-58.md))
- **The rocWMMA ON/OFF FA path does not move DFlash2 acceptance** in the FA4 model-level check (0.681 vs 0.689, one run per arm). See [hardware-optimization](hardware-optimization.md). ([kv-unified-stack-rollout](../handoffs/active/kv-cache-program.md#track-kv-unified-stack-rollout) V11-FA-4; [2026-10-27 harvest](../progress/2026-10/2026-10-27-workspace-58.md))
- **HSF-5.P mirror restore changes drafting state.** A lag-truncated save skips the live draft-state save and restore clears `ctx_dft`, so B rebuilds drafting state differently (continuation draft counts 90/50 vs 55/55). See [inference-serving](inference-serving.md). ([HSF-5.P findings](../docs/design/hsf-5p-host-kv-mirror-findings-20261027.md))

Sources: [dflash2-block-drafter-experimental-build](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build), [kv-unified-stack-rollout](../handoffs/active/kv-cache-program.md#track-kv-unified-stack-rollout), [HSF-5.P findings](../docs/design/hsf-5p-host-kv-mirror-findings-20261027.md), [2026-10-27 harvest](../progress/2026-10/2026-10-27-workspace-58.md)

### Compiled Update — 2026-10-27 (operator full wrap-up, Codex NI, cutoff 14:56:35Z)

**Confidence: verified** (accepted task receipts and source records listed below).

The Q38 correctness result remains separate from speed: 16/16 correctness passed, while timing was confounded. C5’s r10 graph clearance was withdrawn because C++ caller edges were missing; r11 cold reparse is pending full-index output. A canceled Qwopus attempt supplies no measurement. These records do not support a comparative performance claim.

Sources: [Qwen speculative](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh) · [C5 graph](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh) · [2026-10-27 Codex full wrap](../progress/2026-10/2026-10-27-codex-ni-full-wrap-1456.md)

### Compiled Update — 2026-10-27 (incremental full wrap, 16:26:29Z)

**Confidence: verified** for the accepted source audit and preparation receipts; no inference-performance claim is added.

- **C5 r11 repairs a specific GitNexus C++ call-edge defect.** Six sampler call sites and five caller functions were proven, with LOW/MEDIUM impact only for the audited grammar targets. The r10 fold conclusion remains withdrawn. This is a GitNexus tool repair; it grants no full-graph, global-C5, llama source-application, fold, or INF-50 completion authority.
- **XGRAMMAR-A2 native checks and INF-50 split preparation stop before a graph result.** The candidate-only native check passed four sealed binaries; no baseline native comparison or performance run is recorded. The accepted parse-only split packet passed preparation controls and sent READY (`socket_sent`; recipient confirmation pending), but had no normal-run grant or completed capsule recorded at the cutoff. Stage 2 remains conditional on a genuine stage-1 capsule and a separate review.
- **The Qwopus/K1 branch is administratively cancelled.** The canceled partial was deleted under explicit approval, but the dependent PF still refuses the 150 GiB disk floor. No K1 measurement is recorded at the cutoff; this cancellation does not clear the separate KPF gate.

Sources: [C5 caller-graph handoff](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh); [2026-10-27 result harvest](../progress/2026-10/2026-10-27-workspace-58.md); [refactor checkpoint](../progress/2026-10/2026-10-27-refactor-campaign-wrap.md); [Codex full wrap](../progress/2026-10/2026-10-27-codex-ni-full-wrap-1625.md); [DF2 Qwopus handoff](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build)

### Compiled Update — 2026-10-28 (operator wiki sweep, workspace-58)

**Confidence: verified** (accepted receipts; scope limits stated per bullet).

- **Q38-T7b phase C repaired: cache-free pair PASS, a valid speed result.** N arm 16/16 PASS. With `cache_prompt=false` (cache_n 0 on all rows, build 10303) correctness PASSes, aggregate decode is 24.14 tok/s, draft acceptance 0.36, and the drafted arm is faster on every stream. This replaces the cache-confounded 14.13 tok/s phase C figure; the C2 row is ticked. ([qwen38-27b-replace-qwen36](../handoffs/completed/mi210-serving-program.md#track-qwen38-27b-replace-qwen36))
- **DF2 native row-exact readout: FIXED verdict, byte job done.** Q8_0 and Q4_K each reproduced a width-2 difference in all three D27 shapes with the candidate off and none through width 8 with it on (three repeats, width-1 identity passed). The owner-run byte successor completed rc0 at 23:09:16Z: 210 distinct Q8_1 row tuples rederived, injected mutation refused, shared grade valid. Scope is native model-free in-path byte memcmp only; no model parity, timing or promotion claim. ([dflash2-block-drafter-experimental-build](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build); [DF2 follow-ons](../progress/2026-10/2026-10-27-df2-native-followons.md))
- **XGrammar A2 CPU: parity passes, candidate is slower.** v2 parity 16/16 schema-valid and byte-identical to baseline; v3 paired step-grammar p95 0.0666 ms baseline vs 0.0721 ms candidate (lower is better, about 8% slower). No LLM, serving or 5x claim; A2 stays open. ([speculative-decoding-mtp-refresh](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh))
- **INF-50 GNX split executed at C72 scope.** Stage 1 parse rc0 (genuine capsule, 226 cache hashes verified). Stage 2 R2 resolve rc0 in 2331 s: six sampler source sites, five callers, both `llama_grammar_init_impl` overloads, status SCOPED_C72_SENTINELS_PASS_REVIEW_ONLY. No fold authority and no global C5 clearance. ([speculative-decoding-mtp-refresh](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh))

Sources: [qwen38-27b-replace-qwen36](../handoffs/completed/mi210-serving-program.md#track-qwen38-27b-replace-qwen36) · [dflash2-block-drafter-experimental-build](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build) · [speculative-decoding-mtp-refresh](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh) · [DF2 follow-ons](../progress/2026-10/2026-10-27-df2-native-followons.md)

### Compiled Update — 2026-10-31 (operator wiki sweep, workspace-58)

**Confidence: verified** for retained-trace diagnostic (NEMO-LILI-2) and filed native results; CAFE-1, SW-2 and 35B MTP legs are unrun; no speed, acceptance-policy or promotion verdict.

- **NEMO-LILI-2: a DFlash round costs ~4.4x a plain token and the target dominates.** On the Bolt IQ2_XXS + LiLiCorr GPU image, 36 identical interior rounds average 80.4177 ms target verify + 11.1099 ms aggregate drafter = 91.5276 ms summed GPU kernel time versus 20.8195 ms per plain token (4.3963x); the target is 87.86% of round work and 121/225 drafts were accepted. Encoder, injection and draft-decode substages were not timed separately and no hardware-counter causality is claimed; the CPU-drafter control still aborts at reserve because the drafter shares the target's ROCm-resident output.weight. ([source](../handoffs/active/kernel-champion-and-promotion.md#track-autokernel-champion-aggregate))
- **Greedy-determinism and draft counts under np4 vs serial (GPU-ZOS-2.3).** np4 A/A showed 24/24 token mismatches (inconclusive); the serial tier with 27B+DFlash weights agreed on all tokens, draft counts and accepted-draft counts across four arms: correctness PASS, ship unauthorized, speed untested. ([source](../progress/2026-10/2026-10-31-zos23-serial-r4.md))
- **DFlash nonfinite diagnosis: ROCWMMA-OFF C3 image succeeds where the v10 instrument failed.** The v10-based instrument rejected 3,901,440 of 3,942,400 target-feature floats after the first 154-token chunk, while the C3 dcc853b55 ROCWMMA-OFF image completed the exact original L request (160 tokens in each of warm/S/P). This supports the #27870 divergent-barrier repair as a likely cause but is not sole-change proof (source differs v10 to C3); no zero-nonfinite claim since native feature counts were not captured. ([source](../handoffs/active/kernel-champion-and-promotion.md#track-autokernel-champion-aggregate))
- **DF2 recovery R3 meets its rule; KPF D-leg shows MTP-on and no-drafter fork predictions both 9/9.** Retained CPU/HIP artifacts, HIP row-exact marker and native architecture test (4.749 s) passed under the predeclared recovery-only rule: no fresh build, GPU run or parity claim. In KPF-18.1 CPU D, MTP and no-drafter each predicted 9/9 with held-out drop 0 and the MTP server log recorded draft acceptance. ([source](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build))
- **MTP-adjacent tests are READY only.** CAFE-1 p-min (0/0.5/0.75/0.9 + A/A, 5 blocks x 3 prompts) and SW-2 (private v9 clamp, caps 0/7/8/8 echoed) were withdrawn and republished after host-lock and scratch-root defects; controls used tiny or spec-none models, so no acceptance or clamp result exists, and absent draft counters are UNKNOWN, not zero. ([source](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh))

Sources: [speculative-decoding-mtp-refresh](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh) · [dflash2-block-drafter-experimental-build](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build) · [NEMO LILI-2 closure](../progress/2026-10/2026-10-31-codex-ni-nemo-accepted-wrap.md) · [ZOS serial R4](../progress/2026-10/2026-10-31-zos23-serial-r4.md) · [KPF-18.1 CPU/FU03](../progress/2026-10/2026-10-31-codex3-kpf181-fu03-results.md)

### Compiled Update — 2026-11-01 (MTP and DF2 status boundaries)

**Confidence: verified** for the recorded run and source-plan status; no speed or quality result is claimed.

- INF-50-GNX-R3-T1-REQUAL is reopened: 37/37 retained raw returns do not satisfy the broader task rule because its outer run failed rc1 when `--complete-cmd` was missing. The original FAILED-RUN classification and raw returns remain intact.
- DF2-12.1 is an active source/packet task owned by its worker. Proposed next-generation configuration and engineering constraints are planning context only until qualifying native inputs and review arrive; this update adds no performance or production conclusion.
- The task remains tied to a predeclared acceptance contract. Do not infer completion from a partial population or from source preparation alone.

Sources: [speculative decoding/MTP refresh](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh) · [DFlash2 block-drafter build](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build) · [NI wrap progress](../progress/2026-11/2026-11-01-codex-ni.md) · [tick-science audit](../docs/reports/tick-science-audit-20261031.md)


### Compiled Update — 2026-11-01 (source-delta review)

**Confidence: scoped to cited source records; proposed work and partial runs are not acceptance.**

- The operator prioritized proposed DF2-12.1 cross-slot token identity on the two production speculative shapes. Drafter retraining, lattice probes and point-mass proposals are planned experiments, not demonstrated improvements. [Source](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build)

### Compiled Update — 2026-11-01 (operator wiki sweep 2, workspace-58)

**Confidence: verified source records; most items are software/model-free controls or failed-run filings, not measurement verdicts. Proposed work is labelled as such.**

- SW-2 private v9 tiny-model diagnostic: four HTTP 200 on slot 0; requested draft caps 0/7/12/default echoed 0/7/8/8; draft counters absent/19/38/23. Absent counters are unknown, not zero; the terminal verdict is null. CPU r2 is prepped (r1 failed on in-claim CPU parsing); production qualification is refused until first-compute/STOP proof exists. [mtp-refresh](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh)
- DFlash2: the frozen-production CPU rollback test's dirty-context replay "failure" (0.8B qwen35 Q8, position 6: 6.07728 vs 8.13747) was the test overwriting its FULL oracle with PARTIAL logits. A test-only patch preserving the FULL reference passed; omitting the final restore still fails (8.13747 vs 7.72676), so the restore is load-bearing. [dflash2](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build)

### Compiled Update — 2026-11-01 (10-31 intake deep dives, workspace-58)

**Confidence: dive-verified source readings; paper and vendor numbers are claims, not local measurements, and every derived task is proposed, not run.** Source record: [ws58-20261031 deep dives](../research/deep-dives/ws58-20261031/README.md).

- DCOCO (intake-2561#record; [w1_spec](../research/deep-dives/ws58-20261031/dives/w1_spec.yaml)), paper claim on one B200: a trained 2.2M-parameter MLP corrector rescores the top-16 candidates of every DFlash slot and walks prefix-first greedy, reaching 959.7 vs DFlash-1 783.1 tok/s (Qwen3-8B, T=0, c=1). Most of the gain is joint drafter retraining: with the drafter frozen the corrector gives only +4.4% TPS. The "up to 6.6x" headline is one cell, and its claim that Domino/DSpark fall below DFlash at 16-32 streams rests on unreleased reimplementations contradicted by Domino's own SGLang numbers.
- DCOCO's top-16 contains the verifier token at 59% of slots where top-1 is wrong (paper Tab.18). The repo (intake-2560#record) is a Python overlay on vLLM with no training code; use it as a shape/math reference only. Domino (intake-2569#record): GRU plus low-rank full-vocab correction over DFlash, Qwen3-8B T=0 5.49x vs 4.66x on A100, +2.8% latency; not a same-data comparison.
- Local reading (not measured): DFlash2 already ships a learned K=16, rank-256 selector lattice with a prefix-first walk, so DCOCO and Domino are the same family. Proposed: SPEC-1 zero-training lattice-headroom probe, SPEC-2 point-mass proposal screen, SPEC-3 DCOCO-head port gated on SPEC-1 (owner [dflash2](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build)). The DFlash2 selector training recipe is unpublished (intake-1724#record, intake-297#record; [w3_spec](../research/deep-dives/ws58-20261031/dives/w3_spec.yaml)), so DF2-DRAFTER-CAPABILITY budgets it as research; do not cite a 27B tau gain over DFlash-1.
- Soft-MTP (intake-2548#record; [w1_mtp](../research/deep-dives/ws58-20261031/dives/w1_mtp.yaml)), <=1.2B single runs: acceptance +1.8-2.2%, tying KL-MTP, so the gain is the KL target. On a frozen trunk its head gradients equal direct KL (fp64, 1e-14): a cheap exact forward-KL self-distillation. The repo (intake-2549#record) excludes the bonus token from Acc. Len., so add 1 to compare with llama.cpp.
- Drafter fine-tuning plan ([w5_ft](../research/deep-dives/ws58-20261031/dives/w5_ft.yaml)): the served 27B DFlash2 drafter measures 0.29-0.39 acceptance on production agentic temp-1 traffic vs 0.62-0.73 on the benchmark shape. DF2-FT-1 (proposed, replaces MTP-2) is a KL re-alignment pilot on DS41-C95 wire contexts with C4 held out, using the existing NeMo trainer and GGUF converter: ~13 MI210-hours, PROMOTE at >= +0.05 held-out acceptance on both reps and >= +8% tok/s. W5FT-5 proposes a standing rule: any drafter not co-trained on the exact served trunk and quant gets frozen-trunk KL re-alignment. Nemotron 3 Ultra MTP Boosting (intake-2578#record; [w2_spec](../research/deep-dives/ws58-20261031/dives/w2_spec.yaml)) is the vendor precedent (acceptance 4.387 -> 4.584 at draft length 7).
- Flash-Next MTP acceptance collapse (intake-2577#record): 20% lifetime acceptance hid windows of exactly 0, root-caused to a vLLM strided Mamba state-slot bug fixed by PR #55375; not a llama.cpp or generic MTP defect. Proposed SPEC2-1 per-request canary (>=64 drafted, 0 accepted) and SPEC2-2 simultaneous multi-prefill probe.
- llama.cpp #28286 (intake-2591#record): draft-mtp at parallel 4 on a GDN-hybrid target drifts into another slot's content at temp 0; stale-closed with no root cause, and v10 has the same code shape. W3SPEC-1 proposes a 12-prompt solo vs c=2-5 token-for-token probe on the 27B DFlash2 and :8070 MTP np4 shapes. #28158 (intake-2592#record) is Vulkan-only, knowledge-only for us. NCM (intake-2568#record) is a drafter candidate only if a served-vocab generator or measured acceptance appears.

### Compiled Update — 2026-11-01 (intake dive digest backfill, batch b, workspace-58)

**Confidence: verified** — 1 dive-verified intake entries whose Stage-2 results lived only as fields in `research/intake_index.yaml`. Each bullet cites the entry in `#record` form; the full claims, anchors and corrections are in the run digest linked per heading.


#### Run 2026-10-20, IDs 2116–2190 — [digest](../research/deep-dives/intake-digests/2026-10-20-ids-2116-2190.md)

- intake-2116#record (DeepInfer): The dive verified the mechanism: cumulative product of per-position confidences, greedy rank-and-cut maximizing expected tokens per second against a measured step-latency curve, fixed 5-token draft with variable verify length, lossless rejection sampling. A Stage 1 description of the feature was corrected against code. Verdict adopt_patterns, integrated; linked to speculative-decoding-mtp-refresh.

### Compiled Update — 2026-11-01 (intake dive digest backfill, batch d, workspace-58)

**Confidence: verified** — 13 dive-verified intake entries whose Stage-2 results lived only as fields in `research/intake_index.yaml`. Each bullet cites the entry in `#record` form; the full claims, anchors and corrections are in the run digest linked per heading.


#### Run 2026-10-31, IDs 2546–2602 — [digest](../research/deep-dives/intake-digests/2026-10-31-ids-2546-2602.md)

- intake-2546#record (Next-Concept Modeling blog): restates the paper (intake-2568#record) with the same numbers and no independent corroboration; numbers should be cited from the paper, and NCM is never cited as faster than autoregressive decoding. Disposition monitor; linked to dflash2-block-drafter-experimental-build.
- intake-2548#record (Multi-Token Prediction Done Right): recomputing every Table 2 cell found no text/table mismatch; KL-MTP is about equal to Soft-MTP on spec decoding, so the gain comes from the KL target. Integrated via dflash2-block-drafter-experimental-build.
- intake-2549#record (Soft-MTP official code): confirms stage-1 claims and adds a freeze_backbone mode plus released NTP checkpoints as a testbed for the frozen-trunk question; loss.py serves as reference for heads projecting through a frozen lm_head. Integrated via dflash2-block-drafter-experimental-build.
- intake-2560#record (DCOCO vLLM implementation): confirmed as a serving artifact, not a training artifact, built on vLLM's LiLiCorr candidate-head code; usable only as a reference for DCOCOHead shapes and math when sizing a llama.cpp port. Integrated via dflash2-block-drafter-experimental-build.
- intake-2561#record (DCOCO paper): vLLM/B200 result against DFlash-1 (not DFlash2) with a joint-retraining caveat; stage 1's hidden-state framing was incomplete (it also uses candidate embeddings and logits), and 'training-free add-on' is not carried. Integrated via dflash2-block-drafter-experimental-build.
- intake-2568#record (Next-Concept Modeling paper): confirms filing and fills the empty results; citable for coarse-to-fine non-AR generation against diffusion LMs at about 100M, but no acceptance-rate measurement and no shared vocabulary with any served model, so it is not evidence for drafting. Disposition monitor; linked to dflash2-block-drafter-experimental-build.
- intake-2569#record (Domino drafting paper): mechanism and headline numbers confirmed: a sequential causal-correction head needing drafter co-training, +16.6% tau and +12.3% speedup over DFlash-1 on A100 (its own numbers). DCOCO's claim that Domino falls below DFlash under load is not carried. Integrated via dflash2-block-drafter-experimental-build.
- intake-2577#record (vLLM #55357 Flash-Next MTP acceptance collapse): root-caused by a commenter to a strided Mamba state-index bug in qwen4_exp short-conv kernels, triggered by multi-prefill scheduler steps and fixed by merged PR #55375; it is not a generic MTP collapse. Verdict adopt_patterns; linked to speculative-decoding-mtp-refresh.
- intake-2578#record (Nemotron 3 Ultra paper): Sec 3.4 gives one vendor-reported MTP recipe (frozen backbone, forward-KL T=2, sampled hidden states, 12K steps) with +0.2 average acceptance length at draft length 7 on SPEED-Bench; not a wall-clock or CPU/llama.cpp result. Verdict adopt_patterns; linked to dflash2-block-drafter-experimental-build.
- intake-2591#record (llama.cpp #28286 draft-mtp with parallel>1): verified as an unresolved upstream report of cross-slot content mixing on a GDN-hybrid (qwen4exp) target on ROCm; the thread has no root cause and no fix, and 'fixed upstream' or 'qwen4exp-only' are not carried. Integrated via dflash2-block-drafter-experimental-build.
- intake-2592#record (llama.cpp #28158 Qwen3.8 speculative token id out of range): open Vulkan-only report with no fix; the OP's off-by-one hypothesis is contradicted by a constant id, and the suggested clamp would hide a crash as silent garbage. Not a risk for our CPU/HIP serving. Disposition knowledge_only; linked to qwen-mtp-llamacpp-port.
- intake-2597#record (llama.cpp issue 26695 seq_rm on rollback): upstream-acknowledged single-seq limitation of llama_memory_seq_rm for whole-batch rollback under n_rs_seq>0, with the maintainer rationale that spec decoding never removes the anchor; not evidence for or against np>1 cross-slot contamination. Integrated via dflash2-block-drafter-experimental-build.
- intake-2598#record (llama.cpp issue 28019 qwen4exp multi-seq replay): the issue's multi-seq failure was a pre-#28123 artifact; qwen4exp rollback needs #28123 (ported locally), and slot reuse across unrelated conversations under MTP/DFlash is the suspect condition, untested on our binary. Integrated via dflash2-block-drafter-experimental-build.

### Compiled Update — 2026-11-01 (intake dive digest backfill, batch a+c+e, workspace-58)

**Confidence: verified** — 13 dive-verified intake entries whose Stage-2 results lived only as fields in `research/intake_index.yaml`. Each bullet cites the entry in `#record` form; the full claims, anchors and corrections are in the run digest linked per heading.


#### Run 2026-10-20, IDs 2063–2115 — [digest](../research/deep-dives/intake-digests/2026-10-20-ids-2063-2115.md)

- intake-2079#record (llama.cpp MTP clean-up PR 23269): an MTP/speculative clean-up already present in v10, champion and fork, not a checkpoint-invalidation fix; the 14% and 15-20% figures are unverified third-party anecdotes. Verdict already_integrated; linked to autokernel-champion-aggregate.md.
- intake-2085#record (vLLM MTP draft KV groups PR): evidence for an exact-partition guard before a positional drafter-identification rule; it never mentions hit rate, which belongs to #58368. Verdict adopt_patterns.
- intake-2093#record (llama.cpp PARTIAL_ONLY plain KV PR): before absorbing #30514 into the fork, a fork destination should get full drafter KV, since PARTIAL_ONLY does not carry a plain-KV drafter. Verdict adopt_patterns; linked to kv-prefix-fork-and-paged-attention.md.
- intake-2094#record (llama.cpp MTP hidden state PR): if the fork restores an MTP drafter, pending_h/verify_h are not restored; effect is draft-logit drift only (author-measured), not target-output divergence. Verdict worth_investigating.
- intake-2103#record (llama.cpp draft state in slot file PR): overturns the ledger description: #30574 saves the draft state in the slot file, fixing issue #28619 as a follow-up to #30514, not a Gemma 4 restore test. Verdict worth_investigating; linked to autokernel-champion-aggregate.md.
- intake-2104#record (llama.cpp slots save draft context issue): closed as completed: confirmed in substance and fixed upstream by #30574 (merged 2026-10-15). Verdict already_integrated.
- intake-2107#record (llama.cpp EAGLE3 qwen3.5 PR): the get_state/set_state hooks and data_spec-in-checkpoint are confirmed to originate here, though the PR is mainly about EAGLE3 support for Qwen. Verdict already_integrated.
- intake-2110#record (vLLM lookahead-aware prefix hashing PR): confirmed in the PR diff (lookahead gating, request block hasher, lookahead-aware truncation); not merged, open with conflicts. Verdict worth_investigating; linked to kv-prefix-fork-and-paged-attention.md.
- intake-2111#record (vLLM EAGLE-reachable SWA tail fix): confirmed in merged code (EAGLE-only shared_prefix_boundary); author E2E and GSM8K numbers are not independently reproduced. Verdict worth_investigating; linked to kv-prefix-fork-and-paged-attention.md.
- intake-2113#record (vLLM EAGLE group ownership PR): ownership-tag design versus the flag-all failure mode; the ledger claim of an SWA-specific rule was corrected, and GB200 numbers are MTP only, not DFlash2 evidence. Verdict adopt_patterns; linked to kv-prefix-fork-and-paged-attention.md.
- intake-2115#record (vLLM DFlash2 + YaRN zero-hit issue): per-group min-reconcile mechanism and dense-vs-sparse retention control extracted; no one tested #62206 or #61455 against it, and hit or TTFT figures are not ours. Verdict adopt_patterns; linked to kv-prefix-fork-and-paged-attention.md.

#### Run 2026-10-22, IDs 2386–2458 — [digest](../research/deep-dives/intake-digests/2026-10-22-ids-2386-2458.md)

- intake-2394#record (Guided plus speculative decoding): added the target-side rollback rule, draft-side masking via the EAGLE3 d2t map and CPU-callback capture design; draft-side grammar adds +0.12..+0.22 accepted tokens per iteration. Verdict worth_investigating.
- intake-2422#record (llguidance fast-forward PR 17062): the speculator is a forced-extension step with no verification or rollback; the whole batch drops to EXTEND mode if any request has ff tokens. Verdict worth_investigating; linked to autokernel-research-loop.md.


### Compiled Update — 2026-11-05 (operator wiki sweep 2)

- **SR-8 successor.** The prior held-out protocol terminated UNKNOWN and forbids extension, and the named BEP corpus has no unexposed existing-file tasks, so a new independent synthetic diagnostic was prepared: five two-file tasks, a restricted AST verifier with positive and negative controls, pre-rendered tokenized prompts, v10 store binding, fresh-server interleaved arms and prospectively specified zero-proposal accounting. Smoke passed with one complete DFlash request. On the operator takeover the full run was filed as a fail (0.381 against a 1.5 bar); it remains a diagnostic, not a serving decision.
- Production server (v10 `ffc1bac82`) logging is identical across arms so initialization is visible even when no tokens are proposed; startup logging can perturb timing, so the paired comparison is limited to that capture configuration.

Sources: [MTP progress](../progress/2026-11/2026-11-05-handoff-speculative-decoding-mtp.md) · [MTP 11-04](../progress/2026-11/2026-11-04-handoff-speculative-decoding-mtp.md) · [SR-8 predeclared](../docs/reports/sr8-fresh-edit-20261105/PREDECLARED.md) · [SR-8 corpus](../docs/reports/sr8-fresh-edit-20261105/CORPUS.md) · [SR-8 store provenance](../docs/reports/sr8-fresh-edit-20261105/store-provenance.md) · [operator ad-hoc ops](../progress/2026-11/2026-11-05-operator-adhoc-ops-20261105.md) · [speculative-decoding handoff](../handoffs/active/speculative-decoding.md)

### Compiled Update — 2026-11-07 (SR-8 closed FAIL; grammar-decoding boxes declined)

**Confidence: verified** (decline/closure notes in the speculative-decoding handoff, operator-adhoc-ops-20261105).

- **SR-8 (draft from the file being edited) is closed as FAIL on the decision rule (lookup >= 1.5x DFlash2).** Paired ratio 0.381, every block 0.35-0.42, so even the best block is 3.6x short. Prompt-lookup ran 28.2 tok/s, slower than no drafter (33.1); mean accepted draft tokens were 2.33 versus 6.05. The earlier held-out and sealed attempts were UNKNOWN, not contrary evidence, and a larger corpus cannot move an effect this far below the threshold. This supersedes the SR-8 successor diagnostic described in the 2026-11-05 section.
- **SPEC-GRAM.4, .6 and .7 declined on measured ceilings.** SPEC-GRAM.3 already cut reject cost from 26.4 to 0.33 ms (grammar share 15% to 0.15-0.25%), so a validate_tokens path has a ceiling under 0.25% of the step. Compact whitespace (SPEC-GRAM.6) has a ceiling of 1.02-1.04x, below the 10% bar, and exists only on an llguidance build (production v10 builds it OFF). The HIP mask-overlap half of SPEC-GRAM.7 is moot at 0.04-0.06 ms/token (about 0.5% of MI210 step time). Re-open only with the llguidance v-next adoption.
- **SPEC-GRAM.7 draft-side masking half is ticked**: json_schema costs draft-mtp -1.95 pp acceptance (CI -7.86 to +3.52), inside the 10 pp threshold. SPEC-CANARY.1 (passive acceptance-collapse counter) is ticked complete.
- **INF-50 split (operator, 2026-11-07):** boxes are now owned by main-inf22, Pipeline Management or AutoKernel. DF2-20's row-exact verify prototype (experimental branch at `a6c0377e7`, base `e1d9ba2f6`) prices an UPPER BOUND, since it splits a k-token verify into k single-column passes that read the weights k times.

Sources: [speculative-decoding handoff](../handoffs/active/speculative-decoding.md) · [kernel-champion-and-promotion](../handoffs/active/kernel-champion-and-promotion.md) · [SR-8 predeclared](../docs/reports/sr8-fresh-edit-20261105/PREDECLARED.md)

### Compiled Update — 2026-11-07 (CAFE-2 verify-cost census and DF2-13 reuse diagnostic, both INCONCLUSIVE)

**Confidence: verified** (rows filed by operator-adhoc-ops-20261105; both verdicts are INCONCLUSIVE and carry no adoption claim).

- **CAFE-2 r1 (`cafe2-verify-cost-native-20261107`) timing arm is noise-dominated.** T(5)/T(1) = 1.72 with a 95% t interval 0.25-3.18 over 5 paired reps, straddling both thresholds (1.25 and 1.6); per-width medians are non-monotone (w3 111 ms, w4 418 ms), fit RMSE 79 ms, and the run saw host loadavg around 46. CAFE-3 keeps probe-before-veto.
- **The expert-union census from the same row is valid:** mean per-layer union 8.0 / 17.9 / 34.4 experts at 1 / 5 / 9 verified rows (E=256, K=8), i.e. verify width grows the touched-expert set far below linearly in rows but well above the single-row set.
- **The r2 repeat is sized from r1 variance:** sd of paired ratios 1.178 means a 95% half-width under 0.15 needs about 237 reps (about 48 invocations of 5 reps, roughly 20 min), with a pre/post idle check (at most 5% busy on the granted cpus) that discards and counts noisy invocations.
- **DF2-13 r2 (`df2-13-reuse-cpu-r2-20261107`): warm and cold B tokens diverge at token 33** (draft counts 119 vs 112; Qwen3.8-27B-Q8_0 + DFlash2-Q8_0 on v10 `ffc1bac82`, n=1 pair). No checkpoint-versus-live restore was observed, so the checkpoint route is UNKNOWN; the divergence is classified, not passed. DF2-13-CLASSIFY (logprob margin at token 33 plus a native route trace) separates a near-tie from a degenerate divergence.
- **Two boxes are not runnable as written:** mtp-target-precision lost its `/dev/shm` inputs (volatile scratch), and the EXL3 codec repeat has no target weights on disk and adds nothing to the existing CPU codec evidence (EXL3-2, 719,096 checks).

Sources: [speculative-decoding handoff](../handoffs/active/speculative-decoding.md) · [wiki: inference-serving](inference-serving.md) · [wiki: moe-optimization](moe-optimization.md)

### Compiled Update — 2026-11-07 (INF-50 triage, CAFE-4 rewind diagnostic, DF2-EXL3 target, graph writer-race r4)

**Confidence: verified** (handoff records and filings by operator-adhoc-ops-20261105; the CAFE-4 and DF2-13 results are narrow diagnostics, not adoption claims).

- **INF-50 triage (orchestrator `f92a89b8`, root `69daecf69`):** SPEC-CANARY.1, the passive per-request acceptance-collapse canary, is built. SPEC-GRAM.4, .6 and .7-HIP are declined, and SR-8 (edit speculation) is closed as FAIL. Six reassigned boxes have row specs drafted.
- **CAFE-4 r2 PASS is the one-prompt rewind diagnostic only.** The parent box was un-ticked (`38ddd01b8`) because the pass does not cover the `-ngl` and verify-batch parts, which remain open. A pass on a narrow diagnostic must not close a wider parent.
- **DF2-EXL3 target chosen (operator):** `turboderp/Qwen3.8-27B-exl3` at the `4.00bpw` branch, downloaded to `/mnt/raid0/llm/models/turboderp/Qwen3.8-27B-exl3-4.00bpw` with a pinned revision. The download writes a `REVISION` file on completion, and the codec CPU gate row binds that revision. This lifts the earlier "no target weights on disk" blocker.
- **INF-50-GRAPH-WRITER-RACE r4** (`inf50-graph-writerrace-r4-20261107`, q0 19-worker private-HOME run of the pidfd writer fix) was running at 19:55Z with its precheck integrity PASS; it is filed only when its `.ended` marker appears.

Sources: [speculative-decoding handoff](../handoffs/active/speculative-decoding.md) · [operator-adhoc-ops progress](../progress/2026-11/2026-11-07-operator-adhoc-ops-20261105.md) · [wiki: inference-serving](inference-serving.md)

### Compiled Update — 2026-11-08 (np4 DFlash2 output degeneration)

Row `c8-np4-parity-20261108` (Qwen3.8-27B q8_0): np4 DFlash2 returned garbage on 16/40 requests on C7r and 19/40 on fold5, while np1 and np4 without a draft were clean. The defect predates C8 and needs speculation at np>1. An HTTP 500 "does not match the expected Content-only format" appears only when the text breaks the parser, so garbled but valid text returns as a normal response: treat np>1 speculative quality as unproven until text hashes are compared. Tracked as C8-NP4-GARBAGE; it also blocks the SL-2-M1 floor. Sources: `handoffs/active/kernel-champion-and-promotion.md`, `handoffs/active/speculative-decoding.md`.

### Compiled Update — 2026-11-20 (autokernel wrap-up): dtree path-row bugs and the 12-row verify step
Sources: `handoffs/active/speculative-decoding.md` (DTREE-P1, DTREE-0, T9 root cause), `handoffs/active/autokernel-loop.md` (AK-ASM-H15)

- **Recurrent `seq_cp` must carry a pending partial rollback (verified, fork `d5f1ca4ca`).** With path-row tree verify each root-to-leaf path is its own seq_id, forked by `seq_cp` from the lane. On a hybrid (GDN) model a fork taken from a state that still had a pending partial rollback (`rs_idx`) continued from the un-rolled-back recurrent state: forked rows were off by >= 10 max|logit|. After the fix `test-spec-dtree-verify` (Qwen3.5-0.8B Q8_0 CPU, oracle drafter, 3 paths in one decode) is token-identical to no-spec greedy and to linear spec (23 vs 31 rounds); it fails at round 2 without it.
- **The next dtree failure was not the path-row code (verified, `f1d8f383f`).** GPU path-row mismatches on 2/3-path ubatches (22-33 tokens >0.5 nat off, max 18 nat) were the AK-ASM-H15 CUDA fusion racing on the conv state, because the allocator can place its outputs over inputs still being read. CPU is clean; `GGML_CUDA_AK_H15=0` or `GGML_CUDA_DISABLE_FUSION=1` makes GPU clean; wvsk is ruled out (`GGML_HIP_Q8_WVSK=0` still fails). A 27B rerun on the fixed build gave 0/128 oracle disagreements. The kernels branch carries the same bug until `f1d8f383f` is forward-ported, so a batch-mode oracle failure there is ambiguous before that.
- **Why 12 columns is the verify-cost cliff on the 27B (verified, DTREE-0).** Per-batch ms at 1/8/12/16 rows is 31.4 / 43.5 / 61.3 / 62.4: wvSplitK Q8_0 GEMV serves up to 11 rows (`GGML_HIP_Q8_WVSK_MAX`), then `mul_mat_q<Q8_0,16>` takes over at a flat 46.7 ms. The earlier 2.39 ms/row slope was this step averaged over a range. A tree of 12 or 16 columns costs the same MMQ price, so tree width W=12 and W=16 are interchangeable on cost, and any width below 12 stays on the cheap route.

### Compiled Update — 2026-11-20 (operator wrap-up sweep, autokernel): the single-batch draft tree LOSES to linear drafting on the MI210
**Confidence: verified** (row verdicts FUTILITY_BELOW_BASELINE, oracle gate clean; 3 ABBA pairs per model, so CIs are wide).

- **P5 A/B, 27B (`ak-dtree-batch-27b-gpu-20261119-r2`, fork `51b885a8c`, vs linear DFlash2 on the C14 store).** Tok/s ratio to linear: auto arm 0.862 [0.845, 0.879], T12 0.706 [0.694, 0.718], T16 0.725 [0.682, 0.767]. Every tree arm is below linear and the best is 14% down. A3B (`ak-dtree-batch-a3b-gpu-20261119`, fork `47f08e797`, vs draft-mtp n-max 2): auto 0.881, T4 0.697, T6 0.648.
- **Cause.** Tree verification itself is correct (the fresh-prefill oracle stayed at 0 disagreements), but a 12-16 row verify batch costs more than the accepted tokens it adds: the 27B pays a step at 12 rows (wvSplitK serves up to 11 rows, then `mul_mat_q<Q8_0,16>` takes over) and A3B pays a mmvf-to-`mul_mat_f` cliff at 4 rows. The measured ceiling is therefore 0.862x (27B) / 0.881x (A3B) of linear, and the program is parked at that ceiling rather than closed.
- **Reopen condition.** Re-run the same rows as `-r3` only if a verify route lowers the 12-16-row cost: DTREE-0's wvsk16 route (early smoke 1.16 ms/row at 12 rows vs 4.46 default; the paired row itself read NO_EFFECT with a wide default CI) or DTREE-0-Q8MF (a gfx90a small-M Q8_0 MFMA kernel).
- **Two bugs found on the way, fixed on fork branch `llama.cpp-experimental-dtree-kernels-20261119`:** `47f08e797` (the H15 conv fusion wrote its outputs over its own inputs, the same defect as champion box CH-H15-ALIAS) and `51b885a8c` (HTTP 500 from committing after sampling).

#### Source References (2026-11-20, autokernel operator sweep)
- [speculative-decoding handoff](../handoffs/active/speculative-decoding.md) - AK-DTREE-2e result, DTREE-P6, AK-DTREE-2e-REOPEN
- [df2 dtree P5 27B report](../docs/reports/df2-dtree-p5-27b-20261120.md) and [A3B report](../docs/reports/df2-dtree-p5-a3b-20261120.md) - filed verdicts
- [autokernel progress 2026-11-20](../progress/2026-11/2026-11-20-autokernel.md)

### Compiled Update — 2026-11-22 (operator wrap-up sweep, autokernel): tree verify parked; spec-decode gate protocol

- **The single-batch draft tree is parked on the MI210.** It was measured on the V5I matrix-core path. On 27B, T12 runs at 0.924x linear and T16 at 0.963x, and the tree-on-V5I r4 identity check failed. A phase timer puts all of the overhead in the target forward: T12 adds 6.0 ms per round and T16 adds 9.7 ms, while draft and host stages add about nothing. V5I matmul costs only 0.17 ms per extra row, so the remaining ~1.3 ms per row is GDN, FA and mask work. Sources: `progress/2026-11/2026-11-22-autokernel.md`, `handoffs/active/autokernel-loop.md`, epyc-inference-research `scripts/kernel_rnd/autokernel/loop/program.md` (Learnings 2026-11-22).
- **GPU spec-decode runs are not launch-deterministic.** Float atomics are the cause: the V5 MF split half-tiles and mmq-q8-skinny. With fresh servers, the A/A pair diverges on 7/16 prompts with `GGML_DETERMINISTIC` off and 0/16 with it on, at a 2.4x cost. Single-sample identity gates are therefore unsound. Use fresh servers, N>=8 x R>=3 A/A, and the top-2 margin at the point of divergence. Pooled binomial acceptance CIs come out about 3x too narrow because drafts cluster by trajectory, so use paired CIs and trajectory-permutation tests. Sources: `docs/design/spec-decode-run-nondeterminism-20261122.md`, `progress/2026-11/2026-11-22-autokernel.md`, `handoffs/active/autokernel-loop.md`.
- **RS-REPLAY (GDN recurrent-state replay) is a KEEP for multi-slot only.** On 27B at np4, rounds are 7.7% shorter (about +8.6% decode) and the RS buffer is 85% smaller. At np1 replay is neutral, so the auto mode turns it on only when n_seq_max > 1. It is folded into C18. Sources: `progress/2026-11/2026-11-22-autokernel.md`, `handoffs/active/kernel-champion-and-promotion.md`, `handoffs/active/autokernel-loop.md`.

### Compiled Update — 2026-11-23 (autokernel wrap-up): tree verify on the MI210
- Device tree accept (per-row GPU argmax, copy back T ids instead of T x vocab logits) cut the post phase to ~0.43 ms at T12/T16; T16 reaches linear parity, T12 stays ruled out. GDN is the largest per-extra-row cost (T8->16 +0.311 ms/row); a batched tree GDN is the remaining lever.
- Lower-precision DFlash2 drafters (Q4_K FFN, mixed, Q2_K, BF16) were all slower than the Q8_0 drafter on the MI210.
Sources: [progress 2026-11-23 autokernel](../progress/2026-11/2026-11-23-autokernel.md), [autokernel-loop](../handoffs/active/autokernel-loop.md), [autokernel-akx-program](../handoffs/active/autokernel-akx-program.md).

### Compiled Update — 2026-11-23 (operator wiki sweep): draft-tree correctness gates, round budget and the parent-conditional ceiling

- **Tree-verify literature sweep (intake-2705..intake-2717, three sweeps, operator cap six).** The findings that changed the AK-DTREE plan: Infernix's "+12-17%" counts accepted drafts per round. Its tok/s gain on RTX 5090 is +6.9% at 12 columns and +8.6% at 16 with one request, about 0 at four requests and negative at 128K (intake-2705#03). A greedy token-identity gate against linear spec fails even for a correct tree build, because a wider verify block picks different GEMM tiles (intake-2705#02), so the gate became a one-token fresh-prefill oracle. Path rows cost about path count x chain (intake-2705#05). The MI210 slope (2.39 ms per extra verify row, about 4.6% per column, against about 1.2% on the 5090) has to fall before tree width can pay. LumoTree on the same Qwen3.8-27B target only matches the chain rate on GB10 (intake-2716#record). Source: `research/deep-dives/dtree-infernix-20261119.md`.
- **DTREE-P2 27B oracle row: FAIL (`FUTILITY_ORACLE`, `ak-dtree-27b-gpu-20261119`, candidate `70f7d1c09`).** Fixed T9 disagreed with its fresh-prefill oracle at 9/48 positions (18.75%), with a maximum margin of 2.75 nat (> 0.5). L, auto and T13 had 0/48. Tok/s against same-pair L: auto 0.806, T9 0.568, T13 0.585. Only one pair ran, so there is no CI. Source: `docs/reports/df2-dtree-27b-oracle-verdict-20261119.md`.
- **Device argmax (`LLAMA_DEVICE_ARGMAX=1`).** A1 (`ak-dtree-a-argmax-gpu-20261119`) failed `FUTILITY_IDENTITY` on pair 0. The A2 rerun with a lowest-index tie fix (`bf39c2509`) failed the same way. A3 (`ak-dtree-a-argmax-gpu-20261120-r3`, fork `f1d8f383f`, draft max 4, 13 tree nodes) is a bounded **KEEP_CANDIDATE**: X/mean(L,L2) = 1.0154 [1.0088, 1.0220] over seven pairs, oracle 0/336 on every arm. The lower bound clears the 1.0084 floor by only 0.044 pp, and the verdict is row-specific, not a promotion claim. Sources: `docs/reports/df2-dtree-argmax-verdict-20261119.md`, `docs/reports/df2-dtree-argmax-r3-verdict-20261120.md`.
- **AK-DTREE-2 batch identity lineage (all FAIL, the lineage is closed to retries).** r3: tree oracle disagreement 1/64 against 0/32 for the chain, which exceeds the 0.5 pp bound. Its op gate passed (GATED_DELTA_NET 131/131, SSM_CONV 66/66), which completes AK-DTREE-2c. r5 crashed on a duplicate sequence position (`test-dtree-batch.cpp:209`), and r6 crashed on a failed `llama_memory_seq_rm` (`:214`). r7: 27B tree 7/440 (1.59%) against width control 3/385 (0.78%), an excess of +0.81 pp, so it fails. A3B passed at -1.31 pp. Do not publish P5 speed rows on these data. Sources: `docs/reports/df2-dtree-batch-identity-r{3,5,6,7}-verdict-20261120.md`.
- **Where a T12 round's extra 5.9 ms goes, measured under V5I.** Row `ak-dtree-phase-gpu-20261122-r2` (INCONCLUSIVE, 8 ABBA pairs, build `284a03e2d`) replaced the estimated budget lines. Decode adds +6.02 ms [5.67, 6.36] at T12 and +9.70 ms at T16. Draft, pre and post add about nothing, so the host-side cuts are worth about zero. Adding GDN replay made every case slower: T12 iter +8.74 ms, T16 +11.85 ms. The T12 break-even is about 50.9 ms per round at tau 5.26. Source: `docs/design/dtree-v5i-round-budget-20261122.md`.
- **DTREE-REPLAY-DESIGN (GDN input-log replay for tree verify) is GO on paper.** The design uses node-indexed pending logs plus an accept-time `ggml_get_rows` gather, which turns the accepted path into a chain that the existing chain-replay kernel handles. On the 27B it would save about 146 MiB per tree slot (W16: 2394 MiB down to 54 MiB of logs plus 150 MiB of state per sequence). The projected saving is 2.5-3.3% of a round at np1. Treat that projection as historical: the measured replay arms above were slower. Sources: `docs/design/dtree-gdn-replay-20261121.md` (intake-2752#record).
- **E1 parent-conditional siblings (offline CPU replay, 546 aligned rounds).** The DFlash2 lattice is already parent-conditional. Conditional trees reach tau 5.62 at B=12 (1.12x the chain's 5.02) and 5.79 at B=16. That lands right at break-even and loses at 2.39 ms per row (0.89x and 0.78x). Reaching 1.03x needs a verify slope of at most 0.79 ms per row at B=12, or 0.60 at B=16. Trees of 6 nodes or fewer never beat the chain (0.96). Tree drafting on 27B/DFlash2 stays closed until the slope drops below about 0.8 ms per row. Source: `docs/design/e1-dtree-parent-conditional-replay-20261122.md`.
- **Two-stage SVD draft head on CPU: KEEP.** DRAFT-HEAD-APPROX-RECALL r2q0 passed on Q38FN (rank 256, C16384: recall@1 99.63%, low-margin quartile 99.32%, 83.3% of MACs removed) and on 27B (rank 512: 99.83%). A3B failed at 99.17%. The r1q0 attempt was VOID because its sanity check scored 0.9980 against a 0.999 floor. The implementation row `ak-draft-head-svd-cpu-20261121-r3q0` (`LLAMA_MTP_DRAFT_HEAD_SVD`, q8_0 factors, 4 ABBA blocks) measured D1K +7.79% [+2.73, +12.92] with acceptance going from 0.683 to 0.720, and D32K +1.75% [-2.1, +5.7]. It is C17 fold item (f). The df2 progress log instead records a 6-block KEEP: d1k +8.93% [5.85, 12.07], d32k +4.70% [-0.36, 9.96]. It also records that greedy output differed on 2 d1k prompts, so correctness has to be investigated before deployment. Sources: `handoffs/active/speculative-decoding.md` (DRAFT-HEAD-APPROX-RECALL, DRAFT-HEAD-SVD-CPU), `progress/2026-11/2026-11-21-handoff-df2.md`.
- **Other df2 GPU results, 2026-11-20..23.** ROUND-OVERHEAD-2 G12/L was a KEEP_CANDIDATE at 1.0266 [1.0100, 1.0432] over 6 pairs, with oracle 0/288. The T16/L ratio was 0.959. The C17 rerun was FUTILITY_BELOW_BASELINE for 27B (auto/T12/T16 = 0.892/0.927/0.949) and FUTILITY_ORACLE for A3B. Tree replay was NOT_JUDGEABLE: np1 0.956 and np4 1.028. V5I-SERVED-27B was a KEEP at 1.0995 [1.0780, 1.1211] and passed its KLD gate (KLD 0.000387, PPL +0.168%). V5I on A3B was INCONCLUSIVE at 1.0069. MMID split16 r4 was a CONFIRM KEEP: 30/30 correct, KLD 0.003207. COPYWIDTH cap16 gained +13.09% over 65 prompts with 65/65 identity, but it is a candidate only and not folded. On the CPU, RS-REPLAY on Q38FN kept failing correctness (r6 and r7 FAIL). The CAFE-4 native rollback controls all came back UNKNOWN (rc2): mode1 proposed different first drafts, and the cause is unproven. Sources: `progress/2026-11/2026-11-2{0,1,2,3}-handoff-df2.md`, `progress/2026-11/2026-11-19-handoff-df2.md`.
- **COPYSPEC-27B census is descriptive only (`df2-copyspec-27b-gpu-20261120-r2`, C14 `eee3da838`, 360 checkpoints).** DFlash2 cap8 (P) ran at 59.32 tok/s. Ngram-mod plus DFlash2 ran at 0.79x of P and ngram-only at 0.54x (acceptance 95.0%). The P2 repeat of P ran at only 0.83x, and only 62/90 of its outputs matched P. That drift rules out reading either ratio as ngram efficacy, and no recipe change follows. Source: `docs/reports/copyspec-27b-20261120.md`.
- **CAFE-3/CAFE-4 adaptive-width plumbing (build qualification only, no P9 verdict yet).** The first full CPU and HIP builds failed qualification: the supervisor returned rc75 after a 100% link. The R2 builds failed because the validator expected unversioned SONAMEs. HIP R3 passed full gfx90a build qualification against v10 base `ffc1bac82`, and CAFE-4 HIP R5 passed build-only. The CAFE-4 native CPU R2 run was INCONCLUSIVE: its cold-reference error of 0.908 exceeded the 0.744 tolerance. The CPU P9 row went through these repairs: corpus permissions, cleanup-induced ctime drift (the corpus moved outside the engine workdir), a rebind to the retained R4 build, a Path-vs-str output guard (13 tests pass) and a scheduler republish as `df2-cafe3-p9-cpu-r2-20261120`. Each repair ended in smoke PASS only. P9 still requires 100% identity, adaptive throughput >= 1.01x the best static width, and recovery within 128 rounds. Sources: `docs/reports/df2-cafe-build-native-verdicts-20261119.md`, `docs/reports/df2-cafe3-{cpu-r2,hip-r2,hip-r3}-qualification-20261119.md`, `docs/reports/df2-cafe3-p9-{cpu-repair,cpu-cleanup-repair}-20261119.md`, `docs/reports/df2-cafe3-p9-{path-preflight,cpu-r4-binding,cpu-r2-publication}-20261120.md`.
- **Target-precision matrix tooling landed, but no measurement ran.** The native producer, worker, admission, runtime, floor and acquisition guard each have model-free tests (for example, 78 worker/capture tests pass). The matched BF16 acquisition failed twice at the 150 GiB disk floor with zero verified files. Source: `handoffs/active/speculative-decoding.md` (TP-NATIVE-*, TP-ACQUISITION-*).

#### Source References (2026-11-23, operator wiki sweep)
- [speculative-decoding handoff](../handoffs/active/speculative-decoding.md)
- [dtree-infernix deep dive](../research/deep-dives/dtree-infernix-20261119.md)
- [DTREE GDN replay design](../docs/design/dtree-gdn-replay-20261121.md), [DTree V5I round budget](../docs/design/dtree-v5i-round-budget-20261122.md), [E1 parent-conditional replay](../docs/design/e1-dtree-parent-conditional-replay-20261122.md)
- [DTREE-P2 27B oracle verdict](../docs/reports/df2-dtree-27b-oracle-verdict-20261119.md), [argmax A1/A2](../docs/reports/df2-dtree-argmax-verdict-20261119.md), [argmax A3](../docs/reports/df2-dtree-argmax-r3-verdict-20261120.md)
- [batch identity r3](../docs/reports/df2-dtree-batch-identity-r3-verdict-20261120.md), [r5](../docs/reports/df2-dtree-batch-identity-r5-verdict-20261120.md), [r6](../docs/reports/df2-dtree-batch-identity-r6-verdict-20261120.md), [r7](../docs/reports/df2-dtree-batch-identity-r7-verdict-20261120.md)
- df2 progress: [11-19](../progress/2026-11/2026-11-19-handoff-df2.md), [11-20](../progress/2026-11/2026-11-20-handoff-df2.md), [11-21](../progress/2026-11/2026-11-21-handoff-df2.md), [11-22](../progress/2026-11/2026-11-22-handoff-df2.md), [11-23](../progress/2026-11/2026-11-23-handoff-df2.md)
- [COPYSPEC-27B census](../docs/reports/copyspec-27b-20261120.md)
- [CAFE build/native verdicts](../docs/reports/df2-cafe-build-native-verdicts-20261119.md), [CAFE-3 CPU r2](../docs/reports/df2-cafe3-cpu-r2-qualification-20261119.md), [HIP r2](../docs/reports/df2-cafe3-hip-r2-qualification-20261119.md), [HIP r3](../docs/reports/df2-cafe3-hip-r3-qualification-20261119.md)
- [P9 CPU repair](../docs/reports/df2-cafe3-p9-cpu-repair-20261119.md), [P9 cleanup repair](../docs/reports/df2-cafe3-p9-cpu-cleanup-repair-20261119.md), [P9 path preflight](../docs/reports/df2-cafe3-p9-path-preflight-20261120.md), [P9 R4 binding](../docs/reports/df2-cafe3-p9-cpu-r4-binding-20261120.md), [P9 r2 publication](../docs/reports/df2-cafe3-p9-cpu-r2-publication-20261120.md)


### Compiled Update — 2026-11-23 (operator wiki sweep): intake 2705..2717, 2752..2771 and 2792..2823 speculative-decoding verdicts

**Tree and hybrid-verify round (digest 2026-11-19, 12 dive-verified entries).**
- `intake-2705#record` (Infernix tree verification) verdict adopt_patterns: DFlash2, DFlash and MTP rounds verify a small tree in one pass; the GDN tree walk computes each column once from its parent, depth first, and never modifies the persistent recurrent state, so rejected branches need no rollback. Main-chain columns of a tree round are not bit-identical to a chain round's (wider block picks other GEMM tiles). Reported gain is small and shrinks with load: +6.9 % / +8.6 % at 12 / 16 columns for one request on an RTX 5090 (27B NVFP4, sampled T=0.6), -0.9 % at C=4, and a 3-4 % loss at 128K. Path rows (each root-to-leaf as its own row) are used only where attention has no tree form, so a tree round then costs about its path count's chains.
- `intake-2706#record` (Infernix issue #30): the maintainer claims `--draft-tree-nodes auto` gives +12-17 % accepted drafts; a user sees about 30 % DFlash2 acceptance on an abliterated 27B whose drafter was not retrained (worth_investigating, low novelty).
- Hybrid-tree literature: `intake-2707#record` (STree, first scalable tree SD for SSM hybrids; gain depends on drafter quality, -1 % to +9.67 %), `intake-2709#record` (SpecLA, up to 1.70x on a GDN-1.3B target), `intake-2717#record` (traversal verification, advantage over token-level recursive rejection grows with temperature) all filed knowledge_only. `intake-2708#record` (TreeWY, adopt_patterns): per-step recurrent snapshots cannot be shared across branches so wide trees are memory-infeasible; a tree-structured WY transform verifies every node with one triangular solve, but wider trees are not yet a throughput win (N+1 tokens through the target, piecewise not fused). `intake-2716#record` (LumoTree): a correct attention mask cannot repair a wrong recurrent parent, every candidate needs its own root-to-parent recurrent and conv state; its 27-candidate result on Qwen3.8-27B+MTP only reaches the chain stack's rate, so it measures the cost of hosting tree verification, not a gain.
- Cost-aware width: `intake-2710#record` (Bastion) and `intake-2711#record` (CAST) both adopt_patterns: grow the tree until the marginal expected gain no longer pays the added verification time, using a measured latency/roofline model; verification cost jumps at kernel boundaries so the best width is deployment-specific. `intake-2712#record` is superseded (beyond a critical token count more tree tokens are inefficient). `intake-2714#record` (RSD) adopt_patterns: sampling siblings without replacement keeps recursive rejection exact. `intake-2715#record` (UniVer) monitor: +7.5 % acceptance gave about 7 % end-to-end on Vicuna-7B, nothing at or near temperature 0.
- Sources: [digest 2026-11-19](../research/deep-dives/intake-digests/2026-11-19-ids-2705-2717.md).

**AK intake round (digest 2026-11-21, speculative-side entries).**
- `intake-2752#record` (llama.cpp PR #31669, GDN replay instead of rollback) adopt_patterns: opt-in `LLAMA_RS_REPLAY` keeps the last ubatch's post-conv k, v, gate, beta (F32) as pending rows and replays the accepted prefix in registers; memory table reproduces from the 27B GGUF dims, speed gains grow with sequence count (flat at 1, negative for A3B at 2), and the only HIP row is Strix Halo prefill. Ports to gfx90a without wave-size hazards but must be re-applied by hand to the fork's kernel variants. `intake-2771#record` (ReplaySSM) is not the origin of input-log replay, gives nothing at batch 1, is not bit-exact (FP16 corrections); only F32 raw-input replay in the same order passes an identity gate. Plan boxes (primary owner speculative-decoding handoff): RS-REPLAY-PORT, RS-REPLAY-GATE, DTREE-REPLAY-DESIGN, FR-UFH14-DIVERGE, KPF-64-CUTS, KPF-64-SNAPSLOT-READ. Expected MI210 np 1 gain is about 1.3 % of a 51.6 ms 27B round (inferred, unmeasured). Sources: [pr31669](../research/deep-dives/ak-intake-20261121/pr31669.md), [ReplaySSM](../research/deep-dives/ak-intake-20261121/2610.13778v1.md).
- `intake-2759#record` (Raptor) integrated: the 2.39x average sits on a 2.09x baseline (+14 %), greedy, single runs, VLM-only; its frontier-gap and recovery signals transfer but the controller does not beat static width under our verify slope. Boxes: SPEC-CONF-FRONTIER-GAP and AK-H-MTP-DEGEN-1 (suspend drafting on degenerate tails; about 40 % of drafted tokens in r4 sat in 2 of 208 requests). `intake-2769#record` (TALON): gain comes from fewer serial drafter forwards and treats verify width as free; DFlash2 has no serial drafter forwards to cut, and our program tree-formula wording needs a fix. Sources: [Raptor](../research/deep-dives/ak-intake-20261121/2611.25436v1.md), [TALON](../research/deep-dives/ak-intake-20261121/2601.07353v1.md).
- `intake-2757#record` (nvidia Qwen3.5-4B draft for Qwen3.8-27B) monitor: all card numbers check, block 16 means 16 sequential AR draft steps, no speed data and no GGUF found; an MI210 swap cannot beat DFlash2 on the HBM floor. Source: [hf-draft](../research/deep-dives/ak-intake-20261121/hf-draft.md).
- `intake-2755#record` (SonicSampler): 10x is abstract-only (2-5x over the best baseline in most configs); two-stage top-k already landed as TOPK_FAST; the real gap is that `LLAMA_DEVICE_ACCEPT` is greedy-only while :8083 runs at temperature 1. Boxes AK-GAP-1-STOCH-CENSUS, AK-GAP-1-STOCH-ACCEPT, Q38FN-CPU-SAMPLER-SPLIT. Source: [SonicSampler](../research/deep-dives/ak-intake-20261121/2607.20475v1.md).
- Plan: [r2 plan](../research/deep-dives/ak-intake-20261121/README.md) (index of the 37 AK dives; plan packets P1, P2, P6).

**llama.cpp PR batch (intake-lpr-20261122, spec-side).**
- EOG-in-accepted-draft cluster: `intake-2803#record` (#29638) and `intake-2811#record` (philippesic ed1254a) stop accepting draft tokens at an EOG (on hybrids the stale tokens force a checkpoint restore next turn); `intake-2799#record` (#32771) trims slot cache when a stop string or limit lands inside an accepted draft; `intake-2801#record` (issue #28049) measures the loss per follow-up turn as the previous answer length plus four tokens (16,791 lost for a 16,787-token answer) on Qwen3.8-27B draft-mtp; `intake-2802#record` (#28232) is superseded. Filed box SPEC-STALE-1: port both fixes to a fresh experimental branch, one feature per commit, with unit, 48-EOG tail, EOG-at-row-0 and spec-on/off cache-parity tests. The served-traffic frequency is already counted at 0 of 41 v10 turns, so no new count; the DF2-13-style pair run was declined (warm already equals spec-off arms).
- `intake-2816#record` (#32016) splits DFlash into draft-dflash, draft-dflash2, draft-dspark and draft-lilicorr; folded into FOLD-CENSUS-1 (merge-tree census plus launcher `--spec-type` audit, since draft-dspark on a DFlash2 GGUF silently disables speculation). `intake-2807#record` (#32218) and `intake-2817#record`: Inkling 2 DSpark is a distinct RNN-head drafting path (taps [5,23,41,48], block size 8); monitors M3 (alpha vs MTP once a GGUF drafter exists) and M4 (pad the draft block to full block size when the next DFlash2 X-sweep row is booked).
- Sources: [stage3 plan](../research/deep-dives/intake-lpr-20261122/stage3-plan.md), [README](../research/deep-dives/intake-lpr-20261122/README.md), [#32771](../research/deep-dives/intake-lpr-20261122/intake-2799-pr32771.md), [#28049](../research/deep-dives/intake-lpr-20261122/intake-2801-iss28049.md), [#28232](../research/deep-dives/intake-lpr-20261122/intake-2802-pr28232.md), [#29638](../research/deep-dives/intake-lpr-20261122/intake-2803-pr29638.md), [ed1254a](../research/deep-dives/intake-lpr-20261122/intake-2811-phs-ed1254a.md), [#32218](../research/deep-dives/intake-lpr-20261122/intake-2807-pr32218.md), [#32016](../research/deep-dives/intake-lpr-20261122/intake-2816-pr32016.md), [pwilkin flows](../research/deep-dives/intake-lpr-20261122/intake-2817-pwilkin-dspark.md), [digest 2026-11-22](../research/deep-dives/intake-digests/2026-11-22-ids-2789-2823.md), [PR-batch progress](../progress/2026-11/2026-11-22-intake-llama-pr-batch.md).

#### Source References (2026-11-23, operator wiki sweep)
- [digest 2026-11-19 ids 2705-2717](../research/deep-dives/intake-digests/2026-11-19-ids-2705-2717.md)
- [digest 2026-11-21 ids 2752-2787](../research/deep-dives/intake-digests/2026-11-21-ids-2752-2787.md)
- [digest 2026-11-22 ids 2789-2823](../research/deep-dives/intake-digests/2026-11-22-ids-2789-2823.md)
- [AK intake README](../research/deep-dives/ak-intake-20261121/README.md), [pr31669](../research/deep-dives/ak-intake-20261121/pr31669.md), [ReplaySSM](../research/deep-dives/ak-intake-20261121/2610.13778v1.md), [Raptor](../research/deep-dives/ak-intake-20261121/2611.25436v1.md), [TALON](../research/deep-dives/ak-intake-20261121/2601.07353v1.md), [hf-draft](../research/deep-dives/ak-intake-20261121/hf-draft.md), [SonicSampler](../research/deep-dives/ak-intake-20261121/2607.20475v1.md)
- [LPR stage3 plan](../research/deep-dives/intake-lpr-20261122/stage3-plan.md), [LPR README](../research/deep-dives/intake-lpr-20261122/README.md), [pr32771](../research/deep-dives/intake-lpr-20261122/intake-2799-pr32771.md), [iss28049](../research/deep-dives/intake-lpr-20261122/intake-2801-iss28049.md), [pr28232](../research/deep-dives/intake-lpr-20261122/intake-2802-pr28232.md), [pr29638](../research/deep-dives/intake-lpr-20261122/intake-2803-pr29638.md), [ed1254a](../research/deep-dives/intake-lpr-20261122/intake-2811-phs-ed1254a.md), [pr32218](../research/deep-dives/intake-lpr-20261122/intake-2807-pr32218.md), [pr32016](../research/deep-dives/intake-lpr-20261122/intake-2816-pr32016.md), [pwilkin-dspark](../research/deep-dives/intake-lpr-20261122/intake-2817-pwilkin-dspark.md)
- [progress 2026-11-22 llama PR batch](../progress/2026-11/2026-11-22-intake-llama-pr-batch.md)

### Compiled Update — 2026-11-23 (operator wiki sweep): tree-verify dive findings that reshape the AK-DTREE plan (2026-11-19)

- **MI210 breakeven comes first.** DF2-VERIFY-SLOPE (2026-11-09) measured 2.39 ms per extra verify row on a 52.5 ms 27B round, about 4.6%/column, vs about 1.2% on Infernix's RTX 5090; at that slope Infernix-sized acceptance gains lose, so box DTREE-0 attributes and cuts the slope before tree width can pay. LumoTree (`intake-2716#record`) found tree verify on Qwen3.8-27B only matches the chain rate on GB10.
- **"+12-17%" is accepted drafts per round, not speed**; tok/s is +6.9% / +8.6% at 12 / 16 columns with one request, about 0 at four requests and negative at 128K (`intake-2705#03`), so the P5 row must cover context buckets.
- **Gate and design consequences**: a greedy token-identity gate vs linear spec will fail for a correct tree build (wider blocks pick other GEMM tiles, `intake-2705#02`); replace it with a one-token-prefill oracle whose disagreement rate must be no worse than the chain's. DFlash2 already produces the predecessor-conditional lattice Infernix's best-first builder consumes, so P1 builds from it. Path rows cost about path count x chain (`intake-2705#05`), so P1 is a scaffold and the real design is ancestor mask plus compaction. Host accept is already 9.8% of 27B-dflash2 time (DTREE-A: device-side builder and acceptance); `auto` should be a measured controller with a CAST/Bastion latency-curve prior (DTREE-B).
- **GDN tree-record kernel candidates on gfx90a** (depth-first walk needing a wave64 remap; TreeWY closed form within BF16 rounding for rows of 16 columns or fewer; commit-time replay with an ancestor-masked solve) are to be timed at W = 8/12/16 before choosing. Sampled acceptance needs siblings drawn without replacement (RSD); UniVer adds acceptance only above T about 0.

#### Source References (2026-11-23, operator wiki sweep)
- [dtree-infernix deep dive 2026-11-19](../research/deep-dives/dtree-infernix-20261119.md)

### Compiled Update — 2026-11-23 (operator wiki sweep): AK intake batch ids 2831-2836, 2842-2848

- **Shared-randomness / coupled sampling is a sampled-mode lever only, and a null for greedy DTREE.** DICE (`intake-2831#record`, [dive](../research/deep-dives/intake-ak-1123/intake-2831-dice.md)) allocates tree-node and prefetch budget from pre-drawn Gumbel/uniform variables: up to +24.6% throughput (one cell: Llama-3.1-8B + EAGLE-3, T=1, c=1, H200; range 4.3-24.6% over 18 configs), zero at T=0; production roles run T 0.0-0.3, so the gain is expected small (inferred), verdict worth_investigating via a bounded probe. Daliri (`intake-2845#record`, [dive](../research/deep-dives/intake-ak-1123/intake-2845-daliri.md)) shows a keyed Gumbel-max sampler gives drafter- and depth-invariant output at up to ~2x fewer correct draft tokens worst case and no acceptance gain over rejection sampling (adopt_patterns as a design option behind the SPEC-RNG.1 reopen trigger). Kobus/ERSD (`intake-2846#record`, [dive](../research/deep-dives/intake-ak-1123/intake-2846-kobus.md)) does not beat the standard verifier on a chain and its optimal-tree rule is the best-first expansion already in the DTREE simulator and server builder (already_integrated).
- **Determinism and greedy-equivalence evidence.** VERGE (`intake-2842#record`, [dive](../research/deep-dives/intake-ak-1123/intake-2842-verge.md)): 53.55% of 592 prompts diverge from AR by token 128 under free-running speculation, ~0.34% strict reachable disagreement (abstract only, definition unread), independently corroborating that identity gates across verify widths are not valid. LLM-42 (`intake-2843#record`, [dive](../research/deep-dives/intake-ak-1123/intake-2843-llm42.md)): batch-invariant GEMM costs up to 63% of GEMM throughput (194 vs 527 TFLOPS, H100) and 931 to ~415 tok/s in an 11-request mix, versus 911 tok/s with verified speculation; adopt the position-invariance unit test, reference-pass-owns-KV rule and fixed-shape determinism as a cheaper target for `GGML_DETERMINISTIC`, not the DVR system. Batch-spec forensics (`intake-2844#record`, [dive](../research/deep-dives/intake-ak-1123/intake-2844-bspecforensics.md)): v4 reports 90.8-97.3% exact match vs batch-1 AR (the "95% at batch 8" figure is overturned, it is v1); adopt the I2 ragged-rollback invariant and the high-partial/low-exact cache-drift signature as classifier inputs for DF2-12.1 / C8-NP4-GARBAGE and C18-REPLAY-Q4X-CONC-BISECT.
- **Drafter-side acceptance levers.** ReTrace (`intake-2848#record`, [dive](../research/deep-dives/intake-ak-1123/intake-2848-retrace.md)): rejected-trajectory conditioning, +6.97% acceptance length and +5.34% speedup macro-average on DFlash-b16 (Qwen3-4B/8B, 28 cells; speedup flat in some cells, 1.45x to 1.44x), lossless, holds at T=1 and under concurrency, but needs training (8 epochs, 32 GPUs) so it enters only through DF2-FT-1 (worth_investigating). CoPyro (`intake-2832#record`, [dive](../research/deep-dives/intake-ak-1123/intake-2832-copyro.md)): copy proposals fed to parallel drafters give only +1.08-2.00% acceptance length and +0.39-1.33% throughput against the strong 710K-trained DFlash (+2.19-5.08% on Qwen3-4B), worth_investigating. SAM Decoding (`intake-2847#record`, [dive](../research/deep-dives/intake-ak-1123/intake-2847-samdecoding.md)): suffix-automaton retrieval, 2.30 accepted tokens, 69.37 tok/s, 1.84x vs PLD 1.56x (+17.5% tok/s) on Vicuna-7B/A6000 greedy b=1; our measured n-gram + DFlash2 composition lost on the 27B, so the deciding question is offline copy coverage of archived outputs at short match lengths.
- **Context eviction (agent serving, KV-relevant rather than spec-decoding).** Contexture (`intake-2833#record`, [dive](../research/deep-dives/intake-ak-1123/intake-2833-contexture.md)): supersession rules mark 64.3% of final-context tokens as removal candidates (84%/83% of tool-output tokens), raising removed prompt share 21% to 25%; a mid-history cut invalidates all later cached blocks (cost = cached tokens after the earliest cut), which is exactly the hybrid-GDN recompute-from-checkpoint failure; adopt_patterns for TOC-CMP-4 (supersession arm), not for throughput expectations.
- **RL / credit-assignment / agent-policy sources (no inference-kernel effect).** CreditFilter (`intake-2834#record`, [dive](../research/deep-dives/intake-ak-1123/intake-2834-creditfilter.md)): within-response entropy-rank token weights for RLVR, but 2.1x DAPO's tokens and wall time (~145 h vs ~70 h on 16 H100); no active RL lane, MI210 training smoke blocked on a pinned environment, worth_investigating, conditional. ADAPT (`intake-2835#record`, [dive](../research/deep-dives/intake-ak-1123/intake-2835-adapt.md)): cost-priced ask reward with budget-solved price closes 70-85% of the gap to a hindsight oracle (TextWorld 0.85, GAIA 0.70; 1.09 asks/episode at budget c=2); adopt the reward form and ask-calibration protocol for the orchestrator escalation decision, not the headline numbers. HookEvo (`intake-2836#record`, [dive](../research/deep-dives/intake-ak-1123/intake-2836-hookevo.md)): coordinated plugin evolution reaches 63.95% mean vs 38.04% for skill-text-only (A) edits, so gain is scope, not evolution per se; adopt the A/B/C scope ablation and paired retain/reject loop for AutoPilot mutation acceptance (BSV-2).

#### Source References (2026-11-23, operator wiki sweep)
- [intake-2831#record DICE](../research/deep-dives/intake-ak-1123/intake-2831-dice.md)
- [intake-2832 CoPyro](../research/deep-dives/intake-ak-1123/intake-2832-copyro.md)
- [intake-2833 Contexture](../research/deep-dives/intake-ak-1123/intake-2833-contexture.md)
- [intake-2834 CreditFilter](../research/deep-dives/intake-ak-1123/intake-2834-creditfilter.md)
- [intake-2835 ADAPT](../research/deep-dives/intake-ak-1123/intake-2835-adapt.md)
- [intake-2836 HookEvo](../research/deep-dives/intake-ak-1123/intake-2836-hookevo.md)
- [intake-2842 VERGE](../research/deep-dives/intake-ak-1123/intake-2842-verge.md)
- [intake-2843 LLM-42](../research/deep-dives/intake-ak-1123/intake-2843-llm42.md)
- [intake-2844#record batch-spec forensics](../research/deep-dives/intake-ak-1123/intake-2844-bspecforensics.md)
- [intake-2845#record Daliri](../research/deep-dives/intake-ak-1123/intake-2845-daliri.md)
- [intake-2846 Kobus ERSD](../research/deep-dives/intake-ak-1123/intake-2846-kobus.md)
- [intake-2847 SAM Decoding](../research/deep-dives/intake-ak-1123/intake-2847-samdecoding.md)
- [intake-2848#record ReTrace](../research/deep-dives/intake-ak-1123/intake-2848-retrace.md)

### Compiled Update — 2026-11-23 evening (operator wiki sweep, autokernel slice): served spec-decode measurements

- **An offline replay is only as good as its baseline.** The DICE replay (research `03c100462`) projects +7-11 % acceptance for sampled trees, and DICE node selection adds nothing on top. The first served sampled-tree run (`25f846c35`) was not a valid test. MTP/DFlash alternatives are built only at T<=0, so no siblings existed. On 27B, `spec_dists.clear()` also downgraded DFlash2's rejection accept to sample-and-compare. With V0 checked against served acceptance (within ±2.6 %), the A3B tree is parked on verify cost: W8/W12 cost 26 %/45 % of throughput. 27B stays open. Sampled-tree v2 (fork `8bbc8a26e`, recursive rejection-sampling verify) is held for the 27B replay.
- **Served temperature changes the verdicts.** CAFE-1-SERVED-T (A3B CPU, `--draft-p-min 0.5`) is a KEEP at +22/+28 % at one CPU quarter, with SPEC-PIT.1 passing. That is a relative effect at one placement, not a served throughput number. The operator signed the stack package (RATIFY-A3B-PMIN05-20261123). The greedy re-tests (research `da6e2f5ae`) leave most parks standing, and showed that CAFE-1 had been wrongly gated at T=0. SPEC-COUPLE-MTP-1 is futile at <=1.2 %.
- **Identity under speculation is margin-classed.** SPEC-ID-NOISE-1 (CPU + GPU): a single request on the same server is deterministic. Batched and DFlash2 cross-launch runs diverge on near-ties. Batch SIZE breaks invariance. Position in the batch is invariant on CPU, and on GPU varies only with deterministic mode off. Ragged rollback is clean on both devices. So a single divergence inside cross-server noise, such as Q4X R9's FAIL_CORRECTNESS, is not a correctness verdict. Q4X-REPLAY-VS-SNAPSHOT is the queued discriminator.

#### Source References (2026-11-23 evening, autokernel slice)
- [speculative-decoding handoff](../handoffs/active/speculative-decoding.md), [autokernel-loop handoff](../handoffs/active/autokernel-loop.md), [progress](../progress/2026-11/2026-11-23-autokernel.md), [intake-ak-1123 stage 3 plan](../research/deep-dives/intake-ak-1123/stage3-plan.md)

### Compiled Update — 2026-11-24 (operator wiki sweep, autokernel slice): identity-gate protocol, grammar drafts, MoE self-draft evidence

- **Identity gate protocol.** Exact token identity is valid only when same build and config, concurrency 1, same verify-width class, a launch-deterministic config and equal cache state (P1-P7 checklist). A floor is the largest pair over >= 3 reference launches (>= 5 for promotion); fewer is INCONCLUSIVE. Of 235 measured GPU first divergences, 94% have top-2 margin <= 0.1 nats and none exceeded 0.5, so 0.5 nats is the default class tau. On the GPU, DFlash2 is not launch-deterministic (M1 vs M2 diverge on 20/64) even though spec-off is (0/64) ([protocol](../docs/guides/agent-workflows/spec-identity-gate-protocol.md)).
- **Fixed bands are miscalibrated.** C20 vs C18 margin capture diverged at equal rates (7/8 vs 7/8, p 0.77), so identity bands must come from the reference build measured in the same row. C21 later passed the 27B identity gate on Q38FN hybrid logits (divergent units C21 18 vs C18 19, Fisher p 0.794) ([progress](../progress/2026-11/2026-11-24-autokernel.md)).
- **Literature supplies protocol shape, not thresholds.** The floor-then-equivalence protocol (scheduling floor from reordered replicas, paired excess with a one-sided bound, zero-floor control arm) is adopted; no literature rate becomes a threshold (intake-2872#record). Deterministic-mode cost is measured at 1.6x-2.1x slowdown, and batch invariance alone would not make the MI210 verify path deterministic because the skinny kernel also uses atomics (intake-2882#record). Cache state is part of the request: cache-off is exactly reproducible at batch 1 on CUDA, and HIP/q8_0 KV/speculative verify remain an open probe (intake-2891#record). intake-2883#record and intake-2894#record were overturned or narrowed on dive and are discussion-only here; neither supports a gate threshold.
- **Grammar drafts.** Grammar-as-a-Draft contributes a draft-row merge/cut rule and a logit-free GRAMMAR accept; its 2.7x rests on mostly-fixed-text output and is not a transfer estimate, and accept-with-probability-1 is invalid at T>0 except where the mask admits one token (intake-2873#record). The masked-AR distribution is the lossless reference, so the A2 acceptance target stays the masked target (intake-2885#record).
- **MoE self-draft (A5 stands).** Resident-subset drafting accepts well only with 30%-class residency and needs overlap machinery; the CCAMoE 2.33x is a best-cell batch-1 PCIe-offload result (intake-2876#record). SpecMoE and S2-MoE supply an expert-union cost rule and negative evidence on fewer-experts self-draft, with no CPU-resident speedup measured (intake-2895#record, intake-2896#record).

#### Source References (2026-11-24, operator wiki sweep, autokernel slice)
- [spec identity gate protocol](../docs/guides/agent-workflows/spec-identity-gate-protocol.md), [progress 2026-11-24](../progress/2026-11/2026-11-24-autokernel.md), [stage-3 plan](../research/deep-dives/intake-ak-1124/stage3-plan.md)
- [exactpaper dive](../research/deep-dives/intake-ak-1124/intake-2872-exactpaper.md), [grammar-draft dive](../research/deep-dives/intake-ak-1124/intake-2873-grammardraft.md), [CCAMoE dive](../research/deep-dives/intake-ak-1124/intake-2876-ccamoe.md), [digest 2867-2904](../research/deep-dives/intake-digests/2026-11-24-ids-2867-2904.md)

### Compiled Update — 2026-11-25 (operator wiki sweep, intake-kspec-1125 slice): draft trees, draft calibration, drafter training

- **Noise-coupled trees (Pando) do not transfer to our verifier.** The coupling is lossless only under a target-sampling verifier; under our recursive-rejection tree verifier a tree shape that depends on verifier randomness biases output. It does nothing at T=0 and little at low T, while served traffic is mostly T 0.1-0.3, and our own replay (SPEC-DTREE-DICE V3) found no gain on A3B or 27B even at T=1. The headline 5.27x / 4.22x is greedy Pando with no coupling and is roofline-modelled, not measured; the ridge-point model predicts verify within 1.02x of a decode step at 16 nodes, but measured MI210 steps cost 1.32x at T16, so kernel and hybrid-state costs dominate (intake-2963#record). The speed-of-light paper covers deterministic drafting only and does not bound noise-coupled trees (intake-2973#record). UBTree is the concurrency evidence: a fixed 64-node tree falls below the chain at C=32 while load-adaptive trees stay 7-16% ahead, and its Qwen3.8-27B datapoint (tau 7.08, 4.78x vs DFlash 2 at tau 5.78, 4.24x) is the closest external analogue to our lineup (intake-2974#record) ([dive S1](../research/deep-dives/intake-kspec-1125/dive-S1-pando-trees.md)).
- **Draft temperature scaling is lossless but already closed in-house.** SPEC-DRAFT-SHARPEN (2026-11-24) replayed the same lever on the retained 27B DFlash2 capture and closed it (holdout V*/V0 1.0000 at T0.3, 1.0047 at T1.0), so the paper's 5-10% does not carry over; the lever is a no-op at T=0, and only DFlash2 even has a draft distribution at T>0 (intake-2964#record). The paper's numbers were taken at target T=1 with truncation disabled, whereas truncation shrinks the underconfidence gap it corrects (mechanism hypothesis, untested). TreeSpark and ForeSpark calibrate acceptance estimates, not the sampling distribution, and show no gain at np<=2 on our hardware (intake-2975#record, intake-2976#record) ([dive S2](../research/deep-dives/intake-kspec-1125/dive-S2-draft-calibration.md)).
- **Drafter-training recipes are a deferred option, not a present gain.** LEGOSpec/DFlux's 13.7% / 34.7% acceptance gains are GSM8K-on-A3B and SWE-on-Qwen3-4B vs DLite; at matched 80K training the regular gain shrinks to about 1.3-7.8% over DFlash2, and the SWA-hybrid backbone supplies nearly all of the long-context gain. We consume upstream drafters and have never trained one (DF2-FT-1 is deferred), so this matters only if that is un-deferred (intake-2965#record). GramDelta was dive-verified in the same file (intake-2966#record) ([dive S3](../research/deep-dives/intake-kspec-1125/dive-S3-legospec-gramdelta.md)).

#### Source References (2026-11-25, intake-kspec-1125 slice)
- [dive S1 Pando/UBTree](../research/deep-dives/intake-kspec-1125/dive-S1-pando-trees.md), [dive S2 draft calibration](../research/deep-dives/intake-kspec-1125/dive-S2-draft-calibration.md), [dive S3 LEGOSpec/GramDelta](../research/deep-dives/intake-kspec-1125/dive-S3-legospec-gramdelta.md), [stage-3 plan](../research/deep-dives/intake-kspec-1125/stage3-plan.md)

### Compiled Update — 2026-11-25 (operator wiki sweep, second pass): draft window and DFlash2 np4
**Confidence: verified** (filed rows; the cross-slot finding is a row-rule classification, not a proven mechanism)
- Q38FN draft-window KEEP (r6, `ak-q38fn-draftwin-c22-cpu-20261124-r6`): window W4096 / sink 64 / MIN_POS 40000 on the CPU served :8074 shape: P64K +16.2% (CI +11.4..+20.9), step 141.1 -> 132.3 ms, acceptance 0.371 -> 0.461; P1K -0.46% and P32K -0.37% (within CI), 32k acceptance unchanged 0.494; greedy gate passed on a relative bound. One backup-contaminated block was flagged; clean blocks alone give 1.184/1.149. Only W4096 was confirmed, not a sweep; fold pending ([source](../handoffs/active/autokernel-akx-program.md)).
- DFlash2 np4 parity row `ak-df2-np4-parity-reuse-gpu-20261124-r6` classified CROSS_SLOT_DEFECT (one ON4 slot-reuse divergence at token 98, margin 0.299 vs 0.122; OFF4 none; 89 requests, zero canary leaks). Not a proven mechanism or production corruption; served shape kept; DF2-12.1 stays open, follow-up DF2-SNAPSHOT-SLOT-1 ([source](../handoffs/active/kernel-champion-and-promotion.md)).
- DFlash2 always drafts 7 tokens (only the n_remaining clip shortens), so 97.2% of served verify calls are width 8 ([source](../handoffs/active/rocm-kernel-authoring.md)).

#### Source References (2026-11-25, operator wiki sweep, second pass)
- [autokernel-akx-program](../handoffs/active/autokernel-akx-program.md) — draft window r6
- [kernel-champion-and-promotion](../handoffs/active/kernel-champion-and-promotion.md) — DF2-12.1 trigger
- [rocm-kernel-authoring](../handoffs/active/rocm-kernel-authoring.md) — verify width histogram

### Compiled Update — 2026-11-25 (operator wiki sweep, second pass): p-min is CPU-only, the 0.75 amendment and its test fix, CAFE-3 and COPYSPEC numbers
**Confidence: verified** (filed rows with pooled numbers and A/A floors; GPU result is one shadow-lane shape)
- **CAFE-1-SERVED-T (A3B MTP CPU, row `ak-cafe1-served-t-cpu-20261123-r2`): KEEP.** Decode tok/s pooled over 5 blocks (higher is better): T0.3 A0 24.83, P05 30.32, P075 30.53; T1.0 A0 21.89, P05 27.99, P075 29.60. Gain vs p-min 0: P05 +22.1% (T0.3) and +27.9% (T1.0), P075 +23.0% and +35.2%, against A/A floors of 0.80% and 2.88%. Drafted tokens per round fall from 3.87 to 2.12 (P05) and 1.28 (P075). ([source](../handoffs/active/speculative-decoding.md))
- **The P075 rank chi-square FAIL was a test artefact; value 0.75 was ratified.** The companion chi-square compared against an unmatched A0; with a selection-matched A0 and a request-level permutation test the p-values are 0.53/0.71 (T0.3) and 0.63/0.79 (T1.0), KS-PIT passes every arm. RATIFY-A3B-PMIN05 (18:30Z) was amended by RATIFY-A3B-PMIN075 (18:59Z), applied to config (research `707bd2a6e`, orchestrator `b2ac809c`; architect_general stays 0.5), not yet serving (STACK-UP-RELOAD-QUEUE step 8); rollback is reverting `707bd2a6e`. Rule: pooled token-level chi-square must not be used. ([source](../handoffs/active/speculative-decoding.md))
- **CAFE-1-SERVED-T-GPU: DROP (THROUGHPUT_NONE), DIST not run.** A3B MTP on the MI210 shadow-lane argv (D=2, np 1): T0.3 A0 125.57 vs P05 108.93 tok/s (-13.2%, floor 4.39%), T1.0 A0 115.69 vs P05 105.59 (-8.7%, floor 13.47%). Reading: at draft depth 2 truncating the chain loses more accepted tokens than it saves in draft compute, opposite to CPU at D=4. No GPU serving change; `qwen36_35b_a3b_q8_bridge` stays at p-min 0. ([source](../handoffs/active/speculative-decoding.md))
- **CAFE-3 re-probing controller: DROP (THROUGHPUT_NONE, `ak-cafe3-cpu-20261123-r2`, commit `6ed573182`).** Controller vs static p-min 0.75 is -10.2% at T0.3 (A/A floor 24.1%) and +11.1% at T1.0 (floor 65.6%); both inside noise, DIST gate not run per stop rule; 30/30 TIME visits, quiet guard clean. ([source](../handoffs/active/speculative-decoding.md))
- **COPYSPEC-WIDTH is already folded.** P1 met (cap16 +13.09%, identity 65/65); C19 `37c3322d0` carries `8b66aabc6` (patch-id match to `defa269af`), per-impl truncation {ngram-mod 16, draft/MTP/DFlash own n_max}, default off unless `--spec-ngram-mod-n-max` is set. Re-check on the v11 fresh pull. ([source](../handoffs/active/speculative-decoding.md))
- **Cost warning at T1.0 top_p 1.0.** Pocket smoke (4 threads, 48 tokens, n=1 per arm): MTP ON 7.04 vs spec OFF 10.16 tok/s with 23/92 = 25% acceptance, i.e. p-min 0 is slower than no speculation. Suspected full-vocab post-chain sort/copy; whether `pit_probs` itself adds cost is untested. ([source](../handoffs/active/speculative-decoding.md))

#### Source References (2026-11-25, operator wiki sweep, second pass)
- [speculative-decoding handoff (CAFE-1-SERVED-T, -GPU, CAFE-3, COPYSPEC-WIDTH, SPEC-PIT notes)](../handoffs/active/speculative-decoding.md) — all numbers and verdicts above
- [kv-cache-program handoff](../handoffs/active/kv-cache-program.md) — related DF2 launch-nondeterminism context
- [Operator receipts referenced in the box](../artifacts/operator/receipts/RATIFY-A3B-PMIN075-20261123.json) — signed amendment

### Compiled Update — 2026-11-25 (operator wiki sweep, second pass): DF2 cross-slot defect, Q38FN batch invariance, sampler levers, SPEC-PIT interim gate
**Confidence: verified** (each bullet is a filed row verdict with RESULT.json digest in the cited progress log; the cross-slot and PIT results are interim and carry stated limits)
- **DF2-13 / 27B DFlash2 prompt-reuse r6: CROSS_SLOT_DEFECT (and DF2_13_PASS on the leak check).** 89 requests, no canary leaks. ON4 reused-slot P0 first diverged at token 98 with reference margin 0.299444 against the 2B band 0.122440, and OFF4 P0 showed no degenerative divergence. Warm CB0 reused 149 tokens and diverged at token 17 inside a near-tie (margin 0.023331); CB1 reused 146 tokens and matched exactly. The rule filed it against C21 (CH-37) and opened DF2-SNAPSHOT-SLOT-1; the A3B half is outstanding. ([df2 11-25](../progress/2026-11/2026-11-25-handoff-df2.md))
- **The cross-slot event did not replicate.** `ak-df2-np4-slot-reuse-confirm-gpu-20261125` filed NONDET_EARLY: 0/30 ON4 beyond-band units and no repeat of any beyond-band position (B=0.0649). OFF4 and the Fisher test were unobserved because the preregistered futility look stopped the run. This retires the single r6 event under the registered rule; it does not close G2-CONC. Autokernel's wrap-up independently reads np4 slot reuse as clean. ([df2 11-25](../progress/2026-11/2026-11-25-handoff-df2.md), [autokernel 11-25](../progress/2026-11/2026-11-25-autokernel.md))
- **Q38FN batch shape is a correctness suspect, ROWEXACT_N=32 is the localizer.** CPU batch-invariance row: BATCH_VARIANT_LARGE / FAIL, serial repeat bitwise equal, max |dlogit| 2.147 for b2/b4/b8, first large variation at batch 2 (n_prompt 54329). The r3 bisect found OP_FOUND:GGML_ROWEXACT_N=32: base top-1 agreement 7/8, rowexact32 difference 0 and agreement 8/8 (closer-to-reference undetermined). ([df2 11-24](../progress/2026-11/2026-11-24-handoff-df2.md), [df2 11-25](../progress/2026-11/2026-11-25-handoff-df2.md))
- **ROWEXACT costs speed; operator chose FASTER, not lossless (2026-11-25).** Q38FN-ROWEXACT-SPEED-1 filed FUTILITY_COST after 3 of 6 blocks: spec RX/OFF 0.8622 [0.830, 0.894] at P1K (upper bound under the 0.95 futility line), plain RX/OFF 1.0098 [0.997, 1.023]. The variants row (RX32, RX64) is lossless but runs spec at 0.937x and 0.946x. Q38FN-ROWEXACT-SPEC-COST-1 closed on the operator ruling. ([df2 11-25](../progress/2026-11/2026-11-25-handoff-df2.md), [autokernel 11-25](../progress/2026-11/2026-11-25-autokernel.md))
- **Sampler-side levers all lose at the served sampler.** DF2-PM point mass: ON/OFF 0.9708 (95% CI 0.9406-0.9878) at T1 top-p 0.95 top-k 20 np1, acceptance 0.593 ON vs 0.628/0.611 OFF; SPEC-BSAMP backend sampling: 0.8624 [0.829, 0.884] (ON 82.7 vs OFF 96.6 tok/s); DF2-QMATCH screen NOT_BETTER (tokens/verify 5.4894 vs 5.7119, ratio 0.9611 against a 1.02 threshold). Nothing folds into C22. ([df2 11-24](../progress/2026-11/2026-11-24-handoff-df2.md), [autokernel 11-24](../progress/2026-11/2026-11-24-autokernel.md), [df2 11-25](../progress/2026-11/2026-11-25-handoff-df2.md))
- **SPEC-PIT.1 interim distribution gate FAILED on A3B MTP at T=1.0, top_p=1.0:** 3 ON tokens outside target support over 64 trajectories (65536 tokens/arm), ON PIT KS p=0.0644 on the in-support tokens; cause not established, and the harness server returned HTTP 500 on a sibling T4 row (inconclusive). The rc=75 stop/resume chain (r4 to r5, T1 p0.95 r2 to r4) produced WITHDRAWN filings, no distribution claim. ([df2 11-23](../progress/2026-11/2026-11-23-handoff-df2.md), [df2 11-24](../progress/2026-11/2026-11-24-handoff-df2.md))
- **Tree drafting on 27B sampled.** V2 + fused tree GDN at T1.0: GAIN (T16 efficiency 1.0880, CI 1.0822-1.0916, A/A band 0.0383), T0.3 NULL; at the official sampler (C21) KEEP: T10 1.0303 [1.0223, 1.0433], T16 1.0352 [1.0189, 1.0614], A/A band 0.0282. The earlier sampled row was invalid (wrong verifier commit). ([df2 11-24](../progress/2026-11/2026-11-24-handoff-df2.md), [autokernel 11-24](../progress/2026-11/2026-11-24-autokernel.md))
- **Drafter-precision sweep (DF2-11):** relative to Q8_0, BF16 is 0.7343x throughput (acceptance same), Q4KM 0.9655x, Q2K 0.8319x with acceptance 0.9188 (ACC_DROP). The BF16 MMVF8 env arm is PASS_FASTER at 1.12475x vs BF16 (0.82368x vs REF), route gate 719 MMVF calls and zero CUBLAS, but greedy identity differs in 4/12 comparisons. ([df2 11-23](../progress/2026-11/2026-11-23-handoff-df2.md))

#### Source References (2026-11-25, operator wiki sweep, second pass)
- [progress 11-25 df2](../progress/2026-11/2026-11-25-handoff-df2.md) — Q38FN bisect, ROWEXACT speed, DF2-13 r6, QMATCH, np4 confirm
- [progress 11-24 df2](../progress/2026-11/2026-11-24-handoff-df2.md) — PM, BSAMP, sampled tree, SPEC-PIT chain
- [progress 11-23 df2](../progress/2026-11/2026-11-23-handoff-df2.md) — DF2-11 sweeps, PIT interim fail
- [autokernel 11-25](../progress/2026-11/2026-11-25-autokernel.md) — operator ROWEXACT ruling, variants

### Compiled Update — 2026-11-25 (operator wiki sweep, second pass): intake digests 11-24/11-25 and the three Stage-3 plans, draft-tree and grammar-draft packets with their gates
**Confidence: verified** (read from the per-entry verdict and dive-correction records of the digests and the box text of the Stage-3 plans; no measurement re-run here)
- **P3 `DTREE-HEADROOM-REPLAY` (kspec-1125) is the only draft-tree decision still open for 27B DFlash2, and it is CPU-only.** It replays the retained dice.v1 capture `cap-L01.jsonl` (SHA-256 82d46a61...3a845, 7,499 rounds, fit prompts 0-31, holdout 32-63) with two arms: the branching-random-walk ceiling at verifier budgets 8/12/16 (`intake-2973#record`) and a Pando-style best-first tree under V1 recursive-rejection verify (`intake-2963#record`). Predeclared verdicts: CLOSE_TREE_SHAPE if the ceiling over V0 is under 1.10 at N=16 at both T, or the tree-ratio CI upper bound is under 1.02 at both T; FILE_GPU_ROW only if the ratio is at least 1.03 with CI lower above 1.0 at some T. The V0 check must reproduce realized acceptance within 2%; stop-on-answer at CI half-width of 1% or less. Prior: the C21 tree row was 1.030x at T1.0 and NULL at T0.3. ([kspec-1125 plan](../research/deep-dives/intake-kspec-1125/stage3-plan.md))
- **Pando and its neighbours, corrected.** `intake-2963#record`: the 5.3x headline is greedy Pando without noise coupling and modelled; the +8.4% noise-coupling gain is T=1 only, while our served T is mostly 0.1-0.3, and coupling is lossless only for a target-sample walk, so it must not be combined with our recursive-rejection verifier (DICE V3 NULL stands). `intake-2973#record` bounds only deterministic (draw-blind) drafting on sampled targets: E[X] ~ log P / mu, with no concurrency term and greedy excluded. `intake-2974#record` (UBTree) gives the usable concurrency rule: fixed large trees lose to chains at C=32 while load-adaptive budgets keep a 7-16% edge; its "5.36x on Ling3-Flash" restatement is not in the source (Table 3 says 3.27x). ([digest 11-25](../research/deep-dives/intake-digests/2026-11-25-ids-2956-2981.md))
- **Calibration and budget papers do not support an np>1 gain on our stack.** `intake-2975#record` (TreeSpark): Platt edge-acceptance calibration a=0.67, b=-0.46 is usable as a stop-threshold input, the 8-14% gain is single-request, and at bs=16 sampled the authors see chain parity. `intake-2976#record` (ForeSpark): 1.77x is high load, Qwen3-14B, decode-only; at load 1 it is 0.96-1.15x; its "temperature" is a confidence-logit calibration, not draft temperature, and our DFlash2 drafter is 14.7% of the round (not 40%), so no np 1-2 gain is expected. `intake-2964#record` is already_integrated: the paper's 5-10% accepted length is T=1 untruncated on SGLang, our replay gave 1.0000 (T0.3) and 1.0047/1.0070 (T1.0), CLOSE. `intake-2965#record` (LEGOSpec/DFlux): the 13.7% headline is not the regular-benchmark maximum (19.7% on Alpaca A3B), the gain is dominated by SWA-hybrid long-context acceptance (+24.5%/+14.6%) and training scale, R-Corrector/hierarchical loss add only about 1.2%/1.8% on Regular, and no checkpoint is evidenced. ([digest 11-25](../research/deep-dives/intake-digests/2026-11-25-ids-2956-2981.md))
- **Grammar drafts: gated on one missing measurement, not adopted.** `intake-2873#record` (Grammar-as-a-Draft) tau/speedup figures are B=1/B=64 with K=8 for the grammar arm; 1.31-1.38x of the vllm-torchtpu speedup is a baseline-tokenization artefact (B=64 without it is 0.82-1.28x, three of four below 1x); accept-with-probability-1 is valid at T>0 only where the mask admits exactly one token. Our forced share on tool-call traffic caps the gain at 1.02-1.09x, and the json_schema class has never been replayed. Box `SPEC-GRAM-JSON-1` (zero inference, llguidance v1.0.1 `llg_matcher_compute_ff_tokens`) reports forced share, run-length histogram, single-allowed-token subset and serving-token share per production json_schema class; verdict decline if every class is under 10%, otherwise design the chain-path grammar draft, and open an implementation box only if the class-weighted ceiling is at least 1.10x. `intake-2885#record`: the served verifier samples the masked distribution, so speculation adds no bias over plain masked sampling; JSON gaps of 0.174-0.681 TV are on 3-24-string enumerations at T=1 and a Phi correction costs about 12% throughput. `intake-2966#record` (GramDelta): its 37.8%/55.1% llguidance overhead is a rebuild-and-replay protocol artefact, static K=0 is at parity, and no served role grows a grammar mid-request. ([ak-1124 plan](../research/deep-dives/intake-ak-1124/stage3-plan.md), [digest 11-24](../research/deep-dives/intake-digests/2026-11-24-ids-2867-2904.md))
- **`SPEC-STOP-EQ7-1`: offline test of a cost-aware draft-stop rule on A3B MTP.** Replays CAFE-1-SERVED-T per-token probability captures through the `intake-2876#record` Eq 7 rule (stop at the K minimising expected cost per expected token) plus the marginal expert-union cost term of `intake-2896#record`, against fixed p_min 0, 0.5, 0.75. Step 1 fits C(K) and expert-union bytes versus K (futility if R^2 < 0.9); step 2 scores a held-out half at T 0.3 and 1.0. Verdicts: KEEP candidate (gain at least 3% with CI lower above 1.0 at both T), CLOSE (gain under 1% with CI upper under 1.02). The sources themselves are weak for us: CCAMoE's 2.33x is a best-cell batch-1 PCIe-offload result (1.20-1.34x on the RTX 3080, draft-length control worth about 1% in its ablation), and S2-MoE's fewer-experts self-draft is below 1.0x in 96 of 112 cells, so decline A5 gains negative evidence. `CDR-RT9-COVER-1` closes the resident-expert drafter idea if same-domain top-12.5% coverage is under 0.6 (RT-9 top-25% share is already 0.68-0.74). ([ak-1124 plan](../research/deep-dives/intake-ak-1124/stage3-plan.md))
- **ak-1123 plan: the DICE question was reopened for sampled trees, with precise scope.** The `intake-2845#record` 1-TV ceiling is single-draft and per-position, so it closes coupled-draw verification only on single-path chains (DFlash2 rejection path already reaches it); k-candidate verifiers beat the standard one at T>0 (`intake-2846#record`), so `SPEC-DTREE-DICE` step 1 logs the resolved sampling parameters per request and step 2 replays V0/V1/V2/V3 on a fresh capture (OD-5 = C: both A3B CPU and 27B MI210 capture-only rows allowed). `SPEC-COUPLE-MTP-1` corrects that MTP at T>0 is sample-and-compare against an argmax draft (acceptance p(argmax q), below 1-TV). `SPEC-COPY-COV-1` closes the copy-proposal path if match length at least 5 with 3 agreed tokens covers under 5% (code) and 2% (prose) of positions in the 85 archived COPYSPEC requests. ([ak-1123 plan](../research/deep-dives/intake-ak-1123/stage3-plan.md))

#### Source References (2026-11-25, operator wiki sweep, second pass)
- [kspec-1125 Stage-3 plan](../research/deep-dives/intake-kspec-1125/stage3-plan.md) — P3 box, thresholds, rigor controls
- [ak-1124 Stage-3 plan](../research/deep-dives/intake-ak-1124/stage3-plan.md) — P5 boxes SPEC-GRAM-JSON-1, SPEC-STOP-EQ7-1, CDR-RT9-COVER-1 and monitors M2/M10
- [ak-1123 Stage-3 plan](../research/deep-dives/intake-ak-1123/stage3-plan.md) — SPEC-DTREE-DICE, SPEC-COUPLE-MTP-1, SPEC-COPY-COV-1, OD-5
- [digest 11-25 ids 2956-2981](../research/deep-dives/intake-digests/2026-11-25-ids-2956-2981.md) — per-entry verdicts and dive corrections
- [digest 11-24 ids 2867-2904](../research/deep-dives/intake-digests/2026-11-24-ids-2867-2904.md) — grammar-draft and MoE self-draft corrections

### Compiled Update — 2026-11-25 (operator wiki sweep 2, kspec plan and DF2 progress slice)

- **Stage-3 plan for intake-kspec-1125 (approved 2026-11-25).** Four packets: census correctness (AK-MMQ-SK2-CENSUS, VKRC-BYTES-PLAUSIBLE), the keep gate's mechanism witness, DTREE-HEADROOM-REPLAY, and date pinning in evals. Only DTREE-HEADROOM-REPLAY uses compute (one CPU quarter, no GPU, no server) and it decides whether there is enough tree headroom on 27B DFlash2 to keep investing in draft trees and whether a Pando-style shape is worth a GPU row ([stage-3 plan](../research/deep-dives/intake-kspec-1125/stage3-plan.md)).
- **Tree and parallel-drafter papers do not transfer wholesale.** Pando is ALREADY-PRESENT on MI210 via our DTREE path (C21 row 1.030x at T1.0), does not transfer to the MoE CPU lineup, and its noise coupling is lossless only with a target-sample walk (DICE V3 NULL) (intake-2963#record). UBTree reports a 27B datapoint of 4.78x versus DFlash 2 4.24x at TP4 batch 1, with load-adaptive trees winning at concurrency (intake-2974#record). The speed-of-light bound holds for stochastic targets only and has no concurrency analysis (intake-2973#record); TreeSpark calibrates tree stopping, not draft temperature (intake-2975#record); ForeSpark's gain is a high-load drafting-cost effect (intake-2976#record); draft calibration is lossless and already closed by our SPEC-DRAFT-SHARPEN replay (intake-2964#record).
- **Our own sampled-tree results.** At official T1.0 the C21 tree is a KEEP (T10 efficiency 1.0303 [1.0223, 1.0433], T16 1.0352 [1.0189, 1.0614], A/A band 0.0282); V2 tree GDN sampled gains +6.1% to +8.8% at T1.0 with T0.3 NULL; an earlier sampled GPU row lost in all eight cells ([progress df2 11-24](../progress/2026-11/2026-11-24-handoff-df2.md), [11-23](../progress/2026-11/2026-11-23-handoff-df2.md), [AK progress 11-24](../progress/2026-11/2026-11-24-autokernel.md)). Tree verify cost steps up at 12 rows on MI210; GDN leads MUL_MAT by 0.25-0.31 ms/row for 8 to 12 and 8 to 16 ([progress df2 11-23](../progress/2026-11/2026-11-23-handoff-df2.md)).
- **Served-sampler and drafter levers that lost.** Point-mass acceptance 0.971x (CI 0.941-0.988) and backend sampling 0.862x (CI 0.829-0.884) both FUTILITY_BELOW_BASELINE at the served sampler; p-min 0.5 KEEP measure-only on A3B CPU but DROP on GPU (-13.2% at T0.3, -8.7% at T1.0); SPEC-DISTS-TRUNC served A/B NULL in all four cells; DSpine versus DF2 at served T DROP (n7 0.926/0.762). Drafter precision: BF16 is 0.734x of Q8_0 (slower), Q2K drops acceptance, and a BF16 MMVF8 env arm is 1.125x versus BF16 but 0.824x versus the Q8 reference ([progress df2 11-24](../progress/2026-11/2026-11-24-handoff-df2.md), [11-23](../progress/2026-11/2026-11-23-handoff-df2.md)).
- **Correctness and identity.** The cross-slot defect at ON4 slot reuse (P0 diverged at token 98, margin 0.299 vs 2B 0.122) was filed against CH-37 and opened DF2-SNAPSHOT-SLOT-1; the later np4 slot-reuse confirmation retired the single event under the registered rule (0/30 beyond band). Q38FN CPU batch variance (max |dlogit| 2.147 from batch 2) is bisected to `GGML_ROWEXACT_N=32`, which makes spec greedy-lossless at about -6 to -14% spec speed; the operator ruled faster, not lossless. Identity-noise tolerances are TAU_UNSTABLE on both CPU (9/13 classes) and GPU (20/34), so they are not validated for gating ([progress df2 11-25](../progress/2026-11/2026-11-25-handoff-df2.md), [AK progress 11-25](../progress/2026-11/2026-11-25-autokernel.md), [progress df2 11-23](../progress/2026-11/2026-11-23-handoff-df2.md)).
- **Devhandoff drafter nondeterminism.** DEV-INJECT/DEV-SELECT identity failures trace to drafter nondeterminism across a second in-process context, not inject; under the operator's drafter policy the r6 gate uses output identity and ended FUTILITY_HARNESS_WITNESS (inconclusive) ([AK progress 11-25](../progress/2026-11/2026-11-25-autokernel.md)).

#### Source References (2026-11-25, operator wiki sweep 2, kspec plan and DF2 progress slice)
- [kspec stage-3 plan](../research/deep-dives/intake-kspec-1125/stage3-plan.md), [digest 2956-2981](../research/deep-dives/intake-digests/2026-11-25-ids-2956-2981.md)
- [progress df2 11-23](../progress/2026-11/2026-11-23-handoff-df2.md), [11-24](../progress/2026-11/2026-11-24-handoff-df2.md), [11-25](../progress/2026-11/2026-11-25-handoff-df2.md), [AK progress 11-24](../progress/2026-11/2026-11-24-autokernel.md), [11-25](../progress/2026-11/2026-11-25-autokernel.md)

### Compiled Update — 2026-12-03 (S2 `antigravity-cpu-bw`, pure-CPU MTP recalibration & `CAFE-4` CPU rollback diagnostic)

- **DDR5-5600 pure-CPU spec-decode recalibration closed (`POST1129-CPU-SPECDEC-RECAL`, `SPEC-PARD-ALPHA-CPU-CHECK-1`).** On frozen `C27-r7-cpu-final` (`0xd8e3ccea4`), 96T `Q38FN` served `MTP D4` reached `62.06 / 58.79 / 65.96 t/s` (`d1k / d32k / d64k`) and `MTP D5` reached `70.81 / 60.36 / 66.15 t/s`, with Wave 25+26 `GGML_IQK_Q6K_R1_MTP=1` adding `+2.62%` at 48T `d32k` (`49.66 -> 50.96 t/s`, bit-exact) and Wave 28B+28C cutting `d64k` served TTFT by `-84s` (`+51.2%` prompt speed) ([S2 progress 2026-12-03](../progress/2026-12/2026-12-03-antigravity-cpu-bw.md), [speculative-decoding handoff](../handoffs/active/speculative-decoding.md)).
- **`CAFE-4` pure-CPU rollback diagnostic logged (box remains OPEN for MI210 HIP arm).** Running `-ngl 0 --verify-batch {2,4,8}` measured exact rollback (`off_observe = 0.0`, `off_error == floor = 0.9079`, `fault_error = 18.57–22.29`, `20.6–24.7x` floor), proving the observed `rc=2 UNKNOWN` is caused by R8's hardcoded HIP tolerance (`0.743863867 < CPU floor 0.907920361`) rather than rollback failure ([S2 progress 2026-12-03](../progress/2026-12/2026-12-03-antigravity-cpu-bw.md), [speculative-decoding handoff](../handoffs/active/speculative-decoding.md)).

#### Source References (2026-12-03, S2 `antigravity-cpu-bw` spec-decode slice)
- [S2 progress 2026-12-03](../progress/2026-12/2026-12-03-antigravity-cpu-bw.md), [speculative-decoding handoff](../handoffs/active/speculative-decoding.md)

### Compiled Update — 2026-12-06 (intake Dec 5 + Dec 6 dives): Qwen4 MTP fixes, draft-vocabulary trims, shared-KV and parallel drafters, SD switching
**Confidence: inferred.** PR bodies for llama.cpp #33778, #29143 and vLLM #59774 were not readable; only commits and files were. Acceptance and speed figures are author-reported unless stated.
- **MTP hidden-norm fix (llama.cpp #33778, `intake-3592`): draft-only, code-read.** The norm moves in front of the reshape: one RMS over the whole `hc*n_embd` vector instead of per-stream RMS over `n_embd`; `nextn.hnorm` loads as flat `{hc_dim}`, GGUF unchanged; only `graph_mtp` and the tensor load change, so the target output is unchanged. The code puts the new norm on every draft step including depth 1, while the commit claims a gain only on self-fed steps. The operator-relayed figures (66.8 to 73.2% code edit, 46.0 to 47.5% chat) are not in the commit text. The fork likely lacks it (merged 2026-12-05 after the Dec 4 sync; host check `git merge-base --is-ancestor 0a069810 HEAD`), Q38FN shares `graph_mtp` but its trained convention is unknown, so A/B it: 40 paired prompts, greedy, about 10k drafted tokens per arm (SE ~0.5 pp). ([d10-llamacpp-mtp-prs](../research/deep-dives/intake-20261206-dec6/d10-llamacpp-mtp-prs.md))
- **MTP eh_proj fix (llama.cpp #33702, `intake-3520`): prefill-only, backend-agnostic.** One 2D matmul replaces `n_tokens` small ones; the change is `src/models/qwen4exp.cpp` (+4/-1), not ggml-cuda, so the operator's "shared ggml-cuda code" framing is overturned and it applies to HIP and CPU. Author-measured on GB10 (Q4_K_M trunk, best of 3): MTP prefill overhead +9.2% to +6.9% at 2048 tokens and +9.5% to +7.3% at 8192 (Q8_0 head); decode and acceptance unchanged. Absent from v11 `32a68f07a`, v12-unified `96dc34adc` and S1 `23309c0d1` (code-read). The `b13004` tag was not found. ([w1a-vllm-qwen4-pdl-mtp](../research/deep-dives/intake-20261205-dec5/w1a-vllm-qwen4-pdl-mtp.md))
- **Draft-vocabulary trims: upstream d2t does not reach Qwen4.** `intake-3593` (#29143): qwen35/qwen35moe only, a physically trimmed head plus an I64 `d2t` scatter into a -inf full-vocabulary tensor; no performance numbers, no Qwen MTP producer. The fork's runtime `LLAMA_MTP_DRAFT_VOCAB` already measured on Q38FN CPU 48T: d1k +14.91% (acceptance 0.7949 vs 0.7876), d32k -4.44% with -4.18 pp, so it stays a `<4k` opt-in. tqLLM (`intake-3583`) gathers 40,960 of 248,320 head rows at load; Basalt (`intake-3584`) adds up to 1,024 context rows, which targets exactly that d32k failure; a context-rows re-test is proposed. tqLLM's card numbers are not in its repository (relayed from an image); its V100 and M5 Pro lines were mis-relayed. ([d10-llamacpp-mtp-prs](../research/deep-dives/intake-20261206-dec6/d10-llamacpp-mtp-prs.md), [d07-tqllm-basalt-engines](../research/deep-dives/intake-20261206-dec6/d07-tqllm-basalt-engines.md))
- **Shared-KV and parallel drafters are high-concurrency results.** DStreamer `intake-3603` (Apple; drafter attends to the target's KV, no draft KV): 3.8x over AR is GSM8K on Qwen3-4B, one H100, concurrency 64-1024; HumanEval/MBPP about 2.4-2.5x; nothing below concurrency 64 and the authors say it is not batch-1 optimised. Only a Qwen3-4B adapter ships. The lane's DFlash2 drafter keeps a 2,048-token window, so the cost it removes looks small here (ASYMSPEC 0.9985x, -4.2 pp acceptance). Spancast `intake-3604` (98.6M parameters, zero-shot, tree of 127 nodes): tau 6.43 on 13 Qwen3-8B columns versus DFlash 6.05 (computed from Table 1), gains concentrated in copy-heavy edit prompts, tau 1.15-1.48 beyond its 2,048-token training window, batch 1 greedy only; the lane's copy-path probe was a futility loss (-3.61% for DFlash2). No port. ([d14-dstreamer-spancast-drafters](../research/deep-dives/intake-20261206-dec6/d14-dstreamer-spancast-drafters.md))
- **SD on/off switching (JS^2): released code has no B* profiler.** `intake-3602`, `intake-3613`: 2.10x JCT is the largest of 1.18-2.10x cells and compares against the best of several baselines; the repo uses a manual `--sd-switch-threshold` (default 64) with hysteresis 0.75, load = running + about-to-resume polled every 5 s, EAGLE3 only. Per-mode CUDA graphs are keyed by padded batch size and mode, not by active-slot-count changes, so the lane's slot-count-keyed graph-reuse break is not addressed. A B* curve at np 1/2/4/6/8 with speculation on and off is proposed (some cells need a host run). ([d13-kv2-js2](../research/deep-dives/intake-20261206-dec6/d13-kv2-js2.md), [w2d-kv2-code-gatesight-js2-code](../research/deep-dives/intake-20261206-dec6/w2d-kv2-code-gatesight-js2-code.md))
- **Engine claims (author-measured, closed or narrow shapes).** Perence `intake-3581` (closed source, RTX 5090, T=0.2 is the output temperature, not a drafter setting): 1,082.9 effective tok/s, B=8 verify 4.96 ms, lone-straggler promotion 63.3 to 106.1 per-user; acceptance rate not stated; the author's own follow-up (`intake-3582`, stage1-unverified, supplies no numbers) says the post overstated it. Basalt single-stream 1,080 tok/s is the structured-output fixture with DFlash2 (conversation 445, prose 369, drafter off 313). Single-run engine numbers are not comparable across drafters, samplers or GPUs. ([d06-perence-engine](../research/deep-dives/intake-20261206-dec6/d06-perence-engine.md), [d07-tqllm-basalt-engines](../research/deep-dives/intake-20261206-dec6/d07-tqllm-basalt-engines.md))

#### Source References (2026-12-06, intake Dec 5 + Dec 6 dive compile)
- [d10-llamacpp-mtp-prs](../research/deep-dives/intake-20261206-dec6/d10-llamacpp-mtp-prs.md) — dive write-up cited above
- [w1a-vllm-qwen4-pdl-mtp](../research/deep-dives/intake-20261205-dec5/w1a-vllm-qwen4-pdl-mtp.md) — dive write-up cited above
- [d07-tqllm-basalt-engines](../research/deep-dives/intake-20261206-dec6/d07-tqllm-basalt-engines.md) — dive write-up cited above
- [d14-dstreamer-spancast-drafters](../research/deep-dives/intake-20261206-dec6/d14-dstreamer-spancast-drafters.md) — dive write-up cited above
- [d13-kv2-js2](../research/deep-dives/intake-20261206-dec6/d13-kv2-js2.md) — dive write-up cited above
- [w2d-kv2-code-gatesight-js2-code](../research/deep-dives/intake-20261206-dec6/w2d-kv2-code-gatesight-js2-code.md) — dive write-up cited above
- [d06-perence-engine](../research/deep-dives/intake-20261206-dec6/d06-perence-engine.md) — dive write-up cited above

### Compiled Update (2026-12-29)

**Confidence: verified** — measured S4 Colab closure with committed receipt.

- **`COLAB-TORCHSPEC-V2-DF2-REPLAY-PILOT-1` — `GO`** (`intake-5010`, `intake-5043`, `EIR@c56fcd18b`, `192.8s` / `<=0.6 CU` on `A100`, `/mnt/raid0/llm/artifacts/torchspec_v2_df2_replay/`): capture-once `crc32c` hidden-state replay gives `3.21x` epoch-2 speedup (`2.34x` online/replay); 20-step interrupt-at-10 disk resume bit-exact (`0.0` weight and loss diff); `4/4` template/mask parity with `0` mismatches; epoch-specific `strided` anchor resampling (`MAL 1.1946`, `CE 6.953`) > `fixed_epoch0` (`1.1903`) > `dense` (`1.1487`).

#### Source References (2026-12-29, S4 Colab closures)
- [S4 Colab progress 2026-12-29](../progress/2026-12/2026-12-29-s4-colab.md)

### Compiled Update — 2026-12-29 (S2 `antigravity-cpu-v12`, Cool-48T `TALA`/`Polyphase-770M` & `#35105` CPU-MMID verdicts)
- **Real `ddshif/TALA@90ea89be` (Apache-2.0) & `Polyphase-770M@7ab79eb1` (MIT) (`SPEC-DSPINE2-SPECDIAG-AND-2DSD-ORACLE-1`, `EIR@2b6e64b24`, Cool-48T `k10temp_max=57.1°C`):** Upstream `TALA` cleared `37/37` pytest + `8/8` greedy parity (`max_abs_diff = 1.1e-6 <= 1e-3`), unlocking the `M4` CPU parity gate; `Polyphase-770M` failed the `<=1.15×` Zen 5 latency gate (`K=2: 1.196×`, `K=4: 1.787×` -> **decisive `NO-GO`**). `SqueezeAILab/2DSD@7861ef41` was confirmed CUDA/vLLM-only (complemented by clean-room `CascadeVerify <= 1e-12`). ([speculative-decoding](../handoffs/active/speculative-decoding.md), [2026-12-29-s2-cpu-v12](../progress/2026-12/2026-12-29-s2-cpu-v12.md))
- **`#35105` inactive-MoE skip (`CPU-MMID-INACTIVE-SKIP-AND-AIMD-PREFETCH-1` Part A, `EIR@4d878d7fd`, Cool-48T 12-run `ABBAABBAABBA` on `Qwen3.6-35B-A3B-MTP-Q8_0`):** `12/12` byte-identical bodies (`1,038` chars), unmasked MoE decode `+0.19%` (`42.95 -> 43.03 t/s`) and prefill `-2.10%` (`193.30 -> 189.23 t/s`); combined with Zen 5 IQK masked `Q4_0` regression (`0.89×`), `#35105` is **`NO-GO` for pure-CPU `v14.2.2`** (Part B MI210 AIMD handed to S1). ([cpu-decode-roofline-program](../handoffs/active/cpu-decode-roofline-program.md), [2026-12-29-s2-cpu-v12](../progress/2026-12/2026-12-29-s2-cpu-v12.md))

#### Source References (2026-12-29, S2 `antigravity-cpu-v12` spec-decode & CPU roofline slice)
- [2026-12-29-s2-cpu-v12](../progress/2026-12/2026-12-29-s2-cpu-v12.md) — Cool-48T receipts (`EIR@2b6e64b24`, `EIR@4d878d7fd`)
- [speculative-decoding](../handoffs/active/speculative-decoding.md) — `SPEC-DSPINE2-SPECDIAG-AND-2DSD-ORACLE-1` Cool-48T findings
- [cpu-decode-roofline-program](../handoffs/active/cpu-decode-roofline-program.md) — `CPU-MMID-INACTIVE-SKIP-AND-AIMD-PREFETCH-1` Part A `NO-GO`

### Compiled Update (2026-12-29, intake-20261229-dec29)

- **DSpine2 and H-Spec (P9/M1).** On Cool-48T Zen 5, use SpecDiag L3's most recent prefix match (4-gram or longer, falling back to 3-gram) and seven-rule first-rejection classifier on existing Qwen4-35B-A3B MTP-1207 and DFlash2 logs. Then use paired MI210 runs on 8K–64K repo/RAG prompts to measure acceptance by retrieval distance and drafter HBM use. The DSpine2-lite trigger is a ≥25% acceptance drop beyond 2K retrieval distance. For H-Spec-lite, audit Qwen3.8-27B Q8_0 and its DFlash2-Q8_0 drafter at 1, 4 and 8 slots, recording KV bytes/token and the drafter's share of per-step KV writes. The trigger is a drafter-to-target KV ratio ≥1.10×. Both pilots are held at 0.00 CU in M1 pending their respective measurements (intake-5014, intake-5046).
- **2DSD (P9/M4).** Run the CPU CascadeVerify losslessness oracle with the actual proposal distributions for main, frozen and fork candidates. Measure early-loop argmax agreement against final-loop readout on Looped-Qwen3.8 v3.1 at depths 3 and 4. The thresholds are ≥90% at loop 1 or ≥96% at loop 2. M4 holds MI210 Ouro/Dory execution pending the CPU oracle and agreement gate (intake-4988, intake-4989, intake-5038).
- **TALA and Polyphase (P9/M4).** TALA shares a token-derived base latent across layer executions and retains smaller execution-specific stage latents. Screen absorbed inference against `generate_reference` with 8/8 greedy parity and absolute difference ≤1e-3. On Zen 5, compare Polyphase-770M K-state decode against K=1 with a ≤1.15× latency ratio. M4 holds TALA 450M bandwidth and Polyphase 140M follow-ups pending the CPU screens (intake-4985, intake-4986, intake-4987, intake-5037, intake-4990, intake-5039).
- **TorchSpec v2 (P15).** Capture target hidden states once for the paused DS41F-1214/Qwen4 DFlash2 drafter work. Replay the immutable capture with epoch-specific anchor schedules, checking adjacent supervision and wrapped-rank ordering against `anchors.py`. The ≤38 CU pilot checks bit-exact Drive interrupt/resume, measures epoch-2 savings and compares held-out mean acceptance length for dense and strided schedules (intake-5010, intake-5043).

#### Source References (2026-12-29, intake-20261229-dec29)

- [stage3-plan](../research/deep-dives/intake-20261229-dec29/stage3-plan.md)
- [k0_dspine2_s3](../research/deep-dives/intake-20261229-dec29/k0_dspine2_s3.md)
- [k0_tala_2dsd](../research/deep-dives/intake-20261229-dec29/k0_tala_2dsd.md)
- [k0_mirage_torchspec](../research/deep-dives/intake-20261229-dec29/k0_mirage_torchspec.md)

### 2026-12-29 — Qwen4 Retrieval Cliff & H-Spec Audit (`EIR@909a9ce12`)
- **`SPEC-QWEN4-RETRIEVAL-CLIFF-AND-HSPEC-AUDIT-1`:** `DSpine2-Lite TRIGGER`: DFlash2 cliff `36.26%` vs MTP `-2.74%` (paired `+39.00 pp`); at `64K`, the `32K-64K` lag bucket accepts `0.0%`.
- **`HSpec-Lite NO_TRIGGER`:** `0.362x` resident-KV storage; F16 drafter `k_set_rows` is `61.09%` of decode writes (`rocprofv3`), logged as an observation only.
- Follow-up: `SPEC-DSPINE2-LITE-TRIGGER-1`.
- Source: [progress/2026-12/2026-12-29-s1-mi210.md](../progress/2026-12/2026-12-29-s1-mi210.md)

### Compiled Update (2027-01-01, Dec 30-Jan 1 intakes: intake-5074..5285)

- **DFlash draft arena.** Upstream llama.cpp #33537 reports an 86% draft-buffer reduction from slicing output rows. The local DFlash2 backport preserved encoder reserve and passed exact greedy parity, with the S1 arena assay reporting 1972.05 to 96.00 MiB. The buffer and arena work entered staged v14.2.4 (intake-5149).
- **DFly2 rotation parity.** Upstream #35929 adds native HY4 Flash DFly2 drafting and #36345 extends it to quantized KV and an mmproj. The local audit targets drafter/target Hadamard and RoPE parity for Q8_0 and Q4_0 caches. S3 recorded rotation HOLD (intake-5239, intake-5254).
- **JSON and suffix drafting.** Upstream #36404 adds a JSON-escaped ngram-mod shadow index for #33299, #33856 adds mixed hashing and per-slot tags, and #33352 adds adaptive positional suffix drafting. EPYC S3 recorded a synthetic replay GO with 12 tests passing (intake-5240, intake-5256, intake-5257, intake-5277).
- **Verification reuse and interactivity.** Tundra v0.3.1 describes grouped four-way codebook lookup for verification. The Dec 30 review revisited Datadog's BitsEvolve high-interactivity serving results on B200 alongside nanoattention's ragged speculation. EPYC's local FROST port and verify measurements supply separate gfx90a evidence (intake-5209, intake-5085).

#### Source References (2027-01-01, Dec 30-Jan 1 intakes)

- [Dec 30 Stage 3 plan](../research/deep-dives/intake-20261230-dec30/stage3-plan.md)
- [Dec 31 Stage 3 plan](../research/deep-dives/intake-20261231-dec31/stage3-plan.md)
- [Jan 1 Stage 3 plan](../research/deep-dives/intake-20270101-jan01/stage3-plan.md)
- [Jan 1 Stage 4 intake landing](../progress/2027-01/2027-01-01-research-intake.md)
- [Dec 30 intake digest](../research/deep-dives/intake-digests/2026-12-30-ids-5074-5147.md)
- [Dec 31 intake digest](../research/deep-dives/intake-digests/2026-12-31-ids-5148-5201.md)
- [Jan 1 intake digest](../research/deep-dives/intake-digests/2027-01-01-ids-5202-5285.md)
- [Jan 1 S1 MI210 assays and staged v14.2.4 fold](../progress/2027-01/2027-01-01-s1.md)
- [Jan 1 S3 CPU screen results](../progress/2027-01/2027-01-01-antigravity-s3-orch.md)
- [BitsEvolve source review revisited on Dec 30](../research/deep-dives/intake-20261225-dec25/w0c.md)
