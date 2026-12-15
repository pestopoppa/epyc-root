---
schema: epyc.brief.v1
id: LSA-COVERAGE-PROXY-SCREEN-1
box_text_sha: t:5d67a2b9a3abef92
author: intake
written: '2026-12-15'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cpu/ops.cpp
approach: 'Evaluate Coverage-Verified Sparse Attention''s exact LSE-ratio proxy c = exp(LSE_selected - LSE_all) offline over
  already-captured LSA-CPU and QSA dumps without modifying serving kernels, quantifying head-level error prediction AUROC
  and false-accept risk on Qwen.

  '
acceptance: Offline screen script passes targeted pytest and files GO (AUROC >= 0.85 at <=2% overhead) or DROP on captured
  32K/64K Qwen3.8/QSA dumps.
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-llama:ggml/src/ggml-cpu/ops.cpp: 631d90d0f31a5634d92eaa61e90e3f05ac53e6a0
---
