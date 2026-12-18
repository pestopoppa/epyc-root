---
schema: epyc.brief.v1
id: LLAMA-LFM3-ARCH-FORWARD-PORT-PLAN-1
box_text_sha: t:55b2a3040ccc6748
author: intake
written: '2026-12-18'
accepted: owner
where:
- epyc-root:handoffs/active/kernel-champion-and-promotion.md
approach: 'Inspect upstream llama.cpp lfm3 diff (b12128+ vs local lfm2/lfm2moe only at src/llama-arch.cpp:124), revise the
  2-5 eng-day estimate, and execute an isolated experimental CPU/MI210 GGUF load and token-parity smoke for LFM3-1.7B / Voltron-1.4-mini.

  '
acceptance: Upstream diff inspection note + isolated experimental CPU/MI210 GGUF load and token-parity receipt.
new_tests: []
non_goals:
- Do not modify production champion or declare phone fit from weight bytes.
tier: local
grounded:
  at: '2026-12-18'
  blobs:
    epyc-root:handoffs/active/kernel-champion-and-promotion.md: 5f68b4685f58fb159894ee05a3e08a2539328c6c
quality_override: intake-stage4-new-box-brief
---
