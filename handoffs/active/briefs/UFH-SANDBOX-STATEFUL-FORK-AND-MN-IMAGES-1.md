---
schema: epyc.brief.v1
id: UFH-SANDBOX-STATEFUL-FORK-AND-MN-IMAGES-1
box_text_sha: t:eac2853e9c4a1630
author: intake
written: '2026-12-30'
accepted: owner
where:
- epyc-root:handoffs/active/harness-program.md
- epyc-root:handoffs/active/routing-program.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_rsigalaxy_inlines.md
approach: '1) Add deterministic filesystem/workspace checkpoint, restore, and fork primitives to src/cua/linux_sandbox_harness.py
  and src/repl_environment/exec_sandbox.py reusing BranchCaptureRecord and CUA generation counters to feed open DM-REPLAY-GAP-BRANCHING-EVAL-1.

  2) Extend CUA workspace manifest schemas to compose independently pinned task-environment and agent-harness image layers
  (M+N composition) with read-only dataset mounts and unchanged tool restrictions.

  3) Add targeted pytest verifying post-fork state isolation, deterministic rollback, and manifest layer digest validation.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_ufh_sandbox_stateful_fork_mn_images.py
new_tests:
- tests/unit/test_ufh_sandbox_stateful_fork_mn_images.py
non_goals:
- Pure-CPU local sandbox engineering only; zero external cloud sandbox dependency.
tier: sol
grounded:
  at: '2026-12-30'
  blobs:
    epyc-root:handoffs/active/harness-program.md: 13ce049e48292a0ab3e2a1e3a6e4b9068a20bf3f
    epyc-root:handoffs/active/routing-program.md: ba04c51ac67c53ae0ea909e1ba06a49d7e64e0bd
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_rsigalaxy_inlines.md: 72415fcc5d1c56d31eea52db38062761f507e4cb
---
