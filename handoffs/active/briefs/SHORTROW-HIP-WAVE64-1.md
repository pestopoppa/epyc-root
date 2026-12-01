---
schema: epyc.brief.v1
id: SHORTROW-HIP-WAVE64-1
box_text_sha: t:b1618fcdf0063b1f
author: intake
written: '2026-12-01'
accepted: auto
where:
- epyc-llama:ggml/src/ggml-cuda/sumrows.cu
- epyc-llama:ggml/src/ggml-cuda/softmax.cu
- epyc-llama:ggml/src/ggml-cuda/reduce_rows.cuh
approach: 'Wire ggml_cuda_op_sum_rows through the short-row path, widen row*ncols to int64_t, and port one-thread-per-row
  + fastdiv broadcast-mask indexing with an empirical wave64 threshold sweep (8 vs 16).

  '
acceptance: test-backend-ops SOFT_MAX & SUM_ROWS pass on MI210 including >2^31-element 64-bit offsets, and paired gfx90a timing
  JSON reports best wave64 cutoff (8 vs 16) with latency on 3.4M x 4 and DS41/Inkling indexer shapes.
non_goals: []
tier: local
grounded:
  at: '2026-12-01'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/sumrows.cu: 0003658ca95b0ddbd79c5d38914b3609c3f3bca2
    epyc-llama:ggml/src/ggml-cuda/softmax.cu: 285c0e9543a2a6a2e61682b7b98f482910bffbb5
    epyc-llama:ggml/src/ggml-cuda/reduce_rows.cuh: 968c47aa20a19ddc38cb408ef54ffe6fa0ded511
---
