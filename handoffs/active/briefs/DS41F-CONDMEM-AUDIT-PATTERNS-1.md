---
schema: epyc.brief.v1
id: DS41F-CONDMEM-AUDIT-PATTERNS-1
box_text_sha: t:b18f89ae64c696e6
author: intake
written: '2026-12-18'
accepted: owner
where:
- epyc-root:handoffs/active/deepseek-v41-flash-evaluation.md
approach: 'Adopt CHORUS conditional-memory audit patterns alongside existing llama-dsv41-engram.cpp receipts: real residency/bytes
  (not simulated prefetch), folded input/output distribution parity (incl. nonlinear z+logsigmoid), total serving cost vs
  single vocab projection, full aggregate task means, and license/eval_reference verification.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_condmem_audit_patterns.py
new_tests:
- tests/test_condmem_audit_patterns.py
non_goals:
- Do not copy unlicensed CHORUS code or launch CHORUS retraining.
tier: local
grounded:
  at: '2026-12-18'
  blobs:
    epyc-root:handoffs/active/deepseek-v41-flash-evaluation.md: 3face056dae5327b16a21e6a622c204fe979ff3b
quality_override: intake-stage4-new-box-brief
---
