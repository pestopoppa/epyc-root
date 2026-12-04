---
schema: epyc.brief.v1
id: DS41-VERIFY-2-CPU-MXFP4-NUMA-1
box_text_sha: t:cdaa467ff94facb1
author: intake
written: '2026-12-04'
accepted: owner
where:
- epyc-inference-research:tests/test_rt6_rt7_replay.py
approach: 'Base on v12-unified-20261204 (96dc34adc); MOE_WSUM_FOLD (93f975c87) and GGML_IQK_MXFP4_NY1_ROWS=1 / ny=2..4 R_ROWS<=2
  (de93b4c89) are already landed—do NOT re-implement them. Verify WSUM_FOLD default-on consistency, audit m=1..8 verify-occupancy
  weight-once streaming, add ne[1]<=4 batch-invariance tests, extend test_rt6_rt7_replay.py with a HiNa-MoE zero-copy local-first
  NPS4 interleave scoring arm, and add CSA2 partial-acceptance compression-boundary rollback unit tests.

  '
acceptance: Audit report + offline tests pass on v12-unified-20261204 (96dc34adc) verifying WSUM_FOLD default-on consistency,
  m=1..8 weight-once streaming, and ne[1]<=4 batch invariance; RT-6 replay outputs NPS4 local-first vs interleave remote-traffic
  metrics; CSA2 compression-boundary partial-acceptance rollback matches serial replay bit-for-bit.
non_goals: []
tier: local
grounded:
  at: '2026-12-04'
  blobs:
    epyc-inference-research:tests/test_rt6_rt7_replay.py: 5ce90d4799eedae8c21d7168a6f04c7e38cdb471
---
