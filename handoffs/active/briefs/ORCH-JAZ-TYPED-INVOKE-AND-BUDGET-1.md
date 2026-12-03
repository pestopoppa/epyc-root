---
schema: epyc.brief.v1
id: ORCH-JAZ-TYPED-INVOKE-AND-BUDGET-1
box_text_sha: t:51140809f3dbaaba
author: intake
written: '2026-12-03'
accepted: owner
where:
- epyc-orchestrator:src/repl_environment/egress.py
- epyc-orchestrator:src/typed_decisions
- epyc-orchestrator:src/features.py
approach: 'Wire three default-False orchestrator primitives: variable-bound sub-agent egress previews in src/repl_environment/egress.py,
  a scoped escalation helper with deterministic TokenWallClockBudgetPool and explicit RecursionLimit (replacing JAZ USD-only
  budgets), and a direct REPL callable exposing src/typed_decisions/ classifiers with zero extra LLM hops.

  '
acceptance: 'Verified: unit tests pass for REPL variable egress preview truncation, token and wall-clock BudgetPool plus RecursionLimit
  fail-closed exhaustion, zero-extra-hop typed_decisions callable gating, and byte-identical flag-off behavior.'
non_goals:
- Do not install JAZ LiteLLM runtime or permit unbounded agent self-recursion.
tier: local
grounded:
  at: '2026-12-03'
  blobs:
    epyc-orchestrator:src/repl_environment/egress.py: e4fa18bf84421588639f352836524a8b73f7fac1
    epyc-orchestrator:src/typed_decisions: tree:2b65706d7bf99c3483a21e01480cdcdc149536c6
    epyc-orchestrator:src/features.py: 6a6521b5b885295b84810e3df4f246b1607ef2f8
---
