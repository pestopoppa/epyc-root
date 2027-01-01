---
schema: epyc.brief.v1
id: CPU-MMID-COMPACT-WORKSTEAL-AND-VNNI4-1
box_text_sha: t:ad0cb2f4f73a6f96
author: intake
written: '2027-01-01'
accepted: owner
where:
- epyc-root:handoffs/active/cpu-decode-roofline-program.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w0_llamacpp_topk_int64.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w0_llamacpp_vnni_eq.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w1_llamacpp_dfly_fattn.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w2_llamacpp_paging_cpu.md
approach: '1) Replace the dense CPU routed-expert index table on our experimental branch with a compact compressed-sparse-row
  mapping built by counting, prefix summing, and reverse filling, paired with an atomic work-stealing chunk counter benchmarked
  on homogeneous Zen 5 NUMA nodes.

  2) Generalize four-row quantized activation magnitude and scale reuse from single-thread narrow vectors to multithreaded
  512-bit VNNI kernels without repacking weights, retaining clean fallbacks for signed -128 edge values and remainder tails.

  3) Confirm zero numerical deviation against baseline CPU outputs and capture Cool-48T interleaved workspace, microsecond
  latency, and decode throughput metrics.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_cpu_mmid_compact_worksteal_vnni4.py
new_tests:
- tests/test_cpu_mmid_compact_worksteal_vnni4.py
non_goals:
- Strictly CPU-only HIP_VISIBLE_DEVICES=-1 evaluation; never disturb MI210 or live E24 soak.
tier: sol
grounded:
  at: '2027-01-01'
  blobs:
    epyc-root:handoffs/active/cpu-decode-roofline-program.md: 1825302865201e7cf99feea27602e7fc89a79061
    epyc-root:research/deep-dives/intake-20270101-jan01/w0_llamacpp_topk_int64.md: b1ed44fc9bbcea83848b65103168f075066c5d26
    epyc-root:research/deep-dives/intake-20270101-jan01/w0_llamacpp_vnni_eq.md: 0a9078957454110dd1aba31850cd4425acc9b04c
    epyc-root:research/deep-dives/intake-20270101-jan01/w1_llamacpp_dfly_fattn.md: 3ab7541cbcaa67eb1b5238a91808cdd754661020
    epyc-root:research/deep-dives/intake-20270101-jan01/w2_llamacpp_paging_cpu.md: dfe59215c0f30f57ec889174017fb4fb8010dd37
---
