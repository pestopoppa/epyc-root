---
schema: epyc.brief.v1
id: COLAB-LOOP-ADAPTER-INCUMBENT-1
box_text_sha: t:0fa3ffe560d99125
author: intake
written: '2026-12-26'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_inline2.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k1_loop_p1.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k4_nanogpt_paper.md
approach: '1) Train a lightweight sub-300MB recurrent side-adapter over frozen production weights (validating first on a small
  smoke checkpoint) using normalized residual boundary mixing, late recurrence doubling with brief LR re-warming, scalar delta
  updates, and exponentially weighted depth targets.

  2) Probe latent trajectory smoothness to catch quantization collapse and verify answer stability across doubled recurrence
  depths.

  3) Transfer the checkpoint to MI210 for real serving throughput and accuracy gating, terminating cleanly at ten GPU-hours
  if below target.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_loop_adapter_incumbent.py
new_tests:
- tests/test_colab_loop_adapter_incumbent.py
non_goals:
- Do not launch full-backbone looped pretraining from scratch or exceed 10 G4-h.
tier: sol
grounded:
  at: '2026-12-26'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 9b3749ac324d45a4851a67407e55c019de47f4d6
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_inline2.md: fe91f242ad69efad7bcade3f81b3f7f789ca6b6a
    epyc-root:research/deep-dives/intake-20261226-dec26/k1_loop_p1.md: f69f9c9ba570770c78a2c4e82bf793d220d065db
    epyc-root:research/deep-dives/intake-20261226-dec26/k4_nanogpt_paper.md: 89a8df0ad4dd16886d14675f77945c9900a3c1f6
---
