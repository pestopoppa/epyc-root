---
schema: epyc.brief.v1
id: COLAB-TILDA-4B-SELF-DISTILL-PILOT-1
box_text_sha: t:436d9089d328eccd
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k0_tilda_qwen4dsh.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k0_hessian_inline.md
approach: '1) Partition verifiable reasoning tasks into strictly disjoint training, hyperparameter-selection, and held-out
  evaluation splits, wiring a common rollout generator, deterministic verifier, and Drive checkpointing hook for two random
  seeds.

  2) Sweep the mixture interpolation hyperparameter solely on the selection partition comparing arithmetic log-sum-exp teacher-reference
  blending against pure on-policy self-distillation and standard group-relative policy optimization.

  3) Evaluate the winning checkpoints once on the locked held-out suite, reporting paired accuracy confidence intervals, multi-sample
  pass coverage, and trace-length histograms within the hard compute ceiling.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_tilda_4b_self_distill.py
new_tests:
- tests/test_colab_tilda_4b_self_distill.py
non_goals:
- Hard cap <=5 G4-h (<=62 CU); never tune lambda on held-out items.
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 5738df71581534ef52b78040febca38da8801519
    epyc-root:research/deep-dives/intake-20261229-dec29/k0_tilda_qwen4dsh.md: 1d38f95103bc8bce754732c3266243e9f941f178
    epyc-root:research/deep-dives/intake-20261229-dec29/k0_hessian_inline.md: 3eb22a0921f69c91a346036dd5efa638602a36fb
---
