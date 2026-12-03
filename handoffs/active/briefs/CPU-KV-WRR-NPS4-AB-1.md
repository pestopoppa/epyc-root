---
schema: epyc.brief.v1
id: CPU-KV-WRR-NPS4-AB-1
box_text_sha: t:160d20edd9444c26
author: intake
written: '2026-12-03'
accepted: owner
where:
- epyc-llama:ggml/src/ggml.c
- epyc-llama:src/llama-kv-cache.cpp
approach: 'Add a default-off CPU KV allocator flag implementing MAP_NORESERVE allocation, skipping startup zero-fill, and
  calling madvise(MADV_DONTNEED) upon slot release (with max-KV admission reservation). Pair with a synthetic RSS and numastat
  inter-node page-placement harness verifying NPS4 first-touch locality before any multi-slot Zen 5 benchmark.

  '
acceptance: 'Verified: default-off lazy-commit and MADV_DONTNEED patch compiles cleanly on CPU with unit test confirming RSS
  drop after slot release and numastat instrumentation ready for NPS4 A/B.'
non_goals:
- Do not enable lazy KV commit by default or run heavy multi-slot CPU benchmarks while S2 owns Nodes 1-3.
tier: local
grounded:
  at: '2026-12-03'
  blobs:
    epyc-llama:ggml/src/ggml.c: c8f03f9169b20c001052eeff07ba14656eb0d277
    epyc-llama:src/llama-kv-cache.cpp: 2226a0545125c20050c8c7617582db55090528d5
---
