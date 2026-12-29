---
schema: epyc.brief.v1
id: KVC-HAPC-AND-HLA-WINDOW-REPLAY-1
box_text_sha: t:04497f54f46326d4
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/long-context-program.md
- epyc-root:handoffs/active/kv-cache-program.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k0_hapc_slaucb_provgauge.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k1_hapc_slaucb_prov.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k1_dspine_photon_tala_lit.md
- epyc-inference-research:scripts/benchmark/compaction_alpha_sweep.py@520484fcb
- epyc-inference-research:scripts/eval/toc_cmp4_compaction_ab.py@520484fcb
approach: '1) Add a modular importance-scoring plugin into the existing offline cache-pruning simulator that runs five fixed
  template prompts over cached histories, normalizes per-head ranks, blends query-agnostic scores equally with baseline importance,
  and enforces a floor protecting low-frequency document spans.

  2) Instrument the continuation divergence evaluator to bin token-level KL error by relative token lag while toggling an
  uncompressed recent-token tail buffer of thirty-two versus one-hundred-twenty-eight tokens at matched memory budgets.

  3) Replay archived attention traces strictly for the two unclosed compression operating points (sparse MoE at half retention
  and dense 27B at thirty-percent retention), writing JSON decision receipts and unit tests validating rank-blend invariants
  and probe wall-time ratios.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_kvc_hapc_hla_window_replay.py
new_tests:
- tests/test_kvc_hapc_hla_window_replay.py
non_goals:
- Do not modify sealed v14.2.1 :8083 GateSight runtime or reopen closed KVC-GATESIGHT-HIPGRAPH-SAFE-CAPTURE-1.
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/long-context-program.md: bd9af368920714bbec804a08cc6efa573c5fef34
    epyc-root:handoffs/active/kv-cache-program.md: edc62defab6f12b608906c8acd722fcd5500b010
    epyc-root:research/deep-dives/intake-20261229-dec29/k0_hapc_slaucb_provgauge.md: a9ed0cef8b028cb74fe2190d4dac0d656888df0b
    epyc-root:research/deep-dives/intake-20261229-dec29/k1_hapc_slaucb_prov.md: 46cd87510b9e18f29542dab9e20c52804f6ce0b8
    epyc-root:research/deep-dives/intake-20261229-dec29/k1_dspine_photon_tala_lit.md: 2476eb78f49df8c9d058a4bdb6dc45427fd4f75f
    epyc-inference-research:scripts/benchmark/compaction_alpha_sweep.py@520484fcb: 83f27c7a3610888ab8dffa606c8c6ba29da71a26
    epyc-inference-research:scripts/eval/toc_cmp4_compaction_ab.py@520484fcb: 45d8c76644db5846aa69539c2077fff800a0fa7b
---
