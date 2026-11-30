---
schema: epyc.brief.v1
id: C26-HIP-FA-HYGIENE-1
box_text_sha: t:5ff4d658a38b2590
author: intake
written: '2026-11-30'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cuda/vendors/hip.h
- epyc-llama:ggml/src/ggml-cuda/fattn-common.cuh
- epyc-llama:ggml/src/ggml-cuda/fattn-mma-f16.cuh
- epyc-root:research/deep-dives/intake-nov30-mega-batch/sweep3-gdn-kernels-hip-fa-and-reasoning-loops.md
approach: 'Start a fresh experimental branch from C25 (e2248eb21) and fold one commit per upstream correctness fix:

  rename CU_CHECK''s shadowed err -> err_ in hip.h, add multi-sequence mask stride and query bounds in

  fattn-common.cuh, and guard padded GQA sink loads in fattn-mma-f16.cuh before any multi-seq FA work.

  '
acceptance: gfx90a build and verify_ggml_linkage.sh pass, test-backend-ops -o FLASH_ATTN_EXT passes 100%, and multi-seq mask-stride
  plus padded-sink unit tests pass.
non_goals:
- Do not touch frozen production v10 or mix RF7-v2 performance changes into this hygiene branch.
tier: luna
grounded:
  at: '2026-11-30'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/vendors/hip.h: 45b6a50f250902bf89850f2d1d453fec72655acc
    epyc-llama:ggml/src/ggml-cuda/fattn-common.cuh: e67cc7fdf784c18bc4ce93918005cbf048148c26
    epyc-llama:ggml/src/ggml-cuda/fattn-mma-f16.cuh: 17bb58932a6ef6db481e5765083ed3ec7eb67c1b
    epyc-root:research/deep-dives/intake-nov30-mega-batch/sweep3-gdn-kernels-hip-fa-and-reasoning-loops.md: 8e23259e35ecae01a13196da144d09c94f33d1c1
---
