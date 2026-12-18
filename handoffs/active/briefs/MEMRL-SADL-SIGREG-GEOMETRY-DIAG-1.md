---
schema: epyc.brief.v1
id: MEMRL-SADL-SIGREG-GEOMETRY-DIAG-1
box_text_sha: t:a0bc823ce2f11f99
author: intake
written: '2026-12-18'
accepted: owner
where:
- epyc-root:handoffs/active/memory-program.md
approach: Run SADL variance-energy share, mean cosine, rank/collapse and SIGReg FP64-referenced geometry diagnostics on cached
  EmbeddingGemma-2 (:8090), MemRL/SkillBank and routing/selector heads; <=1 CPU-h, 0 G4-h.
acceptance: Freeze 2,048–16,384 rows with sealed labels; synthetic Gaussian/constant/rank-half/rank-3/4 controls and paired
  A/B mean-centering/whitening. Report downstream retrieval/routing regret and invalid/abstention denominators; stop if no
  downstream regret. Only a verified defect and explicit operator sign-off unlock optional P1–P3 at <=4/<=2/<=2 G4-h, 0 reserved
  now.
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
