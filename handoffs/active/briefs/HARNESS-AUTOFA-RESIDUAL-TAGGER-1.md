---
schema: epyc.brief.v1
id: HARNESS-AUTOFA-RESIDUAL-TAGGER-1
box_text_sha: t:16b1f6ee5241db10
author: intake
written: '2026-12-18'
accepted: owner
where:
- epyc-root:handoffs/active/harness-program.md
approach: 'Add residual-cohort discovery and cited-event primary model-versus-harness labels (retaining secondary multi-label
  codes) to the existing failure tagger; compare fixed-taxonomy-only vs discovery-assisted coverage on frozen and held-out
  saved traces.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/unit/test_autofa_residual_tagger.py
new_tests:
- tests/unit/test_autofa_residual_tagger.py
non_goals:
- Zero live inference runs; operate strictly on saved traces.
tier: local
grounded:
  at: '2026-12-18'
  blobs:
    epyc-root:handoffs/active/harness-program.md: a21e205f2c540c04ed814c06e7d716e38124b443
quality_override: intake-stage4-new-box-brief
---
