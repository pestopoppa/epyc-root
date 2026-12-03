---
schema: epyc.brief.v1
id: DS41-INDEXER-MASK-MEM-1
box_text_sha: t:17fe45cfdf0cc96c
author: intake
written: '2026-12-03'
accepted: owner
where:
- epyc-llama:src/models/deepseek4.cpp
approach: 'Inspect build_top_k_mask (lines 703-729) and build_lid_top_k (lines 615-701) in src/models/deepseek4.cpp for whole-graph
  leaf mask tensors and non-inplace adds. Replace leaf allocations with computed fill nodes and in-place broadcast adds following
  upstream PR 33495 (445d5f0), then compare graph compute-buffer allocation size and bit-identical logits on an offline tiny-graph
  check.

  '
acceptance: 'Verified: patch or parity note on src/models/deepseek4.cpp demonstrates reduced graph compute-buffer allocation
  at high context and -ub 2048 with bit-identical logits on offline check.'
non_goals:
- Do not disrupt production MI210 serving or run full 640k GPU benchmarks during v11 freeze.
tier: local
grounded:
  at: '2026-12-03'
  blobs:
    epyc-llama:src/models/deepseek4.cpp: 2a3d75db230085e440d5a8c351172deb3c1d97b4
---
