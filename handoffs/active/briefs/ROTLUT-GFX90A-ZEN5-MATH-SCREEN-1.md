---
schema: epyc.brief.v1
id: ROTLUT-GFX90A-ZEN5-MATH-SCREEN-1
box_text_sha: t:54a29cb087793944
author: intake
written: '2026-12-12'
accepted: auto
where:
- epyc-inference-research:scripts/benchmark
- epyc-llama:ggml/src/ggml-cpu/arch/x86/quants.c
approach: 'Step 1: Implement a standalone single-layer encoder/decoder in C++/Python performing 256-wide Walsh-Hadamard transforms,
  non-uniform signed int8 LUT quantization (8 and 32 levels), and deterministic K32 integer accumulation on real Qwen4 weight
  slices. Step 2: Measure Zen 5 AVX-512 VNNI decode speed and reconstruction KLD head-to-head against Q4_K_M and IQ4_XS. Step
  3: Estimate wave64 VGPR/LDS pressure on gfx90a before considering any GPU port.

  '
acceptance: 1-layer Zen 5 AVX-512 VNNI microbench + KLD vs IQ4_XS/Q4_K + gfx90a wave64 VGPR/occupancy analysis receipt filed
  with KEEP/DROP decision (zero llama.cpp production changes).
new_tests:
- Deterministic K32 fold parity test + standalone 1-layer KLD and Zen 5 VNNI microbench receipt.
non_goals:
- Do not port wave32 RDNA 3.5 kernels or add new GGUF types into llama.cpp unless 1-layer KLD and CPU speed both win.
tier: local
grounded:
  at: '2026-12-12'
  blobs:
    epyc-inference-research:scripts/benchmark: tree:16cf6d7b947a678d9a1454db1f683d836548b31a
    epyc-llama:ggml/src/ggml-cpu/arch/x86/quants.c: 5a9ca24a4d6b34e996ea3ebac2e4dfc9a7f5d4cc
---
