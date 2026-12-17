---
schema: epyc.brief.v1
id: AKX-LACHESIS-LITMUS-AND-SENTRYWARD-1
box_text_sha: t:16403cbe24828e96
author: intake
written: '2026-12-17'
accepted: owner
where:
- epyc-root:handoffs/active/autokernel-akx-program.md
approach: 'Upgrade AKX manual verification receipts with Hyperloom 3-arm stock/final/final-minus-kernel ablation and Lachesis
  metadata, add bounded gfx90a release/acquire & LDS-reuse litmus fixtures with weakened-order failure controls, and draft
  an advisory SentryWard AMD event adapter spec.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_akx_lachesis_litmus.py
new_tests:
- tests/test_akx_lachesis_litmus.py
non_goals:
- Keep the retired AutoKernel autonomous search loop hard-held.
tier: local
grounded:
  at: '2026-12-17'
  blobs:
    epyc-root:handoffs/active/autokernel-akx-program.md: 3b740e4bb58d73142f95cdeadaf8591bd9e2722a
quality_override: intake-stage4-new-box-brief
---
