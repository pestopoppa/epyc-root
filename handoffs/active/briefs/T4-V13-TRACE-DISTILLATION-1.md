---
schema: epyc.brief.v1
id: T4-V13-TRACE-DISTILLATION-1
box_text_sha: 8d37fe8089e7373f
author: owner
written: '2027-01-01'
accepted: owner
where:
- epyc-root:handoffs/active/eval-tower-program.md
- epyc-root:handoffs/active/benchmark-suites.md
approach: '1) Keep T4-v1.2 (179q, 6 archetypes) strictly FROZEN as the E26 era anchor (verify byte-identical manifest hash before and after). Note: operator-approved oracle_tool_compaction verbatim-object counting (paths/URLs/UUIDs/SHAs/required_substrings = 1 unit each) is ALREADY landed live for E26 at epyc-inference-research@fe859befc.

  2) Distill 2-3 new real-trace archetypes from host transcript.jsonl and epyc-root history into a standalone T4-v1.3 candidate manifest with per-archetype counts, redaction receipt, and held-out split: research_intake_synthesis (literature expansion & grounded architectural actionables against real EPYC hardware/license/roofline constraints), fanout_dispatch_hygiene (high-ROI Neon disjoint parallel fan-out / backlog churn vs ceremonial Claude/Codex anti-patterns), and optional production_cutover_forensics (multi-server parity, drift/shape guards, zero-downtime verification).

  3) Add targeted pytest regression tests verifying v1.2 immutability, redaction hygiene, and T4-v1.3 schema validity.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_t4_v13_trace_distillation.py
new_tests:
- tests/unit/test_t4_v13_trace_distillation.py
non_goals:
- Do not mutate, unfreeze, or re-score T4-v1.2 manifest; zero live model inference; zero unredacted transcript content committed.
tier: sonnet
grounded:
  at: '2027-01-01'
  blobs:
    epyc-root:handoffs/active/eval-tower-program.md: d3cca87c02d0ecc5520e5f21ebed331e39fca377
    epyc-root:handoffs/active/benchmark-suites.md: 1195561a00d9816dcf44f5b2d92074dc2f374b82
---
