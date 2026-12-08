---
schema: epyc.brief.v1
id: INF59-LUX-KV-POOLING-OFFLINE-SCREEN-1
box_text_sha: t:b250a096ca9ad925
author: intake
written: '2026-12-08'
accepted: owner
where:
- epyc-root:handoffs/active/long-context-program.md
- epyc-root:research/deep-dives/intake-20261208-dec8/w4a-photon-lux-rebuilt-code.md
approach: 'Port Lux@797e992c2 KV pooling math offline against captured Qwen3.8-27B 16 full-attention layers after reading
  EA-POOL-SCREEN, pairing with a recall-only control inspired by PHOTON-Rebuilt@efd1df053 before spending Colab GPU hours.

  '
acceptance: Offline Lux KV pooling + recall-only control JSON receipt filed with GO/DROP verdict.
non_goals:
- Do not modify production serving configs or run unapproved full-scale reproductions before local smoke/KLD gates pass.
tier: terra
grounded:
  at: '2026-12-08'
  blobs:
    epyc-root:handoffs/active/long-context-program.md: 6cadc81214befd6ba19c8bb9d255f9e0845271c6
    epyc-root:research/deep-dives/intake-20261208-dec8/w4a-photon-lux-rebuilt-code.md: 4ed483ca6a30a78ef943fad389b8b2a3b3a6c3db
---
