---
schema: epyc.brief.v1
id: C26-GDN-SUBLAYER-AND-MFMA-SMOKE
box_text_sha: t:29fcbdf766d91252
author: intake
written: '2026-11-30'
accepted: owner
where:
- epyc-llama:src/models/qwen35.cpp
- epyc-llama:ggml/src/ggml-cuda/gated_delta_net.cu
- epyc-llama:ggml/src/ggml-cuda/mmvq.cu
- epyc-root:research/deep-dives/intake-nov30-mega-batch/sweep3-gdn-kernels-hip-fa-and-reasoning-loops.md
approach: 'Evaluate three independent MI210 gfx90a arms atop C26 hygiene: (1) fused 10-op GDN decode/verify sub-layer,

  (2) uniform in-place bf16x2 3-pass hi+lo MFMA in C8-6-GDN-CHUNKED (0 extra LDS; keep CPU FP32), and

  (3) fixed-order last-WG split-K reduction in GGML_HIP_Q8_SKINNY to eliminate SPEC-ID-NOISE-2 20/64 drift.

  '
acceptance: Weak-erasure and normal GDN parity pass (S_rel <= 1e-5), TBO passes 100%, SPEC-ID-NOISE-2 skinny divergence hits
  0/64, and paired 27B decode + pp8192 KEEP/DROP verdicts are filed.
non_goals:
- Do not switch Zen 5 CPU GDN to BF16 (Sweep 4A negative ruling) or bundle unvalidated arms.
tier: terra
grounded:
  at: '2026-11-30'
  blobs:
    epyc-llama:src/models/qwen35.cpp: af13da0d82f8179c0005dff2c037a6106741edf4
    epyc-llama:ggml/src/ggml-cuda/gated_delta_net.cu: 27e580888e7d7092e53ae161dfc29c0c5fe0bacd
    epyc-llama:ggml/src/ggml-cuda/mmvq.cu: 77f711be4fd5b88e514d3f4ecfb3c91e9346164f
    epyc-root:research/deep-dives/intake-nov30-mega-batch/sweep3-gdn-kernels-hip-fa-and-reasoning-loops.md: 8e23259e35ecae01a13196da144d09c94f33d1c1
---
