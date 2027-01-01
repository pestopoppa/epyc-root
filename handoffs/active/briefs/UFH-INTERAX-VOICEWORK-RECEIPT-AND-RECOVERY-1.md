---
schema: epyc.brief.v1
id: UFH-INTERAX-VOICEWORK-RECEIPT-AND-RECOVERY-1
box_text_sha: t:fd61963d4f271c70
author: intake
written: '2027-01-01'
accepted: owner
where:
- epyc-root:handoffs/active/harness-program.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w0_interax_overview.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w0_interax_arch_runtime.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w1_interax_a2a.md
approach: '1) Refactor our duplex voice-and-CUA control loop to decouple interruptible speech turns from a session-scoped
  backend facade maintaining detached state snapshots, monotonic revision counters, content-hash artifact diffs, and SQLite
  receipt deduplication keyed by inbound message identifiers.

  2) Implement fenced mid-flight task redirection and cancellation guaranteeing zero late writes after abort, and wire our
  landed portable save/restore checkpoint envelope so dropped streams or server restarts resume cleanly without duplicate
  execution.

  3) Build an automated offline fault-injection stress harness running at least one thousand randomized interruption, redirect,
  cancel, early-close, and reconnect scenarios and assert strict invariant pass rates.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_ufh_interax_voicework_receipt_recovery.py
new_tests:
- tests/unit/test_ufh_interax_voicework_receipt_recovery.py
non_goals:
- Pure-CPU orchestrator engineering and offline fault-injection only; do not replace epyc-orchestrator with external runtimes.
tier: sol
grounded:
  at: '2027-01-01'
  blobs:
    epyc-root:handoffs/active/harness-program.md: 93bc12aa010940d2b3571e8090b100e69a9d8f48
    epyc-root:research/deep-dives/intake-20270101-jan01/w0_interax_overview.md: 245bc7d2940fefae81416ad7195faad381daa6a2
    epyc-root:research/deep-dives/intake-20270101-jan01/w0_interax_arch_runtime.md: b97eef59348bcde9fc6c8f0fe5f530093dcac8a1
    epyc-root:research/deep-dives/intake-20270101-jan01/w1_interax_a2a.md: e1f003fd23cb400bc5d0ba9471123410539d3171
---
