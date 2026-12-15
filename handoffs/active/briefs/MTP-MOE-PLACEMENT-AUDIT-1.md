---
schema: epyc.brief.v1
id: MTP-MOE-PLACEMENT-AUDIT-1
box_text_sha: t:bc26eb9635ac44b7
author: intake
written: '2026-12-15'
accepted: owner
where:
- epyc-llama:tools/server/server-context.cpp
- epyc-orchestrator:scripts/server/orchestrator_stack.py
approach: 'Inspect all orchestrator and shadow server launch scripts for --n-cpu-moe combined with MTP draft models, add an
  explicit placement warning/guard matching PR #34774, and verify equal-VRAM placement if affected.

  '
acceptance: Manifest audit and unit-tested placement guard pass pytest + ruff clean, plus paired equal-VRAM measurement if
  any hybrid lane places MTP on CPU under -ncmoe.
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-llama:tools/server/server-context.cpp: 7937f1c1985574e9e3869875e281ab02c13a3361
    epyc-orchestrator:scripts/server/orchestrator_stack.py: dad25281079df38cf4c6d1cbd7acb910e3e83f0e
---
