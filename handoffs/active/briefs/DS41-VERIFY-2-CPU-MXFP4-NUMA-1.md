---
schema: epyc.brief.v1
id: DS41-VERIFY-2-CPU-MXFP4-NUMA-1
box_text_sha: t:cdaa467ff94facb1
author: intake
written: '2026-12-04'
accepted: owner
where:
- epyc-inference-research:tests/test_rt6_rt7_replay.py
approach: 'Inspect GGML_IQK_MXFP4 ne[1]<=4 weight-once streaming and WSUM_FOLD defaults, add batch-invariance tests across
  m=1..8, extend test_rt6_rt7_replay.py with HiNa-MoE zero-copy local-first NPS4 interleave scoring, and add CSA2 partial-acceptance
  compression-boundary rollback unit tests.

  '
acceptance: Audit report + offline tests pass verifying exact MXFP4 weight-once/WSUM_FOLD behavior and ne[1]<=4 batch invariance,
  RT-6 replay outputs NPS4 local-first vs interleave remote-traffic metrics, and CSA2 compression-boundary partial-acceptance
  rollback matches serial replay bit-for-bit.
non_goals: []
tier: local
grounded:
  at: '2026-12-04'
  blobs:
    epyc-inference-research:tests/test_rt6_rt7_replay.py: 6abca23c6997642fba5c1bc82eef7a378fba8937
---
