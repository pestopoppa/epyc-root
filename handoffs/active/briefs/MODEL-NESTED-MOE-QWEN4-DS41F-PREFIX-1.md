---
schema: epyc.brief.v1
id: MODEL-NESTED-MOE-QWEN4-DS41F-PREFIX-1
box_text_sha: t:7c4b836e9c807261
author: intake
written: '2026-12-25'
accepted: owner
where:
- epyc-root:handoffs/active/model-evaluation-queue.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w0k.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w2d.md
approach: '1) Pull released Nested-MoE prefix exports for Qwen4-35B-A3B and Qwen3.8-Flash-Next (plus DS41F prefix metadata)
  and verify VALIDATION.md zero-diff parity between mapped and standard export loaders. 2) Convert 50% and 75% intact-expert
  prefixes to GGUF matching our baseline quant types and measure single-MI210 VRAM headroom and decode/prefill tok/s. 3) Score
  full-vocab KLD and T2/T3/T4 quality retention against unpruned baselines, explicitly logging base-model license terms per
  checkpoint.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_nested_moe_prefix_eval.py
new_tests:
- tests/test_nested_moe_prefix_eval.py
non_goals:
- Do not run Stage-2 Nested-MoE retraining (752 GPU-h) or block S0 v14 promotion (post-v14 queue).
tier: luna
grounded:
  at: '2026-12-25'
  blobs:
    epyc-root:handoffs/active/model-evaluation-queue.md: d61775684bb710dbdd8404b15faa7585984a42d1
    epyc-root:research/deep-dives/intake-20261225-dec25/w0k.md: bebd1b23c43ee17b33bfc2d3a38e1d1f31217fe5
    epyc-root:research/deep-dives/intake-20261225-dec25/w2d.md: 6d1f9300fac9de326809fcbcc1bab9529ad8d451
---
