---
schema: epyc.brief.v1
id: AKX-INTRAKERNEL-WAVE64-PROBE-1
box_text_sha: t:8edcf43abcfc508b
author: intake
written: '2026-12-07'
accepted: auto
where:
- epyc-root:docs/guides/kernel-performance-runbook.md
approach: 'Compute linearized wave index from (threadIdx.x + blockDim.x * (threadIdx.y + blockDim.y * threadIdx.z)) >> 6 so
  2D/3D llama.cpp threadblocks never overwrite sibling slots, keep only a per-wave cursor SGPR while writing s_memrealtime
  start/end records to a caller-allocated global buffer (zero LDS usage), verify compilation under hipcc --offload-arch=gfx90a,
  and link from Stage 3.

  '
acceptance: Header compiles cleanly with hipcc --offload-arch=gfx90a, unit test verifies 2D-block wave IDs have zero collisions
  and bounded buffer writes, and runbook Stage 3 cites the header path.
non_goals: []
tier: local
grounded:
  at: '2026-12-07'
  blobs:
    epyc-root:docs/guides/kernel-performance-runbook.md: 8daf75645cefecbd09e7f6fc76c4647ed2817d3a
---
