---
schema: epyc.brief.v1
id: TPOOL-NSEQ-GUARD-1
box_text_sha: t:e33ba8e9247499a3
author: intake
written: '2026-12-14'
accepted: owner
where:
- epyc-llama:src/llama-context.cpp
approach: 'Apply upstream single-token-per-sequence threadpool predicate in llama-context.cpp so concurrent multi-slot decode
  stays on decode worker threads when split prefill/decode counts are configured, with targeted test coverage.

  '
acceptance: Patched v13.1 builds cleanly and passes multi-sequence threadpool routing unit tests under split -t != -tb with
  zero regression on existing -t == -tb recipes.
non_goals: []
tier: local
grounded:
  at: '2026-12-14'
  blobs:
    epyc-llama:src/llama-context.cpp: b357f18450f18019b0b4da14a04b2481477f17c1
---
