---
schema: epyc.brief.v1
id: UFH13-COORD-METRICS-1
box_text_sha: t:4ac7a6830e6e28d6
author: intake
written: '2026-11-30'
accepted: owner
where:
- epyc-inference-research:scripts/benchmark/thesis_ufh13
- epyc-root:handoffs/active/thesis-experiment-orchestrator-vs-strongest-model.md
- epyc-root:research/deep-dives/intake-nov30-mega-batch/sweep2-decision-models-org-intel-branchfs.md
approach: 'Extend thesis_ufh13 scoring to compute Organizing Intelligence''s five coordination metrics (Delta_L_mosaic,

  eta_coord, a(lambda) over device-seconds, Prop. 7 Delta_y_star, gamma_hat) and add fail-closed

  emit_results.py-style sample-census/truncation contamination guards while recording the Prop. 6 confound.

  '
acceptance: Unit tests on synthetic multi-arm records.jsonl fixtures emit all 5 coordination metrics, fail closed on census/truncation
  contamination, and note Prop. 6 pre-ARCHSWAP confound in the manifest.
non_goals:
- Do not modify the frozen OP-66 UFH-13 decision rule or run live inference.
tier: local
grounded:
  at: '2026-11-30'
  blobs:
    epyc-inference-research:scripts/benchmark/thesis_ufh13: tree:c742b97e35e5970575254873fda44a52f681d144
    epyc-root:handoffs/active/thesis-experiment-orchestrator-vs-strongest-model.md: 95decf0f58459b4ff765c766b74b4bf9d8ca4f1a
    epyc-root:research/deep-dives/intake-nov30-mega-batch/sweep2-decision-models-org-intel-branchfs.md: 4785e3829e5f103f381f89ea3e4e7c1128b068bd
---
