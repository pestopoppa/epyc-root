---
schema: epyc.brief.v1
id: EVAL-TRACEBENCH-MORAINE-AND-WORKSTREAM-GRAPH-1
box_text_sha: t:3f3d4f38f8760bc2
author: intake
written: '2026-12-25'
accepted: owner
where:
- epyc-orchestrator:orchestration/repl_memory/episodic_store.py@64cabac49
- epyc-orchestrator:src/repl_environment/trace_capture.py@64cabac49
- epyc-root:handoffs/active/memory-program.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w0o.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w2f.md
approach: '1) Build an offline closed-loop TraceBench episode replayer modeling shared-prefix fork trees, arrival jitter,
  and SLO goodput accounting without requiring live GPUs. 2) Add cross-harness trace normalization adapters (preserving parent/nested-worker
  spans, outcome-owned workstream IDs, and shared PR/issue edges) plus Omega''s contamination and historical-scope evaluation
  checks. 3) Benchmark an offline 4,096-D directed-graph hypervector index on EPYC CPU against exact CSR adjacency traversal
  on synthetic PR/workstream graphs.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_tracebench_moraine_workstream_graph.py
new_tests:
- tests/unit/test_tracebench_moraine_workstream_graph.py
non_goals:
- Do not deploy ClickHouse servers (monitored in M4) or treat inline Factory numbers as verified claims (K4).
tier: luna
grounded:
  at: '2026-12-25'
  blobs:
    epyc-orchestrator:orchestration/repl_memory/episodic_store.py@64cabac49: 3ba4b74deb03b792470fc6c50122c4f538d5db21
    epyc-orchestrator:src/repl_environment/trace_capture.py@64cabac49: 8dff04b7e83ea221bbc49ed4d001fa0b0f4a9e51
    epyc-root:handoffs/active/memory-program.md: 8889b071d662f11b92b347ef2b0fe4fd03675535
    epyc-root:research/deep-dives/intake-20261225-dec25/w0o.md: d6466305b71459b127be4ffbc7c0ec7d06874a5e
    epyc-root:research/deep-dives/intake-20261225-dec25/w2f.md: 5ccdcb7ab7fa13d033f975292d7449c449c736d6
---
