---
schema: epyc.brief.v1
id: MEM-DECLARED-SLOT-SCHEMA-AND-CHECK-BEFORE-ACT-1
box_text_sha: t:87c0684238a9f3fe
author: intake
written: '2026-12-30'
accepted: owner
where:
- epyc-root:handoffs/active/memory-program.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_memory_schemas_obs2act.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w1_memory_vayl_stale.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_weave_nc.md
approach: '1) Extend ScopedSlotLineageStore and memory_write_record.py in epyc-orchestrator with an optional declared slot
  registry (canonical_predicate, aliases, cardinality single/multi) so multi slots coexist without silent overwrite while
  single slots supersede with preserved history and undeclared slots stay open-world.

  2) Add write-side ProvGauge metrics (declared-slot share, distinct subjects, lost-list, stale-single) plus a check_before_act
  guard that blocks tool execution when inputs depend on a disputed, stale, or in-session-changed fact while exposing the
  prior value for rollback.

  3) Replay logged MemoryEngine proposals under same-slot, links-only, keep-all, and newer-wins-on-flag rules (Vayl Table
  5/6) emitting ID-preserving duplicate/conflict review records with explicit abstention states, verified via targeted pytest
  and ruff.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_mem_declared_slot_schema_check_before_act.py
new_tests:
- tests/unit/test_mem_declared_slot_schema_check_before_act.py
non_goals:
- Default-off / replay-verified in epyc-orchestrator; never break existing open-world memory stores.
tier: sol
grounded:
  at: '2026-12-30'
  blobs:
    epyc-root:handoffs/active/memory-program.md: 1650cc38507c77f7bf510dab326b07f13fcf5161
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_memory_schemas_obs2act.md: a9fb29b493563a2586d2c21b123d3198b3270622
    epyc-root:research/deep-dives/intake-20261230-dec30/w1_memory_vayl_stale.md: e3faa1a9b3a810867a5a86de0027ee60609bccf4
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_weave_nc.md: ef7bb03ace01ec4aa798be8aa33980036b765363
---
