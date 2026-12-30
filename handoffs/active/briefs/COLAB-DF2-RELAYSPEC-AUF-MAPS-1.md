---
schema: epyc.brief.v1
id: COLAB-DF2-RELAYSPEC-AUF-MAPS-1
box_text_sha: t:de5247e3c42d1588
author: intake
written: '2026-12-30'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:handoffs/active/speculative-decoding.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_spec_relayspec_bifocal.md
approach: '1) Reuse epyc-inference-research colab_df2_ft1_qwen4_realign.py on Google AI Ultra Colab S4 GPU, configuring a
  maps-only trainable parameter group of five identity-initialized per-tap linear maps W_i directly in front of frozen DFlash2
  fc while freezing all remaining drafter weights.

  2) Train with accept-until-fail (AUF) loss against our frozen Qwen4-35B-A3B target trajectories within a strict <=1 G4-h
  (~12 CU) cap, logging per-step loss, norm drift, and CU burn.

  3) Export checksummed linear map weights and run held-out acceptance comparison against unadapted frozen DFlash2, filing
  the Colab receipt in epyc-inference-research.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_df2_relayspec_auf_maps.py
new_tests:
- tests/test_colab_df2_relayspec_auf_maps.py
non_goals:
- Off-host Colab S4 only; hard cap <=1 G4-h; never unfreeze core DFlash2 backbone parameters.
tier: sol
grounded:
  at: '2026-12-30'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 3f7f0b8fe40d7b0c63501bca516af39569bb6705
    epyc-root:handoffs/active/speculative-decoding.md: 9506b4c1e7d1a63b9fa0d7c022c0e5ad0d3c9cd7
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_spec_relayspec_bifocal.md: 96bdb030b9b442a63ad2fbd39fcc49c618dab190
---
