---
schema: epyc.brief.v1
id: INF59-SYNC-SPLIT-AND-BELLOWS-SCREEN-1
box_text_sha: t:60e84083d6f2f7d0
author: intake
written: '2026-12-11'
accepted: auto
where:
- epyc-root:handoffs/active/long-context-program.md
approach: 'Evaluate host-offload split attention latency and exact merge stability analytically on saved captures before touching
  serving code. Benchmark Apache-2.0 pre-RoPE cross-layer factor regression against equal-byte pooled PHOTON while keeping
  hybrid GDN state untouched.

  '
acceptance: Offline JSON receipt under epyc-inference-research/data/ files (a) Zen 5/MI210 split-attention latency-budget
  + merge-parity verdict and (b) held-out equal-physical-byte BellowsKV-vs-PHOTON KL table across all 16 full-attention layers
  with GO/DROP verdict.
non_goals:
- Do not port BellowsKV Triton/FlashMLA runtime (2-4 eng-wks), do not train Async Attention, and do not modify frozen production
  kernels.
tier: local
grounded:
  at: '2026-12-11'
  blobs:
    epyc-root:handoffs/active/long-context-program.md: 20d374119e8e4ac51f181cafa81d693b854f9d5f
---
