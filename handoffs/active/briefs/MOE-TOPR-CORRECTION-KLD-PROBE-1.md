---
schema: epyc.brief.v1
id: MOE-TOPR-CORRECTION-KLD-PROBE-1
box_text_sha: t:ebf068d6ffd412d3
author: intake
written: '2026-12-06'
accepted: auto
where:
- epyc-llama:ggml/src/ggml-cpu/
- epyc-inference-research:scripts/benchmark/
approach: 'CPU-only masked double mul_mat_id; fixed corpus; A/A floor first; no hybrid MI210 build unless this passes.

  '
acceptance: A KLD JSON reports r=0..3 and the threshold arm against the A/A floor with a stop-on-answer if r=3 KLD <= 0.4x
  the r=0 KLD and a stop-on-futility at the 5,120-token look if r=3 gives under 25% relative reduction.
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-llama:ggml/src/ggml-cpu/: tree:61961e7e330c5fb9c47d23e67a0810c831a1460b
    epyc-inference-research:scripts/benchmark/: tree:16cf6d7b947a678d9a1454db1f683d836548b31a
---
