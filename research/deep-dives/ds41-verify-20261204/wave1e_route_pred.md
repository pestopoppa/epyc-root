# Wave 1E — Auxiliary routing, hidden-state prefetch and activation utility

Lane head: `199269dcb51bd329dadf61e0f599a97fc718e49b`.
Scope: Stage-2 full-text review of intake-3402/3403/3404 and the supplied operator draft §7.1–7.3. All three text snapshots were read through tables, equations, captions, references and appendices (including MoE-SpAc’s checklist). Evidence comes only from the supplied local snapshots, fetch manifest, dedup map and draft. No web retrieval, external referenced-source read, source-code inspection, benchmark, repository edit, commit or push was performed. Scores below use an explicit 1–5 credibility rubric; they are judgments about the supplied evidence, not acceptance probabilities. Claim indices in JSON are zero-based.

## Findings and exact-routing decision

**Prefetch-Steered Routing’s core routing rule violates the DS41-VERIFY exact-target constraint. SpecExperts’ published fast path also violates it. MoE-SpAc’s scheduler can preserve selected experts, but requires numerical and runtime validation.** All three provide useful scheduling or prediction patterns; none proves a DS41 speedup on EPYC or MI210.

| Paper | Published mechanism | DS41 §7 admissible portion | Evidence boundary |
|---|---|---|---|
| SpecExperts v1 | Quasi-hidden state or trained estimator; executes predicted experts and predicted weights without true-route repair | Causal R4 hint, default-vector feature, layer-selective head; exact actual router and miss repair/CPU fallback | 5–14% TPOT improvement uses approximate execution; some throughput models use random weights |
| Prefetch-Steered v1 | Bonus on logically resident experts before top-k; bounded next-layer insertions | Zero-bonus exact-routing controls, causal hints, eviction statistics and bounded demand-priority physical scheduling | 2.2–2.3× headline is a modified model, even though its policy is deterministic |
| MoE-SpAc v2 | Historical verification-count inertial utility; CPU/GPU partition and asynchronous placement | Training-free R0 comparator, byte/time utility, exact CPU misses, unified scheduling score | Main 41.9% gain is a cross-engine result; layer numerical tests do not prove full-model distribution identity |

PSR selects `TopK(z + λ Δ̄ 1[resident])`; the target selects `TopK(z)`. With K=1, z=(1.00,0.99), resident expert 2 and a 0.02 bonus, PSR executes expert 2 instead of expert 1. Preserving unmodified softmax values for the changed selected set cannot repair this. Logical cache determinism removes scheduler-timing dependence from a *different routed model*. It is not exactness with respect to the original target. The paper explicitly distinguishes these concepts and provides exact-routing baselines.

The portable adaptation sets λ=0, retains actual selected expert IDs and true mixing weights, and uses predictions only to schedule or prefetch. Any missing expert must still execute, using a completed exact copy or the CPU cold path. A scheduling plan may be deterministic, but it never becomes a mask on target eligibility. Cache/transfer timing may change latency, not which experts contribute. PSR’s §7 block restriction, confidence-weighted eligible sets and top-1 rescue remain inadmissible: its replay finds 36% of committed token-layers change expert sets when rejected suffix tokens change.

## Hardware lens — both required targets

The hardware properties in this section are operator-provided assumptions, not measurements performed in this review.

| Dimension | 96T EPYC 9655, DDR5-5600 | MI210, 64GB HBM2e, ~24GB/s PCIe Gen4 |
|---|---|---|
| Primary objective | Predict marginal DDR5 expert-union bytes and CPU verification cost; model already fits RAM | Balance HBM-resident exact work, CPU cold computation, activation copies and optional weight prefetch |
| First predictor | R0 historical statistics, then R1 cost and R2 counts; head reads compete with target bandwidth | Same ladder; keep available feature reduction on device and avoid full hidden-state round trips |
| Useful lookahead | Causal proposal/DSpark features before verification; current target state only after that layer exists | Current target state can support R4 next-layer hint; it cannot retrospectively select initial verification depth |
| Cost model | Real occupancy, quantized CPU kernels, NUMA placement, available channels, barriers and concurrency | `max(CPU, GPU + copies/events)` where overlap is validated, plus fan-in and host overhead; actual m_l,e at d=1..4 |
| Major failure mode | Predictor/default-vector traffic costs more than saved expert streaming; no PCIe overlap benefit in CPU-only mode | False-positive copies saturate link, evict useful data or delay demand; tiny row groups underutilize GPU |
| Control | Corrected average-cost SpecFit and no-spec d=0 under same-era memory posture | Equal-HBM static hot experts + exact CPU cold path, whole-layer placement and no-prefetch controls |

