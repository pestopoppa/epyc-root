---
schema: epyc.brief.v1
id: V141-SUBCUBER-GFX90A-FP16-PREFILL-1
box_text_sha: t:49cba42ad2f4ea56
author: intake
written: '2026-12-26'
accepted: owner
where:
- epyc-root:handoffs/active/kernel-champion-and-promotion.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_subcubic.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k1_subcuber_kda.md
- epyc-inference-research:scripts/analysis/gfx90a_hazard_gate.py@478a77892
approach: '1) Implement a standalone HIP harness evaluating seven-product quadrant decomposition with fused low-overhead quadrant
  sums atop rocBLAS FP16 GEMM for large prefill matrices, preserving an exact cubic fallback below 128 rows.

  2) Guard numerical stability via FP32 quadrant-sum accumulation and validate max absolute error against double-precision
  references across Q27 FFN and square 8192 shapes.

  3) Run isolated MI210 paired ABBA benchmarks against sealed v14 rocBLAS; wire into v14.1 prefill dispatch only above a three-percent
  win, otherwise archive a clean futility receipt.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_v141_subcuber_gfx90a_fp16_prefill.py
new_tests:
- tests/test_v141_subcuber_gfx90a_fp16_prefill.py
non_goals:
- Never apply Strassen-Winograd to batch-1 quantized decode (declined in D5) or mutate sealed v14 production binaries.
tier: sol
grounded:
  at: '2026-12-26'
  blobs:
    epyc-root:handoffs/active/kernel-champion-and-promotion.md: 0a6864a99eb3a23d997d419ff1d88349460ec8b1
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_subcubic.md: 68fc468aba91cd26413e139e998257930e9d0bd9
    epyc-root:research/deep-dives/intake-20261226-dec26/k1_subcuber_kda.md: 637fd9ad2cde9d8a81fc4762860b1d95ce4cc781
    epyc-inference-research:scripts/analysis/gfx90a_hazard_gate.py@478a77892: 5f34f47b2d70fdae6ca83dd8903806e9966469e1
---
