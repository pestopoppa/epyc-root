---
schema: epyc.brief.v1
id: HR-COMPACTION-AUTHORITY
box_text_sha: t:e8c774b332676504
author: intake
written: '2026-11-28'
accepted: auto
where:
- epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3042.md
- epyc-orchestrator:src/graph/approval_gate.py@59a1d469
- epyc-orchestrator:src/tool_policy.py@59a1d469
approach: 'Root 1f30474ac. epyc-orchestrator 59a1d469 src/graph/compaction.py, src/graph/approval_gate.py, src/tool_policy.py
  and their tests. Trace trusted user turns from ingress to approval after compaction and resume, then exercise inert fixtures
  for exact content, order, provenance and completeness.

  The local compactor produces model-facing derived text. Its existence establishes neither a vulnerability nor a guarantee
  about authorization input. Direct policy, persisted resume and delegated tools are distinct consumers.

  Use a frozen benign action/permission matrix with a trusted original projection and unmodified baseline. Cover missing,
  duplicated and reordered entries, derived summaries and delegated records without executing external actions. Compare every
  allow/deny/abstain and record failures; hold out resume sessions. If all consumers already enforce the contract, cite the
  binding tests and close. Otherwise repair the narrowest trust-boundary consumer before any live activation.

  '
acceptance: HR-COMPACTION-AUTHORITY.json contains the pinned incumbent, inputs, per-item outcomes, missing cases and disposition
  under the acceptance conditions above.
non_goals: []
tier: local
grounded:
  at: '2026-11-28'
  blobs:
    epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3042.md: 637e4ca6407dbae27816d241dd7fc7d29ace01d5
    epyc-orchestrator:src/graph/approval_gate.py@59a1d469: efc74da06fc49a5902f71f169285dc37e5a2f2c3
    epyc-orchestrator:src/tool_policy.py@59a1d469: 0035f21190a50e24a6caec394d4d1a7d2e1a618d
---
