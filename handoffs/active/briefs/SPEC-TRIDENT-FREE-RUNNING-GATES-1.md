---
schema: epyc.brief.v1
id: SPEC-TRIDENT-FREE-RUNNING-GATES-1
box_text_sha: t:fca37efcb4a86b4b
author: intake
written: '2026-12-21'
accepted: owner
where:
- epyc-root:handoffs/active/speculative-decoding.md
approach: 'Pure-Python gate module over paired trace records: each of T1-T6 is a small function with synthetic-fixture tests, including a forced-decode +20% vs free-running 0% false-positive fixture; no GPU needed.'
acceptance: 'pytest -p no:cacheprovider -o addopts='''' tests/test_trident_free_running_gates.py && ruff check scripts/kernel_rnd/dist_gate/'
new_tests:
- 'tests/test_trident_free_running_gates.py (epyc-inference-research)'
non_goals:
- Do not run any GPU or server inference.
- Do not alter the v13.1 champion or live production stack.
tier: local
grounded:
  at: '2026-12-21'
  blobs:
    epyc-root:handoffs/active/speculative-decoding.md: 5928f704328698a15bd871470683225413aaa095
---
