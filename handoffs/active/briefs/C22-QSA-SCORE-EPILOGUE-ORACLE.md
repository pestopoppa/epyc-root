---
schema: epyc.brief.v1
id: C22-QSA-SCORE-EPILOGUE-ORACLE
box_text_sha: t:548e0571bebc99d2
author: owner
written: '2026-11-29'
accepted: owner
where:
- epyc-root:artifacts/analysis/v11-currentboot-20261128/PERF20-POST-R5-PROPOSED.md
approach: 'Retain the selected F32 tinyBLAS microkernel arithmetic and compare its store-sink variant against uninstrumented
  stock and witnessed OFF. Actual dispatch, tile counts, final bytes and tied ordered IDs are decisive; any arithmetic or
  path mismatch rejects this bounded variant.

  '
acceptance: python3 /mnt/raid0/llm/tmp/v11-native-matrix-packet-20261128/perf20-screen/qsa-score-epilogue-oracle-PROPOSED/run_oracle.py verify --qualification-sha256 05a615a656936e67402e706f37de445f0b8677f5dd9d779aec5d5f2667695212 /mnt/raid0/llm/tmp/v11-native-matrix-packet-20261128/perf20-screen/qsa-score-epilogue-oracle-build-20261129-r1/result
non_goals:
- No serving or speed claim from synthetic fixtures; no new grading ladder or policy amendment.
tier: sol
grounded:
  at: '2026-11-29'
  blobs:
    epyc-root:artifacts/analysis/v11-currentboot-20261128/PERF20-POST-R5-PROPOSED.md: 46c935864c34d9443413745ec321d74c33f5b47b
---