At 24×10^9 bytes/s, 1 MB has a 41.7 μs ideal PCIe floor, 10 MB 0.417 ms and 100 MB 4.17 ms; these are arithmetic lower bounds using decimal units, not observed transfer rates. Pinned-buffer staging, transactions, direction changes, queueing and synchronization add cost. The 4090 paper’s measured 22.9GB/s is comparable in scale but does not establish MI210 behavior. Neither 32GB/s nominal PCIe nor GH200 NVLink-C2C should substitute for measured MI210 payload/critical-path time.

CPU-only cost curves must never inherit the hybrid curve. EPYC has no Intel AMX, so MoE-SpAc’s AMX fallback ratio cannot be used. Maintain the supplied DDR5-5600/DF-interleave era and placement assumptions; any later CPU benchmark needs the prescribed preflight. No bandwidth measurement was run here. In hybrid, 64GB includes existing GPU target layers, dense/attention, DSpark, KV/indexer, scratch, allocation fragmentation and fleet headroom. It is not 64GB of freely available expert cache. Preserve static hot placement as the first hybrid control: the draft records a losing DS41 dynamic 36GiB configuration (9.32 vs 12.78 tok/s), which must be beaten rather than ignored.

## What the quantitative evidence actually supports

- SpecExperts: batch1 bf16 decoding, prompts 1k/4k/16k/64k and 32 generated tokens, three generations and three trials. Lower TPOT is better. Qwen3 9–14% TPOT reduction implies approximately 1.10–1.16× rate under those conditions, not 9–14% exact-routing speedup on DS41. Exact miss repair can erase the gain. Its default vectors are offline-calibrated, despite the parameter-free predictor description.
- PSR OLMoE: 50% residency exact LRU 24.7ms → best exact cache/prefetch 20.5ms is 17.0% lower latency / 1.205× rate. At 25%, 42.5 → 37.8ms is 11.1% / 1.124×. Exact logical n=8 prefetch is a separate 20.9/39.0ms control. The approximate headline uses 10.7/19.2ms. Protocol is batch1 RTX4090, ~9.8k teacher-forced tokens, three timing rounds; actual free generation changes relative performance.
- PSR Moonlight exact control: 43.6 → 34.6ms; Qwen3.6 FP8 exact control: 30.0 → 27.8ms. These show a portable mechanism worth testing, not an architecture-independent uplift. Qwen’s uncompiled host selection consumed 4.6ms/token before compilation, illustrating why host overhead must be included.
- MoE-SpAc: average TPS 25.06 vs 17.66 is +41.9%; average reported latency 16.31 vs 21.62 is separately −24.6%. Main target/draft Qwen3-30B-A3B/Qwen3-4B-FP8, batch1, γ=8, maximum 512 generated tokens, seven benchmarks. The checklist asserts five repetitions; principal tables do not give full per-cell uncertainty. Different engines, configs and weakly pinned baselines prevent attributing the entire ratio solely to utility scheduling.

## Mapped screening cards for DS41-VERIFY §7

These are proposals for later action distillation, not executed or approved runtime changes. No handoff or repository file was changed.

**Screen A — causal utility and cost first (§7.1, §7.2 R0/R1/R2).** Freeze trace/model/quant/drafter hashes, device-map epoch and feature timestamps. Include actual routes for every proposed position, including rejected suffixes; distinguish verification work from committed-prefix demand. Compare corrected average-cost SpecFit, context-conditioned R0, EWMA/last-window, original MoE-SpAc K=4 utility, corrected zero-boundary utility, and R1/R2. Include a same-budget AR sliding-window history control; count aggregation alone is not proof of superior future information. Split by prompt/session/domain and chronological holdout, never adjacent-row random splits. Score byte-weighted per-prefix union error, cost MAE/p95, depth regret, conservative expected committed tokens per full cycle and SLO/fairness impact. Oracle routes are an upper bound only; they cannot be supplied as live features. Stop when a cheaper baseline captures the headroom or conservative total overhead exceeds savings.

**Screen B — conditional hidden-state hints (§7.2 R4, then only justified R3).** Compare residual-only next-router input, calibrated default-vector quasi-state and tiny layer-selective estimator. Actual current-layer target state becomes available during verification, so R4 can schedule later work but cannot choose the already-started initial prefix. For early prefix choice, a separate predictor from already available frozen DSpark latents/tokens is an unproven transfer hypothesis. Train with exact target labels and position alignment; use cost/byte-weighted loss alongside recall. Report false positives, false negatives, prediction lateness, top-k Jaccard, byte union calibration and wall profit. Always execute exact target IDs/weights. Price feature extraction, default-vector lookup, head projection, host transfer and device synchronization. No router-free execution.

