---
schema: epyc.brief.v1
id: AP-DURABLE-SESSION-AND-TYPED-RETRY-1
box_text_sha: t:f43e8e2a973daad0
author: intake
written: '2026-12-28'
accepted: owner
where:
- epyc-root:handoffs/active/autopilot-program.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k0_context_durability.md
- epyc-orchestrator:scripts/autopilot/state_store.py@de44ed29b
approach: '1) Extend the atomic autopilot state store to record job ID, harness session ID, attempt counter, completed-step
  markers, and output deduplication keys prior to first worker dispatch.

  2) Introduce a six-class failure classifier separating rate limits, context pressure, network faults, progress stalls, setup
  errors, and human blocks with bounded retry policies isolated from daemon health recovery.

  3) Add deterministic crash-injection and frozen event-stream unit tests proving same-session resume, exact-once committed
  effects, non-retry of human blocks, and preservation of healthy slow tools and pause latches.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_ap_durable_session_typed_retry.py
new_tests:
- tests/unit/test_ap_durable_session_typed_retry.py
non_goals:
- Do not weaken pause/halt-latch ownership or alter running daemon API-health recovery loops.
tier: sol
grounded:
  at: '2026-12-28'
  blobs:
    epyc-root:handoffs/active/autopilot-program.md: c89ec0cbc88234d9a125645fe6c4242e712c79cd
    epyc-root:research/deep-dives/intake-20261228-dec28/k0_context_durability.md: b5f6a48cab940891c212d6cb14aa26fe0ce31f06
    epyc-orchestrator:scripts/autopilot/state_store.py@de44ed29b: 76fb46e1a463706225926c0e922f640bc4a6f076
---
