---
schema: epyc.brief.v1
id: COLAB-JEPA-ESCALATION-SIGREG-SWEEP-1
box_text_sha: t:088ab77a7ef7079a
author: intake
written: '2026-12-26'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-orchestrator:src/graph/decision_gates.py@3aa547665
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_jepa1b.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_jepa2b.md
approach: '1) Sweep six logarithmic isotropic regularization weights on the exact frozen Pilot-A data split inside a five-minute
  L4 budget to map the trade-off curve between retrieval recall, escalation discrimination, and embedding spectrum rank.

  2) Evaluate every candidate with paired bootstrap confidence intervals against the frozen embedding baseline and shuffled-goal
  negative controls.

  3) Record whether one unified encoder achieves both high rank and strong escalation AUC or whether retrieval and escalation
  should keep distinct heads.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_jepa_escalation_sigreg_sweep.py
new_tests:
- tests/test_colab_jepa_escalation_sigreg_sweep.py
non_goals:
- Do not exceed 0.25 CU or modify production :8000 routing weights directly from Colab.
tier: luna
grounded:
  at: '2026-12-26'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: d33b35bcab0e473ed8bf86c97087814d617c6cf2
    epyc-orchestrator:src/graph/decision_gates.py@3aa547665: 2ccf3a5294dafc44c12c21fd7ac2d0f09e2fc000
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_jepa1b.md: 1e129a8dcb1dbd5aed94d7735fb427cbdb9ac4af
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_jepa2b.md: 67babcf8ebefd5b1241b4b5c6ab0d8a55b599903
---
