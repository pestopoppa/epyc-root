---
schema: epyc.brief.v1
id: EVL14-JUDGE-ORDER-SWAP-AUDIT-1
box_text_sha: t:63d0a09d78c83afb
author: intake
written: '2026-12-08'
accepted: owner
where:
- epyc-root:handoffs/active/eval-tower-program.md
- epyc-root:research/deep-dives/intake-20261208-dec8/d05-mflashkv-tstt-qwenaudiojev.md
approach: 'Add a deterministic option-order swap wrapper with explicit tie retention and flip-rate metrics to pairwise judge
  evaluation scripts under EVL-14, covered by synthetic order-bias unit tests.

  '
acceptance: Order-swap + tie-retention judge helper and unit test PASS.
non_goals:
- Do not modify production serving configs or run unapproved full-scale reproductions before local smoke/KLD gates pass.
tier: terra
grounded:
  at: '2026-12-08'
  blobs:
    epyc-root:handoffs/active/eval-tower-program.md: 801563d1e72d130040ac347483dd9c96489532a2
    epyc-root:research/deep-dives/intake-20261208-dec8/d05-mflashkv-tstt-qwenaudiojev.md: 5ead507c3971014d1683510bca25f8dba04d0dc3
---
