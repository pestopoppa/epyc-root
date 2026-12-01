---
schema: epyc.brief.v1
id: DF2-SINGLE-SYNC-RING-1
box_text_sha: t:97ed20786edf48d6
author: intake
written: '2026-12-01'
accepted: auto
where:
- epyc-llama:common/speculative.cpp
- epyc-llama:src/llama-kv-cache.cpp
approach: 'Pipeline Verify+Accept+Commit+Propose behind one HIP stream sync for greedy single-slot, assert SWA ring sizing,
  and add a ~30-LOC O(K) calibrated-time depth stopper in DSpark.

  '
acceptance: Paired MI210 greedy DFlash2 (Qwen3.8-27B) and DSpark (Inkling-2-Mini + hybrid DS41 -ncmoe 37) runs prove 100%
  greedy token parity, confirm <=1 host sync/cycle via HIP profiler/instrumentation, and log cycle ms + tok/s delta.
non_goals: []
tier: local
grounded:
  at: '2026-12-01'
  blobs:
    epyc-llama:common/speculative.cpp: 2b365cf37a40c789c52fc38a2ec2420ce5b4a858
    epyc-llama:src/llama-kv-cache.cpp: c0715cb10a62d81ccd8b53353c071d84e27e3376
---
