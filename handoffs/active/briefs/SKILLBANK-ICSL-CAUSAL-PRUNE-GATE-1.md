---
schema: epyc.brief.v1
id: SKILLBANK-ICSL-CAUSAL-PRUNE-GATE-1
box_text_sha: t:cfbc5d99add67428
author: intake
written: '2026-12-18'
accepted: owner
where:
- epyc-root:handoffs/active/routing-program.md
approach: 'Update SkillBank advisory pruning so identify_icsl_prune_candidates explicitly refuses low-pick decisions when
  all-in prompting provides no measured pick event, document replay_icsl_prune_ab as descriptive cohort filtering, and specify
  the matched full-denominator later-window causal test required before live eviction.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/unit/test_skillbank_icsl_causal_gate.py
new_tests:
- tests/unit/test_skillbank_icsl_causal_gate.py
non_goals:
- Do not enable automatic live skill eviction.
tier: local
grounded:
  at: '2026-12-18'
  blobs:
    epyc-root:handoffs/active/routing-program.md: 9f38a9100226b6947c9c0417d5550cc398490a05
quality_override: intake-stage4-new-box-brief
---
