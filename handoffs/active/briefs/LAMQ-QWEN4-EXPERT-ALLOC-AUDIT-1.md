---
schema: epyc.brief.v1
id: LAMQ-QWEN4-EXPERT-ALLOC-AUDIT-1
box_text_sha: t:7ec2b7810dd7d4eb
author: intake
written: '2026-12-12'
accepted: auto
where:
- epyc-inference-research:scripts/benchmark
- epyc-llama:ggml/src/ggml-cuda/exl3.cu
approach: 'Step 1: Map Qwen4-35B-A3B live routing frequencies into eight octiles and compare whole-tensor GGUF override assignments
  against true per-expert bit allocations to quantify rank-loss KLD impact. Step 2: Document the exact ggml stacked-3D tensor
  layout change needed if per-expert mixed types prove worthwhile. Step 3: Analytically model and micro-check 32-bank LDS
  contention on gfx90a wave64 for random 12-bit lookups versus cached-global EXL3.

  '
acceptance: Offline Qwen4 RCO allocation audit + per-expert GGUF axis gap note + gfx90a 8 KiB LDS lookup analysis receipt
  filed with explicit GO/DROP recommendation.
new_tests:
- Pytest checking expert-axis preservation in allocation tables + offline KLD and LDS bank-conflict report.
non_goals:
- Do not modify production GGUF files or build new trellis HIP kernels before offline KLD and LDS checks pass.
tier: local
grounded:
  at: '2026-12-12'
  blobs:
    epyc-inference-research:scripts/benchmark: tree:16cf6d7b947a678d9a1454db1f683d836548b31a
    epyc-llama:ggml/src/ggml-cuda/exl3.cu: 537268228ad654bfe6cd87e3985670d0e12914f2
---
