---
schema: epyc.brief.v1
id: RTG-CASCADE-GAMMA-MIX-AND-LAMBDA-STOP-1
box_text_sha: t:4dda5b9a38a0378d
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/routing-program.md
- epyc-root:research/deep-dives/intake-20261229-arch-review/w0_boute_cascade.md
- epyc-root:research/deep-dives/intake-20261229-arch-review/w1_cascade_replay.md
- epyc-orchestrator:src/routing/decoupled_utility.py@55d66a75c
- epyc-orchestrator:src/routing/propensity_ope.py@55d66a75c
- epyc-orchestrator:src/verification/deterministic_cascade.py@55d66a75c
approach: '1) Implement a default-off Theorem-1 gamma-mixing tie-set adapter over rank_roles_by_utility with lambda in R+,
  gamma in [0, 1], unified sign polarity across router and cascade conventions, binary-search lambda calibration to hit target
  mean latency budgets within 2%, and exact marginal propensity emission into PropensityLogger.

  2) Build an offline Theorem-2/3 lambda-aware expected-max supermodel stopping evaluator for fast_worker_gate and post_specialist
  edges combining calibrated MOBIUS/DM-LoRA probabilities with DeterministicVerifierCascade post-hoc outcomes.

  3) Enforce strict split-fold calibration between quality estimation and lambda tuning, include a variance-units sanity fixture,
  and verify byte-identical flag-off behavior via pytest and check_runtime_wiring.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_cascade_gamma_mix_lambda_stop.py
new_tests:
- tests/unit/test_cascade_gamma_mix_lambda_stop.py
non_goals:
- Pure-CPU offline adapters and replay only (0 GPU, 0 CU); no live threshold changes without operator approval.
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/routing-program.md: 933e386303cf6f0f0e76752738cc1966777ca10e
    epyc-root:research/deep-dives/intake-20261229-arch-review/w0_boute_cascade.md: 0a42154694b9cbc7ba2be4c1e6aca48093e35eac
    epyc-root:research/deep-dives/intake-20261229-arch-review/w1_cascade_replay.md: d10e29550fe7e3e93abe8890999bce8a34fb871a
    epyc-orchestrator:src/routing/decoupled_utility.py@55d66a75c: 64cef37718cc5e223b2992b57eb485d6f88d1cb7
    epyc-orchestrator:src/routing/propensity_ope.py@55d66a75c: 3d17e20dda7fa23705d4189f5e76ce35fdbcb604
    epyc-orchestrator:src/verification/deterministic_cascade.py@55d66a75c: 5baf26feee197f50305e1df13a4ca81926ac96e8
---
