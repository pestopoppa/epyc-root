---
schema: epyc.brief.v1
id: DS41-VERIFY-3-HYBRID-STATIC-PARITY-1
box_text_sha: t:87b465a5bfa9ac74
author: intake
written: '2026-12-04'
accepted: owner
where:
- epyc-inference-research:tests/test_moe_cache_keep_eldr.py
approach: 'In moe_cache_keep_eldr.py add a concurrent DDR5 contention penalty, byte-weighted hit scoring, and iterative swap-with-rollback
  optimization over equal VRAM budgets. Pair with unit fixtures verifying pinned-route arithmetic equality, free-route KLD
  bounds, packed weight streaming, and table-indexed HBM slot reuse.

  '
acceptance: Updated `moe_cache_keep_eldr.py` + unit tests emit equal-HBM static-vs-whole-layer critical-path rankings on held-out
  DS41 traces (accounting for concurrent DDR5 contention and residual VRAM), and the `CAFE-7` split-parity + direct-MXFP4
  + fixed-slot-pool spec/test harness passes offline.
non_goals: []
tier: local
grounded:
  at: '2026-12-04'
  blobs:
    epyc-inference-research:tests/test_moe_cache_keep_eldr.py: 1f22c1e54a67dabc96594ee464d68550ef197716
---
