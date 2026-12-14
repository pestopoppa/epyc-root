---
schema: epyc.brief.v1
id: AKX-FPA-GFX90A-1
box_text_sha: t:97cb9a457d1a5d58
author: intake
written: '2026-12-14'
accepted: owner
where:
- epyc-root:scripts/autokernel/primitive_contracts.py
approach: 'Encode CDNA2 memory-traffic, register/LDS occupancy, and MFMA pipeline-overlap equations in a standalone Python
  analyzer and benchmark fail-closed rank prediction against archived MI210 profiler runs.

  '
acceptance: Offline analyzer passes targeted pytest + ruff clean and achieves held-out Spearman rank correlation rho >= 0.85
  on archived AKX-ALL-35/C6 traces (else DROP).
non_goals: []
tier: local
grounded:
  at: '2026-12-14'
  blobs:
    epyc-root:scripts/autokernel/primitive_contracts.py: 30e381b6c4fb702a81e6d6c5f8880810cf3b2845
---
