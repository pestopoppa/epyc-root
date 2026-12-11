# W2c — RRSI, Successive Scale Racing, randomness in agentic evals
- lane_head: c887004f4e4e6382a29effad82190f434dd7ee1f
- Date: 2026-12-11. Wave 2, expansion from intake-3882 (ASSAY).
- Sources (from disk only): intake-3901 arXiv:2609.24972v3; intake-3902 arXiv:2610.28815v1; intake-3903 arXiv:2602.07150v3.
- Pins: epyc-orchestrator `963f0f3c` (gate landed in `f1c6d7a6`).

## Bottom line
1. EVL-14 has the right inputs (A/A floor, confirmation) but both are optional, the floor only widens the guard tolerance, and the target needs merely delta > 0. RRSI is stricter: measured band, best-ever floor, no free credit for in-band gains.
2. SSR has no statistical stopping or alpha control, so it does not fix ASSAY's 0.9 threshold (6/11 null edits admitted; taken from the d05 dive, not re-read).
3. The randomness paper has **no per-task flip rates**; only suite-level spread.

## intake-3901 — RRSI: Regularized Recursive Self-Improvement of Agent Harnesses (PARTIAL)

| # | Claim | Verdict | Evidence & locator |
|---|---|---|---|
| 0 | Gains up to 6.0 points on the evolve split and up to 4.3 on out-of-distribution benchmarks; no held-out split regresses versus the unevolved base H0. | CONFIRMED | Tables 6-7 give +6.0 (TB2.1) and +4.7 JobBench, +4.3 Frontier-Eng; the abstract "4.3" is below the largest OOD delta in Table 6 (+4.7). CIs are task-bootstrap versus H0 only, not versus baselines. [Abstract; Tables 6-7] |
| 1 | The final harness runs on 30% fewer policy tokens than unregularized evolution. | PARTIAL | Table 2: 2.42 vs 3.80 Mtok/trial = 36% fewer on the one instance ablated. The 30% figure is not derivable from a stated denominator. [Abstract vs Table 2] |
| 2 | RRSI consistently outperforms all baselines on held-out data. | PARTIAL | In-distribution held-out ties Meta-Harness at 89.2; the separation is only on the three OOD suites. Single run per arm in Table 1 and the ablation; RRSI alone was repeated (2 runs). [Table 1] |
| 3 | The noise tolerance delta is measured from repeated evaluations of the unchanged base harness (0.017 coding = 3 passes of 178 trials; 0.004 workspace; 0.020 engineering). | CONFIRMED | The number of repeats behind the spread is not stated; engineering uses the 1st percentile of a half-split null. [App. E.1, Table 5] |
| 4 | Admission floor is S(candidate) >= S* - delta with S* the best score ever seen, so sub-noise regressions cannot accumulate. | CONFIRMED | Alg. 2: S* = max(S*, S_{t+1}). EVL-14 compares only to the current original, so it has no such ratchet. [Eq. 5; Alg. 2 line 19] |
| 5 | A gain within delta is not by itself sufficient: it must buy credit from lower token cost or a new structural component (coding sets w_s=0). | CONFIRMED | Workspace and engineering use positive w_s, so there a within-band gain can still contribute. [App. D.3, Eq. 17] |

**Conclude:** Copy the selection rules (measured noise band, ratchet floor, no credit for in-band gains), not the numbers: delta is benchmark-specific and not a significance test with controlled alpha.

## intake-3902 — Forging More Tasks into Better Harnesses: Agentic Harness Evolution via Successive Scale Racing (PARTIAL)

| # | Claim | Verdict | Evidence & locator |
|---|---|---|---|
| 0 | Racing is a statistically tested early-stopping rule that could replace an uncalibrated admission threshold. | OVERTURNED | SSR is successive halving with a fixed elimination quota; no Hoeffding, Friedman or paired test is used to eliminate or admit, and no alpha is controlled. Hoeffding-type radii appear only in the post-hoc bound. [§4.3; App. A] |
| 1 | The incumbent is replaced on any strict empirical improvement, with no confidence margin. | CONFIRMED | Our iid null simulation of the main config (4 children, 2 stages of 40 executions, p=0.6) accepts a child 75% of the time. [App. B] |
| 2 | Theorem 1 bounds selection loss with probability 1-delta using radius log(4LK/delta) terms. | PARTIAL | Computed at the paper main config (L=5, K=2, n=20/40, R=2, delta=0.05, beta=0): eps=0.578 then 0.409, so even the final-stage bound 2*eps=0.82 on [0,1] rewards is near-vacuous. [App. A.1, Eq. A2-A4] |
| 3 | Racing reaches within 0.4% of full evaluation at 40% of its cost (65.3% vs 65.7%). | PARTIAL | Three task-order replays of one 12-candidate matrix, SWE-Pro-V only, no intervals; compared against uniform allocation, not against a tested race. [§6.5, Fig. 7] |
| 4 | Performance scales 64.3% to 68.3% as the task pool grows 40 to 200. | PARTIAL | Execution budget grows with the pool (Table 2: 200 to 1,000), so pool size and compute are confounded; ablations are single evolution runs. [§6.3, App. C] |
| 5 | SSR leads all six settings by 1.3-3.0 points over the strongest baseline. | CONFIRMED | Stds 0.27-0.98 over 3 runs; App. D states no significance tests are attached; 1.3% on GPT/DeepSWE. [Table 1, App. D] |

