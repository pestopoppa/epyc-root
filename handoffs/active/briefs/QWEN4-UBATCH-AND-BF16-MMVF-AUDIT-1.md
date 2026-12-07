---
schema: epyc.brief.v1
id: QWEN4-UBATCH-AND-BF16-MMVF-AUDIT-1
box_text_sha: t:afe1413083adab1b
author: intake
written: '2026-12-07'
accepted: auto
where:
- epyc-llama:ggml/src/ggml-cuda/mmvf.cu
- epyc-llama:ggml/src/ggml-cuda/gated_delta_net.cu
- epyc-llama:ggml/src/ggml-cuda/gdn-sublayer.cu
approach: 'Run two back-to-back A/A repeats at each -ub in {64, 256, 512, 1024} with fixed seed/prompt to decouple chunk-split
  divergence from stochastic backend drift, dump first diverging layer norm, exercise concurrent qsa-sparse streams, and inspect
  whether local M=1/pair BF16 and gdn-sublayer code already subsume upstream uint4/conv fusions.

  '
acceptance: 'JSON receipt logs per-(-ub, repeat) greedy token SHA, per-layer conv/GDN divergence, multi-stream qsa-sparse
  parity, and a line-by-line gap diff of PR #33953/#33868 vs local HIP and AVX-512 kernels.'
non_goals: []
tier: local
grounded:
  at: '2026-12-07'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/mmvf.cu: 653ca16fcfa971016b1285f6b811224b15640c62
    epyc-llama:ggml/src/ggml-cuda/gated_delta_net.cu: 6ab26a8862e07ffb40334c007e9439244c6eba84
    epyc-llama:ggml/src/ggml-cuda/gdn-sublayer.cu: 961f93c41486706401d21ea3085568378ed3bdcc
---
