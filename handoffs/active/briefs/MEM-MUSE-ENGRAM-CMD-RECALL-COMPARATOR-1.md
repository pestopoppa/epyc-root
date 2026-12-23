---
schema: epyc.brief.v1
id: MEM-MUSE-ENGRAM-CMD-RECALL-COMPARATOR-1
box_text_sha: t:464936640349be9e
author: intake
written: '2026-12-23'
accepted: owner
where:
- epyc-orchestrator:orchestration/repl_memory/skill_bank.py@9e51af06e
- epyc-root:handoffs/active/memory-program.md
- epyc-root:research/deep-dives/intake-20261223-dec23/w0k.md
approach: '1) Implement a lightweight default-OFF event collector reusing SkillBank / CompressiveRuleStore helpers to capture
  foreground passing invocations from a fixed allowlisted check catalogue (pytest, unittest, ruff, cargo, npm, go, tsc) keyed
  by canonical repo path and commit/build hash so stale commands invalidate automatically. 2) Emit recall-only reference hints
  (capped at 2 entries, zero auto-execution) and freeze an offline multi-session trace benchmark evaluating four arms (empty
  baseline, exact last-success lookup, incumbent SkillBank, allowlisted command catalogue) on held-out paraphrased, absent,
  swapped, stale, and changed-condition queries.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_muse_engram_cmd_comparator.py
new_tests:
- tests/unit/test_muse_engram_cmd_comparator.py
non_goals:
- Do not launch an MCP server, do not auto-execute recalled commands, and do not enable live memory mutation before offline
  comparator GO.
tier: luna
grounded:
  at: '2026-12-23'
  blobs:
    epyc-orchestrator:orchestration/repl_memory/skill_bank.py@9e51af06e: 3b54c91bb7aeb300053e5436f93b79d27c086d3d
    epyc-root:handoffs/active/memory-program.md: 60fa6f561186131640fdb0c236a25a26542f95d6
    epyc-root:research/deep-dives/intake-20261223-dec23/w0k.md: cdee9765ff56f122babc6e2c977e713b654c063b
---
