---
schema: epyc.brief.v1
id: DSPARK-ANCHOR-STRIDED-VIEW-1
box_text_sha: 672588b7cf37560b
author: intake
written: '2026-12-12'
accepted: auto
where:
- epyc-llama:src/models/dflash.cpp
approach: 'Rescoped 2026-12-12 (operator): Inkling-2-Mini retired Dec 10; origin intake-3927 / PR #34357 retained as provenance. Targets are the two active ggml_cont_1d anchor-copy sites dflash.cpp:770 (DeepSeek-V4.1-Flash DSpark Markov head) and dflash.cpp:1540 (Qwen4-35B-A3B DFlash2 candidate-lattice selector). Step 1: Inspect the anchor materialization at both sites in dflash.cpp and verify all downstream tensor stride
  assumptions (norms, causal masks, and graph reserve sizing). Step 2: Replace the contiguous 1D copy node with a single row-gather
  feeding a strided view as in upstream #34357. Step 3: Validate zero greedy token drift and run interleaved ABBA benchmarks
  on both active models (S1/S2).

  '
acceptance: Patch on s1-v13-candidate removes ggml_cont_1d anchor copies at src/models/dflash.cpp:770 and :1540, passes targeted unit + bit-exact greedy parity tests, and files paired ABBA DeepSeek-V4.1-Flash and Qwen4-35B-A3B decode receipts with unchanged acceptance.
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
