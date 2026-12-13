---
schema: epyc.brief.v1
id: AKX-MOAT-WAVE64-GUARD-1
box_text_sha: t:1a3a744116f2d187
author: intake
written: '2026-12-13'
accepted: owner
where:
- epyc-root:scripts/autokernel/reciprocal_source_preflight.py
- epyc-root:scripts/autokernel/primitive_contracts.py
approach: 'Encode five static regex/AST lint checks catching AMD CDNA wavefront bugs plus negative/positive test cases, then
  document how Magnitude''s Seismic pass chooses AVX-512 vector widths analytically.

  '
acceptance: AutoKernel static preflight enforces all 5 MOAT wave64 fault checks with passing unit tests (positive/negative
  fixtures) + ruff clean, and static Seismic AVX-512 vs Zen 5 model note filed.
non_goals: []
tier: local
grounded:
  at: '2026-12-13'
  blobs:
    epyc-root:scripts/autokernel/reciprocal_source_preflight.py: 9692f2c03828bcb2da944263c7942dd177090b0b
    epyc-root:scripts/autokernel/primitive_contracts.py: 30e381b6c4fb702a81e6d6c5f8880810cf3b2845
---
