---
schema: epyc.brief.v1
id: Q4K-HESSIAN-SCALE-REFIT-PROBE-1
box_text_sha: t:3607aafdf40da285
author: intake
written: '2026-12-06'
accepted: auto
where:
- epyc-llama:ggml/src/ggml-quants.c
approach: 'CHALICE and SoScale report gains from Hessian-aware scale and code search on FP4 formats; H-Scale reaches about
  80% of a scale-only oracle with a diagonal weighting that is the same statistic as the imatrix; NVIDIA ships a block-Hessian
  encoder for the 1-2 bit GGML types and says it helps most there. Stock Q4_K already runs a weighted scale search per sub-block,
  and the lane''s NARIQ-IMX-1 moved Q4_K KLD by less than 2 standard errors, so headroom at 4 bits is doubtful. One tensor,
  CPU only, same bytes and kernels, judged on held-out activations.

  '
acceptance: 'a JSON receipt holds held-out layer-output error for stock Q4_K, the imatrix-weighted exact refit and the block-Hessian
  refit on one 4096-wide tensor, proof that each output is a legal Q4_K block stream (round trip through ggml dequantize),
  the single-tensor-swap KLD for each arm, and a verdict: a requantization pass after recipe search is worth building (block-Hessian
  arm gains >= 3% on held-out data), or the idea is closed for Q4_K. Stop rule: model one served Q4_K model (27B class) ·
  build Super-Champion 97163a1a5 quantizer · metric held-out layer-output error reduction % and single-tensor KLD (lower)
  · question: does a block-Hessian refit beat imatrix Q4_K at the same bytes · effect vs error: exact error is deterministic;
  require >= 3% held-out reduction and KLD not worse · checkpoints: imatrix-weighted refit, then block-Hessian refit · stop
  on answer: block-Hessian arm >= 3% on held-out decides to scope a pass · futility: both arms < 3% or a gain that vanishes
  on held-out data closes the idea for Q4_K'
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-llama:ggml/src/ggml-quants.c: 8dafe93ccd17b1604f2866a2cdd13bd064b9eae9
---
