---
schema: epyc.brief.v1
id: DS41F-LUMI-TUNDRA-HBM-REPLAY-1
box_text_sha: t:b2e66350589927a6
author: intake
written: '2026-12-28'
accepted: owner
where:
- epyc-root:handoffs/active/deepseek-v41-flash-evaluation.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k0_espa.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k1_espa_tundra_docs.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k1_tundra_kernels.md
- epyc-inference-research:scripts/benchmark/moe_cache_keep_eldr.py@06342dcd9
- epyc-inference-research:scripts/benchmark/ds41f_prefetch_bypass_replay.py@06342dcd9
- epyc-inference-research:scripts/analysis/moe_cache_strata_heat_replay.py@06342dcd9
approach: '1) Parameterize the offline expert-cache simulator with verified 1214 tensor payload sizes and measured 48-thread
  host DDR5 plus PCIe H2D transfer rates, removing any SSD paging tier because every expert fits in system memory.

  2) Implement inclusive fixed-slot anchors, permanent-hot plus second-chance live-ring victim scans, and dual-GPU disjoint
  helper ownership leases on frozen train/held-out routing traces.

  3) Compare total transfer bytes and modeled decode critical path against equal-budget static-hot/CPU-cold and live co-resident
  baselines, advancing a dynamic policy only when both held-out gates clear.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_ds41f_lumi_tundra_hbm_replay.py
new_tests:
- tests/test_ds41f_lumi_tundra_hbm_replay.py
non_goals:
- Do not model SSD L3 paging (declined D2) or launch live GPU inference during the offline replay sweep.
tier: sol
grounded:
  at: '2026-12-28'
  blobs:
    epyc-root:handoffs/active/deepseek-v41-flash-evaluation.md: ad9eb9462f480290d42901d97bdfd6be1d92024c
    epyc-root:research/deep-dives/intake-20261228-dec28/k0_espa.md: 5260fb1e1453b68a054f0aeb69a60ccd536690d5
    epyc-root:research/deep-dives/intake-20261228-dec28/k1_espa_tundra_docs.md: 66d6a0c29bb9f18e7eb844aed6e88feacf52f4c1
    epyc-root:research/deep-dives/intake-20261228-dec28/k1_tundra_kernels.md: 639bc32625778e8bb014a5765394a5cf66945b16
    epyc-inference-research:scripts/benchmark/moe_cache_keep_eldr.py@06342dcd9: 510c799282fec6f2fc238e91a293fd7ddd87c990
    epyc-inference-research:scripts/benchmark/ds41f_prefetch_bypass_replay.py@06342dcd9: d31116b379120d1d57a71765c14cad72fdab96d3
    epyc-inference-research:scripts/analysis/moe_cache_strata_heat_replay.py@06342dcd9: 9edb151ec5a687425d927497875bb83d211da59e
---
