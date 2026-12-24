---
schema: epyc.brief.v1
id: LOOP-91
box_text_sha: 1182ab3f4886458e
author: backfill
written: '2026-11-20'
accepted: owner
where:
- epyc-root:research/refactor-audit-2026-10/packages/wave2.json
- epyc-inference-research:scripts/kernel_rnd/autokernel/controller/hypotheses.py
approach: 'D10: AutoKernel remaining structure (controller, evaluator, execution, schemas, tests; C3-04 at controller/hypotheses.py:1551
  and 30+ more). Requires K1, K2, K3 merged; start with git fetch and rebase. Unit C4-C6 findings were never adversarially
  verified: verify each first-hand. Step: C3-04 with test.

  '
acceptance: python3 -m pytest -q scripts/kernel_rnd/autokernel/controller -x -q
non_goals:
- no work before K1-K3 merge
tier: terra
grounded:
  at: '2026-12-24'
  blobs:
    epyc-root:research/refactor-audit-2026-10/packages/wave2.json: 69d12317bc22636855f108a0f2f3f4c906ec6d6d
    epyc-inference-research:scripts/kernel_rnd/autokernel/controller/hypotheses.py: caa72fd23c4758a82a2865a4f94e0c04c6fc4147
---