**Screen C — bounded exact hybrid scheduling (§7.3, optional §6.2–6.3 consumer).** Use Screen A/B predictions with real expert sizes and equal-HBM allocation. Compare static hot+CPU cold, no-prefetch exact, and bounded physical queues with demand priority, per-slot generation tags and copy/compute lifetime events. Enumerate all K=4 feasible thresholds; optimize actual predicted makespan rather than absolute CPU/GPU imbalance. Model serialized PCIe copies and all layer budgets globally: summing drafting windows independently across layers can overbook one shared link. Empty feasibility disables prefetch; exact CPU fallback remains. Count unused/late/displaced bytes, CPU tail, HBM peak and initialization/churn amortization. Check route-pinned and free-route numerical behavior, complete output/state/acceptance/rollback/sampler contract, supported samplers, and d=0 progress. Schedule perturbations must not change the required route/weight semantics.

Common empirical gates: frozen input manifest and current baseline, complete raw per-item outputs and failure/invalid/abstention denominators, chronological/later heldout window, full controller wall overhead, resource-equivalent paired serving trial after shadow validation, and predeclared stop/promotion rule. Use the draft’s suggested ≥5% wall-throughput target over corrected/context-conditioned SpecFit only when supported by measured noise and existing protocol, or justify a clear latency gain without capacity regression. Reject unprofitable candidates while retaining the exact no-spec/static fallback. No production modification or promotion is implied.

## Important corrections and implementation edge cases

MoE-SpAc’s imbalance objective differs from makespan: (CPU,GPU)=(1,5),(6,3)ms has increasing CPU/decreasing GPU, yet minimizing gaps chooses 6ms over 5ms. Monotonicity supports a crossing search for imbalance, not automatic equivalence to total latency; with K=4 exhaustive scoring is cheap. Its appendix already limits constant-time candidates to an affine model and contiguous feasible interval.

The utility pseudocode’s floored boundary EMA can reach zero. With boundary zero and Δ=0, the upward `>=` branch fires first, increasing utility without rising demand. This is a source-derived edge case, not an inspected code bug. Test explicit initial previous-count state, constant-count sequences, d=0 and γ=0/1; compare strict signed transitions or positive boundary clamping. Variable draft depth also changes raw count range, so window length/acceptance and concurrency must be features or normalizers before transferring utility across depths.

The binomial/SNR argument requires stronger independence conditions than weak correlation; correlated routes add covariance to count variance. More entropy in observed counts does not itself mean more mutual information about the next window. Bounded continuous score drift cannot preserve top-k membership near ties without a margin. Exact safety-margin equality on the cold side can cross a `>=` threshold; strict inequality is the safe sufficient condition. Dropping positive draft overhead from a break-even inequality cannot create a sufficient speedup condition.

SpecExperts’ GSM8K table implies Hybrid-PF recovers ~98.9% of the Router-PF gap, or +37.0 percentage points; its “37% of gap” prose is inconsistent with those values. More fundamentally its Qwen average accuracy declines from .817 to .641 under Router-PF, so “generally maintains task accuracy” must not become an exactness guarantee.

Metadata is recorded as supplied. MoE-SpAc manifest pub_date is 2026/02/12, inconsistent with the March arXiv identifier; local v2 header is 23 Oct 2026. Preserve the manifest date while flagging it as unresolved rather than inventing a first-submission date. Source revision remains v2. Baseline citation mismatches (llama.cpp→Ollama; MiniMax M2.5 table→M2.7 reference) reduce reproducibility confidence.

## Per-paper evidence ledger

### intake-3402 — Speculating Experts Accelerates Inference for Mixture-of-Experts

