---
schema: epyc.brief.v1
id: FA-MMA-DEQ-D512-1
box_text_sha: t:de5456725858a8ab
author: intake
written: '2026-12-01'
accepted: auto
where:
- epyc-llama:ggml/src/ggml-cuda/fattn-mma-f16.cuh
- epyc-llama:ggml/src/ggml-cuda/fattn.cu
approach: 'Implement zero-extra-LDS register-to-LDS Q8_0/Q4_0 loader (#31234 4-thread unroll + gv7_deq4 + #30792 D=512/576
  & F16K/Q8V dispatch) inside wave64 MFMA fattn-mma-f16.cuh and remove the 2 unnecessary kv_rows dispatch guards.

  '
acceptance: test-backend-ops FLASH_ATTN_EXT passes on MI210 gfx90a for D=128/256/512/576 (Q8_0/Q4_0/F16K-Q8V), static LDS
  <= 54 KiB via check_hip_kernel_resources.py, and paired 16c-KLD + np4/D=512 decode/prefill JSON shows <=0.0005 KLD with
  positive or neutral throughput.
non_goals: []
tier: local
grounded:
  at: '2026-12-01'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/fattn-mma-f16.cuh: 17bb58932a6ef6db481e5765083ed3ec7eb67c1b
    epyc-llama:ggml/src/ggml-cuda/fattn.cu: f0661dc65131db25cf836a7f6cab3b621e39ce8e
---
