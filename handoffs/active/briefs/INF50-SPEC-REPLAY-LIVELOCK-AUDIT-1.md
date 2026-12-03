---
schema: epyc.brief.v1
id: INF50-SPEC-REPLAY-LIVELOCK-AUDIT-1
box_text_sha: t:b47e5281f898a4c6
author: intake
written: '2026-12-03'
accepted: owner
where:
- epyc-llama:tools/server/server-context.cpp
approach: 'Diff local INF-70 E2a temp-0 serial verify and checkpoint replay code (server-context.cpp lines 31, 2967-2969,
  3932, 4130-4131) against upstream merged PR 33373 (a14280f). Port the temp-0 re-accept-on-replay guard if absent, and add
  an observe-only rollback-streak watchdog metric so any near-tie livelock fails loudly without silently dropping tokens.

  '
acceptance: 'Verified: diff audit and CPU test_speculative.py or unit test prove temp-0 checkpoint replay re-accepts replayed
  tokens without livelock and rollback-streak watchdog fires on synthetic loop fixture.'
non_goals:
- Do not cherry-pick PR 25819 silent token-drop workaround or run GPU benchmarks.
tier: local
grounded:
  at: '2026-12-03'
  blobs:
    epyc-llama:tools/server/server-context.cpp: 8ca680bd675a1f07a79d3610dea689a3305da28e
---
