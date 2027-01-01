---
schema: epyc.brief.v1
id: ORCH-HERMES-OVERHEAD-PARITY-AND-REDACT-1
box_text_sha: t:bb1e7ce48205c8d6
author: intake
written: '2027-01-01'
accepted: owner
where:
- epyc-root:handoffs/active/engineering-hygiene-backlog.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w0_hermes_blood_a.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w0_hermes_blood_b.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w1_swarms_hermes_ext.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w2_derpk31_hermes_ext.md
approach: '1) Write an instant-response loopback mock inference server and benchmark driver measuring pure Python startup,
  routing, tool dispatch, and JSON serialization milliseconds decoupled from LLM generation latency.

  2) Introduce a machine-checked behaviour-inventory parity map format and linter for AutoPilot refactoring requiring explicit
  test or side-by-side proof before marking any capability migrated while flagging unported gaps honestly.

  3) Audit every tool-output boundary to guarantee secrets are scrubbed before reaching model context, structured logs, or
  SQLite stores, scrub child subprocess environments, and define versioned stdio plugin hook contracts validated via pytest.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_orch_hermes_overhead_parity_redact.py
new_tests:
- tests/unit/test_orch_hermes_overhead_parity_redact.py
non_goals:
- Strictly ZERO Blood rewrite of epyc-orchestrator; pure Python hardening and measurement only.
tier: sol
grounded:
  at: '2027-01-01'
  blobs:
    epyc-root:handoffs/active/engineering-hygiene-backlog.md: 4e443c0d3dd46ce120e83c2f8a1bc0f4d940e61a
    epyc-root:research/deep-dives/intake-20270101-jan01/w0_hermes_blood_a.md: f233850fcb24055ba203ce3ff6714d40d09eec04
    epyc-root:research/deep-dives/intake-20270101-jan01/w0_hermes_blood_b.md: 2bb064a4b6500bf91f99a33992d1cbdd10b84eb6
    epyc-root:research/deep-dives/intake-20270101-jan01/w1_swarms_hermes_ext.md: 1e2ac9c97c491548c314dd8c0849f8843991c083
    epyc-root:research/deep-dives/intake-20270101-jan01/w2_derpk31_hermes_ext.md: 4770bc53a7e53a5f0265a7c090087d83dfba3163
---
