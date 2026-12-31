---
schema: epyc.brief.v1
id: COLAB-SELFFORGE-QWEN-REPAIR-LORA-1
box_text_sha: t:ab17e5432c099c1a
author: intake
written: '2026-12-31'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:research/deep-dives/intake-20261231-dec31/stage3-plan.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w0_evimap_lorarank.md
approach: '1) Assemble verifier-filtered local kernel (gfx90a/Zen 5) and coding repair traces passing P12 4-stage decontamination
  and OPSD G1-G6 gates, and launch a capped Colab S4 GPU run (budget 3-4 G4-h, 1 GPU, 24h Drive checkpoint/resume, 20/10 smoke)
  training a uniform rank-16 attention SelfForge-style Qwen repair LoRA.

  2) Export a SHA-256-verified GGUF LoRA artifact alongside step-level loss, gradient norm, and exact CU spend logs.

  3) Evaluate locally on held-out first-pass plus one-repair success, prior-role retention (A/B/N), full-vocab KLD, and tok/s
  ABBA, filing receipts in epyc-inference-research.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_selfforge_qwen_repair_lora.py
new_tests:
- tests/test_colab_selfforge_qwen_repair_lora.py
non_goals:
- Off-host Colab S4 training only; strictly uniform r=16 LoRA (no concentrated rank); keep sealed production roles untouched.
tier: sol
grounded:
  at: '2026-12-31'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: cbd96eff3eaa1eaa83b36d546157a347128418a8
    epyc-root:research/deep-dives/intake-20261231-dec31/stage3-plan.md: 71d7329220d34f5f63ecb42a347784403b077dee
    epyc-root:research/deep-dives/intake-20261231-dec31/w0_evimap_lorarank.md: be2a1c3e8bac09efaac9d36c026700a3de243ffb
---
