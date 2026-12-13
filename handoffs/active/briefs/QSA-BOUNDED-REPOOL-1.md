---
schema: epyc.brief.v1
id: QSA-BOUNDED-REPOOL-1
box_text_sha: t:35db4576ea6df397
author: intake
written: '2026-12-13'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cuda/fattn-tile.cuh
- epyc-llama:src/llama-graph.cpp
approach: 'Clamp indexer block rebuild ranges when cells shrink or shift so scratch allocation tracks active spans rather
  than full context length, then run synthetic sequence-mutation stress checks.

  '
acceptance: v13.1 bounded QSA re-pool preserves idxk cache and stream isolation, passes all boundary/edit-equivalence tests
  on CPU and MI210, and records non-QSA row-list reservation byte audit.
non_goals: []
tier: local
grounded:
  at: '2026-12-13'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/fattn-tile.cuh: f12b9a4f8b253b10d9a5f3721da43a5631443c6f
    epyc-llama:src/llama-graph.cpp: a0e566526c891d90003d093e513bd54a8402050b
---
