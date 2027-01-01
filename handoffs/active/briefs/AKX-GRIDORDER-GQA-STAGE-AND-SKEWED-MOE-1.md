---
schema: epyc.brief.v1
id: AKX-GRIDORDER-GQA-STAGE-AND-SKEWED-MOE-1
box_text_sha: t:b170acf2967a2a3f
author: intake
written: '2027-01-01'
accepted: owner
where:
- epyc-root:handoffs/active/autokernel-akx-program.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w0_aiter_sglang_kernels.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w1_aiter_sglang_moe.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w2_sglang_llamacpp_safety.md
approach: '1) Extend the AutoKernel configuration generator with a launch-ordering dimension contrasting flat row-major grid
  strides against column-fastest sweeps, adding power-of-two pitch-aliasing matrices (such as 8192 columns) and 16-byte vector
  alignment gates.

  2) Add an explicit 64 KiB LDS occupancy budget guard to asynchronous KV-prefetch stage sweeps while asserting exact bitwise
  equality of attention outputs across prefetch depths.

  3) Incorporate speculative verification batch sizes and skewed expert distributions into the tuning corpus, selecting M-tiles
  from mean rows per expert, short-circuiting empty batches before alignment, and keying kernel switches solely on graph-stable
  shapes.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_akx_gridorder_gqa_stage_skewed_moe.py
new_tests:
- tests/test_akx_gridorder_gqa_stage_skewed_moe.py
non_goals:
- No SM90 WGMMA or FP8 lowering on CDNA2; post-soak MI210 runs only.
tier: sol
grounded:
  at: '2027-01-01'
  blobs:
    epyc-root:handoffs/active/autokernel-akx-program.md: 467329cd23b1b918ee763e0d89f58511aba397f9
    epyc-root:research/deep-dives/intake-20270101-jan01/w0_aiter_sglang_kernels.md: 669aedcef57b29adc0a44d424202075e4df34da0
    epyc-root:research/deep-dives/intake-20270101-jan01/w1_aiter_sglang_moe.md: ebd6546d41a72a555183651dcf2576e6e587a2d7
    epyc-root:research/deep-dives/intake-20270101-jan01/w2_sglang_llamacpp_safety.md: 38d7d1f48e270f37882d37dcaec4606cc2d2cc59
---
