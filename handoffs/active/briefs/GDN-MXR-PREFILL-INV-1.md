---
schema: epyc.brief.v1
id: GDN-MXR-PREFILL-INV-1
box_text_sha: t:490c81d8f94ede1b
author: intake
written: '2026-12-15'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cuda/gated_delta_net.cu
approach: 'Measure current HIP GDN prefill triangular-inversion share with rocprofv3, implement MXR tiny-block repeated squaring
  plus block-recursive products and optional refinement in FP16/BF16+FP32 accum, and gate on numerical residuals plus fused
  layer wall time.

  '
acceptance: Paired MI210 rocprofv3 receipt passes GDN-INV-REGRESSION-CORPUS-1 residual/NaN checks and files GO (>=3% dispatch-weighted
  fused GDN layer speedup) or DROP.
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/gated_delta_net.cu: 70a6c056f799cec796115532ef6df83b1fba1bf8
---
