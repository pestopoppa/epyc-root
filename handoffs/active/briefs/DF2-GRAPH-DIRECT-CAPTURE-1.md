---
schema: epyc.brief.v1
id: DF2-GRAPH-DIRECT-CAPTURE-1
box_text_sha: t:e3795fedce23b616
author: intake
written: '2026-12-15'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cuda/ggml-cuda.cu
approach: 'Add unit fixtures for the consecutive-replay state machine, integrate direct HIP graph recapture bypassing eager
  execution after three replays in ggml-cuda.cu, and run paired MI210 DFlash2 timing plus exact parity checks.

  '
acceptance: State-machine unit fixtures pass and paired MI210 DFlash2 ABBA receipt logs direct-capture speedup with GO (>=3%
  tok/s, 0 token divergence) or DROP.
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/ggml-cuda.cu: 321500217a3ca055c257fac3e87ff91a6182d198
---
