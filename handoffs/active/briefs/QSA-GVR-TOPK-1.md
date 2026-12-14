---
schema: epyc.brief.v1
id: QSA-GVR-TOPK-1
box_text_sha: t:ff35160dfbd9dd1a
author: intake
written: '2026-12-14'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cuda/top-k.cu
- epyc-llama:src/llama-qsa-idxk-cache.h
approach: 'Capture raw indexer score distributions across 32K, 256K, and 704K contexts to check exact candidate guess stability
  under single-row and multi-row speculative decode, then implement a bounded-LDS ballot-free wave64 selection kernel.

  '
acceptance: MI210 score replay confirms exact hit margins and wave64 selection prototype clears 32/32 KLD=0 parity with >=1.4x
  kernel speedup at 256K/704K (else DROP).
non_goals: []
tier: local
grounded:
  at: '2026-12-14'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/top-k.cu: 3bc7b5e3df3be5f3923c22244e7919b53ff99560
    epyc-llama:src/llama-qsa-idxk-cache.h: d6f853319f41e99d9dbee17ea006feb6aab8b445
---
