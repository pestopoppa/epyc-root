---
schema: epyc.brief.v1
id: KRN-HIP-INT64-OOB-AND-FA-F16-SAFETY-1
box_text_sha: t:4446d792ee38f09f
author: intake
written: '2027-01-01'
accepted: owner
where:
- epyc-root:handoffs/active/kernel-champion-and-promotion.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w0_llamacpp_topk_int64.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w1_llamacpp_int64_cache.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w1_llamacpp_dfly_fattn.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w2_sglang_llamacpp_safety.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w2_llamacpp_paging_cpu.md
approach: '1) Audit every matrix-multiply kernel in our experimental HIP tree for 32-bit expert-index arithmetic overflows,
  promoting row and bank stride multiplications to 64-bit signed integers and adding a large-bank allocation boundary test
  exceeding two billion blocks.

  2) Inspect quantized activation buffer tail sizing and small-row index tile loads under GPU memory sanitizers to close out-of-bounds
  reads when active batches contain fewer than eight rows.

  3) Patch the tiled flash-attention kernel to rescale softmax accumulators dynamically whenever running weights approach
  half-precision saturation, verifying long-context numeric stability with zero throughput regression.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_krn_hip_int64_oob_fa_f16_safety.py
new_tests:
- tests/test_krn_hip_int64_oob_fa_f16_safety.py
non_goals:
- Experimental safety-backport worktree only; never perturb live production servers.
tier: sol
grounded:
  at: '2027-01-01'
  blobs:
    epyc-root:handoffs/active/kernel-champion-and-promotion.md: 51b5bf98ddb2eab626d523419970bf7b271870a6
    epyc-root:research/deep-dives/intake-20270101-jan01/w0_llamacpp_topk_int64.md: b1ed44fc9bbcea83848b65103168f075066c5d26
    epyc-root:research/deep-dives/intake-20270101-jan01/w1_llamacpp_int64_cache.md: 19ce3f4bb22ec2a389771530034adbc8b4ce22d4
    epyc-root:research/deep-dives/intake-20270101-jan01/w1_llamacpp_dfly_fattn.md: 3ab7541cbcaa67eb1b5238a91808cdd754661020
    epyc-root:research/deep-dives/intake-20270101-jan01/w2_sglang_llamacpp_safety.md: 38d7d1f48e270f37882d37dcaec4606cc2d2cc59
    epyc-root:research/deep-dives/intake-20270101-jan01/w2_llamacpp_paging_cpu.md: dfe59215c0f30f57ec889174017fb4fb8010dd37
---
