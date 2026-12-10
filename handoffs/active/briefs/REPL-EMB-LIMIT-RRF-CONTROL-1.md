---
schema: epyc.brief.v1
id: REPL-EMB-LIMIT-RRF-CONTROL-1
box_text_sha: t:842bcbe22ebde4b3
author: intake
written: '2026-12-10'
accepted: owner
where:
- epyc-orchestrator:tests/unit/
approach: 'Add the 46-document combinatorial LIMIT-small + synonym control fixture to REPL-EMB eval comparing 256d vs 768d
  embeddings and checking RRF_K=60 against pure BM25 on exact lexical matches.

  '
acceptance: REPL-EMB LIMIT control eval JSON receipt + targeted pytest + ruff PASS.
non_goals: []
tier: local
grounded:
  at: '2026-12-10'
  blobs:
    epyc-orchestrator:tests/unit/: tree:286212a17d78a6fe7ba02a236c9953579f5de70d
---
