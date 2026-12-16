---
schema: epyc.brief.v1
id: COLAB-DF2-DFUSION-AND-SPECO-HYGIENE-1
box_text_sha: t:906cb061f0e74492
author: intake
written: '2026-12-16'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
approach: 'Update COLAB-DF2-BLOCK16-SWEEP-1 Phase-1 spec and colab_prep manifest with one capped +1 G4-h matched DFusion/SlotMix
  arm for Qwen4-35B-A3B, fold SpeCo bounded feature-prefetch plus separate accepted/round/version telemetry at 0 G4-h, and
  diff verl-SpeCo standalone DFlash2 export.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_colab_dfusion_spec.py
new_tests:
- tests/test_colab_dfusion_spec.py
non_goals:
- Do not allocate Colab G4-h to Healing (declined) or Qwen4 own-harness RL (blocked).
tier: local
grounded:
  at: '2026-12-16'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 61ae1bc0e51d77a2dc23f88885e616cfd14ef44b
quality_override: intake-stage4-new-box-brief
---
