---
schema: epyc.brief.v1
id: HIP-GATED-RMSNORM-SIGMOID-VIEW-1
box_text_sha: t:a14004932c6c2196
author: intake
written: '2026-12-16'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cuda/norm.cu
- epyc-llama:src/models/qwen4exp.cpp
approach: 'On an experimental v13.1 branch once the AK-TF2 witness parser clears, add SIGMOID gating to G5 fused RMSNorm and
  fuse CONT(view)->SIGMOID->MUL in-place reads for qwen4exp attention gates with PR #34808 overlap/alias checks under GGML_USE_HIP.

  '
acceptance: ctest -R test-backend-ops --output-on-failure
non_goals:
- Do not edit production v13.1 or dispatch before AK-TF2 witness parser clears.
tier: local
grounded:
  at: '2026-12-16'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/norm.cu: 394b4dee0e9e848b631a20747bb0bc35dc6d8cac
    epyc-llama:src/models/qwen4exp.cpp: 501fc2aa34c72f3f83449d5ecad5ec057164608a
quality_override: intake-stage4-new-box-brief
---
