---
schema: epyc.brief.v1
id: INF50-DMTP-27B-AND-Q38FN-REPLAY-1
box_text_sha: t:2a271aa48a4e1478
author: intake
written: '2026-12-10'
accepted: owner
where:
- epyc-inference-research:scripts/benchmark/
approach: 'Run an offline CPU/torch acceptance replay on released Piggy12 Qwen3.8-27B-DMTP and Q38FN-dmtp weights against
  stock DFlash2 and native MTP before writing any llama.cpp converter/graph code; record DMTP dual-anchor layout dependency
  for COLAB-DF2-BLOCK16-SWEEP-1.

  '
acceptance: Offline DMTP premise replay JSON receipt with per-prefix acceptance lengths, window/license check, and GO/DROP
  gate filed.
non_goals: []
tier: local
grounded:
  at: '2026-12-10'
  blobs:
    epyc-inference-research:scripts/benchmark/: tree:16cf6d7b947a678d9a1454db1f683d836548b31a
---
