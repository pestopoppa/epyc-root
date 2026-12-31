---
schema: epyc.brief.v1
id: COLAB-LEARNER1-MEMORY-WRITER-LORA-1
box_text_sha: t:9440b6a5c045b105
author: intake
written: '2026-12-31'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:handoffs/active/memory-program.md
- epyc-root:research/deep-dives/intake-20261231-dec31/stage3-plan.md
approach: '1) Pre-spend mandatory gate: execute verifier mutation tests on local conversation/memory write episodes (drop/invent/swap-people/hedge
  perturbations must score strictly below reference) and record the passing receipt BEFORE spending any Colab CU.

  2) Train a small auxiliary Qwen uniform-rank memory-writer LoRA on Colab S4 GPU (budget 4-6 G4-h, 1 GPU, 24h Drive checkpoint/resume,
  20/10 smoke — sole remaining memory-writer training track after MemSP dropped) with P12 decontamination and retention logging,
  exporting a SHA-256-verified GGUF LoRA.

  3) Validate locally on held-out factual support, redundant-write rate, full-vocab KLD, and tok/s, filing pre-spend mutation,
  Colab CU, and local receipts in epyc-inference-research.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_learner1_memory_writer_lora.py
new_tests:
- tests/test_colab_learner1_memory_writer_lora.py
non_goals:
- Zero CU spend until verifier mutation tests pass; never mutate live MemRL production stores.
tier: sol
grounded:
  at: '2026-12-31'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: cbd96eff3eaa1eaa83b36d546157a347128418a8
    epyc-root:handoffs/active/memory-program.md: 0c66e4659ee54defde6b1d153edbb7b4ae61d297
    epyc-root:research/deep-dives/intake-20261231-dec31/stage3-plan.md: 71d7329220d34f5f63ecb42a347784403b077dee
---
