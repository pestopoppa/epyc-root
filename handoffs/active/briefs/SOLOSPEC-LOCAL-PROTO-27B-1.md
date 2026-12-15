---
schema: epyc.brief.v1
id: SOLOSPEC-LOCAL-PROTO-27B-1
box_text_sha: t:91e32ef600afe5c6
author: intake
written: '2026-12-15'
accepted: owner
where:
- epyc-llama:src/llama-context.cpp
- epyc-llama:src/models/qwen35.cpp
approach: 'Exploit our d03 finding that SoloSpec keeps all 48 GDN layers strictly causal on read-only scratch state by caching
  separate draft (LoRA-enabled, non-causal FA) and verify (LoRA-disabled, causal/tree) graphs in gf_res_cache and benchmarking
  the public 27B checkpoint locally.

  '
acceptance: Two-graph SoloSpec prototype on nvidia/Qwen3.8-27B-SoloSpec passes lossless verify parity and files paired CPU
  + MI210 speed/AL receipt vs DFlash2 with GO (>=1.15x) or DROP.
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-llama:src/llama-context.cpp: b357f18450f18019b0b4da14a04b2481477f17c1
    epyc-llama:src/models/qwen35.cpp: 6153747fe160ff9929cb68f774a2437e134dd649
---
