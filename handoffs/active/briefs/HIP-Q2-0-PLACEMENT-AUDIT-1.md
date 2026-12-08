---
schema: epyc.brief.v1
id: HIP-Q2-0-PLACEMENT-AUDIT-1
box_text_sha: t:e6aee3d80624a8ba
author: intake
written: '2026-12-08'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cuda/ggml-cuda.cu
- epyc-root:research/deep-dives/intake-20261208-dec8/w2b-lowbit-and-offload.md
approach: 'Load GSQ-IQ3_XXS once on MI210 with verbose layer-placement logging to check whether all 38 Q2_0 tensors (30 ffn_down_exps,
  6.59 GiB) execute on CPU; if CPU fallback is confirmed, record Dec 7 MI210 result confounded and scope HIP Q2_0 kernels.

  '
acceptance: Tensor-placement JSON receipt confirms CPU vs GPU placement of all 38 Q2_0 tensors.
non_goals:
- Do not modify production serving configs or run unapproved full-scale reproductions before local smoke/KLD gates pass.
tier: terra
grounded:
  at: '2026-12-08'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/ggml-cuda.cu: 0ea6585b99c618dd3476272ff931e56dbc4057e1
    epyc-root:research/deep-dives/intake-20261208-dec8/w2b-lowbit-and-offload.md: 0325a5ae41f5c5b2f4c6722a31b43caeeb050786
---
