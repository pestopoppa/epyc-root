---
schema: epyc.brief.v1
id: QWEN4-DFLASH-TAP-SOURCE-1
box_text_sha: t:cc80535dbf5aa80a
author: intake
written: '2026-12-08'
accepted: owner
where:
- epyc-llama:src/models/qwen4exp.cpp
- epyc-root:research/deep-dives/intake-20261208-dec8/d01-llamacpp-aiter-exl3.md
approach: 'Inspect qwen4exp.cpp:465 (champion 184b8c9) and wire a GGUF key + CLI selector switching between mean (default)
  and attn_mix; prove zero greedy token diff on mean default before benchmarking RadixArk Qwen4 DFlash2 on code and prose
  prompts.

  '
acceptance: Mean-default single-stream bit-identity PASS + paired mean vs attn_mix acceptance receipt filed.
non_goals:
- Do not modify production serving configs or run unapproved full-scale reproductions before local smoke/KLD gates pass.
tier: terra
grounded:
  at: '2026-12-08'
  blobs:
    epyc-llama:src/models/qwen4exp.cpp: 5c616bc4310a071f45cacbc2b6d530822be836c6
    epyc-root:research/deep-dives/intake-20261208-dec8/d01-llamacpp-aiter-exl3.md: 0ea84250f0ac014774e9f216a71a94bbbd3b087d
---
