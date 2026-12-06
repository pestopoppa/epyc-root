---
schema: epyc.brief.v1
id: GGUF-RECIPE-LAYER-PROXY-1
box_text_sha: t:9049dae9c8d2e260
author: intake
written: '2026-12-06'
accepted: auto
where:
- epyc-llama:tools/imatrix
approach: 'QuantForge steers its search with a paired full-precision twin and per-stage re-measurement instead of one scalar;
  its own ablation shows scalar-only control loses most of the gain (n=4). Its W4A4 specifics do not transfer to weight-only
  GGUF. Reuse the eval-callback pass; no new search machinery. The 20 candidates are the first ones the search scores, so
  this runs beside the search, not after it.

  '
acceptance: 'a JSON receipt holds per-layer output MSE and the scorer KLD for 20 candidates, the Spearman rho between summed
  layer error and KLD with a bootstrap interval, and a verdict: use as a pre-filter (rho >= 0.8 and the best 5 by KLD all
  inside the best 10 by proxy) or do not. Stop rule: model the GGUF-RECIPE-SEARCH target · build as that box · metric Spearman
  rho of proxy vs KLD (higher) · question: can a cheap layer-error proxy rank candidates well enough to skip full KLD · effect
  vs error: with n=20 a true rho of 0.8 has a 95% interval of roughly 0.55-0.92 · checkpoints: 10 candidates, then 20 · stop
  on answer: rho >= 0.8 with lower bound >= 0.5 adopts the pre-filter · futility: rho < 0.4 at 10 candidates stops'
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-llama:tools/imatrix: tree:cbb9905ea4639a92c8851c4e1a435ad4000c53d2
---
