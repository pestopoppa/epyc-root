---
schema: epyc.brief.v1
id: INF-ROLE-TIER-LATENCY-DB-1
box_text_sha: t:7f378f8a44b3c518
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/routing-program.md
- epyc-root:research/deep-dives/intake-20261229-arch-review/w0_boute_cascade.md
- epyc-orchestrator:src/routing/decoupled_utility.py@55d66a75c
approach: '1) Run a bounded post-soak concurrency sweep across live v14.2.3 role tiers (gpu0, gpu1, cpu) for concurrent request
  depths 1 through 8, measuring P50 and P95 prefill/decode latency distributions into a compact, versioned JSON lookup database.

  2) Wire an optional interpolated lookup path into HardwareCostModel.expected_latency_ms (defaulting cleanly back to static
  speed profiles whenever a cell is absent) to replace the coarse linear busy >= total queueing approximation.

  3) Validate prediction accuracy against held-out contention traces, confirming lower P95 latency MAE than the linear baseline
  plus passing unit tests for missing-cell fallback and monotonicity.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_role_tier_latency_db.py
new_tests:
- tests/unit/test_role_tier_latency_db.py
non_goals:
- 0.00 CU Colab; bounded local sweep only during an open post-soak inference window without modifying sealed server binaries.
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/routing-program.md: 933e386303cf6f0f0e76752738cc1966777ca10e
    epyc-root:research/deep-dives/intake-20261229-arch-review/w0_boute_cascade.md: 0a42154694b9cbc7ba2be4c1e6aca48093e35eac
    epyc-orchestrator:src/routing/decoupled_utility.py@55d66a75c: 64cef37718cc5e223b2992b57eb485d6f88d1cb7
---
