---
schema: epyc.brief.v1
id: KPF-42-PREFILL-DENSE-SHARE-1
box_text_sha: t:fe37a311017b2e2d
author: intake
written: '2026-12-11'
accepted: auto
where:
- epyc-llama:ggml/src/ggml-cuda/fattn-vec-kvrows-plan.h
- epyc-llama:ggml/src/ggml-cuda/fattn-mma-f16.cuh
approach: 'Decode and GQA verify already read rows in place with negligible gather cost; only multi-row prefill falls back
  to a dense scan. Profile exact GPU kernel share under unified KV before investing in a CDNA2 MFMA rows kernel.

  '
acceptance: JSON trace + rocprofv3 receipt reports exact dense-fallback prefill kernel-time share on 4x16k and 4x80k (1-3
  parked neighbours) and records CLOSE (<3%) or MFMA-PREFILL-ARM (>=3%).
non_goals:
- 'Do not cherry-pick RDNA3/4 WMMA PR #33992 (20/20 hunks fail; gfx90a excluded).'
tier: local
grounded:
  at: '2026-12-11'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/fattn-vec-kvrows-plan.h: fa349dc6b5d64ccf688db13a8f94c68f80c6b245
    epyc-llama:ggml/src/ggml-cuda/fattn-mma-f16.cuh: 159d06916eb9a50b079cd53869f232f106c698bf
---
