---
schema: epyc.brief.v1
id: HARNESS-ADAPTER-MERGE-EVAL-1
box_text_sha: t:0c094153954ffe5e
author: intake
written: '2026-12-01'
accepted: auto
where:
- epyc-llama:src/models/qwen35.cpp
- epyc-llama:src/llama-adapter.cpp
- epyc-orchestrator:src
approach: 'Merge offline in BF16 on CPU, requantize to Q8_0, and execute a bounded paired A/B screen on qualified held-out
  tasks plus DFlash2 acceptance telemetry.

  '
acceptance: Paired A/B JSON records pass@1, tool calls, tokens, thinking-leakage rate, and DFlash2 mean accepted tokens vs
  base Qwen3.8-27B-Q8_0 on frozen held-out OpenCode tasks (complete denominator) with stop-on-futility if pass@1 gain <+5
  pp or DFlash2 acceptance drops >15%.
non_goals: []
tier: local
grounded:
  at: '2026-12-01'
  blobs:
    epyc-llama:src/models/qwen35.cpp: af13da0d82f8179c0005dff2c037a6106741edf4
    epyc-llama:src/llama-adapter.cpp: 3e0fe66afff743b779b0abaf620693f27a63a6c4
    epyc-orchestrator:src: tree:92dbf979d76aa9c0e1ed49545d31448faf3c59d0
---
