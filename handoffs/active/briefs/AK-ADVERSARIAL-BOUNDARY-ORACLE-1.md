---
schema: epyc.brief.v1
id: AK-ADVERSARIAL-BOUNDARY-ORACLE-1
box_text_sha: t:233309c48c6b9e0d
author: intake
written: '2026-12-21'
accepted: owner
where:
- epyc-root:handoffs/active/autokernel-loop.md
approach: 'Pure offline unit fixtures inside evaluator/test_correctness.py (and finite/scale-aware guard tightening in correctness.py if needed) verifying 0/0 NaN, sqrt(<0) NaN, Inf, and 1e4 magnitude scale-aware tolerance vs naive 1e-8 absolute checks fail closed while preserving AST no-IO compliance.'
acceptance: pytest -p no:cacheprovider -o addopts='' scripts/kernel_rnd/autokernel/evaluator/test_correctness.py
new_tests:
- scripts/kernel_rnd/autokernel/evaluator/test_correctness.py
non_goals:
- Do not run GPU or CPU kernel benchmarks or alter live serving.
- Do not weaken existing exact_bitwise or ulp_bounded contracts.
tier: local
grounded:
  at: '2026-12-21'
  blobs:
    epyc-root:handoffs/active/autokernel-loop.md: f723b4a1f8e306fdf506e95bbd72d26222da7872
---
