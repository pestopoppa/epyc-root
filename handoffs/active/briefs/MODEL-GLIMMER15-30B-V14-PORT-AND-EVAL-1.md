---
schema: epyc.brief.v1
id: MODEL-GLIMMER15-30B-V14-PORT-AND-EVAL-1
box_text_sha: t:e3e3586f4b5e6468
author: intake
written: '2026-12-20'
accepted: owner
where:
- epyc-root:handoffs/active/model-evaluation-queue.md
approach: 'Phase A is a pure rebase with tests and needs no GPU; Phase B starts only once the loader tests pass, uses stock
  weights, and judges on KLD, speed and knowledge together rather than speed alone.

  '
acceptance: pytest -p no:cacheprovider -o addopts="" tests/test_glimmer15_v14_port.py
non_goals:
- Do not alter the v13.1 champion or live production stack.
tier: local
grounded:
  at: '2026-12-20'
  blobs:
    epyc-root:handoffs/active/model-evaluation-queue.md: ed09d2bb1bfe4e249aacc37d8d6e27b2900507ce
new_tests:
- tests/test_glimmer15_v14_port.py
---
