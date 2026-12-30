---
schema: epyc.brief.v1
id: COLAB-FLASHLIGHT-QSD-ROTATION-1
box_text_sha: t:c08bff9044546470
author: intake
written: '2026-12-30'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:handoffs/active/speculative-decoding.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_spec_flashlight_bracekv.md
approach: '1) Implement FLASHLight range-first interface calibration (5 per-source scales plus clip ratio at the concatenated
  multi-layer feature projection) and a Cayley-parameterized orthogonal residual rotation module for our DFlash2 drafter on
  Colab S4.

  2) Optimize the rotation and interface scales using the verifier-guided QSD prefix-product overlap loss against simulated
  quantized verifier targets while holding core drafter weights frozen.

  3) Measure held-out per-position conditional acceptance A_k and mean accepted draft length against unrotated low-bit draft
  baselines, filing checkpoint hashes and CU receipts.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_flashlight_qsd_rotation.py
new_tests:
- tests/test_colab_flashlight_qsd_rotation.py
non_goals:
- Off-host Colab S4 only; keep base verifier frozen and verify Cayley orthogonality norm <=1e-5.
tier: sol
grounded:
  at: '2026-12-30'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 3f7f0b8fe40d7b0c63501bca516af39569bb6705
    epyc-root:handoffs/active/speculative-decoding.md: 9506b4c1e7d1a63b9fa0d7c022c0e5ad0d3c9cd7
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_spec_flashlight_bracekv.md: 43e2d16045c21d9e27d464d826b0c5b7018e0ead
---
