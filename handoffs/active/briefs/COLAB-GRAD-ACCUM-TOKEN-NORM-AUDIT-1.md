---
schema: epyc.brief.v1
id: COLAB-GRAD-ACCUM-TOKEN-NORM-AUDIT-1
box_text_sha: t:43d9f3a0741862db
author: intake
written: '2026-12-17'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
approach: 'Audit SFT and distillation scripts for global supervised-token loss normalization across gradient accumulation
  starting with memento_sft.py:811, and inspect scripts/colab_prep/ quantized-base adapter paths for low-precision rounding
  sites for a seeded stochastic-rounding comparator.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_grad_accum_token_norm.py
new_tests:
- tests/test_grad_accum_token_norm.py
non_goals:
- Add 0 Colab G4-h; keep Qwen4 own-harness RL blocked.
tier: local
grounded:
  at: '2026-12-17'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: b1015ec7d40a8ba3613e4a4f8c895324e8185da5
quality_override: intake-stage4-new-box-brief
---
