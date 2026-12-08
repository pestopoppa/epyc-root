---
schema: epyc.brief.v1
id: KLD-LONG-HORIZON-2K-DRIFT-GATE-1
box_text_sha: t:30aa62f447bb0493
author: intake
written: '2026-12-08'
accepted: owner
where:
- epyc-root:research/deep-dives/intake-20261208-dec8/d02-qwen4fast-playbook.md
- epyc-root:handoffs/active/kernel-champion-and-promotion.md
approach: 'Capture paired F16/BF16 reference vs Q8_0 logits on MI210 Qwen4 across >=4 2,048-token sequences and compute cumulative
  KLD checkpoints at 24, 128, 512, and 2,048 tokens to test whether short-horizon gates miss late drift.

  '
acceptance: MI210 24/128/512/2048-tok KLD curve JSON receipt filed.
non_goals:
- Do not modify production serving configs or run unapproved full-scale reproductions before local smoke/KLD gates pass.
tier: terra
grounded:
  at: '2026-12-08'
  blobs:
    epyc-root:research/deep-dives/intake-20261208-dec8/d02-qwen4fast-playbook.md: 3e2fd78773892a19c29efe5cbdb24fd7d338a17d
    epyc-root:handoffs/active/kernel-champion-and-promotion.md: cbd2f316f6a2d19bc78a987c5817e52ae4da53b1
---
