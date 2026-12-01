---
schema: epyc.brief.v1
id: KPF-TOKENCAKE-OFFLOAD-1
box_text_sha: t:0d7395ded201b682
author: intake
written: '2026-12-01'
accepted: auto
where:
- epyc-llama:tools/server/server-context.cpp
- 3769-3803
approach: 'Replay TokenCake event-driven DDR5 offload policy (zero RoPE shift, 100% GDN-safe with KPF-RS-1) and enforce EXACT_AGENTS
  routing + Prop 3 free logit-margin monitoring on format-fixing roles.

  '
acceptance: Offline trace replay JSON over frozen multi-turn tool-stall logs reports D2H/H2D PCIe bytes, preemptions, and
  tail latency vs incumbent cache_idle_slots (including variance-margin check against s=0.25 cliff), and A3B-PRESERVATION
  fixture replay clears 4/4 format-fixer exact-path routing.
non_goals: []
tier: local
grounded:
  at: '2026-12-01'
  blobs:
    epyc-llama:tools/server/server-context.cpp: 07544da91b739bcf8d83f95155841ce39e397ec4
    epyc-root:3769-3803: null
---
