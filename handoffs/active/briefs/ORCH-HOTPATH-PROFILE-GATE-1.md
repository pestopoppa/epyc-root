---
schema: epyc.brief.v1
id: ORCH-HOTPATH-PROFILE-GATE-1
box_text_sha: t:ed5cfc1160bf400b
author: intake
written: '2026-12-02'
accepted: auto
where:
- epyc-orchestrator:src/repl_environment/classifier_helpers.py
- epyc-orchestrator:src/trace/ingest_projector.py
approach: 'Measure real Python CPU share first via cProfile on pinned non-serving cores (84-87) without invoking fast-anything''s
  untrusted LLM-to-Rust codegen pipeline; extract only its verified replay+holdout (backend.rs k%5==4, state.rs slower(),
  DISABLE_ENV) gate pattern.

  '
acceptance: cProfile JSON summary ranks top orchestrator Python hot spots with exact % of request wall time (GO for human-reviewed
  native port only if >=10% share, else stop-on-futility), and the reusable replay+holdout+kill-switch verification contract
  + unit test is checked into docs/ or tests/.
non_goals: []
tier: local
grounded:
  at: '2026-12-02'
  blobs:
    epyc-orchestrator:src/repl_environment/classifier_helpers.py: db3bd2c1a105845ecab8fb71a3d1327a606744fb
    epyc-orchestrator:src/trace/ingest_projector.py: 5c463bd7ea38e844fe485dfc96649587d6b6a055
---
