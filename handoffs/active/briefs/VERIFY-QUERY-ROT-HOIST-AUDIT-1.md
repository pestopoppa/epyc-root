---
schema: epyc.brief.v1
id: VERIFY-QUERY-ROT-HOIST-AUDIT-1
box_text_sha: t:08fb528438d33e6c
author: intake
written: '2026-12-13'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cuda/fattn-tile.cuh
approach: 'Inspect split-KV attention kernels statically to determine whether rotary or Hadamard transforms run inside each
  partition loop; only draft a kernel rewrite if redundant per-split work exists.

  '
acceptance: Pinned v13.1 code audit of fattn split-KV verify paths confirms redundant per-partition query rotation (with hoist
  spec) or closes DROP if already hoisted/not applicable.
non_goals: []
tier: local
grounded:
  at: '2026-12-13'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/fattn-tile.cuh: f12b9a4f8b253b10d9a5f3721da43a5631443c6f
---
