---
schema: epyc.brief.v1
id: COLAB-TANPC-WARMSTART-QWEN06B-1
box_text_sha: t:c4772fad2b0b0357
author: intake
written: '2027-01-02'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w0_scaling_pc.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w1_pc_telemetry.md
approach: '1) Implement a clean-room tangent predictive-coding trainer with a separate FP32 displacement buffer on frozen-architecture
  Qwen3-0.6B without copying unlicensed reference code.

  2) Run a bounded 2-3 GPU-hour Colab comparison measuring gradient cosine similarity, relaxation iteration counts, wall-clock
  overhead, and validation perplexity across cold-start, warm-start, and standard backprop.

  3) Archive reproducible timing/PPL receipts and checkpoint metadata for future long-horizon evaluation.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_tanpc_warmstart_qwen06b.py
new_tests:
- tests/test_colab_tanpc_warmstart_qwen06b.py
non_goals:
- Clean-room implementation only (unlicensed reference repo); low-medium priority behind Wave-1 Colab pilots; zero Gemma.
tier: sol
grounded:
  at: '2027-01-02'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 5157c58ea33621528a8ddec1b27670f0936a9e75
    epyc-root:research/deep-dives/intake-20270102-jan02/w0_scaling_pc.md: b0c63b4b7aaa1d7c0269512b221ab29a8bdb7514
    epyc-root:research/deep-dives/intake-20270102-jan02/w1_pc_telemetry.md: b189462756314f32cd6ebaec0f8a816950a93b86
---
