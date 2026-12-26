---
schema: epyc.brief.v1
id: COLAB-JEPA-ESCALATION-SIGREG-DECADE-1
box_text_sha: t:d076b23d264672e0
author: intake
written: '2026-12-26'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-inference-research:scripts/colab_prep/colab_jepa_escalation_sigreg_sweep.py@46670b1d6
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_jepa1b.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_jepa2b.md
approach: '1) Extend colab_jepa_escalation_sigreg_sweep.py across five intermediate regularization weights spanning 0.03 through
  0.30 on the identical two-epoch frozen-teacher split used in Wave 7.

  2) Measure escalation discrimination, retrieval recall, embedding spectrum effective-rank ratio, and shuffled-goal negative
  controls with paired bootstrap confidence intervals.

  3) Export a permanent candidate checkpoint only if one unified model satisfies both rank stability and escalation targets
  simultaneously; otherwise settle dual-head separation permanently.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_jepa_sigreg_decade.py
new_tests:
- tests/test_colab_jepa_sigreg_decade.py
non_goals:
- Do not exceed 0.25 CU or modify production :8000 routing directly from Colab.
tier: luna
grounded:
  at: '2026-12-26'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 288538929a45ceacf19d122a05348e1a885ad96b
    epyc-inference-research:scripts/colab_prep/colab_jepa_escalation_sigreg_sweep.py@46670b1d6: f452938a522684895d20bbe56c86d2446ca3d862
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_jepa1b.md: 1e129a8dcb1dbd5aed94d7735fb427cbdb9ac4af
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_jepa2b.md: 67babcf8ebefd5b1241b4b5c6ab0d8a55b599903
---
