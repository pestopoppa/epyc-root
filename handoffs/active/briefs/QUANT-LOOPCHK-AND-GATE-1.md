---
schema: epyc.brief.v1
id: QUANT-LOOPCHK-AND-GATE-1
box_text_sha: t:3d901ba67bf5ca3a
author: intake
written: '2026-11-30'
accepted: owner
where:
- epyc-inference-research:scripts/benchmark
- epyc-root:handoffs/active/quantization-and-low-bit.md
- epyc-root:docs/guides/agent-workflows/measurement-sufficiency.md
- epyc-root:research/deep-dives/intake-nov30-mega-batch/sweep4-looping-wsp-flatquant-gabliteration.md
approach: 'Build clean-room ~65-LOC streaming LoopCatalystDetector in quant_loopchk.py (microsoft/llm-looping ships

  star-graph synthetic code only). Emit (n=30, k=20) loop rate, rolling-200 p_top1>0.95 & 30-gram>=3,

  </think> termination rate, KLD_H80, and dual-T R_len <= 1.10 JSON receipts from completion_probabilities.

  '
acceptance: Unit tests pass on synthetic looping and (10,10) vs (30,20) math fixtures and emit a complete 4-metric JSON receipt
  with min_trace_frac = 0.05 plotting.
new_tests:
- tests/test_quant_loopchk.py
non_goals:
- Do not implement RTAQ pinned-expert sidecar unless sub-3-bit MoE fails this gate (M3 monitor).
tier: local
grounded:
  at: '2026-11-30'
  blobs:
    epyc-inference-research:scripts/benchmark: tree:1f9a31959666f756eb6af60becbe4827dc8e0a2f
    epyc-root:handoffs/active/quantization-and-low-bit.md: 72f22fe4b8abd766a6a600be3a5249c36e19cc65
    epyc-root:docs/guides/agent-workflows/measurement-sufficiency.md: d674bd17d6a60278eed5d3e1f58f6363e83ef540
    epyc-root:research/deep-dives/intake-nov30-mega-batch/sweep4-looping-wsp-flatquant-gabliteration.md: 9c8dbabb20ddb0e3ef4903a6ab7a80d42ccd0e86
---
