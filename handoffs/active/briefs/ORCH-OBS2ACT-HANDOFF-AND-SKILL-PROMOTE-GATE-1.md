---
schema: epyc.brief.v1
id: ORCH-OBS2ACT-HANDOFF-AND-SKILL-PROMOTE-GATE-1
box_text_sha: t:b8f4ac69e4dbe91b
author: intake
written: '2026-12-30'
accepted: owner
where:
- epyc-root:handoffs/active/harness-program.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_memory_schemas_obs2act.md
approach: '1) Define a typed per-subtask handoff record (goal, key_observations, decision, actions, verification_outcome)
  in epyc-orchestrator workspace_state and src/routing/delegation_handoff_fidelity.py so downstream workers and CUA duplex
  episodes consume structured summaries instead of raw transcripts.

  2) Wire a replace-only-if-validated promotion gate into orchestration/repl_memory/skill_evolution.py requiring candidate
  executable skills to pass sandbox execution and either fix the triggering failure or reduce turns/tokens at non-inferior
  success, retaining the parent revision otherwise.

  3) Add deterministic replay fixtures validating token reduction and parent-rollback safety and verify via targeted pytest
  and ruff.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_orch_obs2act_handoff_skill_gate.py
new_tests:
- tests/unit/test_orch_obs2act_handoff_skill_gate.py
non_goals:
- Pure-CPU orchestrator contract and unit tests; keep default-off behind feature flag until replay passes.
tier: sol
grounded:
  at: '2026-12-30'
  blobs:
    epyc-root:handoffs/active/harness-program.md: 13ce049e48292a0ab3e2a1e3a6e4b9068a20bf3f
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_memory_schemas_obs2act.md: a9fb29b493563a2586d2c21b123d3198b3270622
---
