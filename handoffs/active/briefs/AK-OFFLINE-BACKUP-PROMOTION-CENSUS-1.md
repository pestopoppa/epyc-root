---
schema: epyc.brief.v1
id: AK-OFFLINE-BACKUP-PROMOTION-CENSUS-1
box_text_sha: t:858d7aeaa82a945b
author: intake
written: '2026-12-07'
accepted: auto
where:
- epyc-root:handoffs/active/autokernel-loop.md
approach: 'Scan historical AutoKernel chain logs on disk using a frozen manifest and chronological holdout split; classify
  every rejected candidate by compile/numeric/perf failure mode, measure how often early low-width screening falsely discards
  an eventual winner, bound composite-edit rescue potential without fabricating counterfactual runs, and apply a predeclared
  >= 10% slot-saving threshold.

  '
acceptance: Offline census JSON over frozen retained chain logs reports failure breakdown, false-prune rate, counterfactual
  backup rescue upper bound (keeping unseen candidates explicitly missing), and GO/DROP verdict on search-loop changes.
non_goals: []
tier: local
grounded:
  at: '2026-12-07'
  blobs:
    epyc-root:handoffs/active/autokernel-loop.md: 5863771b15af12d78758a4a8244e4995b26a05f4
---
