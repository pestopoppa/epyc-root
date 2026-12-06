---
schema: epyc.brief.v1
id: AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1
box_text_sha: t:aad40b409fb8a899
author: intake
written: '2026-12-06'
accepted: auto
where:
- epyc-llama:tests/test-backend-ops.cpp
- epyc-inference-research:scripts/kernel_rnd/autokernel
approach: 'Add canary cases and a numeric-class column to the existing keep-gate runner; prove each canary with a seeded fault;
  keep FTZ-safe probe magnitudes on gfx90a.

  '
acceptance: The keep-gate report carries a numeric class for every touched op leg, every new canary catches its seeded fault,
  current champions show zero false positives within the stated runtime budget, and the QDEC sub-2^-14 count is recorded per
  served quant type.
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-llama:tests/test-backend-ops.cpp: ebbd6dd7835e6c1393f4d0c6d6a8bb6185b274e3
    epyc-inference-research:scripts/kernel_rnd/autokernel: tree:938cb90acc3fadf024e9f297e68e5b61dc59cdd7
---
