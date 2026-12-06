---
schema: epyc.brief.v1
id: EV-TTC-ADOPTION-RECEIPT-1
box_text_sha: t:3f8bd33eb4311404
author: intake
written: '2026-12-06'
accepted: auto
where:
- epyc-inference-research:scripts/benchmark
approach: 'The Looped-Qwen4 claim rests on 60-problem slices where a rerun of the same config moves by several problems; the
  475-problem rebuttal finds no difference and 2x the time. At the rebuttal''s discordance rate about 380 paired items are
  needed to see +5 points at 80% power. The lane''s greedy-noise receipt covers device and sampling fields, not paired n,
  identity arms or truncation strata.

  '
acceptance: the receipt schema and scorer reject a claim missing any of the four fields in a unit test, the calculator returns
  the paired n for a given discordance rate and effect, and the worked example reproduces the public rebuttal counts (368
  vs 368 solved of 475, 22 gained and 22 lost) from its traces.
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-inference-research:scripts/benchmark: tree:16cf6d7b947a678d9a1454db1f683d836548b31a
---
