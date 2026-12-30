---
schema: epyc.brief.v1
id: KRN-HIP-MMQFEW-AND-SMALLK-CDNA2-1
box_text_sha: t:df74f367be68d5f9
author: intake
written: '2026-12-30'
accepted: owner
where:
- epyc-root:handoffs/active/kernel-champion-and-promotion.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_llamacpp_cdna_mmvq.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w1_sglang_dflash_cdna.md
approach: '1) Create an isolated experimental worktree off llama.cpp v14.2.3, inspect ggml-cuda/mmq.cu, mma.cuh, and mmvq.cu,
  and apply upstream MIT #33411 (333ab2e) CDNA mmq-few plus tile_blocks while replacing hardcoded 64-lane constants with ggml_cuda_get_physical_warp_size().

  2) Apply upstream #36163 (cf8334d) single-iteration small_k reduction to the generic runtime-K loop and add an env-gated
  #34982 opt-in for Q4_K, Q5_K, Q6_K, IQ4_NL, and MXFP4 dense batch-1 shapes without altering our tuned mmq-q8-skinny or akm-cdna2-q8-b1-eight-warp-four-row
  dispatches.

  3) Build on spare cores 16-23 for gfx90a, execute ABBA timing across ne11 in [1,16] for Q8_0, Q4_K_M, IQ4_XS, and MXFP4
  with full-vocab KLD<=0.001 checks, and record per-type exclusion lists and GO/DROP receipts in epyc-inference-research.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_krn_hip_mmqfew_smallk_cdna2.py
new_tests:
- tests/test_krn_hip_mmqfew_smallk_cdna2.py
non_goals:
- Never mutate /mnt/raid0/llm/kernels/production or live E24 MI210 servers during experimental benchmarking.
tier: sol
grounded:
  at: '2026-12-30'
  blobs:
    epyc-root:handoffs/active/kernel-champion-and-promotion.md: c010ed4d6b643a3854b5fc40bd4c3d33fbcebd90
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_llamacpp_cdna_mmvq.md: 0d88e60918483cf977afbe0eb0e01d11869786c0
    epyc-root:research/deep-dives/intake-20261230-dec30/w1_sglang_dflash_cdna.md: 42eb9442b09e8f11aef94ae913913199d64374ae
---
