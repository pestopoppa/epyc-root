---
schema: epyc.brief.v1
id: PM-STALE-ROW-SWEEP
box_text_sha: t:b23cf64007f2c0db
author: coordinator
written: '2026-12-07'
accepted: owner
where:
- epyc-root:scripts/coordination/rowflow/rowflow.py
- epyc-root:scripts/coordination/rowflow/notify.py
- epyc-root:scripts/coordination/tests/test_rowflow_notify.py
- epyc-root:scripts/coordination/tests/test_rowflow_stale_inactive.py
approach: 'Reconcile the archived D9 patch (epyc-inference-research a37633d4a) against current rowflow.py:7620 and notify.py:11
  (which only flag 2h queued smoke), add deduplicated owner alerts in the churn check when any row stays stopped or smoke-queued
  >6h, and verify both 6h alert branches and non-firing <6h controls in pytest.

  '
acceptance: nice -n 19 taskset -c 20-23 pytest -p no:cacheprovider -o addopts='' --tb=short scripts/coordination/tests/test_rowflow_notify.py
  scripts/coordination/tests/test_rowflow_stale_inactive.py scripts/coordination/tests/test_rowflow_stopped.py
non_goals:
- Do not alter live queue state or start held keeper processes.
tier: terra
grounded:
  at: '2026-12-07'
  blobs:
    epyc-root:scripts/coordination/rowflow/rowflow.py: 54aa87600010898ef66279ac844813092b86982c
    epyc-root:scripts/coordination/rowflow/notify.py: b45dfa8becfb684a9700de089d63f69abdba19f5
    epyc-root:scripts/coordination/tests/test_rowflow_notify.py: d3f4e9d913ef627fc3fef7cc4d23a2b18e6aec97
    epyc-root:scripts/coordination/tests/test_rowflow_stale_inactive.py: e03660920ebab987e59c8b46c96eb1c6490fba60
---
