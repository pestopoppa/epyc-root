---
schema: epyc.brief.v1
id: COLAB-STOPHARM-PREDICTOR-QWEN-1
box_text_sha: t:8c3ea2301f1b716d
author: intake
written: '2027-01-01'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:handoffs/active/routing-program.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w0_stopharm_premiselift.md
approach: '1) Generate paired full-reasoning versus truncated-checkpoint verification outcomes over a frozen Qwen3-4B-Thinking
  backbone on a single Colab GPU using Drive checkpointing and a mandatory 20/10 resume smoke gate.

  2) Train a compact hidden-state stopping classifier minimizing request-balanced binary cross-entropy plus trajectory loss
  under a strict four-to-six GPU-hour cap, certifying final risk thresholds on an independent calibration split.

  3) Export checksummed predictor weights and threshold JSON alongside exact CU burn for post-soak MI210/EPYC latency, token-savings,
  and accuracy verification.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_stopharm_predictor_qwen.py
new_tests:
- tests/test_colab_stopharm_predictor_qwen.py
non_goals:
- Off-host Colab S4 GPU only; frozen Qwen backbone (zero Gemma); zero local soak interference.
tier: sol
grounded:
  at: '2027-01-01'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: a3b7043ea374455357286fc6ecb91123dd1e72a5
    epyc-root:handoffs/active/routing-program.md: dd6dabb200021734877a53246a147bcbc6bef32a
    epyc-root:research/deep-dives/intake-20270101-jan01/w0_stopharm_premiselift.md: a830043b044cffe25e875d774da60ef4b38c2e5f
---
