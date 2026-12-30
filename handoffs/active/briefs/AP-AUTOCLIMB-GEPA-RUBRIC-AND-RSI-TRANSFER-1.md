---
schema: epyc.brief.v1
id: AP-AUTOCLIMB-GEPA-RUBRIC-AND-RSI-TRANSFER-1
box_text_sha: t:7824fc420ff6407e
author: intake
written: '2026-12-30'
accepted: owner
where:
- epyc-root:handoffs/active/autopilot-program.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_selfforge_autoclimb.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_rsigalaxy_inlines.md
approach: '1) Add an offline versioned AutoClimb contrastive rubric evolution loop inside epyc-orchestrator GEPA Omni (gepa_optimizer.py
  / eval_tower_rubric.py): maintain a variance-ranked mixed-outcome buffer, propose/consolidate bounded criterion edits, and
  validate every candidate rubric against a frozen actor using cross-family judges plus length/position/claim-without-test
  perturbations.

  2) Connect accepted offline rubric versions to existing Linux CUA replay evidence (paired screenshot + accessibility tree
  checks with hallucination controls).

  3) Extend local RSI-Galaxy HarnessRegistry evaluation with trace-driven selected-module revisions, private scalar-only grading,
  and frozen second-backbone transfer cost accounting, passing targeted pytest and ruff.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_ap_autoclimb_gepa_rubric_rsi_transfer.py
new_tests:
- tests/unit/test_ap_autoclimb_gepa_rubric_rsi_transfer.py
non_goals:
- Strictly offline behind frozen actor snapshots; NEVER mutate live rubrics during active E24 AutoPilot trials.
tier: sol
grounded:
  at: '2026-12-30'
  blobs:
    epyc-root:handoffs/active/autopilot-program.md: b979bac9197ab53dd30058ae142d6df25bbb6662
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_selfforge_autoclimb.md: e95aa5264725b4c825e1055bf4a911fd984c03aa
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_rsigalaxy_inlines.md: 72415fcc5d1c56d31eea52db38062761f507e4cb
---
