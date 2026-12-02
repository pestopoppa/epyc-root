---
schema: epyc.brief.v1
id: S2-W12-IDXK-BF16-PROMOTE
box_text_sha: t:e391838c352b47ff
author: wrap-up
written: '2026-12-02'
accepted: owner
where:
- repos/epyc-llama/ggml/src/ggml-cpu/vec.cpp
- repos/epyc-llama/ggml/src/ggml-cpu/ops.cpp
approach: 'Replace scalar xs[64] staging in vec_dot_bf16_f32_exact with AVX-512 cvtepu16+slli16, add BF16 shadow lookup in
  float_avx512 for ne11>=2, verify KLD on Q38FN/DS41, and promote default-ON with =0 kill-switches and champion-defaults assertions.

  '
acceptance: test-router-bf16 and test-c27r6-champion-defaults pass 100%, KLD <= 0.003, and 48T ABBA confirms gains on Q38FN
  and DS41.
non_goals:
- No GPU/HIP defaults changed.
tier: local
grounded:
  at: '2026-12-02'
  blobs:
    epyc-root:repos/epyc-llama/ggml/src/ggml-cpu/vec.cpp: 849be9c3efa37e585929259261b0649327c83d2c
    epyc-root:repos/epyc-llama/ggml/src/ggml-cpu/ops.cpp: 17ede663b8c2d81516073412c7dc13fa0d0d70ce
---
