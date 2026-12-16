---
schema: epyc.brief.v1
id: DF2-SLOTMIX-CAPTURE-CONTRACT-1
box_text_sha: t:54057909535bbbaa
author: intake
written: '2026-12-16'
accepted: owner
where:
- epyc-llama:src/models/dflash.cpp
approach: 'Define experimental target-graph sparse feature accumulators and distinct post-residual SlotMix tensor/export contracts
  in dflash.cpp preserving Qwen4 attn_mix taps and sequence isolation; gate any fused kernel on reference parity and >=+3%
  paired decode LCB.

  '
acceptance: ctest -R test-dflash --output-on-failure
non_goals:
- Do not patch production v13.1 serving code before parity and >=+3% LCB gates clear.
tier: local
grounded:
  at: '2026-12-16'
  blobs:
    epyc-llama:src/models/dflash.cpp: 9ccd56482bbb02cc9334294e252b4cc2b121c219
quality_override: intake-stage4-new-box-brief
---
