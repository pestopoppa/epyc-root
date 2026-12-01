---
schema: epyc.brief.v1
id: INK2-INLINE-BIAS-COMPACT-1
box_text_sha: t:3848893bcd662000
author: intake
written: '2026-12-01'
accepted: auto
where:
- epyc-llama:ggml/src/ggml-cuda/mmvq.cu
- epyc-llama:ggml/src/ggml-cpu/iqk
approach: 'Compute relative bias inline in FA, lift fusion==nullptr in mmid-compact with a 20-min 1-layer r(n)=beta_dedup/beta_slot
  screen, and extend Zen 5 #35g fusion to IQ4_XS/Q4_K/Q8_0.

  '
acceptance: 'MI210 paired Inkling-2-Mini & Qwen3.6-35B-A3B 1-layer r(n) + 32K verify benchmark passes 16c-KLD <=0.0005 with
  >=10% verify reduction or documented stop-on-futility, and Zen 5 E22 #35g extension passes test-backend-ops + paired bandwidth
  check.'
non_goals: []
tier: local
grounded:
  at: '2026-12-01'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/mmvq.cu: 77f711be4fd5b88e514d3f4ecfb3c91e9346164f
    epyc-llama:ggml/src/ggml-cpu/iqk: tree:922264cdbbdc1170c66cd3ba5ff6d0c55fb786d3
---
