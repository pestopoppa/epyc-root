---
schema: epyc.brief.v1
id: CTX-CORVUS-FILE-REGISTRY-1
box_text_sha: t:3bef9f14dcd0667d
author: intake
written: '2026-12-15'
accepted: owner
where:
- epyc-orchestrator:src/prompt_builders/builder.py
approach: 'Add a feature-flagged synchronized active-file registry to prompt assembly that deduplicates stale file reads while
  explicitly tracking edits, deletions, external changes, and KV prefix-cache invalidation tradeoffs.

  '
acceptance: Unit tests covering edit/delete/external-change invariants pass pytest + ruff clean and paired frozen coding-task
  replay logs token reduction, prefix-cache hit impact, and pass-rate parity.
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-orchestrator:src/prompt_builders/builder.py: c0dde520f1114e6d12bb86e334a23ce66f816ebf
---
