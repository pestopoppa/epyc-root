---
schema: epyc.brief.v1
id: Q38FN-MTP-DEPTH-SAMPLED-RECHECK-1
box_text_sha: t:7af284ebba49ed97
author: intake
written: '2026-12-14'
accepted: owner
where:
- epyc-llama:tools/server/server-context.cpp
approach: 'Measure empirical per-position speculative acceptance decay and paired decode throughput across draft lengths 1
  through 5 under non-greedy sampling on EPYC CPU to determine whether shorter drafts trim wasted verify bandwidth.

  '
acceptance: Paired Zen 5 48T/96T ABBA receipt logs acceptance curves and decode speed across d={1,2,3,5} at T=0.5-0.7, updating
  the default only on >=3% speedup.
non_goals: []
tier: local
grounded:
  at: '2026-12-14'
  blobs:
    epyc-llama:tools/server/server-context.cpp: 7937f1c1985574e9e3869875e281ab02c13a3361
---
