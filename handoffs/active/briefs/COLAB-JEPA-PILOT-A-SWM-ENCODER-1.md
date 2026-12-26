---
schema: epyc.brief.v1
id: COLAB-JEPA-PILOT-A-SWM-ENCODER-1
box_text_sha: t:c11c5b7279f4bcd5
author: intake
written: '2026-12-26'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-orchestrator:src/graph/decision_gates.py@64cabac49
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_jepa1b.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_jepa2b.md
approach: '1) Run a bounded 2-6 G4-h Colab JEPA Pilot A training a ~100M LeJEPA/SIGReg + SALT frozen-teacher + Language-Reasoning
  JEPA one-step latent energy ranker for MEM-SWM-LITE and advisory escalation (_should_escalate).

  2) Enforce strict data hygiene: 13-token <2% train/eval overlap filter, paired bootstrap (~3 pp noise floor), and effective-rank
  collapse diagnostics.

  3) Promote only if held-out skill/state retrieval or escalation AUC clears +3 pp paired bootstrap over the frozen-embedding
  baseline without collapse, else stop at <=6 G4-h.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_jepa_pilot_a_swm.py
new_tests:
- tests/test_colab_jepa_pilot_a_swm.py
non_goals:
- Do not exceed 6 G4-h or deploy an uncalibrated ranker directly onto production :8000 routing without +3 pp paired gain.
tier: sol
grounded:
  at: '2026-12-26'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 9b3749ac324d45a4851a67407e55c019de47f4d6
    epyc-orchestrator:src/graph/decision_gates.py@64cabac49: 2ccf3a5294dafc44c12c21fd7ac2d0f09e2fc000
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_jepa1b.md: 1e129a8dcb1dbd5aed94d7735fb427cbdb9ac4af
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_jepa2b.md: 67babcf8ebefd5b1241b4b5c6ab0d8a55b599903
---
