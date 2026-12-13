---
schema: epyc.brief.v1
id: MOE-TOKEN-ALPHA-MI210-FUSION-SCREEN-1
box_text_sha: t:cf586a0230852571
author: intake
written: '2026-12-13'
accepted: owner
where:
- epyc-llama:src/llama-graph.cpp::build_moe_ffn
- epyc-llama:src/models/qwen4exp-fused.cpp
approach: 'Check rocprofv3 kernel dispatch to confirm token-alpha multiply does not break HIP topk-moe fusion on gfx90a, then
  measure B=1/B=4 HBM2e bandwidth cost and KLD across k in {4,6,8,12,16}.

  '
acceptance: MI210 rocprofv3 confirms HIP topk-moe fusion intact at r==k_train and paired B=1/B=4 ABBA receipt records tg128
  and KLD across k in {4,6,8,12,16} on Qwen4-35B-A3B-Q4_K_M.
non_goals: []
tier: local
grounded:
  at: '2026-12-13'
  blobs:
    epyc-llama:src/llama-graph.cpp: a0e566526c891d90003d093e513bd54a8402050b
    epyc-llama:src/models/qwen4exp-fused.cpp: 70b54ace5253f21faeb9713c477db8cf15557fa2
---
