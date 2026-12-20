---
schema: epyc.brief.v1
id: ORCH-KSTAR-DIVERSITY-TELEMETRY-1
box_text_sha: t:eb7dba32b48d1e42
author: intake
written: '2026-12-20'
accepted: owner
where:
- epyc-root:handoffs/active/reviewer-control-plane.md
approach: 'Pure offline numerics over stored transcripts: embed, centre, take covariance eigenvalues, exponentiate entropy;
  fixed synthetic fixtures give deterministic tests before any real panel is scored.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_kstar_diversity_telemetry.py
new_tests:
- tests/test_kstar_diversity_telemetry.py
non_goals:
- Do not alter the v13.1 champion or live production stack.
tier: local
grounded:
  at: '2026-12-20'
  blobs:
    epyc-root:handoffs/active/reviewer-control-plane.md: 3376c273875007baacbf2b0ea632c4af859e80e6
---
