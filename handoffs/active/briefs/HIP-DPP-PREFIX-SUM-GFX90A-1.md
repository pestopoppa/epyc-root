---
schema: epyc.brief.v1
id: HIP-DPP-PREFIX-SUM-GFX90A-1
box_text_sha: t:84e78da89670650d
author: intake
written: '2026-12-07'
accepted: auto
where:
- epyc-llama:ggml/src/ggml-cuda/common.cuh
- epyc-llama:ggml/src/ggml-cuda/cumsum.cu
approach: 'Replace __shfl_up wave64 scan hops with __hip_ds_swizzle/DPP row_shr 1/2/4/8 and row_bcast:15/31 under the CDNA/GCN
  preprocessor guard. Verify every lane boundary (0, 15, 16, 31, 32, 63) in float32, grep Qwen4/Qwen3.8 graph builders for
  actual scan call frequency, and format the gfx90a speedup table for upstream.

  '
acceptance: test-backend-ops -o CUMSUM passes float/int wave64 boundary tests on MI210, paired perf receipt across small/large
  CUMSUM shapes plus Qwen4/Qwen3.8 caller audit is filed, and INF-88 upstream comment draft is saved.
non_goals: []
tier: local
grounded:
  at: '2026-12-07'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/common.cuh: ae0aaffd3b4b1728f7d7517e0e6893a8e0fe9389
    epyc-llama:ggml/src/ggml-cuda/cumsum.cu: def9c32955f2ddd8ccd92a8e84e903d6e99ed1ef
---
