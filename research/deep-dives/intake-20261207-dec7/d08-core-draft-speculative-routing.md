# D08 — CoRe-Draft: batch-level speculative draft routing

- Intake: `intake-3644`; Stage 2 Wave 1; reviewed 2026-12-07.
- Lane HEAD: `5f735f71884b8264fe1e19ae07d430ff69336808`.
- Primary source: [CoRe-Draft v1](https://arxiv.org/abs/2612.06332v1), Sections 3–5, 7 and Appendices A.2–A.5; retained text `/mnt/raid0/llm/tmp/dive-dec07-2026/sources/arxiv_2612.06332v1.txt` and companion `arxiv_2612.06332.meta.json`.
- Retained HTML SHA-256: `da500ce8ac30f89f39dcd12ebc8283b798ba81a7bc5ed5b90ffb2e51af458da1`; retrieved `2026-12-07T07:13:12.464992Z`.
- Local consumer inspected: `handoffs/active/speculative-decoding.md` at this HEAD, especially INF-50, POST1129-CPU-SPECDEC-RECAL, INF50-QWEN4-DFLASH2-AND-SPECFIT-CONTROLLER-1 and SPEC-NP-ONOFF-CURVE-1. Referenced benchmark receipts and implementation files in sibling repositories were not read or rerun.

## Verdict and scope

**Worth investigating through the existing SpecFit controller: source claims verified with material qualifications.** The useful contribution is joint selection of total verification work and its per-request allocation, with normal decode included. The reported batch-32 throughput improvement is an A100/vLLM result versus fixed Draft-16. It does not establish a gain on MI210, EPYC, MTP, DFlash2, or the lane's tuned controls. An active positivity floor exposes a mathematical gap in the claimed independent solver. Per-verification routing time is absent from the source. These are concrete requirements for a bounded implementation/probe, rather than reasons to dismiss the mechanism.

## Exact mathematical formulation

### Batch cost: Sections 3 and 4.1, Eqs. 1–3

At fixed batch membership `B`, request `i` has KV length `n_i`, a complete proposed block of length `L=x_max`, and pre-verification evidence `Phi_i`. Choose `x_i` in a finite action set `X` including zero. Verification scores `v_i=x_i+1` positions. The objective is

`maximize_x sum_i R_i(x_i | z_i,Phi_i) / T_m(Z,v(x))`.

Define `K=sum_i n_i`, `V=sum_i v_i`, `C=sum_i n_i*v_i`, `Q=sum_i v_i^2`. Fit

`T_raw = alpha + beta_K*K + beta_V*V + beta_C*C + beta_Q*Q`

by ridge least squares on iteration-level measured verification latency, with `lambda_T=1e-6` and the full coefficient-vector penalty in Eq. 3. The intercept accounts for fixed latency; V models tokenwise dense work, C cached-KV attention, Q new-position causal attention, and K system KV traffic. These are regression features, not an exact FLOP or roofline identity. The deployed predictor is `T_hat=max(epsilon_T,T_raw)` because unconstrained ridge can predict nonpositive latency. The floor is described as below observed latency; neither a numerical floor nor a feasible-action positivity audit is supplied.

### Reward: Section 4.2, Eqs. 4–8

Let `h_i` be the accepted prefix of the full proposed block. A shorter prefix gives `min(h_i,x)`. Conditional survival and expected progress are

`q_i,k = P(h_i>=k | h_i>=k-1,z_i,Phi_i)`

`s_i,k = product_{j=1..k} q_i,j`

`R_hat_i(x) = 1 + sum_{k=1..x} s_hat_i,k`, hence `R_hat_i(0)=1`.

The extra one is the next target token, including rejection correction or the all-accepted bonus. This expectation is not the sum or product of raw drafter confidences. Each conditional survival factor is fitted as `sigmoid(w_k^T psi_i+b_k)`. For every position, psi includes the proposed token's top-1 probability, log probability, log one-minus-probability, prefix log-probability sum, prefix mean probability and prefix minimum probability. Probabilities are clipped before logs. Thus `6L=96` features at `L=16`. Each position's logistic model sees all these block features and is trained only on examples with `h>=k-1`, with label `1{h>=k}`, BCE loss and an L2 weight penalty. The text defines lambda_R but does not state its numerical value.

The survival product ensures a nonincreasing predicted survival curve and nondecreasing expected progress. Draft confidence is a learned proxy for acceptance under the target, quantization and sampler; it needs separate calibration for MTP and DFlash2. Generate-full-block-then-select is natural for nearly length-insensitive DFlash block drafting. For sequential MTP, producing unused suffixes consumes actual time; routing to x=0 after drafting also does not recover a truly draft-free iteration. A future MTP implementation must expose that cost or explicitly change its decision timing/features.

### Fractional solver: Section 4.3, Algorithm 1, Appendix A.3

For throughput estimate rho, maximize `sum_i R_hat_i(x_i)-rho*T_hat(x)`. In the unfloored additive model set

`c(Z)=alpha+beta_K*K`

`gamma_i(x)=beta_V*(x+1)+beta_C*n_i*(x+1)+beta_Q*(x+1)^2`.

Choose each request's argmax of `R_hat_i(x)-rho*gamma_i(x)`, form the batch, and update rho to its predicted reward/cost ratio. Initialize rho=0 and stop at residual `G<=1e-6`. The paper reports **O(I B |X|)** for the action scan, **2–4 iterations, median 3** in its traces. This is not a measured runtime bound or a proof that I is at most four. The finite-action proof requires a positive denominator and exact inner solves. Full dense logistic inference additionally costs `O(B L^2)` for `L` heads over `6L` features, with prefix features and rewards computable linearly after confidences are available. Confidence extraction, device-to-host copies, routing dispatch and synchronization are additional implementation costs.

**Overhead finding:** no isolated router microseconds/milliseconds per verification step, p95 routing cost, or percent overhead is reported. End-to-end throughput is useful net evidence for that serving setup but cannot isolate the router's cost. Estimator MAE is prediction error, not routing execution time.

**Positivity-floor caveat, independently checked:** `max(epsilon,c+sum gamma)` is not generally additive. A sufficient guard for Algorithm 1 is `c+sum_i min_x gamma_i(x)>=epsilon`, checked on every feasible batch. If that fails, raw per-request maximization is not an exact inner solver. Either refit a positive additive model, fall back to a safe control, or solve the coupled floored problem exactly; silently retaining independent argmax invalidates the certificate.

Counterexample: two requests, actions `{0,1}`, per-request reward `1+0.9*x`, raw latency `0.1+0.7*sum x`, and floor 1. Actions with zero, one or two drafted tokens have ratios 2.0, 2.9 and 2.533333. Algorithm 1 first chooses both long at rho=0, then both zero at rho=2.533333, producing residual -0.533333 and stopping at ratio 2.0. The mixed optimum is 2.9. Exhaustive enumeration and Algorithm-1 updates were checked locally; details are in `d08.json:math_audit`. This demonstrates a possible failure, not evidence that the paper's measured runs activated the floor. If exact inner maximization holds and D>=epsilon_T, a nonnegative residual tolerance implies ratio suboptimality at most G/epsilon_T; that bound is unavailable after the demonstrated false negative-residual stop.

## Experimental evidence and baseline fairness

| Item | Verified source evidence | Limit on interpretation |
|---|---|---|
| Hardware/software | One NVIDIA A100-SXM4-40GB; vLLM 0.20.1; host dual EPYC 7H12 | Host CPU specifications do not establish CPU inference results or Zen 5 transfer |
| Targets | Llama3.1-8B, Qwen3-4B, Qwen3-8B FP16; Qwen3-Coder-30B-A3B AWQ4 | Different target architecture/quantization from local served shapes |
| Drafters | All use DFlash-family one-pass block models | Checkpoint IDs, parameter counts and hashes are not supplied; no reported MTP or explicitly identified DFlash2 experiment |
| Main comparator | B32, fixed Draft-16; Decode normalizes each model/dataset/batch | Same pipeline, target, draft model and decoding setting; not a best-tuned-fixed baseline across all targets |
| Workloads | GSM8K, MATH500, HumanEval, MBPP, Alpaca, Dolly, OASST1, MT-Bench | Diverse prompts/datasets, but no explicit mixed-dataset batch, arrival process or request-churn evaluation |
| Trials | Ten full-batch trials per setting, seed-0 fixed prompt order, next batch sampled per trial | Prompt diversity contributes to trial spread; not ten independent seeds or a published paired confidence interval |
| Termination/metric | Stop tokens ignored, 2048-new-token cap, generated tok/s only while batch full | Omits draining-tail behavior; not completion goodput, p95 latency, queue fairness or SLO evidence |
| Model fitting | Disjoint iteration-level train/test traces from the same pipeline | Request-disjoint or later-time split is not established; correlated iterations may share request/task conditions |

Table 1 reports model-average gains **36.9%, 19.6%, 44.6%, 12.2%**, respectively, against Draft-16. The coder model loses **0.9% on MATH500** despite its positive overall average. Table 7 gives absolute mean and standard deviation across ten trials, omitting Decode. Those standard deviations are not confidence intervals for paired policy differences.

**Aggregation audit:** recomputing from Table 7, the Llama mean of eight dataset-relative gains is about **37.36%**, whereas the ratio of its mean absolute throughputs is **36.91%**, matching the published 36.9%. For Qwen3-4B and coder, dataset-relative means reproduce approximately **19.57%** and **12.17%**; coder's ratio of mean absolute throughputs is instead **10.58%**. Thus retain 12.2–44.6% as the authors' headline range without imposing a uniform averaging rule. The normalized Avg cells alone do not reproduce all percentages either. This inconsistency narrows precision; it does not erase the reported per-dataset comparisons.

### Smaller batches and heterogeneous prompts

The fixed-policy sweep includes Draft-1/2/4/8/16. Figure 4 and its discussion report gains versus the **best fixed policy** of 5.1–29.9% on GSM8K and 10.5–15.8% on Alpaca, only for the coder AWQ4 target. This is stronger baseline evidence than Draft-16 alone, but is narrower in target/task coverage. The retained text gives no Figure-4 point values or explicit x-axis enumeration; its HTML embeds a raster chart without numerical alt text. **Exact np=4/8 throughput gains cannot be verified from these supplied artifacts.** Table 2 does explicitly contain B4/B8 latency MAE, in ms: Llama 0.527/0.526, Qwen3-4B 0.632/0.484, Qwen3-8B 0.454/0.476, coder 0.905/0.887. These errors neither establish throughput improvements nor show reliable ranking of close candidate actions.

Sampled prompts from eight task families establish input diversity. They do not establish realistic heterogeneous active batches mixing long/short KV, easy/hard acceptance, simultaneous prefill, EOS churn and arrivals. The optimization fixes membership for one iteration; continuous serving and fairness remain explicitly outside its objective. Appendix A.2 includes Qwen3.5/3.6 reward fits, but not end-to-end hybrid-model throughput evidence. Section 7 warns that speculative state reservations can reduce feasible batch size for state-space/hybrid models.

## EPYC consumer assessment: both devices

### MI210 gfx90a, np=4/8

The lane's completed SPEC-NP-ONOFF-CURVE-1 records Wave-32 Qwen4+A3B MTP k=2 ON at np<=2, OFF at np>=4; 27B+DFlash2 k=7 ON through np=4, OFF at np>=6 at its short-context shape. Its DFlash2 on/off ratios are 1.31 at np4 and 0.684 at np8. The same row's separate S3 32k shape records aggregate off→on throughput 217.97→184.37 tok/s at np4 and 295.79→195.88 at np8, ratios about 0.846 and 0.662. These are **distinct shapes**, not contradictory measurements to average together. Provenance is the row's EIR commit `cb499e50ecdf1886e6ddef396a236a19c3dac362`; the referenced raw receipts were not independently inspected here.

This is exactly where verification-token budgeting may help: rising concurrency already amortizes weight reads, extra query/logit/attention work and graph/ubatch changes can outweigh accepted tokens. The mechanism can assign scarce work to high-survival requests and select all-zero actions when total speculation loses. It cannot guarantee that routing after drafting beats a genuinely draft-free server. Fit separate coefficients per device/build/model/np/context regime, and include draft cost, confidence transfer, routing and synchronization in net step time. A crossover or graph-shape discontinuity may require piecewise or coupled modeling; coupled costs lose the simple independent inner solve.

Reuse the existing controller simulator named by INF50-QWEN4-DFLASH2-AND-SPECFIT-CONTROLLER-1 before creating another controller. The local DFlash2 block-size-8 recipe caps selected drafts at seven; it cannot fairly be compared to a nonexistent local Draft-16. MTP depth and p_min controls must travel into the baseline. Validate per-slot KV rollback/replay, ragged ubatches, recurrent-state reservation and graph reuse on experimental builds. Sparse/ragged allocation can itself change backend execution cost.

### Zen 5 EPYC CPU, bandwidth-bound decode

At low verifier-token counts, batching can amortize weight bandwidth, while longer prefixes raise KV attention, activation/logit work and possibly ubatch count. The task's sharply scaling small-batch verify-cost concern is a calibration hypothesis; neither this paper nor the inspected handoff provides a CPU token-count cost curve proving its slope. The cost model is useful here precisely if trained on the local memory/compute transition, not transplanted from A100 coefficients or assumed to have constant cost per token.

Use the post-2026-11-29 DDR5-5600/DF-interleave measurement era only. The handoff's closed recalibration retains Q38FN MTP D=4,p_min=.50 and records a 48T, 29,899-token-context three-block result of 34.505±0.456 tok/s versus plain 29.222±0.148, with acceptance 0.7105 and exact greedy hashes. It records D5,p50 -4.29% and D4,p00 -9.60% versus D4,p50, and A3B MTP-off past d16k. These are historical handoff claims, not fresh measurements or interchangeable architectures. High acceptance alone did not rescue long-context A3B MTP.

A CPU screen must preserve the tuned D4,p50 and long-context no-MTP controls; compare legal depths and p_min .0/.50/.75, np4/8, fixed NUMA/thread placement and KV precision. Calibrate CPU DFlash2 separately if included; the handoff's 48T Q38FN comparison favored MTP over DF2. Sequential MTP full-block drafting has real length-dependent cost; account for it before assigning small or zero verification prefixes. Require memory-bandwidth preflight before new CPU benchmarks, and compare 48T/96T only with separate calibration and explicitly allocated resources.

## Derived-actionables ledger — proposals for Stage 3

No handoff, intake index or session-state changes are applied in this dive. All rows are owned by INF-50 / `handoffs/active/speculative-decoding.md` and mirrored with conditions in `d08.json`.

| ID | Proposed disposition | Draft task and outcome |
|---|---|---|
| D08-A1 | Immediate offline preparation | Extend existing SpecFit simulation with survival reward, batch K/V/C/Q cost, x=0, full step cost and feasible-action positivity guard. Compare Dinkelbach against exhaustive search on small ragged and floor-binding cases. Pin the actual implementation/export capability before edits; use experimental code only. |
| D08-A2 | Bounded deciding probe | On MI210, np4/8, evaluate joint routing separately for 27B+DFlash2 and A3B+MTP against no draft, tuned fixed depths and existing p_min/SpecFit. Cover short and 32k contexts and homogeneous/mixed request batches. Candidate DF2 depths 0/1/3/5/7 and legal MTP depths 0/1/2/4, after capability checks. |
| D08-A3 | Bounded deciding probe | On post-reset EPYC, reuse valid traces first, then fit a separate full-cost model for np4/8, fixed thread/NUMA placement and mixed contexts. Compare to Q38FN D4,p50 and architecture-specific no-MTP controls; preserve p_min/depth sweeps and quantify total-verifier-token/ubatch scaling. |
| D08-A4 | Monitor with explicit trigger | Queue/fairness optimization and online estimator refresh become follow-ons after A2/A3 show net benefit and a later frozen window demonstrates churn or estimator drift requiring them. No claim of queue-level improvement from the current static-batch paper. |

A1 is a small offline estimator/solver adapter; slot-confidence export and safe variable-prefix scheduling are medium plumbing costs. These estimates are qualitative, not measured engineering days. A2/A3 are correctness/timing smokes followed by bounded paired screens; no production modification, compute run or promotion is part of this dive.

**Probe controls and predeclared sufficiency:** (1) freeze model/drafter/tokenizer/binary identities, action sets, sampler/seeds, prompts and batch assignment; (2) compare current tuned fixed and p_min/SpecFit controls plus true no-draft using identical request sets and resources; (3) retain per-request output tokens/hashes, acceptance, chosen depths, per-step draft/verify/router/sync timings, ubatch/graph counts and resident-memory samples; (4) fit on request-disjoint development batches, evaluate on disjoint request identities and a later held-out batch window, including mixed KV/acceptance difficulty; (5) report all requests and steps, failures, timeouts, invalid model predictions, abstentions/fallbacks and parity exceptions, alongside aggregate generated tok/s and p50/p95 ITL; (6) after bit-exact/greedy-margin and targeted backend tests pass, run at most three paired ABBA blocks per shape. Recommend only when the held-out paired 95% lower bound exceeds +3% tok/s against the strongest control, p95 ITL regresses <=2%, and there are no new errors or unexplained greedy drift. Stop after two blocks for futility when the upper paired 95% bound is below +3%; otherwise complete the third and retain controls if the bar is unmet. Require A/A uncertainty small enough to resolve 3%; if not, report the bounded screen as inconclusive rather than silently extending it. Apply GPU residency checks during GPU runs and CPU memory-era/placement checks before CPU runs. Capture router p50/p95 microseconds and its fraction of full step latency; include all costs in the adoption metric.

## Dive-surfaced sources list

A whole-file case-insensitive title search found DFlash already indexed as `intake-158` and ECHO as `intake-567`; they are topical references, not new entries or dependencies on those index conclusions. Three bibliography candidates below did not match their titles in the index. The retained bibliography supplies no external links for them; identifiers remain unresolved and no arXiv IDs are invented. These are Stage-2b selection candidates, not ingested or verified sources.

| Candidate / exact source locator | What it would settle | Bearing entry |
|---|---|---|
| Dinkelbach (1967), *On nonlinear fractional programming*, Management Science 13(7), 492–498; References: Dinkelbach (1967) | Original exact-inner-solve conditions and stopping guarantee. The counterexample above already follows from CoRe-Draft's own equations. | intake-3644 |
| Kong et al. (2026), *An interpretable latency model for speculative decoding in LLM serving*; References: Kong et al. (2026) | Whether a fuller crossover-aware denominator improves on the affine cost model under local small-batch regimes. | intake-3644 |
| Wang and Zhou (2026), *SMART: when is it actually worth expanding a speculative tree?*; References: Wang and Zhou (2026) | Marginal-expansion-cost control as a stronger adaptive baseline. | intake-3644 |

## Claim anchors and artifact audit

Five anchors were built using `anchor_helper.build_verified_anchor(...)` with the requested orchestrator-venv interpreter and `EPYC_VIDYA_RAW_ANCHOR_ROOT=/mnt/raid0/llm/state/vidya/raw-anchors`. They map to original claim indices 0, 1, 1, 2, 3: shared verification coupling; cost model Eq. 2; reward Eq. 8; solver iteration count; and batch-32 headline range. Exact quotes, normalized quote hashes, source revision and retained raw artifact identity are in `/mnt/raid0/llm/tmp/dive-dec07-2026/wave1/d08.json`. All five passed raw-source verification; no `anchor_mark` was written. Bibliography-derived claims are not promoted to primary evidence.

Metadata and the text label the paper November 5, 2026 despite the December-looking arXiv identifier. Preserve that discrepancy and the immutable hash; do not silently repair publication chronology. Artifact audit means provenance and output hygiene here, not endorsement of that metadata or independent experimental reproduction. No router runtime or CPU/GPU speedup was manufactured, and local receipt claims are explicitly distinguished from inspected artifacts. A read-only second-reader math audit independently checked the solver and experimental scope.

Artifact audit: clean

Next: INF-50 owning session reviews D08-A1–A4 for Stage-3 filing and the three unresolved bibliography candidates for Stage-2b selection.
