---
schema: epyc.brief.v1
id: INF50-HIDRAFT-AND-WIN256-PROBE-1
box_text_sha: t:f88ce5cfee79a814
author: intake
written: '2026-12-10'
accepted: owner
where:
- epyc-inference-research:scripts/benchmark/
approach: 'Evaluate training-free 256-token GGUF metadata override and offline HiDraft target-attention page selection against
  our 2048-window baseline on frozen 32K-128K traces without modifying frozen fdfabc802 or incurring Colab training spend.

  '
acceptance: Offline JSON receipt reports acceptance length and draft overhead across all three arms with GO/DROP verdict and
  FREELONG boundary annotation.
non_goals: []
tier: local
grounded:
  at: '2026-12-10'
  blobs:
    epyc-inference-research:scripts/benchmark/: tree:16cf6d7b947a678d9a1454db1f683d836548b31a
---
