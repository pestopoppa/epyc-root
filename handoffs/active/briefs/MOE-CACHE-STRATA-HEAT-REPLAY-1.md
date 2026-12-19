---
schema: epyc.brief.v1
id: MOE-CACHE-STRATA-HEAT-REPLAY-1
box_text_sha: t:c4bcfa1ad2b61c24
author: intake
written: '2026-12-19'
accepted: owner
where:
- epyc-root:handoffs/active/deepseek-v41-flash-evaluation.md
approach: 'Implement Strata''s integer-heat admission and eviction rules as a pure-python policy and replay retained expert-routing
  traces against ClassLRU at equal slot budgets, reporting miss-rate and bytes moved; no GPU contact.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_moe_cache_strata_heat_replay.py
new_tests:
- tests/test_moe_cache_strata_heat_replay.py
non_goals:
- Do not touch the MI210 or live servers.
tier: local
grounded:
  at: '2026-12-19'
  blobs:
    epyc-root:handoffs/active/deepseek-v41-flash-evaluation.md: 3291987f65b6e0220c6ad72d4ceb55eb64888341
---
