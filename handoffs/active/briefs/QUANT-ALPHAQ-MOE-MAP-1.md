---
schema: epyc.brief.v1
id: QUANT-ALPHAQ-MOE-MAP-1
box_text_sha: t:b8792f7dd4ac0fb0
author: intake
written: '2026-12-15'
accepted: owner
where:
- epyc-llama:tools/quantize/quantize.cpp
approach: 'Solve a global byte-budget multiple-choice knapsack ILP mapping PL_Alpha_Hill scores to IQ2_XXS..IQ4_XS llama-quantize
  overrides, then evaluate equal-size KLD vs Q8_0 and loop/quality gates against our imatrix baseline.

  '
acceptance: Paired equal-size MoE GGUF evaluation logs KLD vs Q8_0 and QUANT-LOOPCHK-AND-GATE-1 metrics with N/2 futility
  stop and files GO/DROP verdict.
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-llama:tools/quantize/quantize.cpp: 15ef64c4b0edc8ab0934277df3f7f449aa0861d9
---
