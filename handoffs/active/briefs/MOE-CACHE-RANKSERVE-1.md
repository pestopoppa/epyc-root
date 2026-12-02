---
schema: epyc.brief.v1
id: MOE-CACHE-RANKSERVE-1
box_text_sha: t:c980ac9b29a31529
author: intake
written: '2026-12-02'
accepted: owner
where:
- epyc-inference-research:scripts/benchmark/moe_cache_keep_eldr.py
- epyc-inference-research:tests/test_moe_cache_keep_eldr.py
approach: 'Add a RankServe policy arm to the existing offline MCT1 simulator (moe_cache_keep_eldr.py) parameterized by measured
  Zen 5 E22 DDR5-5600 CPU expert latency (~3x faster than RankServe''s testbed) and MI210 24 GB/s PCIe Gen4 fetch latency,
  testing admission-free temporary GPU execution and token-load miss-path crossover without modifying live C++ until replay
  passes GO.

  '
acceptance: 'Verified unit tests: pytest tests/test_moe_cache_keep_eldr.py passes with new RankServe scorer/miss-path/temp-exec
  tests, and offline replay JSON on held-out INF-72-RT1 Q38FN & DS41 MCT1 traces compares ClassLRU vs KEEP-warm vs RankServe
  savings-per-byte projected TPOT & PCIe bytes at equal HBM budget (0.0000 KLD, complete denominator) with GO (>=+5% projected
  TPOT) or stop-on-futility verdict before any C++ port.'
non_goals: []
tier: local
grounded:
  at: '2026-12-02'
  blobs:
    epyc-inference-research:scripts/benchmark/moe_cache_keep_eldr.py: cf54b269ef2283c0ea18525f982d616daecd080d
    epyc-inference-research:tests/test_moe_cache_keep_eldr.py: f544367ee521a4f87182efb8988a38be9fcd52ad
---
