---
schema: epyc.brief.v1
id: COLAB-DF2-FT1-REALIGN-PILOT-1
box_text_sha: t:ef5de102c55e55d8
author: intake
written: '2026-12-08'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:research/deep-dives/intake-20261208-dec8/w4b-colab-training-reeval.md
approach: 'OPERATOR DIRECTIVE (2026-12-08): aim this off-host KL alignment run at the new Qwen4-35B-A3B drafter (RadixArk
  attn_mix DFlash2 or 1207 MTP once P1 baseline lands) using single-GPU CUDA checkpointing, then export quantized weights
  back for local MI210 and EPYC quality/speed gates.

  '
acceptance: df2-ft1 GGUF SHA-256 + local MI210/Zen 5 acceptance/tok-s ABBA receipt filed.
non_goals:
- Do not modify production serving configs or run unapproved full-scale reproductions before local smoke/KLD gates pass.
tier: terra
grounded:
  at: '2026-12-08'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 4738bf381d70c0dec30b2ed484a36f82fe6acc60
    epyc-root:research/deep-dives/intake-20261208-dec8/w4b-colab-training-reeval.md: 183d4cec447627c1a2c771dce3c668d3e4715e96
---
