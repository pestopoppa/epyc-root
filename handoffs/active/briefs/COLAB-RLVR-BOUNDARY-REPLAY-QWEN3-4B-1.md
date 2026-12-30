---
schema: epyc.brief.v1
id: COLAB-RLVR-BOUNDARY-REPLAY-QWEN3-4B-1
box_text_sha: t:ea72beff5882158c
author: intake
written: '2026-12-30'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_rl_neuroevo_rlvr.md
approach: '1) Load our archived TILDA pilot base, GRPO, and SDPO checkpoints (Qwen3-4B-Thinking-2507, seeds 42 and 137) on
  Colab S4 GPU with deterministic sampling configuration and identical prompt templates.

  2) Generate n=64 rollouts per item across the locked 150-item GSM8K held-out split using batched vLLM/PyTorch inference,
  verifying every rollout with the deterministic answer verifier.

  3) Compute unbiased pass@{1,4,16,64}, per-item accuracy histograms, and base-only vs arm-only solve fractions to determine
  whether k=4 RL gains invert at k=64, filing raw receipts and CU burn.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_rlvr_boundary_replay_qwen3_4b.py
new_tests:
- tests/test_colab_rlvr_boundary_replay_qwen3_4b.py
non_goals:
- Evaluation replay only on existing checkpoints; no new RL training inside this diagnostic.
tier: sol
grounded:
  at: '2026-12-30'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 3f7f0b8fe40d7b0c63501bca516af39569bb6705
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_rl_neuroevo_rlvr.md: 9411c1ea718eacc5ed702b90d4352bdd44599dea
---
