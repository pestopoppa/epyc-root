---
schema: epyc.brief.v1
id: RTG-RASC-REVERSIBILITY-SHADOW-GATE-1
box_text_sha: t:33733d144a5d9c29
author: intake
written: '2026-12-31'
accepted: owner
where:
- epyc-root:handoffs/active/routing-program.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w0_routing_arb_rasc_stitch.md
approach: '1) Add a feature-flagged policy wrapper right after schema validation in our typed tool-effect registry that inspects
  each proposed action''s declared side-effect tier and partitions read-only queries from state-mutating or external operations.

  2) When a lightweight worker emits a non-read or unclassified invocation, record a structured shadow-deferral telemetry
  event pointing to the primary tier and attach the destructive-tool halt reason without blocking or modifying active live
  traffic.

  3) Run an offline replay script over historical multi-turn agent logs to quantify how often mutating calls would have escalated,
  verifying fail-closed defaults on missing contract entries via unit tests.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_rtg_rasc_reversibility_shadow_gate.py
new_tests:
- tests/unit/test_rtg_rasc_reversibility_shadow_gate.py
non_goals:
- Default-off shadow gate and offline trace replay only; zero live serving change.
tier: sol
grounded:
  at: '2026-12-31'
  blobs:
    epyc-root:handoffs/active/routing-program.md: 86cc4d29947850c720b459f0b275d87458085bef
    epyc-root:research/deep-dives/intake-20261231-dec31/w0_routing_arb_rasc_stitch.md: 8de56c69ab0879953f2b3c8ff5f6fd881215ee0f
---
