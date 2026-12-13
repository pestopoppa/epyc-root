---
schema: epyc.brief.v1
id: ROPE-1M-PHASE-PRECISION-1
box_text_sha: t:cfa3ef6af372d051
author: intake
written: '2026-12-13'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cuda/rope.cu
- epyc-llama:ggml/src/ggml-cpu/ops.cpp
approach: 'Write a Python/C++ reference computing sin/cos in IEEE-754 double at positions 1M-2M, eliminate float32 angle truncation
  across CPU rope helpers, then A/B hardware double vs double-float reduction on CDNA2 registers.

  '
acceptance: d1M/d2M FP64 RoPE oracle verifies phase precision; CPU double path and winning gfx90a path (native FP64 vs Cody-Waite)
  pass TBO with 0 spills and <=1% latency delta on Qwen4-35B-A3B 1M/2M.
non_goals: []
tier: local
grounded:
  at: '2026-12-13'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/rope.cu: 12285d0a794eb6422ac2b81217f14f75e86d1f42
    epyc-llama:ggml/src/ggml-cpu/ops.cpp: 631d90d0f31a5634d92eaa61e90e3f05ac53e6a0
---