**Conclude:** Do not cite SSR for alpha control or calibrated stopping; it has none. It is a budget-allocation heuristic.

## intake-3903 — On Randomness in Agentic Evals (FULL)

| # | Claim | Verdict | Evidence & locator |
|---|---|---|---|
| 0 | Single-run pass@1 on SWE-bench Verified spans 2.2 to 6.0 points across 10 identical runs (60,000 trajectories). | CONFIRMED | Min/max columns of Table 1 match (2.2 for Qwen3-32B nano-agent T0.6; 6.0 for Devstral-2 nano-agent T0). [Table 1] |
| 1 | Standard deviations exceed 1.5 points even at temperature 0. | PARTIAL | Of the six temperature-0 cells only three exceed 1.5 (1.8, 1.6, 1.7); others are 1.2, 1.0, 1.5. [Abstract vs Table 1] |
| 2 | Temperature zero does not give determinism and variance does not drop relative to default temperature. | CONFIRMED | vLLM on A100 and a hosted API; not measured on llama.cpp, so it does not transfer to our greedy A/A floor without measurement. [§2.4.1] |
| 3 | Detecting a 2% improvement at p<0.05 with 80% power needs about 9 full-benchmark runs per arm; 1% needs 36. | CONFIRMED | Arithmetic reproduces from Eq. 11. It is unpaired, normal-theory, on N=500 suite-level means; not a paired-item sizing rule. [§3.2, App. A] |
| 4 | The paper supplies per-task flip-rate priors usable for sizing paired A/B tests. | NOT-FOUND-IN-SOURCE | c_i is defined but no per-task flip distribution is reported. Our derivation 2*N*sigma^2 gives mean pairwise discordance 0.05 / 0.22 / 0.32 for sigma 0.7 / 1.5 / 1.8 (assumes independent tasks; sigma from n=10). [§2.3, Table 1] |
| 5 | Many tasks are unstable: DeepSWE r2e-gym pass@1 34.4% vs pass@5 52.9% and pass-all-5 15.5%. | CONFIRMED | 52.9 - 15.5 = 37.4% of tasks are expected to be mixed across five attempts (default temperature). [§2.4.2] |

**Conclude:** Use as motivation and an order-of-magnitude discordance prior (0.1-0.3), never as a measured per-task flip rate for our stack.

## EVL-14 vs RRSI
| Aspect | EVL-14 (`963f0f3c`) | RRSI |
|---|---|---|
| Noise estimate | caller-supplied `aa_noise_floor`, optional | measured from repeated base runs |
| Effect of floor | tolerance = max(tau, k*floor) on historical/adjacent; target only warns | band for both floor and cost branch |
| Reference | current original | best score ever (S*) |
| Improvement needed | target delta > 0 (and >= min_target_delta, default 0) | above delta: cost rule; inside: cost saving or novelty |
| Confirmation | independent re-run, optional | none (floor + k=2 or 4 trials) |
| Missing/invalid data | fail closed | not specified |

EVL-14 is stronger on data validity, partitions and confirmation; RRSI on ratchet and in-band handling. Neither controls a stated alpha.

## Computed null false-admission (ours, not from any paper)
Assumptions: candidate behaves like original; three partitions of n items each; independent symmetric flips at discordance d; exact trinomial.

| n | d | tau | one run | with confirmation |
|---|---|---|---|---|
| 20 | 0.1 | 0 | 0.148 | 0.022 |
| 100 | 0.1 | 0 | 0.139 | 0.019 |
| 100 | 0.1 | 0.05 | 0.402 | 0.161 |
| 200 | 0.1 | 0.05 | 0.447 | 0.199 |

So confirmation matters, and a larger tau (or a floor that raises it) makes admission of null edits more likely, not less.

## Sizing a paired harness A/B (exact two-sided McNemar, alpha .05, power .80, our computation, n rounded up in steps of 5)
| discordance d | Δ=5 pp | Δ=10 pp | Δ=20 pp |
|---|---|---|---|
| 0.1 | ~340 | ~80 | not feasible (Δ>d) |
| 0.2 | ~660 | ~170 | ~40 |
| 0.3 | ~975 | ~250 | ~65 |

