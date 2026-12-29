---
schema: epyc.brief.v1
id: ARC-NATIVE-GGUF-FLOAT64-PARITY-1
box_text_sha: t:41346da42500f3b4
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/model-evaluation-queue.md
- epyc-root:research/deep-dives/intake-20261229-arch-review/w0_assay_arc.md
- epyc-root:research/deep-dives/intake-20261229-arch-review/w1_rayline_cli_arc.md
- epyc-root:research/deep-dives/intake-20261229-arch-review/w1_rayline_sr_vllm.md
approach: '1) Pin Apache-2.0 rayline-ai/ARC-1.0 artifacts (12-layer Qwen3.5-0.8B specialized encoder, Stage-1 float64 calibrated
  ensemble, Stage-2 float32 quality/4-leg-usage heads, and separate 24-layer question_head) and record SHA-256 digests on
  a clean experimental branch.

  2) Run bounded native llama.cpp b11669 GGUF embeddings encoder parity checks (8192 chunk budget, output-flag patch, final
  norm, and GDN state reset) on experimental MI210 gfx90a HIP and Zen 5 AVX-512 against the PyTorch FP32 reference over frozen
  text/turn fixtures.

  3) Measure Stage-1 float64 versus Stage-2 float32 head numerical agreement, inference latency, and VRAM footprint separately
  from optional question_head/PII/domain heads, publishing a receipt that directly governs the M1 Colab training gate.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_arc_native_gguf_float64_parity.py
new_tests:
- tests/test_arc_native_gguf_float64_parity.py
non_goals:
- 0.00 CU Colab; experimental worktree parity probe only — never disturb sealed v14.2.3 production serving or port vLLM retained
  pooling (M2).
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/model-evaluation-queue.md: 10aee84813c8860a9eb4c0f641354feaeb608c73
    epyc-root:research/deep-dives/intake-20261229-arch-review/w0_assay_arc.md: a09210f94438876a2c0966f89c28c24c0511f5c7
    epyc-root:research/deep-dives/intake-20261229-arch-review/w1_rayline_cli_arc.md: ec798952d28e60b60171157d814516ca747f4cc7
    epyc-root:research/deep-dives/intake-20261229-arch-review/w1_rayline_sr_vllm.md: 32ab531a1d3fd7abf091ef7353520dc73a2c337a
---
