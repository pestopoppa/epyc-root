---
schema: epyc.brief.v1
id: MEGAVERIFY-HIP-CONTRACTS-1
box_text_sha: t:769f8dd47720b16d
author: intake
written: '2026-12-15'
accepted: owner
where:
- epyc-root:scripts/autokernel/primitive_contracts.py
approach: 'Encode MegaVerify''s task/link permission and epoch-counter vector-clock replay for HIP synchronization primitives
  offline in Python, including explicit MI210 104-CU residency deadlock tests.

  '
acceptance: Offline HIP vector-clock contract verifier passes targeted pytest on clean kernels and rejects planted race/deadlock/residency-violation
  fixtures with ruff clean.
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-root:scripts/autokernel/primitive_contracts.py: 30e381b6c4fb702a81e6d6c5f8880810cf3b2845
---
