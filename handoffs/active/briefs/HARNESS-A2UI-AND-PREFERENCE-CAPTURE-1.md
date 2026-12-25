---
schema: epyc.brief.v1
id: HARNESS-A2UI-AND-PREFERENCE-CAPTURE-1
box_text_sha: t:8edd263527d165a7
author: intake
written: '2026-12-25'
accepted: owner
where:
- epyc-orchestrator:src/api/admission.py@64cabac49
- epyc-orchestrator:src/sse_utils.py@64cabac49
- epyc-root:handoffs/active/harness-program.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w0p.md
approach: '1) Define a strict component allowlist schema for declarative A2UI SSE frames rejecting arbitrary HTML/script payloads
  and enforcing single-use host-signed replay nonces on UI action callbacks. 2) Add an append-only human preference event
  schema (accept/reject/revise with explicit actor=''human'' provenance) strictly partitioned from actor=''system'' escalation
  events. 3) Cover allowlist rejection, nonce replay attacks, and preference-log integrity with deterministic pytest unit
  tests.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_a2ui_preference_capture.py
new_tests:
- tests/unit/test_a2ui_preference_capture.py
non_goals:
- Do not deploy the full Univer Open Workspace 22-app stack or expose unauthenticated UI endpoints.
tier: luna
grounded:
  at: '2026-12-25'
  blobs:
    epyc-orchestrator:src/api/admission.py@64cabac49: 9af098f24f287bd0809c8609e8a08a8e4536574c
    epyc-orchestrator:src/sse_utils.py@64cabac49: 6d8b856ce095c45b2189e329ff2134062c35da05
    epyc-root:handoffs/active/harness-program.md: b1902d196e40ceb5ae849b7a4d9664ec309b8c9f
    epyc-root:research/deep-dives/intake-20261225-dec25/w0p.md: 4befc96f13dd5009cba1336db60e5baf918e7dfb
---
