---
schema: epyc.brief.v1
id: MOE-CASE-ALPHA-1
box_text_sha: t:a40fcbd480dfc0ee
author: intake
written: '2026-12-14'
accepted: owner
where:
- epyc-llama:src/llama-graph.cpp::build_moe_ffn
- epyc-llama:src/models/qwen4exp-fused.cpp
approach: 'Benchmark activation-weighted expert ranking versus plain router-score sorting at fixed reduced expert counts on
  Zen 5 CPU decode, charging estimator memory reads directly against skipped weight bandwidth.

  '
acceptance: Paired Zen 5 KLD, Tool-JSON, and ABBA throughput receipt on Qwen4-35B-A3B and Q38FN files GO (>=+2 pp Tool-JSON
  or <=0.5x KLD at <=2% tg overhead) or DROP.
non_goals: []
tier: local
grounded:
  at: '2026-12-14'
  blobs:
    epyc-llama:src/llama-graph.cpp: a0e566526c891d90003d093e513bd54a8402050b
    epyc-llama:src/models/qwen4exp-fused.cpp: 70b54ace5253f21faeb9713c477db8cf15557fa2
---
