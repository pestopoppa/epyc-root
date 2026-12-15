---
schema: epyc.brief.v1
id: CJ-16-CORRELATED-ERROR-AND-AUROC-GATE-1
box_text_sha: t:ad3108e3c60710a6
author: intake
written: '2026-12-15'
accepted: owner
where:
- epyc-orchestrator:scripts/autopilot/safety_gate.py
- epyc-orchestrator:src/typed_decisions/judge_redundancy.py
- epyc-orchestrator:scripts/benchmark/ev16_rubric_judge_validity.py
approach: 'Add correlated-error diagnostics and per-criterion confidence AUROC gating to our rubric-judge and cascade evaluation
  modules so uncalibrated criteria (AUROC 0.41-0.52) cannot trigger broken confidence cascades or naive median juries.

  '
acceptance: Extended judge redundancy and EV-16 validity scripts pass targeted pytest on synthetic correlated-error and low-AUROC
  fixtures with ruff clean.
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-orchestrator:scripts/autopilot/safety_gate.py: 644e24f130db6861e39e354d90c1c9b69a2d16f9
    epyc-orchestrator:src/typed_decisions/judge_redundancy.py: 695b846b103a33d4a6cc49e6f3c592c3fec1933f
    epyc-orchestrator:scripts/benchmark/ev16_rubric_judge_validity.py: 93c6f7e919894c6f43240b7c34251e9660d731b9
---
