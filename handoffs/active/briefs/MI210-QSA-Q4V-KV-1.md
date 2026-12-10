---
schema: epyc.brief.v1
id: MI210-QSA-Q4V-KV-1
box_text_sha: t:c63fac182f0669ee
author: planning
written: '2026-12-10'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cuda/qsa-sparse.cu::ggml_cuda_qsa_sparse_try
- epyc-llama:ggml/src/ggml-cuda/qsa-sparse-plan.h::ggml_qsa_h12_plan
- epyc-llama:ggml/src/ggml-cuda/qsa-sparse-w32x.cuh
- epyc-llama:tests/test-backend-ops.cpp::test_qsa_sparse_attn
approach: 'Run the G2 KLD gate on the masked dense path first; only then split k_type/v_type in the fused QSA sparse kernels
  and add q4_0 V, on a v13 branch.

  '
acceptance: build/bin/test-backend-ops -o FLASH_ATTN_EXT
non_goals:
- host-DDR5 KV paging; changing frozen v12
tier: local
grounded:
  at: '2026-12-10'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/qsa-sparse.cu: e51a3dafbf5dc9914f504cc2246f3ff7904a68f3
    epyc-llama:ggml/src/ggml-cuda/qsa-sparse-plan.h: 712fd69a94f7be8b497f3d3dc6733299034a6536
    epyc-llama:ggml/src/ggml-cuda/qsa-sparse-w32x.cuh: a33dadb90f61ffa1ff70d2ce28d1aa8cec72a219
    epyc-llama:tests/test-backend-ops.cpp: 7f2174470093ebf8b4e97fe26295bb91694bd9a1
---
