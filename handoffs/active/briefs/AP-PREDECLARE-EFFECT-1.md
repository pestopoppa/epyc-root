---
schema: epyc.brief.v1
id: AP-PREDECLARE-EFFECT-1
box_text_sha: t:9b5536e45e3a5e2f
author: intake
written: '2026-12-14'
accepted: owner
where:
- epyc-orchestrator:scripts/autopilot/experiment_journal.py
approach: 'Extend the AutoPilot journal schema so every proposed edit logs its target metric and predicted directional delta
  prior to evaluation, then compute post-gate prediction calibration over historical E23 trial logs.

  '
acceptance: Updated journal writer and backward-compatible reader pass targeted pytest + ruff clean on persisted E23 replay
  fixtures with calibration report generated.
non_goals: []
tier: local
grounded:
  at: '2026-12-14'
  blobs:
    epyc-orchestrator:scripts/autopilot/experiment_journal.py: a4f5eb0fa0329690b9f0f727b9be7f8d03196299
---
