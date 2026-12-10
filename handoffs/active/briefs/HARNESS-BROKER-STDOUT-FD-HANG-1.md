---
schema: epyc.brief.v1
id: HARNESS-BROKER-STDOUT-FD-HANG-1
box_text_sha: t:26bfd11752d99ee4
author: intake
written: '2026-12-10'
accepted: owner
where:
- epyc-orchestrator:src/repl_environment/broker_v6.py
approach: 'Reproduce the inherited-stdout-FD hang in an isolated pytest on broker_v6.py:1197; if confirmed, add bounded post-leader-exit
  pipe drain / process-group FD handling with regression coverage.

  '
acceptance: Targeted broker_v6 pytest (including inherited-FD background child case) + ruff PASS.
non_goals: []
tier: local
grounded:
  at: '2026-12-10'
  blobs:
    epyc-orchestrator:src/repl_environment/broker_v6.py: 73ee6a23ea509975ed8cb04161488e51f59ad4df
---
