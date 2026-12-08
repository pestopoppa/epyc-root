---
schema: epyc.brief.v1
id: SPEC-SPLICE-AND-BANDIT-OFFLINE-REPLAY-1
box_text_sha: t:e7fccbe228dc10a1
author: intake
written: '2026-12-08'
accepted: owner
where:
- epyc-root:research/deep-dives/intake-20261208-dec8/d11-splice-recycling-cdopd-colab.md
- epyc-root:research/deep-dives/intake-20261208-dec8/w3b-loop-and-banditspec-repos.md
approach: 'Simulate tuned n-gram/suffix drafters, Splice copy-span matching, and a cost-aware UCB arm selector (using committed
  tokens per wall-clock second per BanditSpec@4e6dd869) over retained frontdoor coding/research traces on Zen 5 before any
  llama-server switching plumbing.

  '
acceptance: Offline replay JSON receipt with regret/speedup table and GO/DROP verdict filed.
non_goals:
- Do not modify production serving configs or run unapproved full-scale reproductions before local smoke/KLD gates pass.
tier: terra
grounded:
  at: '2026-12-08'
  blobs:
    epyc-root:research/deep-dives/intake-20261208-dec8/d11-splice-recycling-cdopd-colab.md: 8db2970568961dca7db2f5bf35814f3be55e9f13
    epyc-root:research/deep-dives/intake-20261208-dec8/w3b-loop-and-banditspec-repos.md: 62a8386a5f1a9d8753d904f2326b53ec32baaf83
---
