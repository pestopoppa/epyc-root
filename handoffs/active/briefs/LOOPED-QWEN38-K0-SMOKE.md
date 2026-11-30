---
schema: epyc.brief.v1
id: LOOPED-QWEN38-K0-SMOKE
box_text_sha: t:e417cb9ed5d036cc
author: intake
written: '2026-11-30'
accepted: owner
where:
- epyc-root:handoffs/active/speculative-decoding.md
- epyc-root:handoffs/active/model-evaluation-queue.md
- epyc-root:research/deep-dives/intake-nov30-mega-batch/looped-qwen38-recurrent-depth-and-df2-plan.md
approach: 'OP-D2 (A) and OP-D4 T2 (1.05 GB Looped-Qwen3.8 adapter+MTP) are operator-approved. Run zero-training

  1.5-2.0 MI210-h Gate K0 in an isolated ROCm 6.2 harness comparing v3.1 (T=3 + LoopCD-Hidden) with shipped

  MIT model-mtp.safetensors and zero-shot DFlash2-Q8_0 against stock 27B on GPQA slice + DF2-4.

  '
acceptance: Paired quality, token cut, wall-clock s/answer, MTP acceptance, and zero-shot DFlash2 acceptance (>= 0.55 skips
  DF2 training) are filed with GO/DEFER verdict.
non_goals:
- Do not start native llama.cpp looped port or 21-30 MI210-h DF2 training unless Gate K0 clears GO.
tier: luna
grounded:
  at: '2026-11-30'
  blobs:
    epyc-root:handoffs/active/speculative-decoding.md: 200d5246aed53404e8e421ccbd21200cf5eec488
    epyc-root:handoffs/active/model-evaluation-queue.md: f3e431145eb7f20b242943390234e8378ba193af
    epyc-root:research/deep-dives/intake-nov30-mega-batch/looped-qwen38-recurrent-depth-and-df2-plan.md: 8ba930b520fb6ed85f89d8f22ca84a68379934aa
---
