---
schema: epyc.brief.v1
id: AKX-ARBOR-RECEIPT-AND-ATTRIBUTION-1
box_text_sha: t:c9e8dd96c5f5a300
author: intake
written: '2026-12-03'
accepted: owner
where:
- epyc-inference-research:scripts/kernel_rnd/autokernel
- epyc-orchestrator:src/autopilot_core
approach: 'Add typed fields to the AKX receipt validator and archive ledger: NOT_MEASURED outcome (neutral to bandit scoring),
  4-way failure_attribution (candidate/env/harness/unknown), stack_pin, falsification_probe, provisional-until-E2E flag, and
  mandatory workload/precision/acceptance-source/regression_rate disclosure fields. Keep op-ak-hold launch_only respected.

  '
acceptance: 'Verified: schema validator and unit tests reject receipts missing mandatory disclosure, stack-pin, or attribution
  fields, confirm NOT_MEASURED neutrality in bandit updates, and lock microbench-only wins as provisional until E2E confirmation.'
non_goals:
- Do not launch autonomous AutoKernel search loops or quote quarantined intake-3369 claims as evidence.
tier: local
grounded:
  at: '2026-12-03'
  blobs:
    epyc-inference-research:scripts/kernel_rnd/autokernel: tree:264468900519483b6b6a7784a53ddca6d9485004
    epyc-orchestrator:src/autopilot_core: tree:913904462b001e033296bfd5cc5acd71655eecba
---
