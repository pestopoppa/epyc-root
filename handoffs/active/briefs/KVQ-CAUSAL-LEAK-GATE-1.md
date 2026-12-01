---
schema: epyc.brief.v1
id: KVQ-CAUSAL-LEAK-GATE-1
box_text_sha: t:ce2007f40ad03be9
author: intake
written: '2026-12-01'
accepted: auto
where:
- epyc-inference-research:scripts/benchmark
- epyc-llama:src/llama-kv-cache.cpp
approach: 'Implement the 3-test causality probe with a planted leaky-scale negative control so any future token-axis V quantization
  (MI210 MFMA i8 or Zen 5 AVX-512 VNNI) must prove <=1e-4 AR-vs-parallel gap.

  '
acceptance: Pytest/unit harness passes on synthetic leaky vs head-dim-blocked fixtures (catching planted 1-block future scale
  leak with 100% detection) and documents current C27-r3 -fa on (v_trans=false) structural immunity.
non_goals: []
tier: local
grounded:
  at: '2026-12-01'
  blobs:
    epyc-inference-research:scripts/benchmark: tree:1f6b44ae6716f43d4eb085ab274371c5ca2593f8
    epyc-llama:src/llama-kv-cache.cpp: c0715cb10a62d81ccd8b53353c071d84e27e3376
---
