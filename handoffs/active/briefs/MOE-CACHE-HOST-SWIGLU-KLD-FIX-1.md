---
schema: epyc.brief.v1
id: MOE-CACHE-HOST-SWIGLU-KLD-FIX-1
box_text_sha: t:229514db4bbac5d1
author: intake
written: '2026-12-17'
accepted: owner
where:
- epyc-root:handoffs/active/deepseek-v41-flash-evaluation.md
approach: 'On the next moe-cache rebase, bring in llama.cpp PR #34973 (ggml_build_forward_order and gate/up view ordering)
  and verify HIP gate/up/SwiGLU fusion fires on host-lookup MoE runs closing mean KLD 0.014746 -> 0.000000.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_moe_cache_swiglu_kld.py
new_tests:
- tests/test_moe_cache_swiglu_kld.py
non_goals:
- Do not alter standalone GPU-resident MoE paths.
tier: local
grounded:
  at: '2026-12-17'
  blobs:
    epyc-root:handoffs/active/deepseek-v41-flash-evaluation.md: d173a0d41cbaddb83cd8717065c278697a644afd
quality_override: intake-stage4-new-box-brief
---
