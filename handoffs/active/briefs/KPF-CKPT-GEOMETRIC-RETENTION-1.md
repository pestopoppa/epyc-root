---
schema: epyc.brief.v1
id: KPF-CKPT-GEOMETRIC-RETENTION-1
box_text_sha: t:92f10efbc1e1327b
author: intake
written: '2026-12-14'
accepted: owner
where:
- epyc-llama:tools/server/server-context.cpp
approach: 'Simulate multi-turn agentic checkpoint replacement policies offline under constrained slot budgets, testing logarithmic
  boundary spacing plus joint recurrent-state and KV-tail eviction against current LRU behavior.

  '
acceptance: Offline trace simulator reports total re-prefill token savings across checkpoint counts and files GO (>=15% reduction
  vs LRU+first-user) or DROP.
non_goals: []
tier: local
grounded:
  at: '2026-12-14'
  blobs:
    epyc-llama:tools/server/server-context.cpp: 7937f1c1985574e9e3869875e281ab02c13a3361
---
