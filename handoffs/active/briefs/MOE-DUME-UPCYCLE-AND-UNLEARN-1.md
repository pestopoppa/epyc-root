---
schema: epyc.brief.v1
id: MOE-DUME-UPCYCLE-AND-UNLEARN-1
box_text_sha: t:c435bf24cddf25ae
author: intake
written: '2026-12-15'
accepted: owner
where:
- epyc-llama:tools/quantize/quantize.cpp
approach: 'Fit closed-form ridge routers on compatible Llama3-3B experts on disjoint splits, benchmark against dense/averaging/random/oracle
  baselines, and explicitly test incremental expert add/remove subtraction error and feature-space invalidation.

  '
acceptance: Disjoint-split DUME evaluation and incremental add/remove order-control tests pass cleanly and file GO/DROP before
  any GGUF conversion.
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-llama:tools/quantize/quantize.cpp: 15ef64c4b0edc8ab0934277df3f7f449aa0861d9
---
