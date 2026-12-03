---
schema: epyc.brief.v1
id: INK2-GDN-FUSION-AUDIT-AND-DEPTHMIX-1
box_text_sha: t:74179c970f78a221
author: intake
written: '2026-12-03'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cuda/ggml-cuda.cu
- epyc-llama:ggml/src/ggml-cuda/ssm-conv.cu
approach: 'First trace every call site of ggml_cuda_check_fusion_memory_ranges around line 2930 into the SSM_CONV+SILU and
  SSM_CONV+ADD+SILU branches at lines 3098-3125 and dispatch at 3910-3915 to check whether in-place recurrent state cells
  trigger silent fusion misses. Second add a fusion hit/miss counter and register-prefetch alias guard if blocked. Third derive
  CDNA2 wave64 occupancy (3-4 wavefronts per block) for alignment-gated float4 depth_mix without PDL.

  '
acceptance: 'Verified: graph audit and unit test prove SSM_CONV fusion hit vs alias-rejection behavior on in-place recurrent
  cells, patch alias-safe fusion if missed, and record wave64 occupancy sizing for depth_mix float4.'
non_goals:
- Do not run live MI210 GPU benchmarks during v11 freeze or launch autonomous AutoKernel daemons.
tier: local
grounded:
  at: '2026-12-03'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/ggml-cuda.cu: 0ea6585b99c618dd3476272ff931e56dbc4057e1
    epyc-llama:ggml/src/ggml-cuda/ssm-conv.cu: f32224c16f0405db16f67034b325261a0a98af06
---
