---
schema: epyc.brief.v1
id: QUANT-LOOPCHK-QWER-ACC-1
box_text_sha: t:e2d3f3a7173b8aee
author: intake
written: '2026-12-02'
accepted: owner
where:
- epyc-inference-research:scripts/benchmark/quant_loopchk.py
- epyc-llama:src/llama-quant.cpp
approach: 'Add an explicit accuracy-drop FLAG rule alongside cut_off/looped checks in quant_loopchk.py so 3-bit arms cannot
  slip past length-only counters; run read-only gguf-dump on our existing Qwen3.6-35B-A3B GGUFs to confirm stock shexp/nextn
  types before P9; audit GPTQ/ROCm INT3 W3G128 GEMV availability for MI210 and Zen 5 ahead of any LAQuant code release.

  '
acceptance: 'Verified unit tests: pytest passes for new quant_loopchk.py 3-bit accuracy-collapse flagging (synthetic flat-length/wrong-answer
  fixture detected 100%), gguf-dump table documents exact stock Q4_K_M/IQ4_XS tensor types for ffn_gate_inp/shexp/nextn, and
  the INT3 W3G128 gfx90a/Zen5 feasibility memo is archived.'
non_goals: []
tier: local
grounded:
  at: '2026-12-02'
  blobs:
    epyc-inference-research:scripts/benchmark/quant_loopchk.py: e4cccf0040bc3566b248a3ab256467c00a51e608
    epyc-llama:src/llama-quant.cpp: 720c90769fd74723f88f41749d0ce12ae155a98a
---
