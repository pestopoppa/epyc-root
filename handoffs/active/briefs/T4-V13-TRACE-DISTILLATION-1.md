---
schema: epyc.brief.v1
id: T4-V13-TRACE-DISTILLATION-1
box_text_sha: e366f02995a3dd6d
author: owner
written: '2027-01-01'
accepted: owner
where:
- epyc-root:handoffs/active/eval-tower-program.md
- epyc-root:handoffs/active/benchmark-suites.md
approach: '1) Keep T4-v1.2 (179q, 6 archetypes) and its oracles.py strictly FROZEN as the E24-E26 era anchor (verify byte-identical manifest and oracle hashes before and after).

  2) Distill 2-3 new real-trace archetypes from host transcript.jsonl and epyc-root history into a standalone T4-v1.3 candidate manifest with per-archetype counts, redaction receipt, and held-out split: research_intake_synthesis (literature expansion & grounded architectural actionables against real EPYC hardware/license/roofline constraints), fanout_dispatch_hygiene (high-ROI Neon disjoint parallel fan-out / backlog churn vs ceremonial Claude/Codex anti-patterns), and optional production_cutover_forensics (multi-server parity, drift/shape guards, zero-downtime verification).

  3) Implement Daniele''s T4-v1.3-only oracle_tool_compaction update counting verbatim paths/URLs/UUIDs/SHAs as protected single objects (1 unit each, or subtracting verbatim identifier char overhead from the prose allowance so 20-word miss=0/4 answers with 946-char paths like 17233905 pass cleanly without weakening prose conciseness).

  4) Add targeted pytest regression tests verifying v1.2 immutability, redaction hygiene, T4-v1.3 oracle_tool_compaction verbatim-object scoring, and schema validity.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_t4_v13_trace_distillation.py
new_tests:
- tests/unit/test_t4_v13_trace_distillation.py
non_goals:
- Do not mutate, unfreeze, or re-score T4-v1.2 or its frozen oracles.py; zero live model inference; zero unredacted transcript content committed.
tier: sonnet
grounded:
  at: '2027-01-01'
  blobs:
    epyc-root:handoffs/active/eval-tower-program.md: 253905e55e812d6a04192370f70d7cca21df2fae
    epyc-root:handoffs/active/benchmark-suites.md: 1195561a00d9816dcf44f5b2d92074dc2f374b82
---
