---
schema: epyc.brief.v1
id: CPU-TOPP-PREFILTER-BENCH-1
box_text_sha: t:16534e6f2ccc6f3e
author: intake
written: '2026-12-13'
accepted: owner
where:
- epyc-llama:src/llama-sampler.cpp
approach: 'Inspect live orchestrator sampling defaults first; when wide-vocabulary sorting executes, benchmark tail truncation
  and bucketed selection against our existing AVX-512 softmax kernel.

  '
acceptance: Audit confirms whether served chains run top_p/min_p without top_k at V=248K and Zen 5 microbench files GO (>=0.3
  ms/tok saved vs v13.1/OPT-83) or DROP.
non_goals: []
tier: local
grounded:
  at: '2026-12-13'
  blobs:
    epyc-llama:src/llama-sampler.cpp: 01e38a52d28b303bba8c9c0661327615fcd0c976
---
