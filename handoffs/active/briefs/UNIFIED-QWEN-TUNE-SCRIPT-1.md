---
schema: epyc.brief.v1
id: UNIFIED-QWEN-TUNE-SCRIPT-1
box_text_sha: t:a0af8815cf38d106
author: intake
written: '2026-11-30'
accepted: owner
where:
- epyc-inference-research:scripts/models
- epyc-root:handoffs/active/model-evaluation-queue.md
- epyc-root:research/deep-dives/intake-nov30-mega-batch/unified-qwen38-27b-merge-and-foundations.md
approach: 'Build one parameterized CPU-streaming unified_qwen_tune.py (model_profile.yaml, Qwen4-27B reusable)

  covering Stages 0-6: delta geometry + DARE <= 0.002 gate, Signal lm_head blend + NaN-free FP32 3D conv1d

  DELLA, dense+sparse WSP + SHA-256 diff, 4-metric Greedy-Soup, maya-ik2 Arditi bank, looped & SpecZip hooks.

  Per OP-D1 (A), keep Qwopus excluded (--enable-qwopus hard-gated OFF) and reject Gabliteration/OBLITERATUS.

  '
acceptance: CPU dry-run on synthetic multi-shard fixtures passes all 7 stage contracts, refuses --enable-qwopus without receipt,
  and verifies NaN-free 3D conv1d DELLA plus SHA-256 edit round-trip.
non_goals:
- Do not lift the 2026-10-27 Qwopus exclusion (OP-D1 option A) or run full 27B GPU training (OP-D2 option A).
tier: terra
grounded:
  at: '2026-11-30'
  blobs:
    epyc-inference-research:scripts/models: tree:94e648fa1d8a6560d28ee43af32b1fe3fdb36d39
    epyc-root:handoffs/active/model-evaluation-queue.md: f3e431145eb7f20b242943390234e8378ba193af
    epyc-root:research/deep-dives/intake-nov30-mega-batch/unified-qwen38-27b-merge-and-foundations.md: d86fa3f9c16592d335320358ac6915149a0b4052
---
