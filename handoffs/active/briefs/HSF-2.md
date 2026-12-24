---
schema: epyc.brief.v1
id: HSF-2
box_text_sha: b13d39a2280fcf32
author: backfill
written: '2026-11-20'
accepted: owner
where:
- epyc-orchestrator:scripts/server/orchestrator_stack.py::_build_role_command
approach: 'Add --metrics to the CPU llama-server argv in the main role builder (today only the GPU shadow lane builder at
  ~1355 emits it). Ship only inside the next signed stack-change package, never an ad-hoc relaunch.

  '
acceptance: python3 -m pytest -q tests/unit/test_cpu_role_command_metrics.py
new_tests:
- tests/unit/test_cpu_role_command_metrics.py
non_goals:
- no live relaunch of any server
tier: local
grounded:
  at: '2026-12-24'
  blobs:
    epyc-orchestrator:scripts/server/orchestrator_stack.py: dad25281079df38cf4c6d1cbd7acb910e3e83f0e
---
