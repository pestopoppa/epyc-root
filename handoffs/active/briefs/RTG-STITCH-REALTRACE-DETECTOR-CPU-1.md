---
schema: epyc.brief.v1
id: RTG-STITCH-REALTRACE-DETECTOR-CPU-1
box_text_sha: t:c1860f8865866325
author: intake
written: '2026-12-31'
accepted: owner
where:
- epyc-root:handoffs/active/routing-program.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w0_routing_arb_rasc_stitch.md
approach: '1) Build a feature-extraction pipeline directly over archived production orchestrator logs computing per-step provenance
  indicators (novel argument spans, ungrounded observation tokens, duplicate tool invocations, ignored error flags, and premature
  submissions) without importing external synthetic datasets.

  2) Train three compact CPU-only models using k-fold cross-validation: a positional baseline, a gradient-boosted decision
  tree over provenance features, and a small two-layer causal sequence classifier (~740K weights), calibrating warning cutoffs
  with finite-sample conformal quantiles estimated solely on passing trajectories.

  3) Benchmark single-core inference milliseconds, area under the ROC curve, and realised false-positive rates at five and
  ten percent targets, verifying conformal monotonicity with automated unit tests.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_rtg_stitch_realtrace_detector_cpu.py
new_tests:
- tests/unit/test_rtg_stitch_realtrace_detector_cpu.py
non_goals:
- Zero Colab GPU spend; strictly real project traces (no zero-shot AgentSlips transfer).
tier: sol
grounded:
  at: '2026-12-31'
  blobs:
    epyc-root:handoffs/active/routing-program.md: 86cc4d29947850c720b459f0b275d87458085bef
    epyc-root:research/deep-dives/intake-20261231-dec31/w0_routing_arb_rasc_stitch.md: 8de56c69ab0879953f2b3c8ff5f6fd881215ee0f
---
