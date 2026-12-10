---
schema: epyc.brief.v1
id: KPF-INDEXER-ROLLBACK-AND-BYTE-BUDGET-1
box_text_sha: t:f25098c34137fffa
author: intake
written: '2026-12-10'
accepted: owner
where:
- epyc-llama:tools/server/server-context.cpp
- epyc-llama:src/llama-memory-hybrid-idx.cpp
approach: 'Add targeted server/indexer rollback-refusal and failed-partial-load fallback tests on the experimental checkpoint
  branch (6d5698f0d) before post-v12 cherry-pick; verify byte-budget pin refusal and model-free prefix boundary contracts
  without re-doing completed thinning.

  '
acceptance: Deterministic server/indexer rollback + byte-budget + prefix-eligibility unit/integration tests PASS and audit
  receipt filed.
non_goals: []
tier: local
grounded:
  at: '2026-12-10'
  blobs:
    epyc-llama:tools/server/server-context.cpp: 4d5115d77349cb13aefff3f6d1de44b7e538d386
    epyc-llama:src/llama-memory-hybrid-idx.cpp: f51f26da70b6cf16f8c3b49c6cdbad4812a98878
---
