---
schema: epyc.brief.v1
id: KRN-HIP-FACT4-PACKK-AND-ADAPTIVE-TILE-1
box_text_sha: t:df97095e47018ea7
author: intake
written: '2027-01-02'
accepted: owner
where:
- epyc-root:handoffs/active/autokernel-akx-program.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w0_mmq_vllm_moe.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w1_sglang_vllm_prs.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w2_kernels_prs.md
approach: '1) Prototype group-aligned factored affine accumulation and bias-corrected nibble unpacking inside AutoKernel wave64
  microbenchmarks, isolating asymmetric nibble paths from native trellis decoders.

  2) Benchmark byte-interleaved half-width K loads with explicit alignment/tail guards alongside adaptive routed M-row tile
  halving down to a 16-row floor.

  3) Record cancellation stress tests, parity error bounds, and throughput attribution receipts on MI210.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_krn_hip_fact4_packk_tile.py
new_tests:
- tests/test_krn_hip_fact4_packk_tile.py
non_goals:
- Do not disturb live serving slots or conflate affine dequantization paths with native EXL3 codebooks.
tier: sol
grounded:
  at: '2027-01-02'
  blobs:
    epyc-root:handoffs/active/autokernel-akx-program.md: 733ae864994e0bf4e89577fd9b7806863d0f39d4
    epyc-root:research/deep-dives/intake-20270102-jan02/w0_mmq_vllm_moe.md: ded9771330fd9f02f899a4fdc6fadfcaf9782094
    epyc-root:research/deep-dives/intake-20270102-jan02/w1_sglang_vllm_prs.md: 5841a1b48cc59a35a614b035f49008ae3dd6e63d
    epyc-root:research/deep-dives/intake-20270102-jan02/w2_kernels_prs.md: 35b691e8b17fa932e3843e71a232f0f6121ad7bd
---
