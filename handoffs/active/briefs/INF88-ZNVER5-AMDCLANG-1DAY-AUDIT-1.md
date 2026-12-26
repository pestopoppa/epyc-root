---
schema: epyc.brief.v1
id: INF88-ZNVER5-AMDCLANG-1DAY-AUDIT-1
box_text_sha: t:e43b01399265a636
author: intake
written: '2026-12-26'
accepted: owner
where:
- epyc-root:handoffs/active/amd-upstream-contribution.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_gcc_misc.md
approach: '1) Run a strictly time-boxed 1-day disassembly and microbenchmark audit across GCC, Clang, and AOCC under -march=znver5
  checking gather lowering, reduction reassociation, and 256-bit/masked stores.

  2) Compare ROCm 6.2 vs newer AMD clang codegen on gfx90a hot kernels for VGPR/AGPR pressure and launch_bounds regressions.

  3) Package any confirmed >=2% regression as a minimized standalone INF-88 upstream reproducer, or close cleanly below 2%.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_inf88_znver5_amdclang_audit.py
new_tests:
- tests/test_inf88_znver5_amdclang_audit.py
non_goals:
- Do not exceed the 1-day time-box or file unminimized full-repo compiler bug reports.
tier: luna
grounded:
  at: '2026-12-26'
  blobs:
    epyc-root:handoffs/active/amd-upstream-contribution.md: f7b6c0f4c4df124859d9e0870e44dbc3e5ded8a7
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_gcc_misc.md: 2c6ce3c4aa978c09ed7974f94fbbd02077a1fcf0
---
