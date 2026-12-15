---
schema: epyc.brief.v1
id: QUANT-ALPHAQ-HTSR-PRIOR-1
box_text_sha: t:29df4d066f995490
author: intake
written: '2026-12-15'
accepted: owner
where:
- epyc-llama:tools/quantize/quantize.cpp
approach: 'Implement FARMS 256x256 submatrix power-law alpha estimation on CPU using NumPy/LAPACK over MoE expert tensors,
  comparing its layer/expert sensitivity ranking against our existing imatrix importance scores.

  '
acceptance: Offline spectrum ranker passes targeted pytest on synthetic/real tensors and files Spearman rank correlation receipt
  vs imatrix sensitivity on EPYC CPU.
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-llama:tools/quantize/quantize.cpp: 15ef64c4b0edc8ab0934277df3f7f449aa0861d9
---
