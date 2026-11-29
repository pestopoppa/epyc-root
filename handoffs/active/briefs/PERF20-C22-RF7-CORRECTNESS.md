---
schema: epyc.brief.v1
id: PERF20-C22-RF7-CORRECTNESS
box_text_sha: t:e87ac5daf5dbf651
author: owner
written: '2026-11-29'
accepted: owner
where:
- epyc-root:docs/reports/perf20-c22-attribution-20261129.md
- epyc-root:artifacts/analysis/v11-currentboot-20261128/perf20-screen/rf7-harness/README.md
approach: 'Port only the retained RF7 precision experiment and its travelling oracle members onto exact C22ce6. Verify default
  OFF, source/tree, full CPU/HIP artifacts and live library residency. Run only correctness-mode backend operations: OFF,
  legacy RF1 reference and RF7 PREC2 over the exact102 historical occurrences, preserving duplicated header membership, all15
  registered shapes and8 old failures. Preserve every numerical, unsupported, missing or route outcome; no performance op
  or served timing before a complete numeric pass.

  '
acceptance: python3 /mnt/raid0/llm/tmp/v11-native-matrix-packet-20261128/perf20-screen/rf7-ce6-correctness/check_complete.py
non_goals:
- No deployment, native serving-matrix credit, sampled decode speed comparison or threshold relaxation.
tier: sol
grounded:
  at: '2026-11-29'
  blobs:
    epyc-root:docs/reports/perf20-c22-attribution-20261129.md: 6447e710fce47b43f748e3ed4b694db1c5b12f9f
    epyc-root:artifacts/analysis/v11-currentboot-20261128/perf20-screen/rf7-harness/README.md: 03944bf5c793191053964c648dcb4c7c572c4e27
---
