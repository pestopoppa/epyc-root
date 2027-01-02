---
schema: epyc.brief.v1
id: COLAB-STOPHARM-QWEN4-HARD-TRACES-1
box_text_sha: t:1ec1929b0815030e
author: intake
written: '2027-01-02'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:progress/2027-01/2027-01-02-s1.md
- epyc-root:progress/2027-01/2027-01-02-s4-colab.md
approach: '1) Collect hard reasoning rollouts across MATH-500, AIME, and coding tasks from frozen Qwen4-35B-A3B and extract
  layer-26 8,192-dim 4-stream hidden checkpoints.

  2) Train the lightweight early-stopping predictor with 20/10 resume smoke verification and calibrate exact-binomial risk
  thresholds across alpha 0.01, 0.02, and 0.05.

  3) Export checksummed predictor weights and threshold JSON ready for hot-drop into our already-verified v15.1 MI210 HC-tap
  runtime.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_stopharm_qwen4_hard_traces.py
new_tests:
- tests/test_colab_stopharm_qwen4_hard_traces.py
non_goals:
- Off-host Colab S4 GPU only (3-4 G4-h cap); zero Gemma; do not disturb live local AutoPilot.
tier: sol
grounded:
  at: '2027-01-02'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 5157c58ea33621528a8ddec1b27670f0936a9e75
    epyc-root:progress/2027-01/2027-01-02-s1.md: 404d4faa4891a9654803494368466ea922cff578
    epyc-root:progress/2027-01/2027-01-02-s4-colab.md: b5efe324f620a80c7e65b1f7e6382c0eef30489e
---
