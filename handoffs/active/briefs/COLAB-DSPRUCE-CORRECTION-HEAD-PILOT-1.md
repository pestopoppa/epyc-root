---
schema: epyc.brief.v1
id: COLAB-DSPRUCE-CORRECTION-HEAD-PILOT-1
box_text_sha: t:7f3db6f8c712bc7f
author: intake
written: '2026-12-17'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
approach: 'Package the operator-approved capped 5-15 G4-h Colab Qwen4-35B-A3B DSpruce shortlist-restricted serial correction-head
  pilot in scripts/colab_prep/ (fixed backbone first, recurrent shortlist + tail mass, 24h Drive checkpointing, local MI210
  parity/acceptance/tok/s gates).

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_colab_dspruce_pkg.py
new_tests:
- tests/test_colab_dspruce_pkg.py
non_goals:
- Do not exceed 15 G4-h cap or add hours for ilogs (declined) or SpillKV (monitored).
tier: local
grounded:
  at: '2026-12-24'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 4b1c4f8fe88963ae65e9eab1cf61834b6ea679f9
quality_override: intake-stage4-new-box-brief
---
