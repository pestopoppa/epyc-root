---
schema: epyc.brief.v1
id: UFH-QWENDIVE-DUPLEX-GESTURE-SCHEMA-1
box_text_sha: t:34e51b4fc49b536e
author: intake
written: '2026-12-27'
accepted: owner
where:
- epyc-root:handoffs/active/harness-program.md
- epyc-orchestrator:src/cua/linux_sandbox_harness.py@ac86af640
- epyc-root:research/deep-dives/intake-20261227-dec27/k0_qwendive.md
- epyc-root:research/deep-dives/intake-20261227-dec27/k1_misc_a.md
approach: '1) Add a local-only authenticated transport boundary above the existing Linux CUA sandbox rejecting wildcard interfaces,
  missing credentials, and unauthorized background shell shortcuts before any action executes.

  2) Implement a per-seat interrupt/steer queue coordinator and a batch-owned input-state tracker enforcing receipt deadlines,
  reverse key/button release on disconnect or timeout, request-scoped cancellation, and gesture-aware loop detection.

  3) Bundle screenshot hash, accessibility tree snapshot, and generation counter into one freshness check and translate closed-allowlist
  desktop commands into structured schema constraints for the local GPU model server.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_ufh_qwendive_duplex_gesture_schema.py
new_tests:
- tests/unit/test_ufh_qwendive_duplex_gesture_schema.py
non_goals:
- Do not bind 0.0.0.0 by default, bypass Wayland/AT-SPI sandbox seat approvals, or bundle edge SenseVoice ASR (monitored in
  M4).
tier: sol
grounded:
  at: '2026-12-27'
  blobs:
    epyc-root:handoffs/active/harness-program.md: 01054f9ea415853e1f0aa70bceb005e77998c4a6
    epyc-orchestrator:src/cua/linux_sandbox_harness.py@ac86af640: c1b7f132dbb019dec77287c13452688ed3566f49
    epyc-root:research/deep-dives/intake-20261227-dec27/k0_qwendive.md: 2d67e7d5adef1bd734086d454b66d14d4a0a4cf2
    epyc-root:research/deep-dives/intake-20261227-dec27/k1_misc_a.md: 205ec5984b6a2979be1e3b8bbd70772ac235d083
---
