---
schema: epyc.brief.v1
id: AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1
box_text_sha: t:3ff115a52d8db188
author: intake
written: '2026-12-04'
accepted: owner
where:
- epyc-llama:tests/test-backend-ops.cpp
- epyc-root:scripts/autokernel/
approach: 'Generate boundary-shape matrices per op, add repeat-run determinism and LDS stress modes, and validate each canary
  against a seeded fault before enabling it in the keep gate.

  '
acceptance: 'Verified: Canary suite runs in the AK keep gate, detects seeded boundary and race faults for every touched op,
  and shows zero false positives on current champions within a stated runtime budget.'
non_goals: []
tier: local
grounded:
  at: '2026-12-04'
  blobs:
    epyc-llama:tests/test-backend-ops.cpp: ebbd6dd7835e6c1393f4d0c6d6a8bb6185b274e3
    epyc-root:scripts/autokernel/: tree:c1b80a4d2b8617d4779b5a464cfff7558cf57a5c
---