Local context: HARNESS-QWEN4-PROPERTY-ARMS-1 used 30 paired runs per arm with a 20 pp bar, which these sizes say is coarse; the tool-surface A/B (UFH14-TOOLS-1) should not reuse that n for smaller effects. Repeated seeds of one task are not independent items, so count tasks.

## Hardware Principles Extraction
Not applicable (evaluation methodology; no kernels). The only hardware lens: measure A/A floors separately on MI210 and EPYC 9655; do not carry one across devices (already codified by EV-GREEDY-NOISE-RECEIPT-1). RRSI/SSR/randomness results come from hosted frontier models or A100 vLLM.

## Local EPYC Grounding
- `scripts/autopilot/skill_efficacy_paired_ab.py:L291-L313 @963f0f3` — `_delta_failures`: guard rejects delta < -tau; target rejects delta <= 0 or < min_target_delta.
- same file `:L316-L455 @963f0f3` — `evaluate_partitioned_regression_gate`: `effective_tau = max(tau, noise_tau)`; floor warnings only; confirmation optional.
- same file `:L1613-L1633 @963f0f3` — the only call site found (grep of scripts/src): CLI `--preflight-json`; floor read from the JSON.
- `scripts/autopilot/paired_stats.py:L173 @963f0f3` — `mcnemar_from_vectors`, used by the skill A/B path, not by the regression gate.
- `handoffs/active/eval-tower-program.md:L256 @c887004` — EVL14 target-guard box closed; `:L331` rerun flip rate still wanted on a live accept.
- `handoffs/active/context-and-token-economy.md:L124 @c887004` — DCP-12 already requires measured flip rate before McNemar sizing.
- `handoffs/active/harness-program.md:L721-L726 @c887004` — UFH14-TOOLS-1 tool-surface A/B open.

## Derived-Actionables Ledger
| ID | Posture | Owner | Action | Reason |
|---|---|---|---|---|
| W2C-A1 | actionable | handoffs/active/eval-tower-program.md | EVL-14 target rule: require a paired exact test (reuse mcnemar_from_vectors) or at least target delta > measured A/A floor; today target_gain_within_aa_noise_floor is only a warning. | Any strictly positive target delta passes; computed null admission of one unconfirmed run is up to 0.47 (target alone) and up to 0.45 for the 3-partition gate at tau=0.05. |
| W2C-A2 | actionable | handoffs/active/eval-tower-program.md | Make aa_noise_floor (from repeated base runs, per device) and an independent confirmation required for live admission; fail closed when absent. | Both are optional (require_confirmation defaults False, aa_noise_floor defaults None) and no call site computes the floor. |
| W2C-A3 | actionable | handoffs/active/eval-tower-program.md | Add a best-ever ratchet: guard partitions compare with the best admitted score minus delta, not only the current original. | Without it, successive admissions can each regress by up to tau. |
| W2C-A4 | actionable | handoffs/active/eval-tower-program.md | Add a null (A/A) simulation test that reports the gate false-admission rate for the predeclared n, tau and discordance. | Cheap, zero inference; calibrates both EVL-14 and any ported ASSAY-style stop. |
| W2C-A5 | actionable | handoffs/active/harness-program.md | Before UFH14-TOOLS-1 live A/B, run 2+ identical-arm reruns to measure discordance d, then size exact McNemar (80% power, alpha .05): d=0.1: Δ10pp n≈80, Δ5pp n≈340; d=0.2: Δ10pp n≈170, Δ5pp n≈660. | Flip priors from the paper are suite-level only; mirrors DCP-12. |
| W2C-A6 | decline | handoffs/active/eval-tower-program.md | Do not adopt SSR racing as an admission test. | No alpha control; bound near-vacuous at its own configuration. |
| W2C-A7 | monitor | handoffs/active/harness-program.md | Protected-parent successive halving on shared batches as a budget allocator if a multi-candidate harness search is built. | No multi-candidate search is queued. |
| W2C-A8 | monitor | handoffs/active/harness-program.md | RRSI proposer-side rules (annealed edit budget, leakage critic, pruning) if an evolution loop is run. | No such loop is queued; ablation is single-run. |
| W2C-A9 | decline | handoffs/active/eval-tower-program.md | Do not copy the 2-6 pp or 9/36-run figures into local gate thresholds. | Different stack (vLLM/API), unpaired suite-level statistic. |

## Dive-Surfaced Sources
| Source (observed in text) | Bears on | Settles | Rec | Reason |
|---|---|---|---|---|
| https://github.com/google-research/rrsi | intake-3901 | Reference implementation of the selector. | decline | Rules are fully specified in App. D; port is a few lines. |
| arXiv:2411.00640 | intake-3903 | Error bars and sizing for evals (cited as Miller 2024). | decline | Exact McNemar sizing computed here already covers the local need. |


Not verified: no live inference; the gate was read, not executed; RRSI code not read.

Artifact audit: clean
