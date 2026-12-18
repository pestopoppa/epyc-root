---
schema: epyc.brief.v1
id: HIP-TOPK-MOE-BITPACK-SHUFFLE-1
box_text_sha: t:916a47da47d6850b
author: intake
written: '2026-12-18'
accepted: owner
where:
- epyc-root:handoffs/active/kernel-champion-and-promotion.md
approach: 'Pack (ordered_float_key, ~expert) into one 64-bit word in ggml/src/ggml-cuda/topk-moe.cu:201-204 so wave64 argmax
  reduction performs one 64-bit shuffle instead of three (val, val_s, expert); verify bit-exact routing on gfx90a and log
  rocprofv3 VGPR/latency delta.

  '
acceptance: test-backend-ops parity and bit-exact gfx90a MoE top-k routing check on experimental v14 build (rocprofv3 receipt
  archived).
new_tests: []
non_goals:
- Do not modify argsort.cu bitonic path or mutate live production champion.
tier: local
grounded:
  at: '2026-12-18'
  blobs:
    epyc-root:handoffs/active/kernel-champion-and-promotion.md: 5f68b4685f58fb159894ee05a3e08a2539328c6c
quality_override: intake-stage4-new-box-brief
---
