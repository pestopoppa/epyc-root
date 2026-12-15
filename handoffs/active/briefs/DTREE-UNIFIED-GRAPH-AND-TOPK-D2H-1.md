---
schema: epyc.brief.v1
id: DTREE-UNIFIED-GRAPH-AND-TOPK-D2H-1
box_text_sha: t:18f426802d7560d6
author: intake
written: '2026-12-15'
accepted: owner
where:
- epyc-llama:src/llama-graph.h
- epyc-llama:src/llama-context.cpp
approach: 'Populate default chain parent indices uniformly on full-width speculative ubatches to reuse one compiled HIP/CPU
  graph across chain and branched proposals, and replace full-vocab D2H copies with guarded top-9 candidate histories.

  '
acceptance: test-dtree-device-accept passes with 0 logit divergence, HIP/CPU graph cache shows unified reuse across chain
  and tree steps, and PCIe D2H byte reduction is verified.
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-llama:src/llama-graph.h: bfc653abb94d2938ef6073a53a6d6841896e80ce
    epyc-llama:src/llama-context.cpp: b357f18450f18019b0b4da14a04b2481477f17c1
---
