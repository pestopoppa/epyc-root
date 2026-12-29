---
schema: epyc.brief.v1
id: RTG-TRAJECTORY-OPE-AND-BRANCH-SCHEMA-1
box_text_sha: t:631fdbc472aeb9d7
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/routing-program.md
- epyc-root:research/deep-dives/intake-20261229-arch-review/w0_replay_gap.md
- epyc-root:research/deep-dives/intake-20261229-arch-review/w1_cascade_replay.md
- epyc-orchestrator:src/routing/propensity_ope.py@55d66a75c
- epyc-orchestrator:scripts/routing/eval_routing_ope.py@55d66a75c
approach: '1) Extend PropensityRecord and OffPolicyEvaluator in src/routing/propensity_ope.py to track episode_id, explicit
  target-action trajectory support coverage distinct from binary single-step overlap, fail-closed unevaluable flags when deterministic
  out-of-band policies disagree, and episode-clustered block bootstrap confidence intervals.

  2) Implement MIT replay-gap diagnostic metrics (action edit distance, first-divergence step, and replay-stitch fidelity)
  and validate them offline against a pinned CC-BY-4.0 subset of ashritha0907/replay-gap-trajectories@3f3e9f54 as a data-only
  fixture.

  3) Define a versioned branched-capture schema recording frozen container/tool state digests, message-prefix hashes, endpoint/model
  config identity, and per-step rollout token/wall-clock costs to feed S0''s open DM-REPLAY-GAP-BRANCHING-EVAL-1 harness.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_propensity_ope.py
new_tests:
- tests/unit/test_propensity_ope.py
non_goals:
- Pure-CPU offline OPE and schema hardening only (0 GPU, 0 CU); live branching rollouts stay owned by DM-REPLAY-GAP-BRANCHING-EVAL-1.
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/routing-program.md: 933e386303cf6f0f0e76752738cc1966777ca10e
    epyc-root:research/deep-dives/intake-20261229-arch-review/w0_replay_gap.md: 663c674e7638205e644acdebf396b04e22fb5401
    epyc-root:research/deep-dives/intake-20261229-arch-review/w1_cascade_replay.md: d10e29550fe7e3e93abe8890999bce8a34fb871a
    epyc-orchestrator:src/routing/propensity_ope.py@55d66a75c: 3d17e20dda7fa23705d4189f5e76ce35fdbcb604
    epyc-orchestrator:scripts/routing/eval_routing_ope.py@55d66a75c: d53b9a07a11b83f791c37448b44885d4566be807
---
