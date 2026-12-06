---
schema: epyc.brief.v1
id: SPEC-VERIFY-CPU-SAMPLER-TIMING-1
box_text_sha: t:d9995df398e592a2
author: intake
written: '2026-12-06'
accepted: auto
where:
- epyc-llama:tools/server/server-context.cpp
- epyc-inference-research:scripts/benchmark/
approach: 'Instrument or trace the existing served path; no kernel change; stop rule <1% closes; a GPU exact-sampler port
  stays a monitor until >=3%.

  '
acceptance: 'A timing JSON reports sampler us and logits D2H us per verify step as a percentage of step time for both configurations
  with n stated, and closes as knowledge-only if the total is below 1% of the step. Stop rule: stop-on-answer when both configurations
  have a timing with n stated; stop-on-futility is the under-1% close.'
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-llama:tools/server/server-context.cpp: 8ca680bd675a1f07a79d3610dea689a3305da28e
    epyc-inference-research:scripts/benchmark/: tree:16cf6d7b947a678d9a1454db1f683d836548b31a
---
