---
schema: epyc.brief.v1
id: DF2-SKIP-ANCHOR-LMHEAD-1
box_text_sha: t:e5590b38a49be694
author: intake
written: '2026-12-15'
accepted: owner
where:
- epyc-llama:src/models/dflash.cpp
approach: 'Trim the anchor position before the draft lm_head matmul in dflash.cpp while guarding single-token blocks and selector
  indexing, then certify exact greedy/acceptance parity and paired MI210 latency.

  '
acceptance: Patched dflash.cpp passes bit-exact token and acceptance parity tests across block_size=1/8/16 and records paired
  MI210 timing.
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-llama:src/models/dflash.cpp: 9ccd56482bbb02cc9334294e252b4cc2b121c219
---
