---
schema: epyc.brief.v1
id: V141-BF16-ACT-QWEN4-GFX90A-AB-1
box_text_sha: t:3f4aeadc91f0485c
author: intake
written: '2026-12-28'
accepted: owner
where:
- epyc-root:handoffs/active/kernel-champion-and-promotion.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k0_tundra_bf16.md
approach: '1) Apply upstream MIT commit fa786e7e9 on an isolated experimental fork branch so eligible linear projections lower
  to BF16 while recurrent state, sparse selection, per-layer embeddings, and final logits stay in FP32.

  2) Run single-MI210 resolver checks confirming native CDNA2 BF16 MFMA execution without silent FP32 fallback, plus explicit
  negative checks for LoRA, tensor-split, and MoE cache fallbacks.

  3) Measure full-vocabulary FP64 KL divergence against FP32 reference and run balanced prefill/decode ABBA blocks across
  prompt lengths and concurrency levels, aborting immediately on any KLD breach.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_v141_bf16_act_qwen4_gfx90a.py
new_tests:
- tests/test_v141_bf16_act_qwen4_gfx90a.py
non_goals:
- Never enable BF16 on GDN gates/state, QSA selection, PLE, or output logits, and never alter sealed v14 binaries.
tier: sol
grounded:
  at: '2026-12-28'
  blobs:
    epyc-root:handoffs/active/kernel-champion-and-promotion.md: 70d8e73935862951ffff231fff0af64e9c391fdd
    epyc-root:research/deep-dives/intake-20261228-dec28/k0_tundra_bf16.md: 2cfe2d1c8e9741571d94201947182c102a71b2c6
---
