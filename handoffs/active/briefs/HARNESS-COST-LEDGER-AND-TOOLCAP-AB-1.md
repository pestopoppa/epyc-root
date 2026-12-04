---
schema: epyc.brief.v1
id: HARNESS-COST-LEDGER-AND-TOOLCAP-AB-1
box_text_sha: t:1f8b2983a7780f74
author: intake
written: '2026-12-04'
accepted: owner
where:
- epyc-orchestrator:src/
- epyc-root:scripts/benchmark/
approach: 'Instrument token accounting per task, add a configurable tool-output cap, and run paired capped/uncapped evaluations
  on a frozen task set.

  '
acceptance: 'Verified: Paired capped vs uncapped runs report success with CI, token cost by category and truncation-caused
  failures, with an adopt/close verdict and an N/2 futility look.'
non_goals: []
tier: local
grounded:
  at: '2026-12-04'
  blobs:
    epyc-orchestrator:src/: tree:557959dae930a34450a7c10ab6d8dbab8f53f66c
    epyc-root:scripts/benchmark/: tree:743afab0f1c746c5ff1ea3e7b8b55012866dcbdd
---
