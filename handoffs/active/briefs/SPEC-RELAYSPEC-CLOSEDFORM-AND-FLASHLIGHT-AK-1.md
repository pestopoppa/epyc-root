---
schema: epyc.brief.v1
id: SPEC-RELAYSPEC-CLOSEDFORM-AND-FLASHLIGHT-AK-1
box_text_sha: t:042163c3c49c46f5
author: intake
written: '2026-12-30'
accepted: owner
where:
- epyc-root:handoffs/active/speculative-decoding.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_spec_relayspec_bifocal.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_spec_flashlight_bracekv.md
approach: '1) On Cool-48T Nodes 2+3 (HIP_VISIBLE_DEVICES=-1), capture paired 5-tap hidden features from base and live-tuned
  Qwen4-35B-A3B over ~1,024 E23 trajectories via df2_feature_dump and solve closed-form norm-weighted ridge linear maps W_i
  in front of frozen DFlash2 fc.

  2) Evaluate frozen DFlash2 acceptance with and without closed-form ridge maps W_i on held-out trajectories as a zero-CU
  CPU benchmark paired with P16 Colab AUF training.

  3) Extend mtp_acceptance_report to log paired per-position conditional acceptance A_k and all-K-accepted fraction across
  draft precisions (Q8_0 vs Q4_K_M) under the identical live verifier.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_spec_relayspec_closedform_flashlight_ak.py
new_tests:
- tests/test_spec_relayspec_closedform_flashlight_ak.py
non_goals:
- Zero GPU/Colab execution inside this CPU diagnostic task; keep production endpoints untouched.
tier: sol
grounded:
  at: '2026-12-30'
  blobs:
    epyc-root:handoffs/active/speculative-decoding.md: 9506b4c1e7d1a63b9fa0d7c022c0e5ad0d3c9cd7
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_spec_relayspec_bifocal.md: 96bdb030b9b442a63ad2fbd39fcc49c618dab190
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_spec_flashlight_bracekv.md: 43e2d16045c21d9e27d464d826b0c5b7018e0ead
---
