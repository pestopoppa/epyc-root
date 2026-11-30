---
schema: epyc.brief.v1
id: QUANT-SILIQWEN-GAUGE-SMOKE
box_text_sha: t:84592b7d6b1b682e
author: intake
written: '2026-11-30'
accepted: owner
where:
- epyc-inference-research:scripts/models
- epyc-root:handoffs/active/quantization-and-low-bit.md
- epyc-root:scripts/session/preflight_membw.sh
- epyc-root:research/deep-dives/intake-nov30-mega-batch/sweep2-siliqwen-wsp-quant-reasoning-della.md
approach: 'Apply exact diagonal weight equilibration offline prior to GGUF conversion so served inference executes identical
  kernels at zero runtime cost. Restrict transforms to safe diagonal symmetries with per-block activation calibration, learnable
  clipping thresholds, and a strict monotone error safeguard; reject online Kronecker transforms that exceed MI210 LDS capacity.

  '
acceptance: BF16 gauge equivalence passes (max_abs_err < 1e-5) and paired 16-chunk KLD, KLD_H80, R_len, and (30,20) loop-rate
  KEEP/DROP verdict is filed.
non_goals:
- Do not add online Kronecker FlatQuant transforms (104.1 KiB > 64 KiB MI210 LDS + breaks Gated Attention).
tier: terra
grounded:
  at: '2026-11-30'
  blobs:
    epyc-inference-research:scripts/models: tree:94e648fa1d8a6560d28ee43af32b1fe3fdb36d39
    epyc-root:handoffs/active/quantization-and-low-bit.md: 72f22fe4b8abd766a6a600be3a5249c36e19cc65
    epyc-root:scripts/session/preflight_membw.sh: 7786aa36d75624800f171080ef67ab6391321960
    epyc-root:research/deep-dives/intake-nov30-mega-batch/sweep2-siliqwen-wsp-quant-reasoning-della.md: 229d51e99e7341062037b3935e044dce56ecf93e
---
