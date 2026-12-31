---
schema: epyc.brief.v1
id: GDN-MAMBAMOLT-AND-GHOSTCAKE-SCREEN-1
box_text_sha: t:8cbb5da03294447f
author: intake
written: '2026-12-31'
accepted: owner
where:
- epyc-root:handoffs/active/cpu-decode-roofline-program.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w0_mambamolt_ghostcake.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w1_mambamolt_optiq_codex.md
approach: '1) Author a standalone NumPy/PyTorch host-side simulator exercising factorized low-rank recurrent state updates
  (half-precision stochastic-rounded factors with single-precision singular values and readout-first projections) against
  full-precision reference traces across multiple random seeds, automatically rejecting optional rank-warming whenever unstable
  heads rise above one percentage point.

  2) Derive an analytical PCIe-and-DRAM transfer model contrasting active per-token bytes touched against total recurrent
  footprint to locate the break-even context and batch thresholds for host-resident state updates on our EPYC-plus-MI210 topology.

  3) Cover matrix orthogonality, numerical error bounds, and transfer-cost monotonicity with deterministic unit tests and
  archive the feasibility memo.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_gdn_mambamolt_ghostcake_screen.py
new_tests:
- tests/test_gdn_mambamolt_ghostcake_screen.py
non_goals:
- Pure-CPU zero-CU offline feasibility screen only; do not start C++/HIP implementation before GO triggers.
tier: sol
grounded:
  at: '2026-12-31'
  blobs:
    epyc-root:handoffs/active/cpu-decode-roofline-program.md: b7057fc9279838ca435328fc22b9d365bb4128ac
    epyc-root:research/deep-dives/intake-20261231-dec31/w0_mambamolt_ghostcake.md: 805c132b732438dd28abcc42835b269afa5fc00e
    epyc-root:research/deep-dives/intake-20261231-dec31/w1_mambamolt_optiq_codex.md: 28705cae0caee6d915c734009f2fcb5ca793644d
---
