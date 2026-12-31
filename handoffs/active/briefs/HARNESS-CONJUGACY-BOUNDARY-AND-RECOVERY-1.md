---
schema: epyc.brief.v1
id: HARNESS-CONJUGACY-BOUNDARY-AND-RECOVERY-1
box_text_sha: t:e5765a5412e9e76d
author: intake
written: '2026-12-31'
accepted: owner
where:
- epyc-root:handoffs/active/harness-program.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w0_harness_conj_a.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w0_harness_conj_b.md
approach: '1) Inspect the Python AST execution sandbox and tool-dispatch middleware to map every mutable object reachable
  by generated agent code, verifying that host-level limits, rate budgets, and security controls live strictly in read-only
  outer state with negative mutation tests.

  2) Design a minimal serialization envelope combining interpreter state and typed payload metadata into a single save/restore
  checkpoint structure aligned to recorded execution branch points for deterministic trace replay.

  3) Write regression tests ensuring round-trip serialization preserves encoder identity and reuses previously committed tool
  side effects identically across replay runs.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_harness_conjugacy_boundary_recovery.py
new_tests:
- tests/unit/test_harness_conjugacy_boundary_recovery.py
non_goals:
- Zero Lean 4 proof re-verification; pure-CPU contract hardening and unit tests only.
tier: sol
grounded:
  at: '2026-12-31'
  blobs:
    epyc-root:handoffs/active/harness-program.md: b0b0ec42a114d98c71e6c3bd36df529ea23640f1
    epyc-root:research/deep-dives/intake-20261231-dec31/w0_harness_conj_a.md: 22885420358982f31047532d21a15da6da204da5
    epyc-root:research/deep-dives/intake-20261231-dec31/w0_harness_conj_b.md: 9badf91efbcf5aefb981074fdbc22d5496808362
---