Source: [2603.19289v1](https://arxiv.org/html/2603.19289v1); manifest date `2026/03/09`; authors: Madan, Vivan, Singhania, Prajwal, Bhatele, Abhinav, Goldstein, Tom, Panda, Ashwinee. Novelty: medium; relevance: high; credibility: 3/5; verdict: `adopt_patterns`.

Snapshot: `/mnt/raid0/llm/tmp/dive-ds41-verify-20261204/sources_w1/2603.19289_SpecExperts.txt`; SHA-256 `503b4680823bfe47a7998f52a1323eac116b9147bfd5e66df1ebd13f721e7b6f`; 49,108 characters / 988 lines.

**Five exact Python-verified claim anchors**

Claim 0: Execution substitutes predicted experts AND associated weights, rather than repairing misses to preserve exact routing.

Locator: §4; text line 226; zero-based character offset 13850

> Specifically, we execute predicted experts and their associated routing weights rather than treating them as cache misses.

Claim 1: Qwen3 reported 9–14% TPOT reduction uses the approximate execution path.

Locator: §5.1.3; text line 650; zero-based character offset 33372

> For Qwen3-30B-A3B, prefetching yields a 9–14% reduction in TPOT, with bigger gains at longer sequence lengths.

Claim 2: Router-logit estimators use 4M–45M parameters, requiring actual overhead measurement.

Locator: §6.1; text line 670; zero-based character offset 36966

> We train estimators with the following parameter counts: 4M for GPT-OSS-20B, 45M parameters for GPT-OSS-120B, and 17M parameters for Qwen3-30B-A3B.

Claim 3: Approximately 90% average expert hit rate after 4M tokens on Qwen3 is not exact set equality or measured DS41 profit.

Locator: §6.2; text line 676; zero-based character offset 37366

> After 4M tokens, the estimator for Qwen3-30B-A3B reaches an average hit rate of approximately 90%.

Claim 4: Some performance model configurations use random expert weights and simplified attention.

Locator: §5.1.1 Models; text line 590; zero-based character offset 29603

> For GLM-4.7-Flash and GPT-OSS-120B, we retain the MoE layer configurations, but use random expert weights and a simplified RoPE-based attention mechanism due to limitations in YALIS.

**Corrections**

- Algorithm 1 reuses prefetched indices/mixing weights after layer 0; §4 says true experts are not refetched. This is approximate expert execution, not exact speculative token verification. Router-free inference and route substitution cannot enter DS41-VERIFY §7.
- Table 1: Qwen3 average accuracy 0.817 baseline versus 0.641 Router-PF, 0.750 Est-PF and 0.766 Hybrid-PF. GSM8K 0.950 versus 0.576/0.918/0.946. GPT-OSS-20B mean 0.799 versus 0.779 Router-PF; GPT-OSS-120B 0.849 versus 0.857. Quality preservation is architecture/task-dependent and does not establish probability equivalence.
- §6.3 says Hybrid-PF recovers approximately 37% of the GSM8K accuracy gap. Table 1 implies (0.946-0.576)/(0.950-0.576)=98.93% gap recovery, or +37.0 percentage points absolute accuracy. The prose confuses these quantities.
- Default vectors are collected offline from expert activations: parameter-free is not calibration-free. q_l=LN_(l+1)(d_l+r_l) approximates next-layer router input, omitting uncomputed contributions. Appendix A uses reduced projection, learned layer embedding, residual SiLU MLP, LayerNorm and expert head with KL distillation.
- Long-prefill all-expert reasoning (§5.2) does not apply to short d=1..4 verification unions. Performance random-weight/simplified-attention configurations must be distinguished from actual pretrained-model quality tests; GLM shared expert is omitted. All performance evaluation is bf16, not DS41 MXFP4.

**Hardware and evidence notes**

- Credibility 3/5: substantive mechanisms/tables and open-code pointer, limited by approximate execution, surrogate throughput and untested AMD portability. Novelty relative to draft is default-vector and layer-selective head candidates, not a new controller.
- 96T EPYC 9655 DDR5-5600: RAM-resident target has no CPU–GPU demand-copy bottleneck in CPU-only mode. Start with R0/R1 marginal DDR5 union/cost estimates. A 4M–45M parameter predictor and default-vector reads compete for bandwidth/cache; measure complete CPU cost at d=0..4 and concurrency under same-era DF-interleave/NUMA placement. No Intel AMX assumption. Current target hidden state supports only later R4 prefetch; it cannot select initial depth before it exists.
- MI210 64GB HBM2e, ~24 GB/s PCIe Gen4: portable design candidates are bounded pinned staging, HIP copy/compute overlap, events and double buffers, with exact miss repair or CPU fallback. A 100 MB wrong transfer costs at least 4.17ms of ideal link time (decimal units), 1 MB 41.7us, before queueing. Reserve HBM for target/drafter/KV/indexer/scratch/fragmentation; do not treat 64GB as expert capacity. NVIDIA A6000/A100 and GH200 NVLink-C2C ratios are not MI210 forecasts.
- Ideal overlap saving is bounded by min(copy time, independent compute window); false-positive traffic, late misses, head/normalization and synchronization subtract from it. 84–88% copy share and 8–13% compute share explain a limited overlap ceiling in the author engine, not a DS41 ceiling. Original miss-free approximate path must be replaced with exact handling before measuring benefit.

**Derived actionables**

- `proposed_offline_screen` → **DS41-VERIFY §7.2 R4 / §7.3**: Compare residual-only next-router hints, default-vector quasi-state and tiny layer-selective R4 estimator; execute true top-k and true mixing weights with misses repaired. Isolates useful prediction from forbidden route substitution; evaluate layer-specific byte recall, late misses and rejected suffixes.
- `proposed_offline_screen` → **DS41-VERIFY §7.1–7.2**: Price low-rank shared layer-embedded head against R0/R1/R2 using frozen DSpark features and future target routes only as labels. DSpark-latent early-prefix prediction is a new domain-transfer hypothesis; paper uses current target quasi-state.
- `conditional_shadow_trial` → **DS41-VERIFY §7.3**: Advance exact-hint prefetch only after oracle headroom, heldout net gain and parity; measure feature extraction, head, copies, queue, repair and synchronization. Stop if head cost exceeds saved wall time; compare CPU-only and equal-HBM hybrid independently.

**Surfaced sources (deduplicated, not read)**

- `https://github.com/axonn-ai/yalis/tree/offload_prefetch` — Implementation lead for double buffering and inspecting where predictions replace true indices. Reference-only lead; external contents not read or independently verified in this wave. Bearing: intake-3402.
- `2504.12463` — Dense Backpropagation Improves Training for Sparse Mixture-of-Experts: provenance for default vectors and their calibration. Reference-only lead; external contents not read or independently verified in this wave. Bearing: intake-3402.
- `2509.23638` — PreScope: learned layer predictors and multi-layer prefetch horizon comparator for exact hint-only use. Reference-only lead; external contents not read or independently verified in this wave. Bearing: intake-3402.

### intake-3403 — Prefetch-Steered Routing: Deterministic Cache-Aware Expert Selection for Offloaded Mixture-of-Experts Decoding

Source: [2610.34721v1](https://arxiv.org/html/2610.34721v1); manifest date `2026/10/26`; authors: Huang, Siming. Novelty: high; relevance: high; credibility: 4/5; verdict: `adopt_patterns`.

Snapshot: `/mnt/raid0/llm/tmp/dive-ds41-verify-20261204/sources_w1/2610.34721_PrefetchSteered.txt`; SHA-256 `ed030f85ed01a9c21fa514864cc060609c4d4fcf7c48cf369b7e29c1837a0700`; 119,987 characters / 2,483 lines.

**Five exact Python-verified claim anchors**

Claim 0: Cache bonus is applied before top-k; logical deterministic routing is a modified model, not preserved target routing.

Locator: §2; text line 185; zero-based character offset 13025

> Cache-Prior routing (Skliar et al., 2025) adds a bonus to the logits of resident experts before the top-KK selection:

Claim 1: Logical cache removes timing dependence only; arithmetic and batch differences remain.

Locator: §3; text line 232; zero-based character offset 17491

> Determinism here is relative to fixed numerics: the logical cache removes the dependence on timing, not the dependence on kernels, batch composition or hardware arithmetic, which affect any implementation, including exact routing.

Claim 2: Bounded physical prefetch queue and demand prioritization are separable from the routing bonus.

Locator: §4.2; text line 359; zero-based character offset 23449

> Prefetch copies are queued and issued at layer boundaries with at most two in flight, so that a later demand copy waits behind at most two prefetches.

Claim 3: An eligible exact-routing control reduces OLMoE latency from 24.7 to 20.5 ms, not to approximate PSR 10.7ms.

Locator: §6.2; text line 559; zero-based character offset 35563

> A better eviction priority and throttled cross-layer prefetch bring exact routing to 20.5 ms, but the link stays saturated: about 30 copies per token, of which more than half still stall.

Claim 4: Block-restricted verification lets wrong rejected suffix tokens affect committed-token expert sets.

Locator: §7; text line 1693; zero-based character offset 85486

> In a replay of 3346 recorded verification blocks with AcceptMoE’s selection, 36% of committed token-layers execute a different expert set when the rejected positions carry the drafter’s wrong tokens than when they carry the true continuation.

**Corrections**

- PSR S=TopK(z+lambda*Delta_bar*1[e in R]) differs from target TopK(z). Example K=1, z=(1.00,0.99), resident expert 2 and bonus 0.02 selects expert 2. Unmodified softmax on a changed expert set does not restore the original computation. Deterministic cache evolution is not exact target fidelity.
- Only lambda=0 with unmodified target top-k, true weights and exact misses is admissible here. Borrow scheduler/eviction ideas, not the 2.2–2.3x PSR headline. At 50% residency, exact 24.7→20.5ms is 1.205x throughput/17.0% latency reduction; at 25%, 42.5→37.8ms is 1.124x/11.1%. These controls still require DS41 reproduction.
- Do not merge exact control policies: exact logical n=8 prefetch is 20.9/39.0ms; best physical cache+prefetch is 20.5/37.8ms. Exact Moonlight control is 43.6→34.6ms; Qwen3.6 FP8 30.0→27.8ms. PSR 10.7/19.2ms OLMoE uses biased routes.
- §7 eligible block sets, confidence-weighted eligibility, top-1 rescue and pruning of nonresident members are route substitution. Reported Qwen 2.1–2.9x mixes block drafter with approximate verifier selection on 64 prompts. Exact verification is separate: 23.0/15.8ms, 7.8/12.8 committed tokens per verify on GSM8K/HumanEval. Keep confidence weighting only for cost/prefix choice.
- Quality non-significance is not equivalence. OLMoE operating points were chosen after benchmarks; n=3 timing rounds. Engine/harness paired-difference resolution is ~3.2–4.8 points, exact routing itself differs numerically between implementations. Free-generation HumanEval reverses PSR lead at 50% residency; Qwen copy-cheap case also loses speed advantage. No tuned external-system or EPYC/MI210 comparison.

**Hardware and evidence notes**

- Credibility 4/5: explicit exact controls, paired testing, negative results and numerics/workload caveats; self-reported single-GPU reimplementations and post hoc OLMoE points remain limits. High novelty is exactness audit and physical scheduler controls, not adoption of biased routing.
- 96T EPYC 9655 DDR5-5600: CPU-only exact target lacks PCIe weight-copy stalls. Retain raw-router EWMA/token priors for R0 union/cost estimates and schedule work without changing expert IDs. Measure DDR5 bytes, per-node service and barriers at d=0..4/concurrency; GPU-engine host microsecond costs do not predict EPYC cost. Hardware data are lens assumptions supplied by operator, not new measurements.
- MI210 64GB HBM2e, ~24 GB/s PCIe Gen4: 4090 measured 22.9GB/s is a useful scale, not device equivalence. Portable mechanisms: causal next-router hints, bounded queue, demand priority, stale-queued-copy cancellation and slot generation/completion events. Adapt to HIP and real byte budget; reserve target layers, DSpark, KV/indexer, scratch and fragmentation. Compare static HBM hot experts plus CPU cold execution before enabling dynamic churn.
- Physical slot must not be overwritten while any kernel reads it. Expert/version tags, copy completion and compute-use lifetimes are distinct. Freeze target and routes; vary inflight limits/bandwidth and require invariant selected IDs/true weights plus reference output/state/sampler gates. Logical planning metadata may guide order but never become router eligibility.
- Eviction priority tracks raw-router top-k using fast/slow EWMA decays 0.5/0.98 plus token prior, not executed biased selections. This avoids one feedback channel but does not make PSR exact. Token priors are statistical for learned layers; only real hash-layer mappings can be known exactly before verification.

**Derived actionables**

- `proposed_offline_screen` → **DS41-VERIFY §7.2–7.3**: Audit PSR versus original top-k on frozen scores and retain only lambda=0 scheduling controls with exact repair. Counterexample proves incompatibility; explicitly log every substituted expert and ensure scheduler-only path has zero substitutions.
- `proposed_offline_screen` → **DS41-VERIFY §7.1 / §7.3**: Replay byte/time-bounded prefetch with demand priority, stale cancellation and slot/event generation checks using actual verify unions at equal HBM. Compare no-prefetch and exact CPU cold fallback; count late, unused and displaced bytes, not just demand copies.
- `proposed_offline_screen` → **DS41-VERIFY §7.1–7.2**: Compare raw-router EWMA/token priors with static hot placement and R1/R2 for cost/eviction hints. Avoid residency-driven prediction feedback; preserve target routing and device-map epoch binding.
- `required_design_constraint` → **DS41-VERIFY §7.3**: Preserve full per-position exact routes during verification; use confidence only to forecast marginal cost or choose prefix. The 36% rejected-suffix effect directly warns against block eligible sets.

**Surfaced sources (deduplicated, not read)**

- `2602.03921` — SpecMD: inspect routing/prefetch/eviction ablations and independently check the PSR authors’ reading of physical-cache-dependent routing. Reference-only lead; external contents not read or independently verified in this wave. Bearing: intake-3403.
- `2412.00099` — Mixture of Cache-Conditional Experts / Cache-Prior: primary source for the routing bonus and modified-model semantics. Reference-only lead; external contents not read or independently verified in this wave. Bearing: intake-3403.
- `2510.26730` — ExpertFlow adaptive scheduling: described as changing horizon/order without changing executed experts; distinct from similarly named 2410.17954. Reference-only lead; external contents not read or independently verified in this wave. Bearing: intake-3403.
- `2609.12978` — SeqMoE predictive graph-compatible offloading: comparator for implementing hints without breaking graph or routing invariants. Reference-only lead; external contents not read or independently verified in this wave. Bearing: intake-3403.

### intake-3404 — MoE-SpAc: Efficient MoE Inference Based on Speculative Activation Utility in Heterogeneous Edge Scenarios

Source: [2603.09983v2](https://arxiv.org/html/2603.09983v2); manifest date `2026/02/12`; authors: Li, Shuhuai, Lin, Jianghao, Ge, Dongdong, Ye, Yinyu. Novelty: medium; relevance: high; credibility: 3/5; verdict: `adopt_patterns`.

Snapshot: `/mnt/raid0/llm/tmp/dive-ds41-verify-20261204/sources_w1/2603.09983_MoE-SpAc.txt`; SHA-256 `7e3d104c2efd33bd7e3e9b61f38d713de0841bb6ddcf0ba7c0e47dccf42dfa22`; 114,647 characters / 2,903 lines.

**Five exact Python-verified claim anchors**

Claim 0: Utility predicts next verification demand from historical counts, not a future hidden-state oracle.

Locator: §3.2; text line 520; zero-based character offset 21581

> As illustrated in Algorithm 1, we conduct speculative utility estimation based on the historical activation frequencies at each verification step tt, which consists of two key components: inertial utility transition and adaptive boundary calibration.

Claim 1: Reported best-baseline throughput improvement is 41.9%; cross-engine comparison alone does not isolate causal scheduling benefit.

Locator: §4.2; text line 945; zero-based character offset 33089

> Table 1 shows that MoE-SpAc improves average TPS by 4.04×\times over the original baselines and by 41.9% over the strongest baseline, llama.cpp-w/SD.

Claim 2: Missed predicted experts execute on CPU rather than being replaced or necessarily copied to GPU.

Locator: Appendix F; text line 2547; zero-based character offset 92231

> A false negative executes the missing expert on CPU and transfers hidden states instead of the expert weights.

Claim 3: Constant-candidate analytical threshold selection requires an affine timing model, not just monotonicity.

Locator: Appendix C.2; text line 2458; zero-based character offset 84510

> A constant-time analytical crossing requires an affine time model, as in the solver microbenchmark; it is not implied by monotonicity alone.

Claim 4: Kernel/layer numerical tests are not proof of full-model distribution preservation.

Locator: Appendix H.1; text line 2629; zero-based character offset 95795

> These tests establish numerical agreement at the kernel and layer levels; exact distributional preservation remains conditional on the sampling rule and target evaluation.

**Corrections**

- Causal input is previously observed verification-window counts, not current unknown target routing. It is an R0 baseline rather than evidence for learned R3 hidden-state expert prediction. ~0.87 hot/cold accuracy at threshold 1 is not route-set accuracy, byte recall or calibrated marginal prefix cost.
- Objective mismatch: minimizing |T_cpu-T_gpu| need not minimize max(T_cpu,T_gpu). Two feasible monotone thresholds with (CPU,GPU)=(1,5),(6,3)ms have gaps 4,3ms, so imbalance minimization selects latency 6ms instead of 5ms. Enumerate K=4 and minimize measured critical path including copy/sync; uniform per-expert coefficients are not sufficient for heterogeneous occupancies.
- Appendix C explicitly corrects naive convexity: monotone device times imply unimodal absolute difference, not convexity or universally O(1) selection. Affine model plus contiguous feasibility enables constant candidates; arbitrary measured ratios need O(K) reference. If no feasible threshold exists, disable prefetch and execute misses on CPU; tau=K alone is not safe.
- Algorithm 1 floor-EMA boundaries can reach zero after positive unit deltas; then delta=0 satisfies the upward >= test before the downward branch, spuriously raising utility on constant demand. Initialize f_(i,0), test d=0 and gamma=0/1, clamp thresholds positive or require signed nonzero deltas in a corrected comparison. This is a source-pseudocode inference, not a verified repository bug.
- Appendix A.1 drops positive draft overhead from a+gamma*T_D/Z < b*Omega, then treats a/b<Omega as sufficient. It is necessary, not sufficient, absent explicit margin covering draft overhead. Use measured per-prefix survival, full draft cost and rollback/controller cost instead of stationary-alpha shorthand.
- Appendix A.2 weak inter-token correlation does not imply binomial independent trials. Entropy of current counts does not establish mutual information with future demand. sqrt(window) SNR scaling depends on zero covariance; compare correlation-aware unions and same-budget AR sliding-window histories (w/o SD uses 10 tokens).
- Appendix A.3 Eq22 uses <= distance to a >= hot threshold: on the cold side equality can land exactly at threshold and flip the decision. Strict < is a safe sufficient condition. Appendix B correctly warns score drift does not guarantee discrete top-k stability near ties; unmeasured Lipschitz constants do not prove useful predictability.
- Metadata: manifest pub_date 2026/02/12 is preserved verbatim; 2603 identifier indicates March and local header is v2 23 Oct 2026. February date is inconsistent and unverified; do not invent corrected first-submission date. Source revision remains 2603.09983v2.
- Baseline traceability: llama.cpp citation points to Ollama; MiniMax table says M2.5 but reference points to M2.7. 4.04x aggregate has unclear baseline averaging methodology. Paper MoE-SpeQ reference is 2511.14102; verify identity rather than silently merging nearby identifiers. No DS41/EPYC/MI210 result is supplied.

**Hardware and evidence notes**

- Credibility 3/5: detailed state machine, ablations, solver caveats and kernel tests; host CPU/build details, timing uncertainty and baseline metadata are insufficiently pinned. Five repetitions are asserted in checklist, without per-cell uncertainty in principal tables. No experiment independently reproduced. Novelty relative to draft is concrete inertial utility and unified eviction/prefetch score.
- 96T EPYC 9655 DDR5-5600: compare K=4 inertial utility to EWMA and same-window AR as R0. CPU-only scheduling cannot gain CPU–GPU overlap; evaluate marginal DDR5 byte unions, temporal drift and prefix regret first. EPYC has no Intel AMX; Appendix H AMX/AVX2 fallback ratios cannot be imported. Refit small-occupancy quantized CPU service under same-era NUMA/DF-interleave posture.
- MI210 64GB HBM2e, ~24GB/s PCIe Gen4: CPU cold fallback avoids multi-MB missed-expert copies by exchanging batched activations/contributions. Actual m_l,e at d=1..4 controls GPU service, not gamma8 NVIDIA averages. Wrong-positive weight traffic has ideal time floor bytes/24e9 seconds. 32GB/s stated PCIe rate is not measured MI210 payload. Reserve HBM for DSpark, target layers, KV/indexer, scratch and fragmentation.
- Exact compatibility requires disjoint CPU/GPU partitions whose union equals every actual target route, original mixing weights and reference merge contract. Appendix D backend IDs label per-device skipping, not permission to prune experts globally. Kernel NMSE tolerances must be validated on DS41 quantized CPU/HIP plus routing, sampler, acceptance and rollback state.
- Source reports ~30KB state, 0.063ms update per step, 0.529ms threshold selection per 512-token generation; warmup arithmetic 4.31ns/layer excludes acquiring profile data. Different denominators cannot be added or interpreted as complete controller overhead; include locks/events, observation and coefficient collection.
- Dynamic weight migration remains conditional: supplied draft records DS41 dynamic 36GiB arm losing 9.32 vs 12.78 tok/s. That evidence is a baseline to beat, not a blanket decline. Keep equal-HBM static hot experts plus CPU misses as primary hybrid control; compare utility hints offline before changing runtime.

**Derived actionables**

- `proposed_offline_screen` → **DS41-VERIFY §7.1 / §7.2 R0**: Add R0 five-state inertial utility comparator from exact historical verification counts; test original versus corrected zero-boundary transitions and explicit d=0 initialization. Compare EWMA, last-window and same-budget AR on chronological/domain heldouts; measure byte-union errors, drift and depth regret.
- `proposed_offline_screen` → **DS41-VERIFY §7.1 / §7.3; optional §6.2 consumer**: Enumerate all K=4 thresholds under measured occupancy-dependent CPU/GPU service, byte-based PCIe limits and real HBM budget; minimize critical-path wall time. Repairs imbalance-objective mismatch and solver assumptions; empty feasibility falls back to CPU/static map or d=0.
- `conditional_shadow_trial` → **DS41-VERIFY §7.3 / §6.2–6.3**: Compare unified utility eviction/prefetch with equal-HBM static hot placement and CPU cold fallback; gate bounded HIP shadow trial on offline net profit. All actual experts execute; price false positives, CPU tails, merge/rollback and in-flight tensor lifetimes.

**Surfaced sources (deduplicated, not read)**

- `https://github.com/lshAlgorithm/MoE-SpAc` — Implementation lead for utility zero-boundary cases, ids_tensor complementary masks and heterogeneous merge. Reference-only lead; external contents not read or independently verified in this wave. Bearing: intake-3404.
- `2508.17137` — MoE-Beyond learning-based expert activation prediction: trained edge comparator for R2/R3 after baseline headroom. Reference-only lead; external contents not read or independently verified in this wave. Bearing: intake-3404.
- `2502.12224` — Fate cross-layer gate: exact-hint R4 comparator; inspect fallback and miss behavior before reuse. Reference-only lead; external contents not read or independently verified in this wave. Bearing: intake-3404.

## Validation and filing boundary

The JSON array has three entries and all requested keys. Each entry contains five verbatim claim anchors, verified using Python exact Unicode substring membership against its pinned text before JSON serialization; locator offsets and text hashes bind the quotes to the supplied snapshots. All 15 anchors were rechecked after writing. Ten unique surfaced reference leads passed exact arXiv-ID/URL checks against `existing_dedup.json`; they are not expanded intake entries, and no new intake IDs are assigned. Additional relevant references already in the supplied dedup map are omitted from surfaced lists; that exclusion is deduplication, not dismissal. Cross-paper source identity is preserved.

No existing intake row payloads or implementation code were provided/read, so corrections refer to full-text claims and their DS41 interpretation, not a purported diff against existing intake prose. No independent hardware, code, artifact-origin, deployment or speedup claim is made. The lane head is the supplied review binding, not a newly verified checkout state. No checkpoint command ran because the operator explicitly prohibited repository writes. Only the two requested temporary deliverables were written.

Next: operator / Stage-3 owning session — distill the exact-routing-compatible screening cards into the existing DS41-VERIFY §7 / DS41-CONF.1 workflow; preserve every actual target route and sampler, and require oracle headroom before any live predictor or migration trial.
