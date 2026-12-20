---
schema: epyc.brief.v1
id: HARNESS-EXPLICIT-GIVEUP-TOOL-1
box_text_sha: t:34238c3a1da293be
author: intake
written: '2026-12-20'
accepted: owner
where:
- epyc-root:handoffs/active/harness-program.md
approach: 'Keep the new tool behind a flag so the default schema is byte-identical; prove routing parity in a unit test before
  spending any inference on the comparison run.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_harness_giveup_tool.py
new_tests:
- tests/test_harness_giveup_tool.py
non_goals:
- Do not alter the v13.1 champion or live production stack.
tier: local
grounded:
  at: '2026-12-20'
  blobs:
    epyc-root:handoffs/active/harness-program.md: 06a3ec6dfff4ddd94105765d56e26fb0ed10496b
---
