---
schema: epyc.brief.v1
id: EVAL-FACTORIO-T5-VERIFIER-PILOT-1
box_text_sha: t:738e2d476088d2b5
author: intake
written: '2026-12-17'
accepted: owner
where:
- epyc-root:handoffs/active/eval-tower-program.md
- epyc-orchestrator:src/autopilot_core/tier_specs.py
approach: 'Keep local 60-task T4 baseline (44/60 = 73.3%) intact and spec a bounded separate T5 two-world FactorioBench verifier/adapter
  pilot (1 circuits + 1 repair world, save-hash, no-change fail control, unseen-shift replay, missing-as-failure export);
  resolve tier_specs.py T5 registration and T4 provenance.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_factorio_t5_verifier_spec.py
new_tests:
- tests/test_factorio_t5_verifier_spec.py
non_goals:
- Do not replace T4, provision Factorio licenses, or run 6h rollouts until pilot passes.
tier: local
grounded:
  at: '2026-12-17'
  blobs:
    epyc-root:handoffs/active/eval-tower-program.md: 8b5c9acb118586f55f7fd00981371628d07bb586
    epyc-orchestrator:src/autopilot_core/tier_specs.py: 7c19887743e5aaadda0989334029c75ee4410186
quality_override: intake-stage4-new-box-brief
---
