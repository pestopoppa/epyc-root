---
schema: epyc.brief.v1
id: DSPARK-ANCHOR-STRIDED-VIEW-1
box_text_sha: t:f38020c31a69302f
author: intake
written: '2026-12-12'
accepted: auto
where:
- epyc-llama:src/models/inkling2-loop.cpp
approach: 'Step 1: Inspect the draft-input materialization routine in inkling2-loop.cpp and verify all downstream tensor stride
  assumptions (norms, causal masks, and graph reserve sizing). Step 2: Replace the contiguous 1D copy node with a single row-gather
  feeding a strided view as in upstream #34357. Step 3: Validate zero greedy token drift and run interleaved ABBA benchmarks
  on Zen 5 and MI210.

  '
acceptance: Patch on s1-v13-candidate removes ggml_cont_1d anchor copy, passes targeted unit + bit-exact greedy parity tests,
  and files paired ABBA Inkling-2-Mini decode receipt with unchanged acceptance.
new_tests:
- Unit test asserting zero ggml_cont_1d anchor node + bit-exact greedy parity + ABBA decode receipt.
non_goals:
- Do not alter target verification math, draft tree width, or frozen v12.
tier: local
grounded:
  at: '2026-12-12'
  blobs:
    epyc-llama:src/models/inkling2-loop.cpp: 8a78e8cffc208078c259fb4de4c932c6c7f6cfd6
---
