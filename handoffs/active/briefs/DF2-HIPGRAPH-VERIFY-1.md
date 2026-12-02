---
schema: epyc.brief.v1
id: DF2-HIPGRAPH-VERIFY-1
box_text_sha: t:3c5837a3c178ab52
author: intake
written: '2026-12-02'
accepted: auto
where:
- epyc-llama:common/speculative.cpp
- epyc-llama:ggml/src/ggml-cuda/ggml-cuda.cu
approach: 'Profile the exact host-side gap between target verify, accept, and sampler on MI210 first; only if >=3% of step
  time, port DeepInfer 7008148''s TargetSamplingCudaGraphRunner (shared graph pool + pinned bitmask) and copy_streams <=64
  KiB H2D coalescing to HIP (Ascend 1 GiB hugepages and UDMA EPLB excluded; EPYC CPU retains GGML_NOHUGEPAGE=1 from P5a).

  '
acceptance: MI210 HIP-event / rocprof step-breakdown JSON reports exact verify+sample host gap % on Qwen3.8-27B DFlash2 and
  Inkling-2-Mini DSpark; either closes cleanly on futility (<3% gap) or lands HIP-graph verify+sample + coalesced pinned H2D
  passing 100% greedy token parity with measured step-ms delta.
non_goals: []
tier: local
grounded:
  at: '2026-12-02'
  blobs:
    epyc-llama:common/speculative.cpp: 2b365cf37a40c789c52fc38a2ec2420ce5b4a858
    epyc-llama:ggml/src/ggml-cuda/ggml-cuda.cu: fe4652125893551b139328a54d4b243ccaba3bf2
---
