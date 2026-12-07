---
schema: epyc.brief.v1
id: ISTA-GSQ-RCO-IQ3XXS-KLD-SPEED-1
box_text_sha: t:90d855c7d9661f0e
author: intake
written: '2026-12-07'
accepted: auto
where:
- epyc-llama:ggml/src/ggml-cuda/mmvq.cu
- epyc-llama:ggml/src/ggml-cuda/mmq.cu
approach: 'Pull the upstream ISTA-DASLab GGUF shards via HuggingFace API with SHA-256 verification (never the refusal-ablated
  repack), dump every tensor''s GGUF quant type via gguf-py to recover the exact RCO allocation recipe, run llama-perplexity
  --kl-divergence and llama-bench across concurrency slots, and isolate whether dense vs MoE matvec limits MI210 speed since
  v11 already stages MoE grids.

  '
acceptance: Pinned SHA-256 manifest of ISTA GGUF tensor types plus paired 20k KLD, MI210 np=1/4/8 VRAM/tok/s, and Zen 5 48T
  tok/s receipt vs Q4_K_M is filed with GO/DROP decision on dense IQ3_XXS MMVQ kernel work.
non_goals: []
tier: local
grounded:
  at: '2026-12-07'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/mmvq.cu: 9160b9fd3c7fe13fab930a85ffe987de9db5bc7a
    epyc-llama:ggml/src/ggml-cuda/mmq.cu: 9de0ce0b9c06f0b4a4b47cfbc9598bcdc366f422
---
