---
schema: epyc.brief.v1
id: QWEN4-35B-LINEUP-SWAP-PACKAGE-1
box_text_sha: t:56a74146401b8137
author: intake
written: '2026-12-04'
accepted: owner
where:
- epyc-orchestrator:stack_templates/default.yaml
- epyc-orchestrator:orchestration/
- epyc-orchestrator:src/routing/
approach: 'Generate the 14-file diff from one model-id/artifact/template-SHA source, substitute P3-measured ceilings, re-point
  dashboards, and emit a rollback package; validate by dry-run apply plus grep and registry validators.

  '
acceptance: 'Verified: Dry-run apply leaves zero qwen3.6-35b-a3b-mtp-q8_0 references in the 14 files, registry validators
  pass, ceilings cite only P3 artifacts, the template SHA matches the P2 pin, and the rollback package restores byte-identical
  files.'
non_goals: []
tier: local
grounded:
  at: '2026-12-04'
  blobs:
    epyc-orchestrator:stack_templates/default.yaml: 20d1f7053c747a4c2eb545c269b8dd95ff421c41
    epyc-orchestrator:orchestration/: tree:1f9121cbadb1103fef0e4d5ffe90b4f89faaf207
    epyc-orchestrator:src/routing/: tree:d3da58333c958a536b2063b58ad9f6e420d711cc
---
