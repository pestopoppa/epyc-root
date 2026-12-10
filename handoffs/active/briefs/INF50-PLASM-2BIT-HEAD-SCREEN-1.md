---
schema: epyc.brief.v1
id: INF50-PLASM-2BIT-HEAD-SCREEN-1
box_text_sha: t:20fc900c8f67a922
author: intake
written: '2026-12-10'
accepted: owner
where:
- epyc-inference-research:scripts/benchmark/
approach: 'Implement plasm''s uniform 4-level 2-bit chunk-winner draft-head screener offline in Python against captured Qwen4
  draft hidden states and benchmark recall/bytes directly against SVD r=128 and FlashHead.

  '
acceptance: Offline JSON receipt with top-k recall and byte-traffic comparison against SVD r=128/FlashHead and GO/DROP verdict.
non_goals: []
tier: local
grounded:
  at: '2026-12-10'
  blobs:
    epyc-inference-research:scripts/benchmark/: tree:16cf6d7b947a678d9a1454db1f683d836548b31a
---
