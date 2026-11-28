---
schema: epyc.brief.v1
id: SHORT-REDUCE-DISPATCH
box_text_sha: t:a0c58eebccd7d22e
author: intake
written: '2026-11-28'
accepted: auto
where:
- epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3037.md
- epyc-llama:ggml/src/ggml-cuda/sumrows.cu@b1e1864cb
approach: 'Root 1f30474ac. llama.cpp b1e1864cb ggml/src/ggml-cuda/sumrows.cu::ggml_cuda_op_sum_rows, softmax.cu; AK-SHORT-ROW-CENSUS.
  Count SOFT_MAX and SUM_ROWS ncols≤8 in retained served GPU traces, with shape, dispatch entry, summed kernel time and a
  full-request upper bound.

  The earlier census was about weight matmuls. SUM_ROWS has a separate backend entry path. Local incidence of tiny reduction
  rows is unknown.

  Freeze eligible workloads and hold out later traces. Retain zeros, missing shapes, partial joins, row strides, masks and
  tail widths. Compare current block/row to one thread/row only for a material bin; test 1–8 and adjacent widths, FP32 reference,
  noncontiguous/masked cases. AMD wave64 and CPU SIMD across rows have distinct thresholds. Stop on negligible recoverable
  wall time.

  '
acceptance: SHORT-REDUCE-DISPATCH.json contains the pinned incumbent, inputs, per-item outcomes, missing cases and disposition
  under the acceptance conditions above.
non_goals: []
tier: local
grounded:
  at: '2026-11-28'
  blobs:
    epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3037.md: 4e092a4f8a81493ef2c8c9909eb785969b866907
    epyc-llama:ggml/src/ggml-cuda/sumrows.cu@b1e1864cb: 0003658ca95b0ddbd79c5d38914b3609c3f3bca2
---
