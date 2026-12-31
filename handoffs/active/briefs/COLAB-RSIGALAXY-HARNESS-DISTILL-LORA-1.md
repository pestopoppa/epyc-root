---
schema: epyc.brief.v1
id: COLAB-RSIGALAXY-HARNESS-DISTILL-LORA-1
box_text_sha: t:5af22aff6512b186
author: intake
written: '2026-12-31'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:handoffs/active/autopilot-program.md
- epyc-root:research/deep-dives/intake-20261231-dec31/stage3-plan.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w0_evimap_lorarank.md
approach: '1) Build a multi-trial trace-filter manifest selecting diverse successful project harness traces verified via EviMap-style
  repeated trials (rejecting single-pass flaky wins) and passing P12 4-stage decontamination and OPSD G1-G6 gates.

  2) Fine-tune a smaller Qwen4-class uniform-rank GGUF LoRA on Colab S4 GPU (budget 3-4 G4-h, 1 GPU, 24h Drive checkpoint/resume,
  20/10 smoke), exporting a SHA-256-verified GGUF LoRA and exact CU receipt.

  3) Benchmark locally against the static-harness baseline on held-out task success, full-vocab KLD, and tok/s, filing the
  manifest and paired receipts in epyc-inference-research.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_rsigalaxy_harness_distill_lora.py
new_tests:
- tests/test_colab_rsigalaxy_harness_distill_lora.py
non_goals:
- Off-host Colab S4 training only; reject single-pass flaky traces; never modify live production harness routing.
tier: sol
grounded:
  at: '2026-12-31'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: cbd96eff3eaa1eaa83b36d546157a347128418a8
    epyc-root:handoffs/active/autopilot-program.md: 61b4ca26dd2a2eb53a57cd2a0d41e09786a38c81
    epyc-root:research/deep-dives/intake-20261231-dec31/stage3-plan.md: 71d7329220d34f5f63ecb42a347784403b077dee
    epyc-root:research/deep-dives/intake-20261231-dec31/w0_evimap_lorarank.md: be2a1c3e8bac09efaac9d36c026700a3de243ffb
---
