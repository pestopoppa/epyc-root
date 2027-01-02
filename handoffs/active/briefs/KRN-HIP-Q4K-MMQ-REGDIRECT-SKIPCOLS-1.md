---
schema: epyc.brief.v1
id: KRN-HIP-Q4K-MMQ-REGDIRECT-SKIPCOLS-1
box_text_sha: t:0f2ead9d3e3b3117
author: intake
written: '2027-01-02'
accepted: owner
where:
- epyc-root:handoffs/active/kernel-champion-and-promotion.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w0_mmq_vllm_moe.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w1_mmq_35995.md
approach: '1) Introduce compile-time column-bound skip guards aligned to step-16 MFMA tiles into experimental gfx90a multi-expert
  matrix multiplication while preserving full Stream-K fixup paths.

  2) Stage register-direct quantized fragment fetches with activations-only LDS and persistent compute-unit dispatch for 4-bit
  and 5-bit K-quant experts.

  3) Verify numerical operator parity, register budgets, and paired Qwen4 MoE prompt-throughput ABBA measurements on MI210.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_krn_hip_q4k_mmq_regdirect.py
new_tests:
- tests/test_krn_hip_q4k_mmq_regdirect.py
non_goals:
- Do not mutate sealed v15.0/v15.1 binaries or alter canonical GGUF on-disk weight layout.
tier: sol
grounded:
  at: '2027-01-02'
  blobs:
    epyc-root:handoffs/active/kernel-champion-and-promotion.md: 05ec75941179923f0a7ce148aba50f5568a6e567
    epyc-root:research/deep-dives/intake-20270102-jan02/w0_mmq_vllm_moe.md: ded9771330fd9f02f899a4fdc6fadfcaf9782094
    epyc-root:research/deep-dives/intake-20270102-jan02/w1_mmq_35995.md: 06be02102195b1be4383e2d39f543e8e9051f254
---
