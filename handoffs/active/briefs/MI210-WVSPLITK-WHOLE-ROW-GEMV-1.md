---
schema: epyc.brief.v1
id: MI210-WVSPLITK-WHOLE-ROW-GEMV-1
box_text_sha: t:234a2dd0056c8756
author: intake
written: '2026-12-10'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cuda/mmvq.cu
- epyc-llama:ggml/src/ggml-cuda/mmq.cu
approach: 'Benchmark wave-owns-row Q8_0 bs=1 GEMV with 4x 16B NT loads on MI210 post-v12 before touching production dispatch;
  independently add PR #33618 negative expert-ID skip guards across HIP MoE kernels with deterministic TBO fixtures.

  '
acceptance: MI210 Q8_0 GEMV ABBA receipt + deterministic negative expert-ID TBO PASS on CPU/ROCm0.
non_goals: []
tier: local
grounded:
  at: '2026-12-10'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/mmvq.cu: 2eaa3ce8135b83fd99078103a2e22ceca7bd0610
    epyc-llama:ggml/src/ggml-cuda/mmq.cu: 70ccd16fff1c63954e9b20251a4b8e99dc59649e
---
