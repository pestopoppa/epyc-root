---
schema: epyc.brief.v1
id: MEMRL-EMBED-UPGRADE-CONTINUITY-SCREEN-1
box_text_sha: t:77772caa3575ee6e
author: intake
written: '2026-12-18'
accepted: owner
where:
- epyc-root:handoffs/active/memory-program.md
approach: Screen closed-form embedding alignment (10..1,000 calibration pairs), rank-limited Procrustes and ridge against
  old/full-reembed/unaligned/mean-shift/shuffled on copied MemRL/REPL-EMB-2.x stores; <=2 CPU-h, 0 G4-h.
acceptance: Freeze manifest, record per-query raw outputs and failures on 1,000 held-out queries. Paired 95% LB nDCG >= -0.01
  vs full re-embed, adapter p95 <=1 ms on 4 cores, update cost >=2× cheaper; otherwise DROP.
new_tests: []
non_goals:
- No production deployment, live-store mutation or added Colab allocation.
tier: local
grounded:
  at: '2026-12-18'
  blobs:
    epyc-root:handoffs/active/memory-program.md: 55d27e1839aa3baab3eb7109d0d261da2802d510
quality_override: intake-stage4-new-box-brief
---
