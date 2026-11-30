---
schema: epyc.brief.v1
id: HARNESS-SHEPHERD-PERM-AND-CRO-1
box_text_sha: t:0c0471f0468afcfe
author: intake
written: '2026-11-30'
accepted: owner
where:
- epyc-orchestrator:src/features.py
- epyc-orchestrator:src/edit_transaction.py
- epyc-orchestrator:src/trace/replay/driver.py
- epyc-root:research/deep-dives/intake-nov30-mega-batch/harness-vdm-ebr-shepherd-sag-ebpf.md
approach: 'Extend existing edit_transaction.py and trace replay infrastructure behind default-False feature switches without
  duplicating event stores. Combine kernel filesystem confinement, network egress taint enforcement, and commit-time verification
  outside neural routing; add non-destructive patch staging with three-way merge plus counterfactual suffix replay for credit
  assignment.

  '
acceptance: Orchestrator unit suites pass on symlink/inode confinement refusal, retained-proposal three-way apply/conflict,
  and counterfactual suffix-replay plus fork-point credit fixtures behind default-False flags.
non_goals:
- Do not require BranchFS kernel >= 6.9 FOPEN_PASSTHROUGH or flip default-False flags on.
tier: terra
grounded:
  at: '2026-11-30'
  blobs:
    epyc-orchestrator:src/features.py: 6d23ada2011711ec6bc2659fe01af3eaa4759613
    epyc-orchestrator:src/edit_transaction.py: ea7aeaa122e543f53e61e4eba3d33ec4b906546d
    epyc-orchestrator:src/trace/replay/driver.py: 0f90a7b556d002def214aa0aab7e42e363a289eb
    epyc-root:research/deep-dives/intake-nov30-mega-batch/harness-vdm-ebr-shepherd-sag-ebpf.md: e4e9ff1f39d374fd99d3f84b5540f52c5d0ac57e
---
