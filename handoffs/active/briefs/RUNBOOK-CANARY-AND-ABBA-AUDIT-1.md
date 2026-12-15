---
schema: epyc.brief.v1
id: RUNBOOK-CANARY-AND-ABBA-AUDIT-1
box_text_sha: t:eb035810749c32cb
author: intake
written: '2026-12-15'
accepted: owner
where:
- epyc-root:scripts/autokernel/primitive_contracts.py
approach: 'Map every cuda-xray verification gate onto our Runbook v1.1 and AutoKernel scripts to isolate genuine gaps (universal
  guard canaries, Holm-Bonferroni multiple-comparison ABBA CIs, 8 MB L2 flush spec, wave64 VGPR/LDS cliffs) and add unit-tested
  checks.

  '
acceptance: Audit note and missing guard-buffer / Holm-Bonferroni ABBA / MI210 occupancy-cliff helpers pass targeted pytest
  + ruff clean with retired AutoKernel loop hold unchanged.
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-root:scripts/autokernel/primitive_contracts.py: 30e381b6c4fb702a81e6d6c5f8880810cf3b2845
---
