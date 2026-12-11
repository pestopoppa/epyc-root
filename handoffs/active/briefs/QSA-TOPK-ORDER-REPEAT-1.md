---
schema: epyc.brief.v1
id: QSA-TOPK-ORDER-REPEAT-1
box_text_sha: t:b6a67f85c175be0f
author: intake
written: '2026-12-11'
accepted: auto
where:
- epyc-llama:ggml/src/ggml-cuda/top-k.cu
- epyc-llama:ggml/src/ggml-cuda/qsa-sparse-w32x.cuh
approach: 'Verify fused QSA log engagement on long prompts where the 2026-12-07 audit stayed below threshold. If repeated
  runs diverge, sort selected indices before accumulation and gate decode overhead via ABBA. Reuse the captured indices to
  bound adjacent-token column sharing.

  '
acceptance: JSON receipt under epyc-inference-research/data/ reports 5/5 greedy match or sorted-row ABBA verdict (<=1% decode
  cost, 0 KLD drift) plus 32k/130k median adjacent-token top_k union ratio (/2051) with GO/DROP for two-token W32X.
non_goals:
- 'Do not cherry-pick upstream llama.cpp #33007 wholesale or mutate frozen v12 champion binaries.'
tier: local
grounded:
  at: '2026-12-11'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/top-k.cu: 10138804ace706194e303b84a10a1ba2a51e316c
    epyc-llama:ggml/src/ggml-cuda/qsa-sparse-w32x.cuh: a33dadb90f61ffa1ff70d2ce28d1aa8cec72a219
---
