---
schema: epyc.brief.v1
id: EV-RLVR-MULTISEED-AND-BEHAVIOR-TAXONOMY-1
box_text_sha: t:abed2825d461d2d9
author: intake
written: '2026-12-04'
accepted: owner
where:
- epyc-root:scripts/benchmark/
- epyc-orchestrator:src/
approach: 'Extend the scoring schema with seed and k dimensions, compute spread and pass@k, add a taxonomy tagger, and add
  a seeded-regression fixture.

  '
acceptance: 'Verified: Eval reports carry seed spread, pass@k vs base and behavior-taxonomy tags, and a seeded pass@k regression
  fixture is detected.'
non_goals: []
tier: local
grounded:
  at: '2026-12-04'
  blobs:
    epyc-root:scripts/benchmark/: tree:743afab0f1c746c5ff1ea3e7b8b55012866dcbdd
    epyc-orchestrator:src/: tree:557959dae930a34450a7c10ab6d8dbab8f53f66c
---
