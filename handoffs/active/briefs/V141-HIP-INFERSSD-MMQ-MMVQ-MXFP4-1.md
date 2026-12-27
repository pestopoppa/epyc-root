---
schema: epyc.brief.v1
id: V141-HIP-INFERSSD-MMQ-MMVQ-MXFP4-1
box_text_sha: t:341ef4d7706a325f
author: intake
written: '2026-12-27'
accepted: owner
where:
- epyc-root:handoffs/active/kernel-champion-and-promotion.md
- epyc-root:research/deep-dives/intake-20261227-dec27/k1_inferssd_a.md
- epyc-root:research/deep-dives/intake-20261227-dec27/k1_inferssd_b.md
approach: '1) Lift superblock scale loads outside the inner k01/j0 loops in the AMD MFMA dot-product templates for the 6-bit
  and 2-bit K-quants, leaving 4-bit and 8-bit paths untouched to preserve occupancy.

  2) Rewrite 17-byte MXFP4 weight unpacking using wide aligned integer loads with bit-alignment recombination, then add multi-column
  weight-hoisting dispatch predicates calibrated specifically for CDNA2 four-warp scheduling.

  3) Benchmark compact head-inner F16 KV staging prior to sparse attention on active quantized-KV blocks and keep only cells
  delivering verified paired speedup with zero VGPR scratch spills.

  '
acceptance: test-backend-ops -o MUL_MAT && pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_v141_hip_inferssd_kernels.py
new_tests:
- tests/test_v141_hip_inferssd_kernels.py
non_goals:
- Do not port RDNA4 native FP8 cvtfp8, Blackwell load_tiles_mxfp4_fp4 FP4-MMA, or NVIDIA __ldcs cache hints (declined in D4).
tier: sol
grounded:
  at: '2026-12-27'
  blobs:
    epyc-root:handoffs/active/kernel-champion-and-promotion.md: 8d1cd954fa1fb897390eae72ab3fd820f705d026
    epyc-root:research/deep-dives/intake-20261227-dec27/k1_inferssd_a.md: 16a2058aa1b3f52b45cd93054d55c6657483f20d
    epyc-root:research/deep-dives/intake-20261227-dec27/k1_inferssd_b.md: 8663ec8861a21f3ecfe432dda59bc58669edfdc7
---
