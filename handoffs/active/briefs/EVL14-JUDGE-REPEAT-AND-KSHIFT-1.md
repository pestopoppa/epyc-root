---
schema: epyc.brief.v1
id: EVL14-JUDGE-REPEAT-AND-KSHIFT-1
box_text_sha: t:5c0e5ca34f856dff
author: intake
written: '2026-12-15'
accepted: owner
where:
- epyc-orchestrator:scripts/autopilot/safety_gate.py
approach: 'Extend our judge validity gate beyond K=2 AB/BA swaps to measure identical-repeat jitter, K>=3 cyclic permutations,
  and paired output-cap/truncation symmetry so budget-cap shifts cannot masquerade as model quality gains.

  '
acceptance: Updated judge validity checks pass targeted pytest across AA-repeat, K>=3 cyclic, and mismatched-cap synthetic
  fixtures with ruff clean.
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-orchestrator:scripts/autopilot/safety_gate.py: 644e24f130db6861e39e354d90c1c9b69a2d16f9
---
