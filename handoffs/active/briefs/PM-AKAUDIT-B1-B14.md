---
schema: epyc.brief.v1
id: PM-AKAUDIT-B1-B14
box_text_sha: t:79655586b3bb9b4d
author: coordinator
written: '2026-12-07'
accepted: owner
where:
- epyc-root:scripts/coordination/rowflow/publish_row.py
- epyc-root:scripts/coordination/rowflow/rowflow.py
- epyc-root:scripts/coordination/tests/test_rowflow_b1_b14_acceptance.py
approach: 'Reconstruct the B1-B14 audit disposition matrix from git log and existing tests (publish_row.py:1419-1507 strike
  tracking, rowflow.py:908-914 estimate_basis, test_rowflow_b1_b14_acceptance.py), implement or record explicit written declines
  for remaining gaps B5/B6, B7 warn-vs-enforce boundary, B9, B10, and B11, and file a durable receipt under docs/reports/
  rather than the absent /mnt/raid0/llm/tmp path.

  '
acceptance: nice -n 19 taskset -c 20-23 pytest -p no:cacheprovider -o addopts='' --tb=short scripts/coordination/tests/test_rowflow_b1_b14_acceptance.py
  scripts/coordination/tests/test_rowflow_gpu_estimate_basis.py scripts/coordination/tests/test_rowflow_family_strikes.py
  scripts/coordination/tests/test_rowflow_same_filed_result.py
non_goals:
- Do not start or re-enable live held keeper loops or flip SMOKE_MEASURE_ENFORCE=True (tracked in PM-SMOKE-ENFORCE-REENABLE).
tier: terra
grounded:
  at: '2026-12-07'
  blobs:
    epyc-root:scripts/coordination/rowflow/publish_row.py: 89edfe588da55c3fb25464104f6d6a5b5b5e9ae4
    epyc-root:scripts/coordination/rowflow/rowflow.py: 54aa87600010898ef66279ac844813092b86982c
    epyc-root:scripts/coordination/tests/test_rowflow_b1_b14_acceptance.py: 15b1d6a4619c5bb2e508da500296b635ef05298e
---
