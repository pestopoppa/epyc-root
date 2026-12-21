---
schema: epyc.brief.v1
id: EVAL-PASS-POW-K-REPORTING-1
box_text_sha: t:3dce04fb7335fd0f
author: intake
written: '2026-12-21'
accepted: owner
where:
- epyc-root:handoffs/active/eval-tower-program.md
approach: 'Extend eval_tower_summary_validator.py maj_vs_pass_at_k validation and raw-unit cross-check with unbiased combinatorial pass^k (pass_pow_k = C(c,k)/C(n,k)) and monotonicity bounds 0 <= pass_pow_k <= pass_at_1 <= pass_at_k <= 1, covered by deterministic synthetic unit tests.'
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_eval_tower_summary_validator.py
new_tests:
- tests/test_eval_tower_summary_validator.py
non_goals:
- Do not modify live AutoPilot or run inference evaluations.
tier: local
grounded:
  at: '2026-12-21'
  blobs:
    epyc-root:handoffs/active/eval-tower-program.md: 2a0ec5c4363d1ec47db641ae277a59f5cc05a5d3
---
