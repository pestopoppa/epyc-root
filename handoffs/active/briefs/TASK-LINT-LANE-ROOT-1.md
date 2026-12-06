---
schema: epyc.brief.v1
id: TASK-LINT-LANE-ROOT-1
box_text_sha: t:82e689bb2977de21
author: wrap-up
written: '2026-12-06'
accepted: auto
where:
- epyc-root:scripts/handoffs/task_lint_core.py::path_exists
- epyc-root:scripts/handoffs/task_lint.py
approach: 'Derive the epyc-root entry of REPOS from the checkout containing the script, and keep the sibling repos at their
  /workspace/repos paths. Keep /workspace as a fallback only if callers outside a checkout need it.

  '
acceptance: A test lints a box in a temporary checkout whose input exists only there and reports no missing input, and a truly
  absent path is still reported missing.
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-root:scripts/handoffs/task_lint_core.py: 9e03e08beb0ca1485da1b3d98eabc82ed75c2327
    epyc-root:scripts/handoffs/task_lint.py: 333907b6e00e4c6e8811e219a2f8017500b63756
---
