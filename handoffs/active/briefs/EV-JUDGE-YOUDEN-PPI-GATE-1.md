---
schema: epyc.brief.v1
id: EV-JUDGE-YOUDEN-PPI-GATE-1
box_text_sha: t:2faef928c63638c8
author: intake
written: '2026-12-15'
accepted: owner
where:
- epyc-orchestrator:scripts/autopilot/safety_gate.py
- epyc-orchestrator:scripts/autopilot/experiment_journal.py
approach: 'Implement Youden''s J gate reliability check and PPI++ gold-anchored debiased pass-rate estimation to detect and
  correct optional-stopping pass-rate inflation in retry-until-PASS judge loops.

  '
acceptance: Targeted pytest + ruff pass on synthetic judge-gated optional-stopping fixtures (recovering true success rate
  cleanly) and audit receipt logs J and naive-vs-PPI++ delta on local gold-labeled runs.
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-orchestrator:scripts/autopilot/safety_gate.py: 644e24f130db6861e39e354d90c1c9b69a2d16f9
    epyc-orchestrator:scripts/autopilot/experiment_journal.py: a4f5eb0fa0329690b9f0f727b9be7f8d03196299
---
