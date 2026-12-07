---
schema: epyc.brief.v1
id: QWEN4-HC-POST-3OP-FUSION-1
box_text_sha: t:2015379ecfbae32a
author: intake
written: '2026-12-07'
accepted: auto
where:
- epyc-llama:ggml/src/ggml-cuda/dsv4-hc.cu
- epyc-llama:ggml/src/ggml-cuda/hc-fuse.cu
- epyc-llama:tests/test-backend-ops.cpp
approach: 'Allow gate_scale_in == nullptr inside dsv4_hc_post template instantiation and graph matcher so qwen4exp''s merged
  w_down_inject hits the single fused kernel rather than unfused sigmoid+scale+post. Check precedence against hc-fuse.cu tail
  combine and HIP-graph capture; validate with 3 alternating llama-bench rounds plus rocprofv3 kernel counts and greedy token
  SHA.

  '
acceptance: test-backend-ops passes all 4 gate_prescaled=0 cases, rocprofv3 confirms dispatch delta on MI210 Qwen4-35B-A3B,
  greedy output matches champion, Q4 20k KLD <= 0.005, and paired tg128 receipt (3 rounds x 5 reps) is filed with GO/DROP
  decision.
non_goals: []
tier: local
grounded:
  at: '2026-12-07'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/dsv4-hc.cu: c4b19a787b0e4b5bc6e8763a9281ec207340f639
    epyc-llama:ggml/src/ggml-cuda/hc-fuse.cu: fb1e926cc197f12ee2a3c4bc9fec29aed315e19d
    epyc-llama:tests/test-backend-ops.cpp: ebbd6dd7835e6c1393f4d0c6d6a8bb6185b274e3
---
