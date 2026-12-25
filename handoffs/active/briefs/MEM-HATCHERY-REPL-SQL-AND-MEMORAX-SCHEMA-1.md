---
schema: epyc.brief.v1
id: MEM-HATCHERY-REPL-SQL-AND-MEMORAX-SCHEMA-1
box_text_sha: t:1eeacbe85cb4e49b
author: intake
written: '2026-12-25'
accepted: owner
where:
- epyc-orchestrator:orchestration/repl_memory/raw_log_hybrid.py@64cabac49
- epyc-orchestrator:orchestration/repl_memory/memory_record.py@64cabac49
- epyc-root:handoffs/active/memory-program.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w0m.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w1j.md
approach: '1) Expose a strictly read-only SQLite/FTS5 query handle (threads.query) over raw session event logs inside the
  persistent REPL sandbox with query timeouts, row caps, and zero write permissions. 2) Add an opt-in 5-field provenance record
  (subject_key, predicate_key, value, timestamp, source_ids) plus an empty-memory leakage test ensuring unanswered queries
  return empty provenance rather than hallucinated recalls, paired with Memory^3 explicit-vs-parametric write/read cost gating.
  3) Build an offline Frontier Memory / MEME replay benchmark comparing REPL SQL+FTS5 test-time retrieval against static top-k
  injection.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_hatchery_repl_sql_memorax.py
new_tests:
- tests/unit/test_hatchery_repl_sql_memorax.py
non_goals:
- Do not train MemoraX's 0.8B GRPO writer (monitored in M5) or promote unanchored PDF metrics from intake-4591 (K4).
tier: luna
grounded:
  at: '2026-12-25'
  blobs:
    epyc-orchestrator:orchestration/repl_memory/raw_log_hybrid.py@64cabac49: 6ff7f28bdd90726927a8d2dd7495c3dccf3f6f47
    epyc-orchestrator:orchestration/repl_memory/memory_record.py@64cabac49: d5f27f92081bca10ffa730f4e4ebacfa5bacc784
    epyc-root:handoffs/active/memory-program.md: 22be47c4f107939070ddf2d83f422a7152fb4419
    epyc-root:research/deep-dives/intake-20261225-dec25/w0m.md: 65ec6721c6b345fd3e3f30d0a96c9d6e4c18aa15
    epyc-root:research/deep-dives/intake-20261225-dec25/w1j.md: 712fda82b3e2edaa37677fbf3d2ba6faf3458fa6
---
