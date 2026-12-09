---
schema: epyc.brief.v1
id: HC-W39-LDS-STALL-AUDIT-AND-SWIZZLE-1
box_text_sha: t:db60c6aeb5fe59a4
author: intake
written: '2026-12-09'
accepted: auto
where:
- epyc-llama:ggml/src/ggml-cuda/qwen4-hc-mfma-w39.cuh@fdfabc802
- epyc-root:research/deep-dives/intake-20261209-dec9/d03-aiter-lds-swizzle-and-hip-prs.md
approach: 'Wait for v12 promotion to lift the freeze, collect MI210 bank-conflict hardware counters first, and only modify
  shared-memory indexing using a gfx90a-verified 32-bank XOR mapping if actual stall latency clears the 0.15 ms/step bar.

  '
acceptance: Post-v12 MI210 rocprofv3 LDS-stall receipt filed with per-kernel counter breakdown and GO/DROP decision; if GO,
  experimental branch passes 0-spill/0-hazard gates, KLD parity, and paired ABBA >= 0.15 ms/step saving.
non_goals:
- Do not modify frozen fdfabc802 pre-v12 or copy raw CDNA3 AITER swizzle masks blindly.
tier: sol
grounded:
  at: '2026-12-09'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/qwen4-hc-mfma-w39.cuh@fdfabc802: a83a22592d02da4e4e44ab22027080456272b3a2
    epyc-root:research/deep-dives/intake-20261209-dec9/d03-aiter-lds-swizzle-and-hip-prs.md: fe753e0c9ea5457fe718c0032717475d77f4af6b
---
