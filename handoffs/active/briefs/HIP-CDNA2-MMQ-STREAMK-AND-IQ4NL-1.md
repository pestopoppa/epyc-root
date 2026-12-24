---
schema: epyc.brief.v1
id: HIP-CDNA2-MMQ-STREAMK-AND-IQ4NL-1
box_text_sha: t:16643186881cbcc9
author: intake
written: '2026-12-20'
accepted: owner
where:
- epyc-root:handoffs/active/kernel-champion-and-promotion.md
approach: 'Land lint first because it is free, then gate each patch arm separately behind build flags so a failing arm is
  dropped without touching the other; ABBA only after test-backend-ops is clean.

  '
acceptance: pytest -p no:cacheprovider -o addopts="" tests/test_hip_cdna2_mmq_arms.py
new_tests:
- tests/test_hip_cdna2_mmq_arms.py
non_goals:
- Do not alter the v13.1 champion or live production stack.
tier: local
grounded:
  at: '2026-12-24'
  blobs:
    epyc-root:handoffs/active/kernel-champion-and-promotion.md: 21b0dc1940edf0b121dbb9dd0c4db799df62b333
---
