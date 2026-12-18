---
schema: epyc.brief.v1
id: COLAB-PLATONIC-RECALL-SCREEN-1
box_text_sha: t:f676e4c38ebd26ec
author: intake
written: '2026-12-18'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
approach: 'Prepare and run a bounded closed-form centered orthogonal Procrustes 200/200 relation/subject-disjoint factual-recall
  screen (EPYC CPU SVD fit preferred, 0 G4-h; optional <0.5 G4-h activation collection held behind explicit eligibility review)
  comparing 0-shot, 3-shot, mean-shift, identity, shuffled pairs, rank-64, and full rotation with paired bootstrap/McNemar
  CIs and isolated reference-harness parity.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_platonic_recall_screen.py
new_tests:
- tests/test_platonic_recall_screen.py
non_goals:
- Do not spend Colab hours without explicit eligibility sign-off; do not mutate production llama.cpp.
tier: local
grounded:
  at: '2026-12-18'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 53eeb75cf331c5e591ab1afaa0167906155badfe
quality_override: intake-stage4-new-box-brief
---
