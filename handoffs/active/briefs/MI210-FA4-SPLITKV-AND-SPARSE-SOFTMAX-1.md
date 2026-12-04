---
schema: epyc.brief.v1
id: MI210-FA4-SPLITKV-AND-SPARSE-SOFTMAX-1
box_text_sha: t:9b98e18bfe41f580
author: intake
written: '2026-12-04'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cuda/fattn.cu
- epyc-llama:ggml/src/ggml-cuda/lightning-indexer.cu
- epyc-llama:ggml/src/ggml-cuda/topk-moe.cu
- epyc-llama:ggml/src/ggml-hip/CMakeLists.txt
approach: 'Implement split-KV with CU-count-aware split choice and AOT cache keying, add top-1-first block reorder in the
  QSA path, prototype a fused 256x8 router+planner in HIP, and gate every lever on test-backend-ops parity plus a targeted
  MI210 A/B.

  '
acceptance: 'Verified: Each sub-lever has test-backend-ops parity on gfx90a and a same-era targeted MI210 A/B verdict under
  the >=2% isolated / >=5% E2E keep rule (with A/A floor); kept levers are recorded for a manual @stablequan share-out by
  the operator.'
non_goals: []
tier: local
grounded:
  at: '2026-12-04'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/fattn.cu: 4382f3d330622d7ed4aa16508890bff2b1912b99
    epyc-llama:ggml/src/ggml-cuda/lightning-indexer.cu: 1bce72da65908d0aa2e4e963d273a948355fe138
    epyc-llama:ggml/src/ggml-cuda/topk-moe.cu: 68badfeee78af3265abfa61b2cdfd0d875fa828c
    epyc-llama:ggml/src/ggml-hip/CMakeLists.txt: 168673c1ca01df3d2667ae4a0ad9c9af994fb6e4
---
