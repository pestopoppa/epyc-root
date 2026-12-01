---
schema: epyc.brief.v1
id: CPU-SUMROWS-MT-AVX512-1
box_text_sha: t:cb815c2888f4d2c7
author: intake
written: '2026-12-01'
accepted: auto
where:
- epyc-llama:ggml/src/ggml-cpu/ops.cpp::ggml_compute_forward_sum_rows_f32
approach: 'Partition rows across OpenMP/ggml threads and batch 16 contiguous short rows (ncols <= 16) in ZMM AVX-512 registers
  with FP32 accumulation parity.

  '
acceptance: test-backend-ops SUM_ROWS passes bit-identically on CPU, and paired 96T/48T E22 microbenchmark JSON records >=5x
  speedup on >=1M x 4..16 float rows with zero regression on single-row cases.
non_goals: []
tier: local
grounded:
  at: '2026-12-01'
  blobs:
    epyc-llama:ggml/src/ggml-cpu/ops.cpp: 17ede663b8c2d81516073412c7dc13fa0d0d70ce
---
