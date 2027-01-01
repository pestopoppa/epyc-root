---
schema: epyc.brief.v1
id: KV-SPACED-CHECKPOINTS-HYBRID-PRUNE-1
box_text_sha: t:e0e16bb13b5b5ea8
author: intake
written: '2027-01-01'
accepted: owner
where:
- epyc-root:handoffs/active/kv-cache-program.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w0_llamacpp_spec_kv_prs.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w1_llamacpp_checkpoints.md
approach: '1) Cherry-pick the live upstream checkpoint-thinning policy onto our experimental server branch so retention spacing
  is measured forward from the most recently kept checkpoint while exempting oldest, current-task, and latest anchors.

  2) Port the deterministic three-phase branching reproducer (primary thread, deep side branch, return to primary thread)
  targeting our hybrid state-space Qwen checkpoint alongside host-RAM cache mirroring.

  3) Measure prompt token re-evaluation drops and assert zero recurrent-state corruption across repeated branch switches.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_kv_spaced_checkpoints_hybrid_prune.py
new_tests:
- tests/test_kv_spaced_checkpoints_hybrid_prune.py
non_goals:
- Experimental server branch only; post-soak MI210/Cool-48T validation; never disturb live ports.
tier: sol
grounded:
  at: '2027-01-01'
  blobs:
    epyc-root:handoffs/active/kv-cache-program.md: a3eeeffeddf11689a0827d89f6ce64a5e15725e4
    epyc-root:research/deep-dives/intake-20270101-jan01/w0_llamacpp_spec_kv_prs.md: aec189f1562cb669a7829459752f0f38652dc836
    epyc-root:research/deep-dives/intake-20270101-jan01/w1_llamacpp_checkpoints.md: 589f90bb4a1dc170dac9e43af5e03f72ae0fb773
---
