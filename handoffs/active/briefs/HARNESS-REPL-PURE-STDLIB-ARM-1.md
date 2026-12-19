---
schema: epyc.brief.v1
id: HARNESS-REPL-PURE-STDLIB-ARM-1
box_text_sha: t:79d1b1c61bc96390
author: intake
written: '2026-12-19'
accepted: owner
where:
- epyc-root:handoffs/active/harness-program.md
approach: 'Add a default-off tool-surface arm that hides redundant wrapper tools while keeping the sandboxed REPL, then A/B
  it through the existing tool-surface suite measuring tokens per solved task.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_repl_pure_stdlib_arm.py
new_tests:
- tests/test_repl_pure_stdlib_arm.py
non_goals:
- Do not adopt an unsandboxed execution model.
tier: local
grounded:
  at: '2026-12-19'
  blobs:
    epyc-root:handoffs/active/harness-program.md: 84fb50ace9cebc450dc656ed70007ff8932c3129
---
