---
schema: epyc.brief.v1
id: MOE-TOKEN-ALPHA-CPU-SCREEN-1
box_text_sha: t:d836768337c4dd7e
author: intake
written: '2026-12-13'
accepted: owner
where:
- epyc-llama:src/llama-graph.cpp::build_moe_ffn
- epyc-llama:src/models/qwen4exp-fused.cpp
- epyc-llama:src/models/qwen35moe.cpp
- epyc-llama:src/models/qwen3next.cpp
approach: 'Add opt-in LLAMA_MOE_TOKEN_ALPHA_KTRAIN scaling routed sum only after top-r norm (excluding non-renormalizing/Gemma4/DeepSeek-sigmoid
  routers), mirror in qwen4exp-fused.cpp, wire existing n_expert_used_il(il) on Qwen MoE builders, and run paired Zen 5 KLD/Tool-JSON/tg
  screen.

  '
acceptance: Env-gated LLAMA_MOE_TOKEN_ALPHA_KTRAIN patch passes alpha=1 bit-exact unit parity on v13.1 and Zen 5 CPU 6-control
  receipt files GO (>=1.10x tg, KLD<=0.005, Tool-JSON drop<=2 pp) or DROP on Qwen4-35B-A3B and Q38FN.
non_goals: []
tier: local
grounded:
  at: '2026-12-13'
  blobs:
    epyc-llama:src/llama-graph.cpp: a0e566526c891d90003d093e513bd54a8402050b
    epyc-llama:src/models/qwen4exp-fused.cpp: 70b54ace5253f21faeb9713c477db8cf15557fa2
    epyc-llama:src/models/qwen35moe.cpp: a76b636aa8c8587234ead7d74cec1b42ba2ac251
    epyc-llama:src/models/qwen3next.cpp: fe98785ede843030d3855fe294af26365d5d7218
---
