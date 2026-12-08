---
schema: epyc.brief.v1
id: COLAB-SELECTOR-FIT-1
box_text_sha: t:90df2a41fc6096c7
author: intake
written: '2026-12-08'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:research/deep-dives/intake-20261208-dec8/w4b-colab-training-reeval.md
approach: 'Confirm top-16 candidate lattice geometry on RadixArk Qwen4 DFlash2 vs 27B DFlash2 first, verify exact offline
  server-parity replay on captured candidate lattices, then train the lightweight neural re-selector on off-host NVIDIA CUDA
  with Drive checkpoints using train_df2.py selector loss; bring exported weights back for local GPU/CPU speed and KLD verification.

  '
acceptance: Exact offline replay parity (0 mismatches), selector.safetensors SHA-256 archived, local MI210 + Zen 5 acceptance
  >= +0.02, decode >= 1.05x, prefill >= 0.98x, verifier KLD inside A/A band
non_goals:
- Do not run training on local MI210/EPYC or modify frozen production serving configs; do not include full-vocab Domino GRU
  co-training in this bounded pilot.
tier: terra
grounded:
  at: '2026-12-08'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 4738bf381d70c0dec30b2ed484a36f82fe6acc60
    epyc-root:research/deep-dives/intake-20261208-dec8/w4b-colab-training-reeval.md: 183d4cec447627c1a2c771dce3c668d3e4715e96
---
