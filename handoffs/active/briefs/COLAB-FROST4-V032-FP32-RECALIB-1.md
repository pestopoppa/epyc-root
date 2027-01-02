---
schema: epyc.brief.v1
id: COLAB-FROST4-V032-FP32-RECALIB-1
box_text_sha: t:b5a83095501888cb
author: intake
written: '2027-01-02'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w0_tundra_v032.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w0_tundra_paged_kv.md
approach: '1) Run our 2.29 GiB streaming calibrator on a single Colab GPU to recalibrate exclusively the FROST4 down projections
  of frozen Qwen4-35B-A3B using FP32 64-weight activation blocks.

  2) Execute the mandatory 20/10 bit-exact resume smoke check and score held-out logit KLD strictly against our 0.02996 held
  checkpoint.

  3) Export SHA-256-verified codebook metadata and archive the pass/hold receipt under a 1-3 GPU-hour budget.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_frost4_v032_fp32_recalib.py
new_tests:
- tests/test_colab_frost4_v032_fp32_recalib.py
non_goals:
- Off-host Colab S4 GPU only; frozen Qwen4 backbone (zero Gemma); promote nothing unless KLD < 0.02996.
tier: sol
grounded:
  at: '2027-01-02'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 5157c58ea33621528a8ddec1b27670f0936a9e75
    epyc-root:research/deep-dives/intake-20270102-jan02/w0_tundra_v032.md: 04ee6a43c603d22502ab43912c60f88574070ca5
    epyc-root:research/deep-dives/intake-20270102-jan02/w0_tundra_paged_kv.md: 667949cbc52864c38d6a5443f6ebca49c7c797b3
---
