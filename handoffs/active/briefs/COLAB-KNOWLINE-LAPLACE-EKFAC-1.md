---
schema: epyc.brief.v1
id: COLAB-KNOWLINE-LAPLACE-EKFAC-1
box_text_sha: t:5e254a049bf2620c
author: intake
written: '2026-12-26'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-orchestrator:src/typed_decisions/decision_backend_pin.py@64cabac49
- epyc-orchestrator:src/llm_primitives/stat_tests.py@64cabac49
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_kfac2.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k1_laplace_jepa.md
approach: '1) Fit low-rank Kronecker-factored curvature approximations and sample-influence scores on Colab GPU under a one-hour
  compute ceiling to flag mislabeled routing examples and estimate epistemic variance.

  2) Evaluate calibrated probabilities on held-out routing families directly against the deployed scalar-temperature baseline.

  3) Compress any net calibration improvement into a lightweight forward-only auxiliary layer compatible with llama.cpp serving
  latency ceilings.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_knowline_laplace_ekfac.py
new_tests:
- tests/test_colab_knowline_laplace_ekfac.py
non_goals:
- Do not use diagonal-Fisher Laplace (regressed ARC-E ECE 16.6 vs 13.4 in D5) or exceed the <1 G4-h budget cap.
tier: luna
grounded:
  at: '2026-12-26'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 9b3749ac324d45a4851a67407e55c019de47f4d6
    epyc-orchestrator:src/typed_decisions/decision_backend_pin.py@64cabac49: 2cbf72524aa5c0dc3a1e6ab6fdfd742b293e51ef
    epyc-orchestrator:src/llm_primitives/stat_tests.py@64cabac49: d5b487f36c8896ed07be2352573c1d53df45a207
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_kfac2.md: b949f74a473595a0a0dc36b82cd6d2747ad1d944
    epyc-root:research/deep-dives/intake-20261226-dec26/k1_laplace_jepa.md: 10751ef84374dbeb91d33d9dd06b68d3567bd100
---
