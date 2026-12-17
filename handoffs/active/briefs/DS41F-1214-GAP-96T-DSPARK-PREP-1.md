---
schema: epyc.brief.v1
id: DS41F-1214-GAP-96T-DSPARK-PREP-1
box_text_sha: t:4514754d53cbe01d
author: intake
written: '2026-12-17'
accepted: owner
where:
- epyc-root:handoffs/active/deepseek-v41-flash-evaluation.md
approach: 'Prepare matched offline local DS41F-1214 AD-MXFP4+LoRA benchmark inputs for 48T vs 96T (with DIMM A-F 80 C thermal
  guard), plain vs compatible 1214 DSpark drafter, and np1/2/4/8/16 steady-vs-whole-run accounting; separately compile an
  offline MaxCrush codec/KLD evidence packet.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_ds41f_1214_gap_prep.py
new_tests:
- tests/test_ds41f_1214_gap_prep.py
non_goals:
- Do not touch live :8074 serving during prep or promote quarantined EXO inline claims.
tier: local
grounded:
  at: '2026-12-17'
  blobs:
    epyc-root:handoffs/active/deepseek-v41-flash-evaluation.md: d173a0d41cbaddb83cd8717065c278697a644afd
quality_override: intake-stage4-new-box-brief
---
