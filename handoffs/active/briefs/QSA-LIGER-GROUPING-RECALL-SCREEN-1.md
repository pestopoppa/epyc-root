---
schema: epyc.brief.v1
id: QSA-LIGER-GROUPING-RECALL-SCREEN-1
box_text_sha: t:fc94f3f670e979c8
author: intake
written: '2026-12-14'
accepted: owner
where:
- epyc-llama:src/llama-qsa-idxk-cache.h
approach: 'Simulate LIGER query-block and head-group candidate pooling strictly in FP16 over dumped Qwen4 long-context indexer
  tensors without assuming native FP8 hardware, comparing selected sets against exact top-k.

  '
acceptance: Offline recall-vs-FLOP receipt across 10 QSA layers at 256K and 1M records exact recall and speedup ratio with
  GO (>=99.5% recall, >=2x FLOP reduction) or DROP.
non_goals: []
tier: local
grounded:
  at: '2026-12-14'
  blobs:
    epyc-llama:src/llama-qsa-idxk-cache.h: d6f853319f41e99d9dbee17ea006feb6aab8b445
---
