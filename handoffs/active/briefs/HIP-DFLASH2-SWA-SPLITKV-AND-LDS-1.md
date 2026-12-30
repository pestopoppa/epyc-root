---
schema: epyc.brief.v1
id: HIP-DFLASH2-SWA-SPLITKV-AND-LDS-1
box_text_sha: t:8c1445111c9b02d8
author: intake
written: '2026-12-30'
accepted: owner
where:
- epyc-root:handoffs/active/speculative-decoding.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_sglang_gdn_dflash.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w1_sglang_dflash_cdna.md
approach: '1) Inspect gv_fattn split-KV dispatch and DFlash2 draft window-attention launches on experimental v14.2.3; restrict
  split distribution to the active sliding window min(P, W) starting at P - W and apply the left-window bound on draft tiles
  per sglang #46648/#58747.

  2) Audit every DFlash2 draft small-M GEMM launch (draft MLP and context K/V at 8/16/32 tokens) against MI210 gfx90a 64 KiB
  LDS limits using two pipeline stages for the largest tiles per sglang #62608.

  3) Profile selector_top_k wall-time share on gfx90a; only if material, fuse top-k selection and merge with a deterministic
  tie-breaking reference test and file paired parity and latency receipts.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_hip_dflash2_swa_splitkv_lds.py
new_tests:
- tests/test_hip_dflash2_swa_splitkv_lds.py
non_goals:
- Do not attempt FP8 MFMA lowering on gfx90a (CDNA2 lacks native FP8 MFMA) or alter sealed production binaries.
tier: sol
grounded:
  at: '2026-12-30'
  blobs:
    epyc-root:handoffs/active/speculative-decoding.md: 9506b4c1e7d1a63b9fa0d7c022c0e5ad0d3c9cd7
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_sglang_gdn_dflash.md: 97175bfd5613615f0a17d3f9ba200af11785ac32
    epyc-root:research/deep-dives/intake-20261230-dec30/w1_sglang_dflash_cdna.md: 42eb9442b09e8f11aef94ae913913199d64374ae
---
