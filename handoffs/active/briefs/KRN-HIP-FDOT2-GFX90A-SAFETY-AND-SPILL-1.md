---
schema: epyc.brief.v1
id: KRN-HIP-FDOT2-GFX90A-SAFETY-AND-SPILL-1
box_text_sha: t:68cf9bf3f13b6664
author: intake
written: '2027-01-02'
accepted: owner
where:
- epyc-root:handoffs/active/kernel-champion-and-promotion.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w0_hip_fdot2.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w1_hip_mmq_a.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w2_kernels_prs.md
approach: '1) Scan llama.cpp common/fattn/mmq headers and AutoKernel HIP generators for raw inline dot2 assembly instructions
  outside DPP wait-state guards.

  2) Compile experimental gfx90a targets on ROCm 6.2 comparing compiler intrinsic replacement against per-callsite template
  gating, logging exact VGPR and scratch-byte counts per symbol.

  3) Execute full flash-attention backend operator checks on MI210 and archive the same-symbol register-spill table and safety
  verdict before staging any promotion.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_krn_hip_fdot2_gfx90a_safety.py
new_tests:
- tests/test_krn_hip_fdot2_gfx90a_safety.py
non_goals:
- Keep sealed production GPU/CPU binaries untouched; run all checks on an isolated experimental worktree.
tier: sol
grounded:
  at: '2027-01-02'
  blobs:
    epyc-root:handoffs/active/kernel-champion-and-promotion.md: 05ec75941179923f0a7ce148aba50f5568a6e567
    epyc-root:research/deep-dives/intake-20270102-jan02/w0_hip_fdot2.md: bb0a1173745a26a6a0608d6fc3cdc9a8c43813cf
    epyc-root:research/deep-dives/intake-20270102-jan02/w1_hip_mmq_a.md: 1ad0b2cc0084e57066e3fc7718a9bd1a920aeba3
    epyc-root:research/deep-dives/intake-20270102-jan02/w2_kernels_prs.md: 35b691e8b17fa932e3843e71a232f0f6121ad7bd
---
