---
schema: epyc.brief.v1
id: MEMRL-RAW-LOG-HYBRID-FTS5-AND-MEME-EVAL-1
box_text_sha: t:ac44f7b6cac46523
author: intake
written: '2026-12-04'
accepted: owner
where:
- epyc-orchestrator:orchestration/repl_memory/strategy_store.py
- epyc-orchestrator:orchestration/repl_memory/faiss_store.py
- epyc-orchestrator:tests/
approach: 'Fuse FTS5 and FAISS candidates with reciprocal-rank fusion plus a local reranker, add tombstone/dependency tables,
  and port agent-memory-benchmarks + MEME to a local runner with frozen question sets.

  '
acceptance: 'Verified: Local runner reports BM25/dense/hybrid/hybrid+reranker accuracy and per-query latency on agent-memory-benchmarks
  plus MEME Deletion/Cascade/Absence with tombstone/dependency rows, with failures classified by reason.'
non_goals: []
tier: local
grounded:
  at: '2026-12-04'
  blobs:
    epyc-orchestrator:orchestration/repl_memory/strategy_store.py: 6e1891212780564b42279ec2c901acc1e8d0c464
    epyc-orchestrator:orchestration/repl_memory/faiss_store.py: 681116dd5669e51ce263daa634c72e7802bc0936
    epyc-orchestrator:tests/: tree:7c042ab999bd5e885f2abedeb93127967782b5e4
---
