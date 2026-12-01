---
schema: epyc.brief.v1
id: MOE-CACHE-KEEP-ELDR-1
box_text_sha: t:37ed56ca25cff096
author: intake
written: '2026-12-01'
accepted: owner
where:
- epyc-inference-research:scripts/benchmark
approach: 'Fit a linear ridge predictor from prefill router statistics to warm-initialize ClassLRU priority scores at zero
  quality drift, combine with compact per-block expert frequency counters, and add a graph-lifetime RAM/VRAM budget calculator.

  '
acceptance: Held-out MCT1 trace replay reports cold vs warm HBM hit rates and PCIe miss reduction at zero router masking,
  plus passing budget-calculator unit tests.
non_goals: []
tier: local
grounded:
  at: '2026-12-01'
  blobs:
    epyc-inference-research:scripts/benchmark: tree:1f6b44ae6716f43d4eb085ab274371c5ca2593f8
---
