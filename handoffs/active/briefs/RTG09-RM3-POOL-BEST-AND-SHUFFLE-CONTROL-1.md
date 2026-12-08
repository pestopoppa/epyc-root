---
schema: epyc.brief.v1
id: RTG09-RM3-POOL-BEST-AND-SHUFFLE-CONTROL-1
box_text_sha: t:ebb33619cf185db6
author: intake
written: '2026-12-08'
accepted: owner
where:
- epyc-root:handoffs/active/routing-program.md
- epyc-root:research/deep-dives/intake-20261208-dec8/d12-governance-eval-rigor-harness.md
approach: 'Extend offline RM-3/RC-6a routing replay tests to compute both training-selected best-single-model and share-preserving
  shuffle baselines alongside router Pareto frontiers with zero live-stack edits.

  '
acceptance: Offline replay baselines implemented and targeted pytest PASS.
non_goals:
- Do not modify production serving configs or run unapproved full-scale reproductions before local smoke/KLD gates pass.
tier: terra
grounded:
  at: '2026-12-08'
  blobs:
    epyc-root:handoffs/active/routing-program.md: 636b2b8198ba5a7383afac871c02edc8613f27da
    epyc-root:research/deep-dives/intake-20261208-dec8/d12-governance-eval-rigor-harness.md: 275e9e5e234e9c96d9c8dda4abf01090f40a5de3
---
