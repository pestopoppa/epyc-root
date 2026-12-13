---
schema: epyc.brief.v1
id: MEM-BM25F-FIELD-WEIGHT-SCREEN-1
box_text_sha: t:e69253a112473a9e
author: intake
written: '2026-12-13'
accepted: owner
where:
- epyc-root:scripts/vidya/adapters/repl_retrieval_eval.py
- epyc-orchestrator:src/repl_environment/query_memory.py
approach: 'Extend the existing retrieval evaluator with separate lexical boosts for titles, aliases, and answers relative
  to raw body text, scoring ranking lift offline before touching live memory pipelines.

  '
acceptance: Offline BM25F field-weighted arm runs on frozen held-out REPL raw-log retrieval suite with pytest passing and
  files GO (>=+2% MRR/Recall@5) or DROP verdict.
non_goals: []
tier: local
grounded:
  at: '2026-12-13'
  blobs:
    epyc-root:scripts/vidya/adapters/repl_retrieval_eval.py: 2bceafa64f8bdbcb9969b7e05853e5a17d08458f
    epyc-orchestrator:src/repl_environment/query_memory.py: 88c28914da9f6ecda83eb9344ed11b4bb485e312
---
