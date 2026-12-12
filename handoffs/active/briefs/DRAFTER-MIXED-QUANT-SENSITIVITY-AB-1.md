---
schema: epyc.brief.v1
id: DRAFTER-MIXED-QUANT-SENSITIVITY-AB-1
box_text_sha: t:d0d4c180c7578b2f
author: intake
written: '2026-12-12'
accepted: auto
where:
- epyc-inference-research:scripts/benchmark
- epyc-llama:tools/quantize/quantize.cpp
approach: 'Step 1: Write a standalone Python scorer from scratch computing per-tensor saliency-weighted quantization error,
  logit KL, and cosine shift against Q8_0 activations on saved calibration prompts. Step 2: Use greedy/DP knapsack allocation
  to emit a tensor-type override file matching a Q4_K_M+Q8_0 byte budget. Step 3: Quantize the drafter and run paired acceptance
  and tok/s evaluations at short and deep contexts.

  '
acceptance: Clean-room composite sensitivity ranker + --tensor-type-file manifest + paired d1k/d26k acceptance and decode
  A/B receipt filed with KEEP/DROP verdict against -0.005 acceptance and >=2% decode gates.
new_tests:
- Pytest suite for clean-room knapsack ranker + paired d1k/d26k acceptance and speed receipt.
non_goals:
- Never copy code from unlicensed intake-3972, do not run distillation training, and exclude PEARL async overlap.
tier: local
grounded:
  at: '2026-12-12'
  blobs:
    epyc-inference-research:scripts/benchmark: tree:16cf6d7b947a678d9a1454db1f683d836548b31a
    epyc-llama:tools/quantize/quantize.cpp: 15ef64c4b0edc8ab0934277df3f7f449aa0861d9
---
