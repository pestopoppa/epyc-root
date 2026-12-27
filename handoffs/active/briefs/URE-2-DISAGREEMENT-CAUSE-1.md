---
schema: epyc.brief.v1
id: URE-2-DISAGREEMENT-CAUSE-1
box_text_sha: t:658b1f990caff1d6
author: intake
written: '2026-12-27'
accepted: owner
where:
- epyc-root:handoffs/active/routing-program.md
- epyc-root:research/deep-dives/intake-20261227-innoloop/k0_innoloop.md
- epyc-orchestrator:src/trace/escalation_state.py@f12eeb646
- epyc-orchestrator:src/trace/harness_schema.py@f12eeb646
- epyc-inference-research:scripts/analysis/hg4_escalation_audit_protocol.py@2b93743f1
approach: '1) Define a closed four-member root-cause vocabulary and optional argument on the downstream outcome updater, rejecting
  invalid values via the existing approval-validation error while persisting valid tags inside the mutable JSON history list
  without altering DDL or immutability triggers.

  2) Add a fail-closed dataset ingestion helper that admits rows strictly when their root-cause tag indicates a model mistake,
  excluding missing, unknown, context, policy, and infrastructure rows by default.

  3) Extend the weekly audit report generator to tally per-cause disagreement counts alongside existing metrics and verify
  validation, trigger immutability, filtering, and reporting in unit tests.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_ure2_escalation_trace_state.py tests/unit/test_ure2_disagreement_cause.py
new_tests:
- tests/unit/test_ure2_escalation_trace_state.py
- tests/unit/test_ure2_disagreement_cause.py
non_goals:
- Do not perform any SQLite schema migration, weaken IMMUTABLE_AUDIT_FIELDS triggers, or admit non-model_error rows into retraining
  pipelines.
tier: sol
grounded:
  at: '2026-12-27'
  blobs:
    epyc-root:handoffs/active/routing-program.md: 71ba30d631afc2ee5e6b41806addba0e854cfbc5
    epyc-root:research/deep-dives/intake-20261227-innoloop/k0_innoloop.md: 8f91e4c8a25ad1eeb75c6ffb456f18833b55ff54
    epyc-orchestrator:src/trace/escalation_state.py@f12eeb646: 8ed89562e351e8bdf89971be10aeba4eea5701be
    epyc-orchestrator:src/trace/harness_schema.py@f12eeb646: 30c4f428da064d5eb48aaff6a85f7902eb899361
    epyc-inference-research:scripts/analysis/hg4_escalation_audit_protocol.py@2b93743f1: f1731d8b478c9a25688b58d1c0ed0f503cfb62c0
---
