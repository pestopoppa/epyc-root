# W2E: Sparse OPD theory and failure modes

Entries: intake-3668 ([Distillation with Errors](https://arxiv.org/abs/2611.27131v1), DWE), intake-3669 ([Escaping the KL Agreement Trap](https://arxiv.org/abs/2606.09471v1), KAT), both expanded from intake-3645 (DWC). Lane head `5f735f71884b8264fe1e19ae07d430ff69336808`. Both retained HTML text files read in full; source claims are author-reported, not local measurements. No training or implementation was run.

## Verdict

DWE is an unbiased sparse **backward-gradient alternative** for full-vocabulary forward KL, but is not a drop-in equivalent to DWC's restricted-forward-KL cost model. KAT exposes an important weakness in interpreting local KL as correctness, but does not invalidate DWC's independently measured benchmark scores or establish that DWC encountered the trap. No immediate EPYC weight-distillation build or run is justified by the inspected consumer state. Retain both as monitor/knowledge, with explicit reopening conditions below.

## Sparse unbiased gradients versus DWC

At fixed context and weights, forward-KL logit gradient is `p - q` and sums to zero. DWE splits its positive and negative mass, samples paired coordinates with equal opposite weights, and averages K pairs; its expected logit and parameter gradients equal the exact dense gradients. Geometry-aware shared-quantile pairing and stratification reduce variance, with at most 2K rows per position. Its proof is conditional on the exact dense gradient and fixed state; it does not make an Adam update, a training trajectory, or an end-to-end rollout objective unbiased. Noise and nonlinear optimizer behavior still matter. The paper also derives reverse-KL gradients and evaluates reverse-KL OPD.

DWC instead normalizes both distributions on a sampled candidate set, avoiding full teacher and learner projections at supervised positions; its expected restricted gradient is not generally full forward KL (see D09). DWE requires the exact full-vocabulary gradient and therefore full distribution information, then sparsifies the output-head backward products. It cannot inherit DWC's teacher-projection savings without a new estimator and proof. This tradeoff is material on EPYC: compare total generation, teacher, projection, optimizer, communication and memory, not just sparse row counts.

DWE reports 63.5% and 57.9% lower hidden-state and output-weight gradient MSE than importance sampling at equal budget. Off-policy uses three Qwen teacher/student pairs, 80M FineWeb-Edu tokens, one H100, and excludes cached-teacher construction. For OPD the paper reports 1.96–2.20x output-head speedup but only 1.53% mean update-time reduction across three seeds: generation and teacher dominate. These are source results, not MI210 forecasts; optimizer and allocation overhead must be measured locally. Source code is cited but not inspected.

## Does agreement collapse undercut DWC?

KAT identifies sustained low reverse KL on potentially corrupted student prefixes, where teacher and student can agree locally without repairing the error. This makes KL agreement alone an unreliable proxy for successful reasoning. Its SVD projection is alignment with the eventual training update, not independent proof of utility or ground-truth correctness; persistent low KL is a heuristic that can also cut benign reasoning. KAT's unweighted stopping changes which trajectories and tokens train the model, even though its per-token loss is unchanged. Online teacher scoring and KV-cache maintenance are real system costs, especially against a batched or deferred teacher baseline.

The authors report, averaged over Qwen3-1.7B-Base and 4B-Base students with Qwen3-8B teacher and four math benchmarks, avg@k 30.27 to 31.08 and pass@k 54.74 to 56.62, with mean rollout length 1480 to 596; three training seeds. The headline 2.66% and 3.43% are relative improvements, not percentage points. Their reverse-KL approximation uses top-64 plus a tail bucket; reported ~0.5% loss error does not prove gradient accuracy or transfer to DWC's candidate-only forward KL. The paper reports fixed-prefix and random controls, but no direct DWC comparison; its math-only domain and A800 setup limit transfer.

DWC reports held-out task accuracy, not solely KL, so a low-KL trap cannot by itself overturn its observed score. It does motivate logging errors, low-KL segments and subsequent correctness and comparing full and stopped trajectories. D09 already identifies DWC's single training seed and confounded forward-vs-reverse loss, stopping, and rollout reuse: KAT adds a possible mechanism, not evidence that any particular DWC gain or loss was caused by collapse. Neither KAT nor STOPD is established as universally preferable.

## EPYC consumer check

Inspected lane `handoffs/active/` search and D09: routing-program's LRC projection is frozen and its Phase 3 distillation was skipped; speculative-decoding explicitly gates OPSD on a local LoRA campaign. Long-context-program has a real **gated prospective** LSA-MOE-1 teacher-capture and distillation pilot after 27B quality and fast-path gates, but its attention-routing objective is not an active vocabulary OPD trainer; these papers do not justify adding a dependency to that gate. SkillBank and knowledge distillation are textual/memory consumers, not model-output-head training. This is a scoped search, not proof no future consumer exists. Build and port costs are unknown, not grounds for dismissing either source.

## Derived-actionables ledger

| ID | Disposition | Trigger and smallest useful follow-through |
|---|---|---|
| W2E-A1 | monitor | When a compatible weight-distillation consumer opens, first verify DWE expectation and gradient variance on frozen minibatches; compare dense full forward KL, DWE with the same loss, and DWC restricted forward KL using matched rollouts, seeds, quality, wall time and peak memory. DWE needs exact full teacher/student distributions. |
| W2E-A2 | monitor | When an OPD consumer opens, compare full rollout, length-matched random/fixed truncation and KAT, plus DWC/STOPD where applicable, with the same loss and comparable budgets; account for online teacher scoring. Freeze inputs and baseline, retain per-item outputs and complete error/invalid/abstention denominators, use a held-out window and predeclare stop/promotion rules. |
| W2E-A3 | knowledge-only | Do not use low KL as correctness evidence or assert DWC failure; track segment onset, prefix error, final outcome and false early-stop cases in any future evaluation. |

## Dive-surfaced sources (not read)

- [dwe-lab/DWE](https://github.com/dwe-lab/DWE): implementation cited by DWE.
- [Learning to Foresee](https://arxiv.org/abs/2605.11739): cited by KAT for update-trajectory analysis.
- [Fast and Effective On-Policy Distillation from Reasoning Prefixes](https://arxiv.org/abs/2602.15260): prefix-only comparison context.
- [Rethinking On-Policy Distillation](https://arxiv.org/abs/2604.13016): OPD phenomenology cited by KAT.

## Anchors and audit

Eight anchors (four per entry) were verified against retained raw source artifacts with `build_verified_anchor`; verification confirms quotation provenance, not experimental truth. No `anchor_mark` was written. Credibility 1/6 each: recent preprint; peer review, independent corroboration and author authority not established. Handoffs unchanged; no independent contradiction search or local performance reproduction was performed.

Artifact audit: clean
