---
schema: epyc.brief.v1
id: AP-EVIMAP-RERUN-GATE-AND-CREDIT-1
box_text_sha: t:78e3a91e4cb3515a
author: intake
written: '2026-12-31'
accepted: owner
where:
- epyc-root:handoffs/active/autopilot-program.md
- epyc-root:handoffs/active/harness-program.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w0_evimap_lorarank.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w1_evimap_lora_code.md
approach: '1) Record an immutable upstream commit hash for the reference evolution codebase and translate its probe, selection-gate,
  and history-map routines into stateless pure-Python modules with deterministic fixtures.

  2) Integrate the shadow scoring logic behind an off-by-default flag in our offline optimization and forum trackers: maintain
  per-item smoothed pass rates and stability buckets, re-evaluate only the top candidate on matched acceptance prompts using
  frozen parent baselines, and require repeated reversals before awarding bug-fix credit while preserving legacy ledgers alongside.

  3) Add thorough unit tests checking stability classification, threshold edges, tie-breaking, and complete isolation from
  active live optimization runs.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_ap_evimap_rerun_gate_credit.py
new_tests:
- tests/unit/test_ap_evimap_rerun_gate_credit.py
non_goals:
- Default-off pure-CPU offline wiring only; zero mutation of live E24 AutoPilot loops.
tier: sol
grounded:
  at: '2026-12-31'
  blobs:
    epyc-root:handoffs/active/autopilot-program.md: 61b4ca26dd2a2eb53a57cd2a0d41e09786a38c81
    epyc-root:handoffs/active/harness-program.md: b0b0ec42a114d98c71e6c3bd36df529ea23640f1
    epyc-root:research/deep-dives/intake-20261231-dec31/w0_evimap_lorarank.md: be2a1c3e8bac09efaac9d36c026700a3de243ffb
    epyc-root:research/deep-dives/intake-20261231-dec31/w1_evimap_lora_code.md: ca54305e35eb9c2c8d9b2d50246eeff5e12ab5bf
---
