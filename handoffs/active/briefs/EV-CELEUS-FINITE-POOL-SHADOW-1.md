---
schema: epyc.brief.v1
id: EV-CELEUS-FINITE-POOL-SHADOW-1
box_text_sha: t:af109a63a242de46
author: intake
written: '2026-12-15'
accepted: owner
where:
- epyc-orchestrator:src/typed_decisions/judge_redundancy.py
- epyc-orchestrator:scripts/benchmark/ev16_rubric_judge_validity.py
approach: 'Build a clean-room binary finite-pool e-process evaluator fixing the acquisition-floor and grid-inversion bugs
  caught in d04, verify conservative anytime-valid coverage on stress fixtures, and measure full end-to-end cost savings on
  frozen CJ-16 judge-label pools.

  '
acceptance: Targeted pytest + ruff pass on boundary/between-grid/empty-intersection stress tests and frozen CJ-16 shadow replay
  reports full-budget cost savings with preserved coverage (incumbent seq-v1 untouched).
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-orchestrator:src/typed_decisions/judge_redundancy.py: 695b846b103a33d4a6cc49e6f3c592c3fec1933f
    epyc-orchestrator:scripts/benchmark/ev16_rubric_judge_validity.py: 93c6f7e919894c6f43240b7c34251e9660d731b9
---
