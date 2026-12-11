---
schema: epyc.brief.v1
id: CPU-QSA-ELIDE-ASYM-1
box_text_sha: t:0ef95b983edf31ef
author: intake
written: '2026-12-11'
accepted: auto
where:
- epyc-llama:ggml/src/ggml-cpu/ggml-cpu.c
- epyc-llama:ggml/src/ggml-cpu/ops.cpp
approach: 'Align the elision precondition check with sparse flash-attention type acceptance for mixed-quant K/V caches. Verify
  bit-exact parity against materialized-mask reference outputs across causal edge cases on an isolated branch.

  '
acceptance: Experimental CPU branch compiles cleanly and unit test confirms bit-exact output parity for q8_0/q4_0 QSA mask
  elision with zero mask materialization overhead.
non_goals:
- Do not modify frozen production v12 binaries or touch HIP/GPU QSA kernels.
tier: local
grounded:
  at: '2026-12-11'
  blobs:
    epyc-llama:ggml/src/ggml-cpu/ggml-cpu.c: b181e1fd08694231094086e963a1411034fe1940
    epyc-llama:ggml/src/ggml-cpu/ops.cpp: de05595c80e36844744540b760ad1c128ea0dc28
---
