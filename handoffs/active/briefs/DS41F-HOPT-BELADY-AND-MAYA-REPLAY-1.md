---
schema: epyc.brief.v1
id: DS41F-HOPT-BELADY-AND-MAYA-REPLAY-1
box_text_sha: t:8d26a17b39596de6
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/deepseek-v41-flash-evaluation.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k0_hopt_llamacpp_moe.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k0_playbook_basalt.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k1_playbook_basalt_sleek.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k2_maya_basalt_prs.md
- epyc-inference-research:scripts/benchmark/moe_cache_keep_eldr.py@520484fcb
- epyc-inference-research:scripts/analysis/moe_cache_strata_heat_replay.py@520484fcb
approach: '1) Add oracle clairvoyant and multi-step lookahead replacement policies into the offline sparse-expert cache simulator,
  stripping any disk-backing assumptions since system DRAM accommodates all weight shards, and quantify overlap between discarded
  speculative trajectories and subsequent target activations.

  2) Model contended host-memory decode latency against bounded NUMA-local pinned DMA uploads, enforcing single-owner shard
  residency assertions and logging active-expert cardinality across multi-token verify windows.

  3) Implement an opt-in low-weight routing-skip filter with fixed normalization denominators alongside dual statistics tracking
  raw demand versus committed tokens, verifying hit-rate curves and regression assertions via offline unit tests.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_ds41f_hopt_belady_maya_replay.py
new_tests:
- tests/test_ds41f_hopt_belady_maya_replay.py
non_goals:
- Zero SSD tier modeling (D2) and zero live GPU execution during offline trace replay.
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/deepseek-v41-flash-evaluation.md: 80a39af0a3304a4c96b85233cccb34ca6b103fcb
    epyc-root:research/deep-dives/intake-20261229-dec29/k0_hopt_llamacpp_moe.md: 375713c809d04ea6cacdf7c8ac75cc9cc386ee8f
    epyc-root:research/deep-dives/intake-20261229-dec29/k0_playbook_basalt.md: 1b810e8d0b1a35d47e69e1a5e311a94e570e0ceb
    epyc-root:research/deep-dives/intake-20261229-dec29/k1_playbook_basalt_sleek.md: 1979291860acb0081d74aff7bab8ce881dda35d8
    epyc-root:research/deep-dives/intake-20261229-dec29/k2_maya_basalt_prs.md: 5ed41ef807c47df8e1d0cfd2fb865cd792c68cac
    epyc-inference-research:scripts/benchmark/moe_cache_keep_eldr.py@520484fcb: 510c799282fec6f2fc238e91a293fd7ddd87c990
    epyc-inference-research:scripts/analysis/moe_cache_strata_heat_replay.py@520484fcb: 9edb151ec5a687425d927497875bb83d211da59e
---
