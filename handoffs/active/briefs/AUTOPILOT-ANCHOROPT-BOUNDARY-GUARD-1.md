---
schema: epyc.brief.v1
id: AUTOPILOT-ANCHOROPT-BOUNDARY-GUARD-1
box_text_sha: t:12aa5d1095037be1
author: intake
written: '2026-12-18'
accepted: owner
where:
- epyc-root:handoffs/active/autopilot-program.md
- epyc-root:handoffs/active/memory-program.md
approach: 'Map one residual failure onto an existing Wave BI/BJ or MemRL boundary with eligible/fired/executed/outcome counters
  and a no-op control; evaluate write-side controllers on isolated copied stores with matched construction and later held-out
  queries while keeping episodic live-write isolation intact.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/unit/test_anchoropt_boundary_guard.py
new_tests:
- tests/unit/test_anchoropt_boundary_guard.py
non_goals:
- Do not enable live unisolated episodic writes or live skill pruning.
tier: local
grounded:
  at: '2026-12-18'
  blobs:
    epyc-root:handoffs/active/autopilot-program.md: 5a999adaf9fbd89334020d6e9cffc138013b4ca6
    epyc-root:handoffs/active/memory-program.md: 9a86d5e6100cc2a680783d98da2ef7120b13a0fa
quality_override: intake-stage4-new-box-brief
---
