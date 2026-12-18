---
schema: epyc.brief.v1
id: EVAL-TTC-REFINEMENT-VS-COMP-SPLIT-1
box_text_sha: t:816873b9725a9c23
author: intake
written: '2026-12-18'
accepted: owner
where:
- epyc-root:handoffs/active/eval-tower-program.md
approach: 'Add a refinement-versus-composition task-type split to the existing TTC adoption receipt so looped-transformer
  or recirculation evaluations report longer-than-trained-chain generalization separately from refinement-only gains.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/unit/test_ttc_receipt_split.py
new_tests:
- tests/unit/test_ttc_receipt_split.py
non_goals:
- Zero inference runs; receipt schema/template update only.
tier: local
grounded:
  at: '2026-12-18'
  blobs:
    epyc-root:handoffs/active/eval-tower-program.md: 963d4b1362ce9b9b1a26b0d80d019df1932927e2
quality_override: intake-stage4-new-box-brief
---
