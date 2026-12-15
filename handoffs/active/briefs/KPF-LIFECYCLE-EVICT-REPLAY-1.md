---
schema: epyc.brief.v1
id: KPF-LIFECYCLE-EVICT-REPLAY-1
box_text_sha: t:c1e7a715f29d5a4c
author: intake
written: '2026-12-15'
accepted: owner
where:
- epyc-llama:tools/server/server-context.cpp
- epyc-orchestrator:src/api/routes/chat_pipeline/routing_decision.py
approach: 'Simulate CoRE+APP rewrite-invalidated suffix eviction and Evolving-Infra sub-agent completion eviction over archived
  orchestrator traces, explicitly modeling llama-server whole-slot erase constraints and active-request safety.

  '
acceptance: Offline replay harness passes targeted pytest and files GO (>=15% re-prefill/TTFT reduction with zero active-slot
  cancellation) or DROP.
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-llama:tools/server/server-context.cpp: 7937f1c1985574e9e3869875e281ab02c13a3361
    epyc-orchestrator:src/api/routes/chat_pipeline/routing_decision.py: 80cb916195ea49d1f14cc576a73ff68797bb94ce
---
