---
schema: epyc.brief.v1
id: CPU-MOECACHE-AFFINITY-AND-AVGROWS-MMID-1
box_text_sha: t:f89ba24a1122e564
author: intake
written: '2027-01-02'
accepted: owner
where:
- epyc-root:handoffs/active/numa-placement-and-contention.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w0_cpu_mxfp6_affinity.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w1_cpu_sglang_prs.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w0_tundra_paged_kv.md
approach: '1) Propagate explicit CPU mask and strictness flags into MoE-cache worker pools and draft/MTP threadpools while
  routing generation-only speculative batches to the decode pool.

  2) Switch tiled multi-expert CPU kernel selection to average routed rows per expert and test 24 cross-slot prompt pairs
  for zero output divergence.

  3) Sweep cold-expert worker thread caps below total core count under NPS4 and record latency versus throughput curves.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_cpu_moecache_affinity_determinism.py
new_tests:
- tests/test_cpu_moecache_affinity_determinism.py
non_goals:
- Zero Colab spend; avoid touching live NUMA-pinned production processes.
tier: sol
grounded:
  at: '2027-01-02'
  blobs:
    epyc-root:handoffs/active/numa-placement-and-contention.md: a3d6c8b8f72a4f9f641e67e3c46d21a2814f86bc
    epyc-root:research/deep-dives/intake-20270102-jan02/w0_cpu_mxfp6_affinity.md: 816c96eb5ed0176cd40a1cbaf08117e24e003ff8
    epyc-root:research/deep-dives/intake-20270102-jan02/w1_cpu_sglang_prs.md: 61d041772b836da063222ceb7220208ddff8e6ec
    epyc-root:research/deep-dives/intake-20270102-jan02/w0_tundra_paged_kv.md: 667949cbc52864c38d6a5443f6ebca49c7c797b3
---
