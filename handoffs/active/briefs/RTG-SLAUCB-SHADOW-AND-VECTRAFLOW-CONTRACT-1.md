---
schema: epyc.brief.v1
id: RTG-SLAUCB-SHADOW-AND-VECTRAFLOW-CONTRACT-1
box_text_sha: t:ea4116a4102a94a7
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/routing-program.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k0_hapc_slaucb_provgauge.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k1_hapc_slaucb_prov.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k0_msgboard_vectraflow.md
- epyc-orchestrator:src/routing/lrc1_routing_policy.py@ecc70ee5e
- epyc-orchestrator:src/routing/cache_affinity.py@ecc70ee5e
approach: '1) Implement a rank-one inverse-covariance contextual bandit module tracking multi-metric confidence bounds across
  quality, deadline adherence, token spend, and completion reliability, wired behind an opt-out shadow flag and timed on a
  single host core.

  2) Define a typed streaming-monitor schema and crash-safe adapter parsing archived telemetry feeds to emit advisory routing
  alerts without ever overriding hard modality or context-length constraints.

  3) Replay historical routing logs to compute paired SLA-violation confidence intervals against the mean baseline, backed
  by unit tests and static lint verification.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_rtg_slaucb_shadow_vectraflow.py
new_tests:
- tests/unit/test_rtg_slaucb_shadow_vectraflow.py
non_goals:
- Keep SLA-UCB strictly default-OFF shadow only; never bypass explicit-role/vision/long-context guards.
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/routing-program.md: 09712ab3c59933f0c0536da96b7d9e8d9e45b10f
    epyc-root:research/deep-dives/intake-20261229-dec29/k0_hapc_slaucb_provgauge.md: a9ed0cef8b028cb74fe2190d4dac0d656888df0b
    epyc-root:research/deep-dives/intake-20261229-dec29/k1_hapc_slaucb_prov.md: 46cd87510b9e18f29542dab9e20c52804f6ce0b8
    epyc-root:research/deep-dives/intake-20261229-dec29/k0_msgboard_vectraflow.md: f0157ed10dcd6667ea3b5e93ae7c67d8324e2862
    epyc-orchestrator:src/routing/lrc1_routing_policy.py@ecc70ee5e: 626993904f0523c019e504fa95d1b8488ef81b46
    epyc-orchestrator:src/routing/cache_affinity.py@ecc70ee5e: 298f965bb53f7a944c13f0073cb100d95b529313
---
