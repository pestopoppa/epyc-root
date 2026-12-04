---
schema: epyc.brief.v1
id: CPU-FA-PREFETCH-AND-HEADMAJOR-KV-1
box_text_sha: t:cbb6853ff409274d
author: intake
written: '2026-12-04'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cpu/ops.cpp
approach: 'Add a prefetch-distance knob and an optional head-major KV layout to the tiled FA path, verify bit-exactness, then
  sweep threads and context on isolated cores with same-era preflight.

  '
acceptance: 'Verified: Microbench report with bit-exact parity gives per-shape (threads/ctx) isolated FA deltas for prefetch
  and head-major layout, and a keep/close verdict under the >=2% isolated / >=5% E2E rule.'
non_goals: []
tier: local
grounded:
  at: '2026-12-04'
  blobs:
    epyc-llama:ggml/src/ggml-cpu/ops.cpp: 356bc5d941d0644cc7dac999ca041e523a929ff8
---
