---
schema: epyc.brief.v1
id: MEM-VALIDITY-INTERVAL-AND-EXT-BENCH-1
box_text_sha: t:5c1b8267fd9912df
author: intake
written: '2026-12-28'
accepted: owner
where:
- epyc-root:handoffs/active/memory-program.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k0_tailscale_mem_kanban.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k1_lispm_pix_mem.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k1_ttc_mem_evals.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k2_mem_datasets.md
- epyc-orchestrator:src/trace/store.py@de44ed29b
- epyc-orchestrator:src/trace/review_ledger.py@de44ed29b
- epyc-inference-research:data/s4-colab-wave6-pack2-v3/GATE2-MEMORYAGENTBENCH-V3.json@06342dcd9
approach: '1) Add a default-OFF query-time as-of interval filter deriving valid_from/valid_to windows from existing supersedes
  pointers while retaining immutable historical rows.

  2) Build an offline idle-window consolidation A/B harness with long-tail outlier recall checks and publish official 7-source/4-split
  metric parity for retained Pack 2 v3 MemoryAgentBench outputs.

  3) Implement local CPU-only evaluation adapters for LongMemEval/LongMemEval-V2 and HaluMem operation-level extraction/update/QA
  suites, keeping CC-BY-NC-ND datasets strictly local.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_mem_validity_interval_ext_bench.py
new_tests:
- tests/unit/test_mem_validity_interval_ext_bench.py
non_goals:
- Do not alter SQLite audit immutability or redistribute CC-BY-NC-ND benchmark datasets.
tier: sol
grounded:
  at: '2026-12-28'
  blobs:
    epyc-root:handoffs/active/memory-program.md: f9a91ec403d4f52da303c33bf23bbaedbd1998f6
    epyc-root:research/deep-dives/intake-20261228-dec28/k0_tailscale_mem_kanban.md: 319b40318ac6f65922601798c75eba4b10379b68
    epyc-root:research/deep-dives/intake-20261228-dec28/k1_lispm_pix_mem.md: 598d390641329a1112348d52e1fe199e71ef7746
    epyc-root:research/deep-dives/intake-20261228-dec28/k1_ttc_mem_evals.md: 2ba877b14c9eab37a4ede39b2e5c757fb7daff79
    epyc-root:research/deep-dives/intake-20261228-dec28/k2_mem_datasets.md: ba9eee6a0b42807371b210b19cd9ed713dd8115a
    epyc-orchestrator:src/trace/store.py@de44ed29b: 5ac26c2bdc39027e416efd513b5aaa6311d00dd9
    epyc-orchestrator:src/trace/review_ledger.py@de44ed29b: 8a8b73bae47b13671f3d5ea9badb6e39b243989a
    epyc-inference-research:data/s4-colab-wave6-pack2-v3/GATE2-MEMORYAGENTBENCH-V3.json@06342dcd9: 4b9b49ff7b16daf8eeec161223d2f46cff4f88a4
---
