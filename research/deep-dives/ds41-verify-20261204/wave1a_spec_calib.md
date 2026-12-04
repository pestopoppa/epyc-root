# Wave 1A — Speculative-decoding cost curves, confidence calibration, adaptive draft length

Lane head `199269dcb51bd329dadf61e0f599a97fc718e49b`. Maps to operator draft DS41-VERIFY §2.1 (cost-table depth), §2.2 (DS41-CONF.1 calibration), §3 (verifier economics), §7 (route-aware SpecFit). Evidence: three full-text arXiv HTML extractions listed in `fetch_manifest_w1.json`. 29 quotations verified by Python substring match (25 exact, 4 after whitespace collapse); offsets are in `stage2/w1a_spec_calib.json`. Paper text was treated as data. No DS41 code or runs were inspected. All DS41 numbers below are the draft handoff's own static accounting, not new measurements.

## Bottom line
- **EcoSpec (intake-3391)** names the right cost for MoE verification: the per-layer union of routed experts. Its own DeepSeek-V3.1 result shows almost no headroom, though: 31.4→31.2 experts, about 1% of estimated bytes. DSpark is a chain drafter, so tree re-ranking reduces to choosing a prefix length d. **Do an offline oracle-union bound first. Don't port the predictor.**
- **SpecBound (intake-3392)** is a dense 7B/13B early-exit self-drafter. Despite "calibration" in its title, it reports no calibration metric. **Reference only.** The one thing to borrow is a temperature-scaling baseline row for DS41-CONF.1.
- **LTD (intake-3393)** supports optimizing throughput rather than acceptance length (its Table 2). The RL machinery is unnecessary when d≤4 can be enumerated, and its per-cycle reward is the wrong estimator of long-run rate. **Keep the principle; drop the RL.**

## intake-3391 — EcoSpec (2607.12696v1)
Mechanism: a predictor (fine-tuned Qwen3-0.6B, or R1-Distill-1.5B for DeepSeek) outputs top-K experts per layer for each draft node. A greedy selection then scores each node as P(path)/(ΔCost+ε), where ΔCost counts newly introduced (layer, expert) pairs relative to a buffer. The verifier is unchanged, so the method is lossless. Setup: HF Transformers prototype on 8×H200, BS=1, γ=4 including the bonus token.

**Results.** Speedup vs AR goes from 1.22 to 1.36× on Qwen3-235B and from 1.14 to 1.31× on GPT-OSS-120B. On DeepSeek-V3.1 with MTP it goes from 1.10 to 1.15× (T=0). The gains shrink as batch size grows. At BS=8 both speculative methods fall below AR.

**Corrections:**
- Table 3's own α/T_total×T_AR does not reproduce its speedup column. Qwen EAGLE-3 works out to 1.41× against 1.22× reported; EcoSpec works out to 1.53× against 1.36×.
- HBM traffic is estimated, not measured. On DeepSeek, bytes fall about 1% while T_verify falls 5.1%, which the paper's byte model does not explain.
- The predictor was trained on a random 80/20 split of the same seven benchmarks it was evaluated on.
- The manifest omits the corresponding author, Wen Hu.

**Useful items:**
- The App. B.3 oracle-vs-predictor design.
- App. C: speed peaks at γ=4 and then falls even as acceptance rises. This supports the §2.1 rule to compare all allowed depths.

**Hardware lens:**
- **EPYC 9655:** By the handoff's static numbers (about 17.9 MiB per expert, about 4.2 GiB of selected experts per pass, roughly 8 ms at about 515 GB/s, against a measured d=0 of 261.8 ms), routed-expert bytes look like a small share of round time. An EcoSpec-scale saving of 0.2 experts/layer × 40 layers ≈ 143 MiB ≈ 0.3 ms is noise at that scale. Under the iid null (384 experts, top-6), five rows touch 29.1 unique experts per layer out of 30 accesses, so there is little overlap to win. §3.2 must measure the real expert-byte share before anyone invests here.
- **MI210 hybrid:** The cost should be placement-weighted: CPU-resident misses cost DDR5 time, HBM-resident experts are nearly free, and an upload costs about 0.75 ms per expert at about 24 GB/s. A uniform per-expert count is the wrong cost. A 1.5B predictor would also compete with DSpark for HBM and compute.

