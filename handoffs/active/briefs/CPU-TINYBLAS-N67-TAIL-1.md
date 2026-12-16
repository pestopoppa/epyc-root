---
schema: epyc.brief.v1
id: CPU-TINYBLAS-N67-TAIL-1
box_text_sha: t:5acfc0379d554ae1
author: intake
written: '2026-12-16'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cpu/llamafile/sgemm.cpp
approach: 'Extend existing n==5 single-pass gemm4xN to n=6,7 by folding narrow tail tiles inside the same job loop per PR
  #34844 (tail-free exact-multiple instance, ALWAYS_INLINE block); gate on bit-exact parity and Zen 5 48T Q8_0 verify speedup.

  '
acceptance: ctest -R test-backend-ops --output-on-failure
non_goals:
- Do not change default --repack behavior or alter n=1 decode paths.
tier: local
grounded:
  at: '2026-12-16'
  blobs:
    epyc-llama:ggml/src/ggml-cpu/llamafile/sgemm.cpp: 3021769f966293f23da06c62c8c7a7918b716730
quality_override: intake-stage4-new-box-brief
---
