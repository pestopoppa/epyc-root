---
schema: epyc.brief.v1
id: AP-RHE-RUBRIC-GATE-AND-TRIGGER-AUDIT-1
box_text_sha: t:70881cbe1d7a8709
author: intake
written: '2026-12-28'
accepted: owner
where:
- epyc-root:handoffs/active/autopilot-program.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k0_dair_swarms_rhe.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k1_ocd_rhe_papers.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k2_ocd_rhe_ftlc.md
- epyc-orchestrator:scripts/autopilot/harness_layers.py@de44ed29b
- epyc-orchestrator:scripts/autopilot/rejected_mutation_ledger.py@de44ed29b
approach: '1) Add default-OFF structured behavioral rubric records linked many-to-many with accepted and rejected realization
  entries in the mutation ledger, indexed via lightweight CPU embedding retrieval.

  2) Implement a pre-evaluation content gate rejecting benchmark question IDs, suite filenames, and trial-number recitations,
  paired with a structural-mutation trigger audit tagging unfired flag paths as inert.

  3) Add held-out test-view plus repeat-band promotion checks and a winner-base merge manifest that drops redundant advisory
  rules already enforced by code, validated via unit tests and offline journal replay.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_ap_rhe_rubric_gate_trigger_audit.py
new_tests:
- tests/unit/test_ap_rhe_rubric_gate_trigger_audit.py
non_goals:
- Do not turn new RHE gates ON by default before offline journal replay verifies false-positive rates.
tier: sol
grounded:
  at: '2026-12-28'
  blobs:
    epyc-root:handoffs/active/autopilot-program.md: c89ec0cbc88234d9a125645fe6c4242e712c79cd
    epyc-root:research/deep-dives/intake-20261228-dec28/k0_dair_swarms_rhe.md: d6113c54ecbd76501e7350bc033f840d4d406986
    epyc-root:research/deep-dives/intake-20261228-dec28/k1_ocd_rhe_papers.md: 44c731c42f2d0a0606ae4fc3f8f8f6e8ebd53c9d
    epyc-root:research/deep-dives/intake-20261228-dec28/k2_ocd_rhe_ftlc.md: 89692a846393adc074b3376e2e20668a6c428500
    epyc-orchestrator:scripts/autopilot/harness_layers.py@de44ed29b: d92983bc83d7542f9e79cdd0af6dc9a2b9b52d19
    epyc-orchestrator:scripts/autopilot/rejected_mutation_ledger.py@de44ed29b: a41611eee8ce88a6fecb9c5ee453647109f9c901
---
