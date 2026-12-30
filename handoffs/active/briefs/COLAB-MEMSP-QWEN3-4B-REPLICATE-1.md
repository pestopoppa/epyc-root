---
schema: epyc.brief.v1
id: COLAB-MEMSP-QWEN3-4B-REPLICATE-1
box_text_sha: t:d1b8db9811619d22
author: intake
written: '2026-12-30'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:handoffs/active/memory-program.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_memory_dreaming_selfplay.md
approach: '1) Stage the Apache-2.0 Memory Self-Play (ahmedehabb/memory-self-play) trainer on Colab S4 GPU and verify the writer/proposer/solver
  loop with P14 TAM/M ratio-capping and provenance logging enabled.

  2) Execute the Qwen3-4B reference self-play run (K=4, n=4, 25 steps, beta=0.40) over raw multi-session dialogues, saving
  periodic checkpoints and exact CU spend to Drive.

  3) Evaluate base vs MemSP-trained Qwen3-4B on our 973-question locked LoCoMo split via EIR run_locomo_deltamem, filing accuracy,
  token-budget, and GO/DROP receipts.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_memsp_qwen3_4b_replicate.py
new_tests:
- tests/test_colab_memsp_qwen3_4b_replicate.py
non_goals:
- Off-host Colab S4 GPU only; never touch local MI210 or live MemRL production stores.
tier: sol
grounded:
  at: '2026-12-30'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 3f7f0b8fe40d7b0c63501bca516af39569bb6705
    epyc-root:handoffs/active/memory-program.md: 1650cc38507c77f7bf510dab326b07f13fcf5161
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_memory_dreaming_selfplay.md: 471bef5f6bf9bac87d3902935b1e048905b4a5ea
---
