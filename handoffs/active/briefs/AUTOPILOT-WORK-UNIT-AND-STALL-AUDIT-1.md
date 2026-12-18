---
schema: epyc.brief.v1
id: AUTOPILOT-WORK-UNIT-AND-STALL-AUDIT-1
box_text_sha: t:a1ebd6ba34812dec
author: intake
written: '2026-12-18'
accepted: owner
where:
- epyc-root:handoffs/active/autopilot-program.md
approach: 'Extend existing AutoPilot trial/journal analysis with generated-token work, attempts, accepted changes, intervention
  boundary, and observed execution; audit pinned autoresearch-scaling manifests and corpus counts offline (13,081 graded rows
  in HF card intake-4277 vs 14,325 cited in 4249) and batch-drift controls.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/unit/test_autopilot_work_unit_audit.py
new_tests:
- tests/unit/test_autopilot_work_unit_audit.py
non_goals:
- Do not import a second controller or launch 100-agent search.
tier: local
grounded:
  at: '2026-12-18'
  blobs:
    epyc-root:handoffs/active/autopilot-program.md: 5a999adaf9fbd89334020d6e9cffc138013b4ca6
quality_override: intake-stage4-new-box-brief
---
