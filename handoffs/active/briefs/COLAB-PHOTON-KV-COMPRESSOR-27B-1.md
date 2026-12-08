---
schema: epyc.brief.v1
id: COLAB-PHOTON-KV-COMPRESSOR-27B-1
box_text_sha: t:5d208957313be614
author: intake
written: '2026-12-08'
accepted: owner
where:
- epyc-llama:src/llama-memory-hybrid.cpp
- epyc-root:research/deep-dives/intake-20261208-dec8/w4a-photon-lux-rebuilt-code.md
approach: 'Train a compact multi-position cache merger on off-host NVIDIA hardware with periodic state saves, freezing base
  transformer parameters and restricting scope to full-attention layers; transfer resulting weight tensors back for offline
  host rewrite testing against our per-cell bias path.

  '
acceptance: Compressor weights SHA-256 + local MI210/Zen 5 KLD, LongBench/RULER, and decode tok/s receipt filed.
non_goals:
- Do not modify production serving configs or run unapproved full-scale reproductions before local smoke/KLD gates pass.
tier: terra
grounded:
  at: '2026-12-08'
  blobs:
    epyc-llama:src/llama-memory-hybrid.cpp: 6e27a8156a7c9210ad05aa1aef0d5808a6d0440c
    epyc-root:research/deep-dives/intake-20261208-dec8/w4a-photon-lux-rebuilt-code.md: 4ed483ca6a30a78ef943fad389b8b2a3b3a6c3db
---
