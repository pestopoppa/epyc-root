---
schema: epyc.brief.v1
id: DS41-VERIFY-0-SPECFIT-AUDIT-1
box_text_sha: t:f48af7513fbfecaf
author: intake
written: '2026-12-04'
accepted: owner
where:
- epyc-root:scripts/emergency_serve.py
approach: 'Replace K=min(n_max,n_costs-1) silent truncation and clamped c4 logging with strict depth-keyed table validation
  and full d=0..K renewal-rate search; add unit tests for missing/NaN/non-positive tables, depth-4 winner, d=0 sunk draft
  latency, LLAMA_SPEC_EXACT modes, pinned chat-template dates, and DS41-CONF.1 survival/entropy/temp-scaling metrics.

  '
acceptance: Unit tests pass covering fail-closed SpecFit table validation, depth-4 winning synthetic selection, explicit d=0
  sunk-draft accounting, LLAMA_SPEC_EXACT mode audit, pinned chat-template dates, and DS41-CONF.1 survival/temperature/entropy
  calibration fixtures (zero frozen v11 mutation).
non_goals: []
tier: local
grounded:
  at: '2026-12-04'
  blobs:
    epyc-root:scripts/emergency_serve.py: 60d1f49bac4c77abf1de569fe383fcf526bb7d3e
---
