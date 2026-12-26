---
schema: epyc.brief.v1
id: COLAB-JEPA-PILOT-B-AUX-SFT-1
box_text_sha: t:3ebc5ccba416f726
author: intake
written: '2026-12-26'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_jepa1a.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_jepa2a.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k2_merc_fish.md
approach: '1) Couple supervised fine-tuning on a compact 1-4B backbone with an auxiliary latent-space predictive cosine objective
  and asymmetric-view spectral logging inside an eight-hour GPU cap.

  2) Train parallel matched baselines (original checkpoint, plain SFT, and latent-objective SFT) under identical step budgets
  and data splits.

  3) Accept the recipe only if held-out coding and QA accuracy clears both baselines beyond bootstrap variance with zero perplexity
  erosion.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_jepa_pilot_b_sft.py
new_tests:
- tests/test_colab_jepa_pilot_b_sft.py
non_goals:
- Do not omit the untouched-base control arm or exceed 8 G4-h.
tier: sol
grounded:
  at: '2026-12-26'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 9b3749ac324d45a4851a67407e55c019de47f4d6
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_jepa1a.md: d7df839477e5817d40e34f2f4befdd023e1d2a5d
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_jepa2a.md: b668a61a40ee3ee918734a89ffbe539d3e0fbffc
    epyc-root:research/deep-dives/intake-20261226-dec26/k2_merc_fish.md: 48e44cd1d030a47aaa1b734280c4c055ad566131
---
