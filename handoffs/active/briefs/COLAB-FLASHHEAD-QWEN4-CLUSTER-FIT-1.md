---
schema: epyc.brief.v1
id: COLAB-FLASHHEAD-QWEN4-CLUSTER-FIT-1
box_text_sha: t:801302581671b843
author: intake
written: '2026-12-08'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:research/deep-dives/intake-20261208-dec8/w4b-colab-training-reeval.md
approach: 'Wait for the offline Zen 5 screening gate to pass, then compute vocabulary partition centroids in one short NVIDIA
  notebook session; copy the resulting projection arrays back to the workstation and compare speed plus greedy exactness against
  top-65536 and full vocabulary.

  '
acceptance: Cluster centroid SHA-256 + local Zen 5/MI210 acceptance and tok/s receipt filed.
non_goals:
- Do not modify production serving configs or run unapproved full-scale reproductions before local smoke/KLD gates pass.
tier: terra
grounded:
  at: '2026-12-08'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 732d52202a96967c242be83339c839b1ea32ed7d
    epyc-root:research/deep-dives/intake-20261208-dec8/w4b-colab-training-reeval.md: 183d4cec447627c1a2c771dce3c668d3e4715e96
---
