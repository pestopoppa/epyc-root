---
schema: epyc.brief.v1
id: MI210-BATCH-INVARIANCE-PROBE-1
box_text_sha: t:24e89f0c7b35ea7a
author: intake
written: '2026-12-02'
accepted: auto
where:
- epyc-root:handoffs/active/autokernel-loop.md
- epyc-inference-research:scripts/benchmark/autokernel_aa_noise_floor.py
approach: 'Queue after active GPU champion runs; execute paired np={1,4,8} request-order-permuted A/A runs on MI210 with VLLM_BATCH_INVARIANT=0
  vs 1 to quantify the exact gfx90a determinism tax and calibrate our GGML-DETERMINISTIC-KNOB target.

  '
acceptance: Paired MI210 JSON (with rocm-smi clocks/power-cap, request-order permutations, n>=3 repeats per np in {1,4,8})
  records byte/token flip rate and tok/s overhead % for VLLM_BATCH_INVARIANT=1 vs default, with clear recommendation on whether
  deterministic eval mode is viable for KLD/ABBA gates.
non_goals: []
tier: local
grounded:
  at: '2026-12-02'
  blobs:
    epyc-root:handoffs/active/autokernel-loop.md: 60c5bf575b0058eebea876bd5829e3869e65ee74
    epyc-inference-research:scripts/benchmark/autokernel_aa_noise_floor.py: e60644a24838befcb33eee9bb8dac6d6ff9a19be
---
