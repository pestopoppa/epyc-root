---
schema: epyc.brief.v1
id: ROUTE-QWEN4-VS-Q38FN-REPAIR-INCLUSIVE-PROBE-1
box_text_sha: t:2bfb8266e80f919c
author: intake
written: '2026-12-19'
accepted: owner
where:
- epyc-root:handoffs/active/routing-program.md
approach: 'Freeze a paired task set and pre-register the scoring, run both routing arms on the local endpoints, and compare
  repair-inclusive wall time and pass rate with a paired test; external claims are hypotheses only.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_route_qwen4_vs_q38fn_probe.py
new_tests:
- tests/test_route_qwen4_vs_q38fn_probe.py
non_goals:
- Do not cite quarantined external numbers.
tier: local
grounded:
  at: '2026-12-19'
  blobs:
    epyc-root:handoffs/active/routing-program.md: 2dd0a51e34ceb67011a44ee1ba13d6aac2a0907d
---
