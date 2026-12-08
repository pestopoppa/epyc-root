---
schema: epyc.brief.v1
id: QWEN4-FLASHHEAD-OFFLINE-SCREEN-1
box_text_sha: t:61a55f385160ea53
author: intake
written: '2026-12-08'
accepted: owner
where:
- epyc-root:research/deep-dives/intake-20261208-dec8/d06-qwen4-mtp1207-flashhead.md
- epyc-root:handoffs/active/speculative-decoding.md
approach: 'Extract cached Qwen4 draft hidden states offline on Zen 5, fit cluster partitions vs top-65536 draft vocab, and
  compute top-1/top-k containment plus gather byte counts to decide whether Colab cluster fitting is worth running.

  '
acceptance: Offline containment + gather-byte JSON receipt filed with GO/DROP verdict.
non_goals:
- Do not modify production serving configs or run unapproved full-scale reproductions before local smoke/KLD gates pass.
tier: terra
grounded:
  at: '2026-12-08'
  blobs:
    epyc-root:research/deep-dives/intake-20261208-dec8/d06-qwen4-mtp1207-flashhead.md: 99078f28a3eb181311bd90864613d8aa301d4baf
    epyc-root:handoffs/active/speculative-decoding.md: 0a66ccb7f344dfe21059b9f4d440ef3bd8047bd7
---