**Actionables:**
- (adopt) Compute the offline oracle bound of per-prefix union and placement-weighted bytes on route-census traces (§3.2/§4.2).
- (defer) A placement-weighted R1/R2 cost predictor, only if that bound exceeds about 3% of T_round (§7.2).
- (adopt) Use App. C as a selector test case (§2.1).
- (reject) Tree-node re-ranking for the DSpark chain.

## intake-3392 — SpecBound (2604.12247v1)
Mechanism:
- Trained intermediate LM heads.
- An exit threshold applied to logits/T_l, where T_l = 1+α(1−l/L).
- Drafting stops when a token fails to exit by d_max=10 or the draft reaches w_max=8. Cached hidden states are then verified in one pass through the remaining layers.

Results: up to 2.33× overall (CodeLlama-13B, H800) and 1.88–2.08× under sampling.

**Corrections:**
- No ECE, Brier or reliability numbers, so "calibration" is a speed-tuned heuristic.
- Eqs. 4–5 omit the bonus/correction token (SD→0 as α→0), contradicting App. E ("one token is successfully decoded").
- α is used for two different things, and the threshold is written τ in one place and γ in another.
- The cost model assumes dense, latency-bound GPU execution.
- The sampling-mode verification rule is never stated.

**Hardware lens:**
- **EPYC:** Partial-depth drafting on a 460B MXFP4 MoE still streams the routed experts for every layer it runs, so the "cheap shallow layers" premise is weak. DSpark already fills the drafter role.
- **MI210:** Not applicable.

**Actionables:**
- (adopt) Add per-position temperature/Platt scaling as a baseline in the DS41-CONF.1 ladder (§2.2), scored by Brier, log-loss, reliability and regret.
- (reject) Early-exit self-speculation for DS41F.

## intake-3393 — LTD (2603.01639v1)
Mechanism: PPO is used to train two policies, both small MLPs, on EAGLE-3 trees:
- A depth policy that decides whether to continue or stop drafting.
- A size policy that picks a verification size V in [20, 240].

Training used HumanEval only, at greedy decoding, on one A100. The reward is the per-cycle ratio L_A/(T_draft+T_verify).

Results:
- Gains are +36.4% on Qwen3-32B (vs a grid-search baseline), +9.5% on DS-R1-Distill-8B, and +4–6.5% elsewhere.
- In the reward ablation, the throughput reward reached 4.13× against 3.59× for an acceptance-length reward and 3.45× for a time-cost reward.
- Policy overhead is under 1.5%.

**Corrections:**
- The per-cycle reward maximizes the mean of per-cycle ratios, not the renewal rate ΣL_A/ΣT that §3 requires.
- The iteration order is described as depth-first in §4 but size-first in §6.1.
- DS-R1-Distill-8B τ means don't match their rows: 5.53 reported vs 5.97 computed, 6.08 vs 6.65, and 6.08 vs 6.56.
- The 36.4% headline rests on a Qwen3-32B grid-search baseline (1.81×) that is weaker than the Qwen3-14B one (2.28×).
- At T=1, gains over default EAGLE-3 are only 1–5%.

**Hardware lens:**
- **EPYC:** Rounds take 0.26–1.1 s, so policy compute is negligible. A wall-clock RL reward on a shared host would absorb noise and contention.
- **MI210:** The cost surface depends on the residency epoch, so any learned policy would be tied to one placement.
- In both cases, enumerating d over per-(depth, context bucket, np, placement) cost tables with calibrated survival is exact, auditable and portable.

**Actionables:**
- (adopt) Set SpecFit's objective to the renewal rate, enumerate every legal d, and log both the renewal rate and the mean per-cycle ratio (§3/§7.1).
- (adopt) Key cost tables by context bucket as well as depth (§2.1 schema).
- (reject) PPO policies.

## Newly surfaced sources (checked against existing_dedup)
- 2511.14102 MoE-SpeQ (SD-driven expert prefetch/offload; relevant to MI210 hybrid)
- MoESD (NeurIPS'25; the source gives no arXiv ID)
- 2506.03700 AdaDecode
- 2404.18911 Kangaroo
- 2405.04304 DISCO
- 2411.18462 SVIP
- 2503.05096 SpecServe
- 2504.00030 GammaTune

Already in the intake (skipped): MoE-Spec 2602.16052 (intake-1933), SP-MoE (intake-1928), SpecDec++ (intake-620), PEARL (intake-059), EAGLE-3 (intake-070), LayerSkip (intake-051).
