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
  at: '2026-12-24'
  blobs:
    epyc-root:handoffs/active/harness-program.md: dd8491d32609e00c6e7c3e57c79f39403349e110
---
