---
schema: epyc.brief.v1
id: ROUTE-ACT-PROBE-DEADEND-SCREEN-1
box_text_sha: t:c9180a876ff65f0f
author: intake
written: '2026-12-22'
accepted: owner
where:
- epyc-orchestrator:src/prompt_builders/builder.py
- epyc-llama:src/llama-ext.h
- epyc-llama:common/speculative.cpp
- epyc-llama:tools/server/server-context.cpp
- epyc-llama:src/models/deepseek41.cpp
- epyc-root:research/deep-dives/intake-20261222-dec22/path3_activation_escalation_probe.md
approach: 'Leverage TD-35 unfreezing hidden-state routing and the existing DFlash2 llama_get_embeddings_layer_inp host residual
  tap on :8070/:8083 (8 KB last-prompt-token row readable in ~1 us at server-context.cpp:7505-7521 with zero HIP-graph or
  DFlash2 overhead under a launch-only LLAMA_SERVER_PROBE_LAYERS flag; :8074 via deepseek41.cpp:1756). Run an offline linear/ridge
  probe benchmark (0 G4-h) testing three falsifiable gates with shuffled controls: (a) pre-gen escalation stacking >=+0.02
  AUROC over :8198 KnowLine-4B and >=+0.03 over :8090 EG2 text; (b) mid-turn per-tool-output dead-end detection beating generation_monitor
  entropy by >=+0.05 AUROC with >=30% caught by turn 2, <=5% false aborts, and >=2 turns saved; and (c) TransLatent Procrustes-rotated
  cross-model probe beating EG2 text by >=+0.02.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_act_probe_deadend_screen.py
new_tests:
- tests/test_act_probe_deadend_screen.py
non_goals:
- Do not toggle probe layers per request or attach cb_eval hooks that break HIP graphs.
- Do not restart live :8070/:8083/:8074 servers during this offline screen.
tier: terra
grounded:
  at: '2026-12-22'
  blobs:
    epyc-orchestrator:src/prompt_builders/builder.py: c0dde520f1114e6d12bb86e334a23ce66f816ebf
    epyc-llama:src/llama-ext.h: 8995f94789d0b625f71fd22cd24147071d29f7ea
    epyc-llama:common/speculative.cpp: dd6fadab0c4f62d7b2fa8c52864cd47cbd825fc7
    epyc-llama:tools/server/server-context.cpp: 7937f1c1985574e9e3869875e281ab02c13a3361
    epyc-llama:src/models/deepseek41.cpp: 07b1f1d61f59ba1288b5c0ed990c2690520bbba1
    epyc-root:research/deep-dives/intake-20261222-dec22/path3_activation_escalation_probe.md: 9aa2e2c69b39bb54ad5964c209444ccb669d6c3a
---
