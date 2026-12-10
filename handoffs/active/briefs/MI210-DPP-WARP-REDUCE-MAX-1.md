---
schema: epyc.brief.v1
id: MI210-DPP-WARP-REDUCE-MAX-1
box_text_sha: t:4b7ddc44444d8434
author: intake
written: '2026-12-10'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cuda/common.cuh
approach: 'Inspect compiled gfx90a ISA for quantize.cu:116/229, topk-moe, and fattn-vec; replace plain ds_bpermute shuffle
  max loop with guarded wave64 DPP row_shr/quad_perm reduction matching AITER hip_reduce.h while keeping wave32 fallback intact.

  '
acceptance: gfx90a ISA audit + bit-exact max parity TBO + 3-pair ABBA JSON receipt filed with KEEP/DROP verdict.
non_goals: []
tier: local
grounded:
  at: '2026-12-10'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/common.cuh: ac1a15c7aa4895e924f939d55cbe1cb821f7e22d
---
