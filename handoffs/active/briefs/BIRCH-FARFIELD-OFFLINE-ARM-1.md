---
schema: epyc.brief.v1
id: BIRCH-FARFIELD-OFFLINE-ARM-1
box_text_sha: t:009eede98e61edbc
author: intake
written: '2026-12-14'
accepted: owner
where:
- epyc-inference-research:scripts/analysis/cf_akv0_resident_context_screen.py
approach: 'Evaluate treecode clustering with monopole and damped quadrupole far-field summaries on saved Qwen3.8-27B 32K global-layer
  KV tensors at equal memory footprints versus attention-matching and hard eviction.

  '
acceptance: Offline CPU frontier receipt logs exact attention KL across matched 8-12% KV budgets with GO (>=5x KL reduction
  over hard pruning at <=+2% extra bytes) or DROP.
non_goals: []
tier: local
grounded:
  at: '2026-12-14'
  blobs:
    epyc-inference-research:scripts/analysis/cf_akv0_resident_context_screen.py: a330deead56652ab6e5e87f8430ac90a476554f3
---
