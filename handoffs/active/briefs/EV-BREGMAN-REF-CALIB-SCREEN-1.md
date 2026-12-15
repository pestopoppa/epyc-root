---
schema: epyc.brief.v1
id: EV-BREGMAN-REF-CALIB-SCREEN-1
box_text_sha: t:2be265963adcbe53
author: intake
written: '2026-12-15'
accepted: owner
where:
- epyc-orchestrator:scripts/autopilot/safety_gate.py
- epyc-orchestrator:src/typed_decisions/judge_redundancy.py
approach: 'Implement the sparse CPU Bregman reference-compatible projection with explicit solver-residual and shuffled-reference
  fail-closed guards, benchmarking finite-choice calibration on disjoint held-out data without touching live routing or security
  gates.

  '
acceptance: Offline screen passes targeted pytest + ruff clean across synthetic and held-out finite-choice fixtures, verifies
  refusal on bad/shuffled references, and reports proper-loss/ECE delta vs TS and DACA.
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-orchestrator:scripts/autopilot/safety_gate.py: 644e24f130db6861e39e354d90c1c9b69a2d16f9
    epyc-orchestrator:src/typed_decisions/judge_redundancy.py: 695b846b103a33d4a6cc49e6f3c592c3fec1933f
---
