---
schema: epyc.brief.v1
id: RTG-R2ROUTER-LENGTH-COMPLIANCE-AND-PCHIP-1
box_text_sha: t:eb272d094a6a9cb0
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/routing-program.md
- epyc-root:research/deep-dives/intake-20261229-arch-review/w1_kairos_r2router.md
- epyc-orchestrator:src/routing/decoupled_utility.py@55d66a75c
- epyc-orchestrator:src/routing/effort_controller.py@55d66a75c
approach: '1) Execute a bounded 200-prompt WAL compliance probe across live v14.2.3 quantized roles requesting explicit output
  token budgets {50, 100, 200, 500, 1000} and certified effort levels, logging actual token counts, <=1.1x budget compliance
  rate, and judge-scored quality per cell.

  2) Evaluate the hard empirical gate: if fewer than two roles achieve >=75% compliance, halt immediately and publish the
  non-compliance heatmap receipt so no dead-end routing code is added.

  3) If >=2 roles pass compliance, add a default-off 6-anchor PCHIP quality-vs-budget curve extension to CapabilityEstimate
  and joint (role, budget) ranking in rank_roles_by_utility with unit tests verifying interpolation monotonicity and byte-identical
  flag-off behavior.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_r2router_compliance_pchip.py
new_tests:
- tests/unit/test_r2router_compliance_pchip.py
non_goals:
- 0.00 CU Colab; hard empirical stop if local quantized GGUF roles fail >=75% budget compliance.
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/routing-program.md: 933e386303cf6f0f0e76752738cc1966777ca10e
    epyc-root:research/deep-dives/intake-20261229-arch-review/w1_kairos_r2router.md: 125c40c636a9cc7a93254b9755cd74a8542d83c5
    epyc-orchestrator:src/routing/decoupled_utility.py@55d66a75c: 64cef37718cc5e223b2992b57eb485d6f88d1cb7
    epyc-orchestrator:src/routing/effort_controller.py@55d66a75c: fefc9ca9b15e21d59f4c58c2283e9337dd2fe0b3
---
