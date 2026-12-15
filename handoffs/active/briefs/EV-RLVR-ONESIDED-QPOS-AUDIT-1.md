---
schema: epyc.brief.v1
id: EV-RLVR-ONESIDED-QPOS-AUDIT-1
box_text_sha: t:8b0a89ed1d785026
author: intake
written: '2026-12-15'
accepted: owner
where:
- epyc-orchestrator:scripts/autopilot/safety_gate.py
approach: 'Update rlvr_tiers calibration diagnostics to separate falsifiable negative verifications from unlabeled passes
  and quantify verifier false-positive rate q_pos on gold subsets before any future policy optimization consumes tier labels.

  '
acceptance: One-sided rlvr_tiers q_pos calibration diagnostic passes targeted pytest + ruff clean over persisted tier logs
  with zero Colab G4-h spent.
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-orchestrator:scripts/autopilot/safety_gate.py: 644e24f130db6861e39e354d90c1c9b69a2d16f9
---
