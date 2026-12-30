---
schema: epyc.brief.v1
id: CPU-GDN-WY2-CHAIN-AND-L2-CHUNK-1
box_text_sha: t:31f2a7c8c183b647
author: intake
written: '2026-12-30'
accepted: owner
where:
- epyc-root:handoffs/active/cpu-decode-roofline-program.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_sglang_gdn_dflash.md
approach: '1) Inspect existing Zen 5 AVX-512 GATED_DELTA_NET kernels (colshard_avx512, chunk_avx512, rowtile_avx512) in ggml/src/ggml-cpu/ops.cpp
  and establish a frozen numerical oracle for K+1 linear-chain MTP verification and long-prompt prefill.

  2) Reimplement the Apache-2.0 sglang #62804 (138122f) 2-step register-fused WY chain (delta_rule_chain_wy2) behind a toggle
  reading the [D,D] recurrent state once per two verify steps, plus an L1d/L2-resident chunk sweep (CHUNK_SIZE=32 vs 64, Dv-split
  NV=1/2/4).

  3) Run HIP_VISIBLE_DEVICES=-1 Cool-48T Nodes 2+3 ABBA benchmarks directly against our existing AVX-512 GDN kernels verifying
  max_abs<=1e-4 numerical parity and logging ms/step and prefill TTFT deltas.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_cpu_gdn_wy2_chain_l2_chunk.py
new_tests:
- tests/test_cpu_gdn_wy2_chain_l2_chunk.py
non_goals:
- Never compare against scalar fallback as the baseline; must beat or match our existing AVX-512 GDN kernels on Cool-48T.
tier: sol
grounded:
  at: '2026-12-30'
  blobs:
    epyc-root:handoffs/active/cpu-decode-roofline-program.md: f15ef00f15ba61eda462ca5b54e1ccccbcaae5ee
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_sglang_gdn_dflash.md: 97175bfd5613615f0a17d3f9ba200af11785ac32
---
