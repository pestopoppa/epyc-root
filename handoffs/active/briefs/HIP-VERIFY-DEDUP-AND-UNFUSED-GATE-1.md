---
schema: epyc.brief.v1
id: HIP-VERIFY-DEDUP-AND-UNFUSED-GATE-1
box_text_sha: t:90b49db25bda8bf4
author: intake
written: '2026-12-16'
accepted: owner
where:
- epyc-root:handoffs/active/kernel-champion-and-promotion.md
approach: 'Audit live MI210 HIP paired/dense verify dispatch for any remaining duplicated weight decode or batch-dependent
  arithmetic order, and add KernelFuser per-shape fastest-valid-unfused comparator plus predeclared headroom/ABBA decision
  rules to the Qwen4 HC fusion screen.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_hip_verify_unfused_gate.py
new_tests:
- tests/test_hip_verify_unfused_gate.py
non_goals:
- Do not modify production v13.1 kernels; only stage uncovered shapes for experimental v14.
tier: local
grounded:
  at: '2026-12-16'
  blobs:
    epyc-root:handoffs/active/kernel-champion-and-promotion.md: 9c4f0dd8356ed88e7b91bc39163586d69487045c
quality_override: intake-stage4-new-box-brief
---
