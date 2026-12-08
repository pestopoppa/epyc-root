---
schema: epyc.brief.v1
id: COLAB-DISTILL-DWC-CDOPD-PILOT-1
box_text_sha: t:299e357893f30772
author: intake
written: '2026-12-08'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:research/deep-dives/intake-20261208-dec8/w4b-colab-training-reeval.md
approach: 'Queue this head-to-head distillation trial behind the top three notebook priorities; execute equal-compute runs
  contrasting restricted divergence against causal-step filtering with periodic checkpoint saves, then evaluate quantized
  exports locally on workstation hardware.

  '
acceptance: DWC vs CD-OPD GGUF SHA-256s + local Zen 5/MI210 validation receipt filed.
non_goals:
- Do not modify production serving configs or run unapproved full-scale reproductions before local smoke/KLD gates pass.
tier: terra
grounded:
  at: '2026-12-08'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 72a1dd531a52978107e0613ff20c9672a21260fa
    epyc-root:research/deep-dives/intake-20261208-dec8/w4b-colab-training-reeval.md: 183d4cec447627c1a2c771dce3c668d3e4715e96
---
