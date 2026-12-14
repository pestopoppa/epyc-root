---
schema: epyc.brief.v1
id: ROUTE-MOER-SHADOW-1
box_text_sha: t:f66e356e5a1fd8d9
author: intake
written: '2026-12-14'
accepted: owner
where:
- epyc-llama:src/llama-graph.cpp
- epyc-orchestrator:src/api/routes/chat_pipeline/routing_decision.py
approach: 'Add an opt-in device-side router-logit aggregation tap during Qwen4 prefill, benchmark exact transfer latency,
  and replay extracted signals offline alongside typed_decisions and SkillBank classifiers without modifying production routing.

  '
acceptance: Offline shadow replay receipt reports total extraction overhead, abstention/invalid denominator, and held-out
  accuracy delta vs incumbent routing baselines with GO/DROP verdict.
non_goals: []
tier: local
grounded:
  at: '2026-12-14'
  blobs:
    epyc-llama:src/llama-graph.cpp: a0e566526c891d90003d093e513bd54a8402050b
    epyc-orchestrator:src/api/routes/chat_pipeline/routing_decision.py: 80cb916195ea49d1f14cc576a73ff68797bb94ce
---
