---
schema: epyc.brief.v1
id: UFH-T3CODE-MANAGED-OPENCODE-SPIKE-1
box_text_sha: t:f69eb45a0c315ca6
author: intake
written: '2026-12-23'
accepted: owner
where:
- epyc-orchestrator:src/api/routes/openai_compat.py@9e51af06e
- epyc-root:handoffs/active/harness-program.md
- epyc-root:research/deep-dives/intake-20261223-dec23/w0j.md
approach: '1) Provision an isolated T3 state directory and disposable git worktree so production OpenCode settings and shared
  git indexes stay untouched. 2) Point T3''s OpenCode driver at a managed local OpenCode server whose inline provider config
  targets our fake-upstream probe (preserving x_tool_mode=client, x_memory=off, stable x_session_id, and explicit background-compaction
  opt-out; explicitly avoiding T3 managed Codex which deletes OPENAI_BASE_URL). 3) Assert wire-level tool-call IDs, cancellation,
  error propagation, and permission refusal in unit tests, then execute a bounded paired comparison against direct OpenCode
  over :8000 using the frozen UFH-CLIENT-SPIKE-1 task manifest.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_t3code_opencode_probe.py
new_tests:
- tests/unit/test_t3code_opencode_probe.py
non_goals:
- Do not mutate production OpenCode/orchestrator configs, do not route via T3 managed Codex, and do not promote T3 as a default
  operator harness before paired spike clearance.
tier: luna
grounded:
  at: '2026-12-23'
  blobs:
    epyc-orchestrator:src/api/routes/openai_compat.py@9e51af06e: 03861315103e7219dbe1301164609c5415c75201
    epyc-root:handoffs/active/harness-program.md: abcb533c1e64e5516f28d0c03086f6dd57e6514a
    epyc-root:research/deep-dives/intake-20261223-dec23/w0j.md: 0d07d0a7d545c5def33f5ae6836c661fe4ac0c24
---
