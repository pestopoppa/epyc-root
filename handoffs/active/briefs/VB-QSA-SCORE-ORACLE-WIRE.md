---
schema: epyc.brief.v1
id: VB-QSA-SCORE-ORACLE-WIRE
box_text_sha: t:e4a067bf91f71ad4
author: owner
written: '2026-11-29'
accepted: owner
where:
- epyc-root:scripts/vidya/adapters/README.md
approach: 'Extend the existing software-conformance projection for original source/toolchain/case and stock/OFF/ON outcomes.
  Retain missing and failed cases, reject changed dispatch or arithmetic, and prove the projected record is visible in planning
  context through the existing grader.

  '
acceptance: python3 -m pytest -q tests/unit/test_vidya_qsa_score_oracle.py
new_tests:
- tests/unit/test_vidya_qsa_score_oracle.py
non_goals:
- No serving or speed claim from synthetic fixtures; no new grading ladder or policy amendment.
tier: sol
grounded:
  at: '2026-11-29'
  blobs:
    epyc-root:scripts/vidya/adapters/README.md: 1174baa6816d4487013fbeb8a85508f1fd458197
---
