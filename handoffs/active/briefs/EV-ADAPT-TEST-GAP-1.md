---
schema: epyc.brief.v1
id: EV-ADAPT-TEST-GAP-1
box_text_sha: t:5e776134468f3e7b
author: intake
written: '2026-12-14'
accepted: owner
where:
- epyc-orchestrator:scripts/autopilot/safety_gate.py
approach: 'Pair adaptation-split gains against zero-overlap sealed held-out scores for each accepted E23 configuration champion
  so overfitting wins are surfaced before promotion.

  '
acceptance: Held-out transfer gap reporter runs over E23 champion checkpoints, flags non-transferring candidates, and passes
  targeted pytest + ruff clean.
non_goals: []
tier: local
grounded:
  at: '2026-12-14'
  blobs:
    epyc-orchestrator:scripts/autopilot/safety_gate.py: 644e24f130db6861e39e354d90c1c9b69a2d16f9
---
