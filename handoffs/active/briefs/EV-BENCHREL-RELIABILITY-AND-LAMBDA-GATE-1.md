---
schema: epyc.brief.v1
id: EV-BENCHREL-RELIABILITY-AND-LAMBDA-GATE-1
box_text_sha: t:7c8c27070a8b5e56
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/eval-tower-program.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k0_bench_rsi_trinity.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k1_bench_trinity_occ.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k2_occ_bench_forms.md
- epyc-orchestrator:scripts/autopilot/ap55_shadow_review.py@ecc70ee5e
approach: '1) Implement the closed-form variance-component estimator in Python handling balanced, incomplete, zero-residual,
  and degenerate score matrices while generating prefix reliability curves and optimal binary sub-benchmark selections.

  2) Enforce strict data-split boundaries so item selection runs solely on calibration strata while sealed evaluation locks
  remain read-only.

  3) Cross-check numerical precision against golden reference outputs across interior and corner cases, replay equal-cost
  subset selection versus random sampling on historical trial matrices, and verify clean pytest and lint runs.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_ev_benchrel_reliability_lambda_gate.py
new_tests:
- tests/unit/test_ev_benchrel_reliability_lambda_gate.py
non_goals:
- Never touch or tune on live holdout locks; pure CPU diagnostics only.
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/eval-tower-program.md: 922b1e926bf62d9385ee1f6538ec906e0394ace0
    epyc-root:research/deep-dives/intake-20261229-dec29/k0_bench_rsi_trinity.md: 4c7cdc5171c0a9e5cd0699ce5a357670fc83cc78
    epyc-root:research/deep-dives/intake-20261229-dec29/k1_bench_trinity_occ.md: b18afbaa55dd43ec1149365418a6a0eef48794db
    epyc-root:research/deep-dives/intake-20261229-dec29/k2_occ_bench_forms.md: 36ec1567153847e479eebf2d5465ccf5d1261a3d
    epyc-orchestrator:scripts/autopilot/ap55_shadow_review.py@ecc70ee5e: 5d78c883d8a029fafb96857e78b390c15aa8612b
---
