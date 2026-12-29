---
schema: epyc.brief.v1
id: ARC-4LEG-CONTRACT-AND-SHADOW-CONSUMER-1
box_text_sha: t:8714b71223c2eb7f
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/routing-program.md
- epyc-root:research/deep-dives/intake-20261229-arch-review/w0_assay_arc.md
- epyc-root:research/deep-dives/intake-20261229-arch-review/w1_rayline_cli_arc.md
- epyc-root:research/deep-dives/intake-20261229-arch-review/w1_rayline_sr_vllm.md
- epyc-orchestrator:src/routing/decoupled_utility.py@55d66a75c
- epyc-orchestrator:src/routing/cache_affinity.py@55d66a75c
approach: '1) Extend CapabilityEstimate and routing telemetry schemas with Rayline ARC''s four-leg token usage contract (input,
  cache_read, cache_write, output), explicit requested/selected/executing model and effort provenance, and one unified policy
  receipt across lookup and generation keeping metadata signals strictly separate from routing controls.

  2) Wire a default-off shadow consumer of rank_roles_by_utility at predispatch and transition ingress alongside an inverse-permutation
  offset/refusal/binary-shape normalizer and a retained-encoder-session state machine enforcing reconstructible history, idempotent
  retries, rebuild-on-divergence, and TTL/LRU bounds.

  3) Implement a paired offline replay harness comparing ARC-1.0 versus MOBIUS-1 Flash under identical monetary, static-prior,
  and live-prefix/load cost models with explicit price-only invariance and zero-mutation verification via pytest and check_runtime_wiring.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_arc_4leg_shadow_consumer.py
new_tests:
- tests/unit/test_arc_4leg_shadow_consumer.py
non_goals:
- Pure-CPU default-off shadow wiring and contract tests only (0 GPU, 0 CU); no live traffic rerouting or Colab training (held
  in M1).
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/routing-program.md: 933e386303cf6f0f0e76752738cc1966777ca10e
    epyc-root:research/deep-dives/intake-20261229-arch-review/w0_assay_arc.md: a09210f94438876a2c0966f89c28c24c0511f5c7
    epyc-root:research/deep-dives/intake-20261229-arch-review/w1_rayline_cli_arc.md: ec798952d28e60b60171157d814516ca747f4cc7
    epyc-root:research/deep-dives/intake-20261229-arch-review/w1_rayline_sr_vllm.md: 32ab531a1d3fd7abf091ef7353520dc73a2c337a
    epyc-orchestrator:src/routing/decoupled_utility.py@55d66a75c: 64cef37718cc5e223b2992b57eb485d6f88d1cb7
    epyc-orchestrator:src/routing/cache_affinity.py@55d66a75c: 8459eff073c9a923689ed567c69fa0ef4920eaa8
---
