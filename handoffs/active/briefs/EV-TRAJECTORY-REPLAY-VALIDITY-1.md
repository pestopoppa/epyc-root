---
schema: epyc.brief.v1
id: EV-TRAJECTORY-REPLAY-VALIDITY-1
box_text_sha: t:a6ab8c2aabca82de
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/autopilot-program.md
- epyc-root:research/deep-dives/intake-20261229-arch-review/w0_replay_gap.md
- epyc-orchestrator:src/autopilot_core/selective_replay.py@55d66a75c
approach: '1) Extend journal row inspection in src/autopilot_core/selective_replay.py so plan_selective_replay checks descendant/delegated
  role sets, tool-invocation role traces, fork-state digests, and message-prefix hashes in addition to top-level route.

  2) Harden merge_selective_replay_results canary divergence checks so any mismatch in descendant role traces, tool observations,
  or prefix hashes triggers a fail-closed fallback to full evaluation of reused questions.

  3) Add deterministic unit fixtures simulating multi-step REPL tool mutations that leave top-level route identical while
  diverging post-fork, verifying fail-closed full-eval fallback alongside preserved savings on genuinely untouched single-role
  records.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_selective_replay.py
new_tests:
- tests/unit/test_selective_replay.py
non_goals:
- Pure-CPU screening safeguard only (0 GPU, 0 CU); never relax screening-versus-promotion boundaries.
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/autopilot-program.md: 3df66bdaf04f98f650180c043412ab4c9b8ce627
    epyc-root:research/deep-dives/intake-20261229-arch-review/w0_replay_gap.md: 663c674e7638205e644acdebf396b04e22fb5401
    epyc-orchestrator:src/autopilot_core/selective_replay.py@55d66a75c: dd9e4b239c0fa9f805937f147701a0689f8d728f
---
