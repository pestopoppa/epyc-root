---
schema: epyc.brief.v1
id: INF50-QWEN4-DFLASH2-AND-SPECFIT-CONTROLLER-1
box_text_sha: t:da79df1f2e59a4f1
author: intake
written: '2026-12-04'
accepted: owner
where:
- epyc-llama:common/speculative.cpp
- epyc-inference-research:scripts/benchmark/
approach: 'Diff the RadixArk config and tensor names against our DFlash2 loader, check lm_head-tied width, then simulate curve/early-exit/batch-aware
  depth policies on retained traces under renewal-rate scoring.

  '
acceptance: 'Verified: Audit report states DFlash2 drafter layout compatibility and a GO/NO-GO for a GGUF port conditioned
  on P3 built-in MTP AL, and an offline controller simulation reports held-out renewal-rate regret vs static SpecFit for the
  curve/early-exit/batch-aware policy.'
non_goals: []
tier: local
grounded:
  at: '2026-12-04'
  blobs:
    epyc-llama:common/speculative.cpp: 3c2aadda3c2c04936dc01af38dc7a7629aa97eb9
    epyc-inference-research:scripts/benchmark/: tree:f155609f53efc826f243ba2b3b53beb80ba45362
---
