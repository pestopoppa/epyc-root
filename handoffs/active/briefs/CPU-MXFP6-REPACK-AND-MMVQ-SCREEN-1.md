---
schema: epyc.brief.v1
id: CPU-MXFP6-REPACK-AND-MMVQ-SCREEN-1
box_text_sha: t:7e87857c1533a2bf
author: intake
written: '2027-01-02'
accepted: owner
where:
- epyc-root:handoffs/active/quantization-and-low-bit.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w0_cpu_mxfp6_affinity.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w1_cpu_sglang_prs.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w2_kernels_prs.md
approach: '1) Build experimental Zen 5 AVX-512 8x8 repack kernels for two-plane 6.25-bit microscaling weights, validating
  exact 0xFF exponent NaN handling.

  2) Measure Cool-48T prompt throughput, decode throughput, and held-out logit divergence against existing 4-bit, 6-bit, and
  8-bit K-quants.

  3) Perform an analytical and microbenchmark feasibility screen for LUT-free integer-unpack GPU vector-quantized decode on
  CDNA2.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_cpu_mxfp6_repack_screen.py
new_tests:
- tests/test_cpu_mxfp6_repack_screen.py
non_goals:
- Zero Colab CU spend; keep production Pure-CPU v15.0 binary untouched.
tier: sol
grounded:
  at: '2027-01-02'
  blobs:
    epyc-root:handoffs/active/quantization-and-low-bit.md: 8a881269d2286a428eff70f563f2ab5a35c117b6
    epyc-root:research/deep-dives/intake-20270102-jan02/w0_cpu_mxfp6_affinity.md: 816c96eb5ed0176cd40a1cbaf08117e24e003ff8
    epyc-root:research/deep-dives/intake-20270102-jan02/w1_cpu_sglang_prs.md: 61d041772b836da063222ceb7220208ddff8e6ec
    epyc-root:research/deep-dives/intake-20270102-jan02/w2_kernels_prs.md: 35b691e8b17fa932e3843e71a232f0f6121ad7bd
---
