---
schema: epyc.brief.v1
id: S1-GDN-READ-GETROWS-ELIDE
box_text_sha: t:1151de932c609e4c
author: wrap-up
written: '2026-12-02'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cuda/ggml-cuda.cu
- epyc-root:handoffs/active/rocm-kernel-authoring.md
approach: 'Detect single-consumer GET_ROWS(cache, rs_idx) feeding conv_st and state_in in gdn_sublayer_match, pass (cache,
  rs_idx, row_stride) directly into gdn_sublayer_params while keeping cache/rs_idx live via keep_live, add both GET_ROWS nodes
  to plan.skip, and guard in-place overlap when read and write alias the same recurrent state slot.

  '
acceptance: test-gdn-sublayer-plan, test_gdn_sublayer_parity, ROCm0 TBO GATED_DELTA_NET, and check_hip_kernel_resources.py
  (0 spills/violations) pass, and bare 0-env MI210 ABBA on 35B-A3B and 27B confirms >=0% tg64/served gain with bit-exact 27B
  hash (0x320548ad7ae4).
new_tests:
- test-gdn-sublayer-plan read-side GET_ROWS elision + in-place aliasing cases
non_goals:
- No hybrid/CPU sweeps, no changes to frozen v10, and no relaxation of in-place overlap or multi-sequence aliasing guards.
tier: local
grounded:
  at: '2026-12-02'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/ggml-cuda.cu: fe4652125893551b139328a54d4b243ccaba3bf2
    epyc-root:handoffs/active/rocm-kernel-authoring.md: 67d8a26174ba49580d3095fcf61995e739c01166
---
