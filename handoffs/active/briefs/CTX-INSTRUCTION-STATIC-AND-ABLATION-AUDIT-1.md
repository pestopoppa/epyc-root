---
schema: epyc.brief.v1
id: CTX-INSTRUCTION-STATIC-AND-ABLATION-AUDIT-1
box_text_sha: t:b19acf1525fcc996
author: intake
written: '2026-12-07'
accepted: auto
where:
- epyc-root:handoffs/active/context-and-token-economy.md
- epyc-root:handoffs/active/engineering-hygiene-backlog.md
approach: 'Measure exact byte counts of every always-loaded and on-demand agent instruction file, tag each rule as code-restatement,
  lint-candidate, on-demand manual, or permanent guardrail, reconcile governance status with open AGENTFILE-INJECT-DEPLOY,
  and specify a 3-arm blinded replicate design with uncached-vs-cached token metering before any file edits.

  '
acceptance: Static byte-classification inventory JSON and pre-registered blind ablation protocol spec (with guardrail preservation
  criteria, opened-file trace check, and cache-aware token formula) are filed without altering ratified agent files.
non_goals: []
tier: local
grounded:
  at: '2026-12-07'
  blobs:
    epyc-root:handoffs/active/context-and-token-economy.md: 8b7fe3c08f0d9e8486d1f760cc7e4397875483cc
    epyc-root:handoffs/active/engineering-hygiene-backlog.md: e62fc634ce3af2137c4435162f61f6d7140856d0
---
