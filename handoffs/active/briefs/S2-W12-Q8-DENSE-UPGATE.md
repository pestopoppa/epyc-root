---
schema: epyc.brief.v1
id: S2-W12-Q8-DENSE-UPGATE
box_text_sha: t:6f2658d6e4e1e8ed
author: wrap-up
written: '2026-12-02'
accepted: owner
where:
- repos/epyc-llama/ggml/src/ggml-cpu/iqk/iqk_gemm_legacy_quants.cpp
- repos/epyc-llama/ggml/src/ggml-cpu/iqk/iqk_dispatch.cpp
approach: 'Implement 1-row/2-row K-paired Q8_0 fused up+gate+SwiGLU (48-96 streams vs 768), lower Dense Q8_0 slab_gran 16->1,
  add stack quant for nt<=8, and gate via GGML_CPU_Q8_0_DENSE_UPGATE without altering test-cpu-35g-fused-quants mode=1 assertion.

  '
acceptance: test-cpu-35g-fused-quants exits 0 and 48T DS41/Q38FN ABBA receipts show speedup with 0 greedy diffs.
non_goals:
- Do not break iqk_cpu_fused_upgate_allows(1,false,Q8_0)==false contract.
tier: local
grounded:
  at: '2026-12-02'
  blobs:
    epyc-root:repos/epyc-llama/ggml/src/ggml-cpu/iqk/iqk_gemm_legacy_quants.cpp: c10095a064cc4650f33ee634c1eea7f068367eda
    epyc-root:repos/epyc-llama/ggml/src/ggml-cpu/iqk/iqk_dispatch.cpp: 9e4c7c3376e7eb16d40dfe9c70937d045e1c9bed
---
