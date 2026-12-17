---
schema: epyc.brief.v1
id: HARNESS-DIAG-RAS-AND-NANOCODE-CI-1
box_text_sha: t:bfbfc5af5e45c085
author: intake
written: '2026-12-17'
accepted: owner
where:
- epyc-root:handoffs/active/harness-program.md
approach: 'Fold 2612.26833 routing/adherence/scope conditions into HARNESS-FAILURE-CODE-TAGGER-1 and skill-trigger regression
  over saved traces, plus reuse nanocode-eval-results raw-attempt CI/denominator reporting and harness-leaderboard timeout/overflow/re-read
  audit checks.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_harness_diag_ras_ci.py
new_tests:
- tests/test_harness_diag_ras_ci.py
non_goals:
- Do not cite Nanocode TB 4.1 pass rates as harness rankings (inside CI, stitched Pi).
tier: local
grounded:
  at: '2026-12-17'
  blobs:
    epyc-root:handoffs/active/harness-program.md: 1a77c1e744a1f9a3e1dc8407d3a5c15f2c5e6d1f
quality_override: intake-stage4-new-box-brief
---
