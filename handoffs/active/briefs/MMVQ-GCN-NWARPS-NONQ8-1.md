---
schema: epyc.brief.v1
id: MMVQ-GCN-NWARPS-NONQ8-1
box_text_sha: t:7d35a51a09ac9b5a
author: intake
written: '2026-12-02'
accepted: auto
where:
- epyc-llama:ggml/src/ggml-cuda/mmvq.cu
approach: 'Sweep MMVQ_PARAMETERS_GCN nwarps in {2, 4} for Q4_K, Q6_K, and IQ4_XS at M=1 (ncols_dst=1) on C27-r9 (273ee24c3),
  mirroring our prior Q8_0 nwarps=4 (+4.6%) MI210 win while testing Pascal PR #25479''s per-type bandwidth-bound principle
  (Zen 5 AVX-512 iqk paths unaffected).

  '
acceptance: test-backend-ops MUL_MAT/MUL_MAT_ID passes bit-identically on MI210, and paired ABBA JSON (with rocm-smi mclk/sclk/power-cap
  echo, n>=3 interleaved rounds) records M=1 Q4_K/Q6_K/IQ4_XS tok/s & GB/s deltas vs C27-r9 incumbent with promote (>=+1.5%
  and >2x spread) or stop-on-futility verdict.
non_goals: []
tier: local
grounded:
  at: '2026-12-02'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/mmvq.cu: 77f711be4fd5b88e514d3f4ecfb3c91e9346164f
---
