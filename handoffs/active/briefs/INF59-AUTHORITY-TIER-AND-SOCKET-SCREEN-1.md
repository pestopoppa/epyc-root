---
schema: epyc.brief.v1
id: INF59-AUTHORITY-TIER-AND-SOCKET-SCREEN-1
box_text_sha: t:212988a6754a7477
author: intake
written: '2026-12-10'
accepted: owner
where:
- epyc-inference-research:scripts/benchmark/
approach: 'Implement the standalone tier-then-score rule (not KVPress wrapper) with strict out-of-range rejection and span-boundary
  pooling guards; add SOCKET''s data-agnostic selector as one matched-byte column in the existing 27B offline frontier harness.

  '
acceptance: Fail-closed authority-tier unit tests PASS + offline 27B frontier JSON receipt including SOCKET arm filed.
non_goals: []
tier: local
grounded:
  at: '2026-12-10'
  blobs:
    epyc-inference-research:scripts/benchmark/: tree:16cf6d7b947a678d9a1454db1f683d836548b31a
---
