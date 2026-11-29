---
schema: epyc.brief.v1
id: C22-I8PC-STAGE-TIMING
box_text_sha: t:82f742e5b07c71e4
author: owner
written: '2026-11-29'
accepted: owner
where:
- epyc-root:artifacts/analysis/v11-currentboot-20261128/I8PC-STAGE-CPU-BUILD-RECEIPT.json
approach: 'Compare both full incumbent launches with direct staging on six retained shapes, one warm nonblocking stream and
  identical F16 destination/allocation obligations. Preserve original pack partition, exact bytes and guards, fixed A/A and
  reversed pairs; bind strict compact exposure and report local times separately from conditional sensitivity.

  '
acceptance: /usr/bin/python3 -I -B /mnt/raid0/llm/tmp/v11-native-matrix-packet-20261128/perf20-screen/perf20-c22-i8pc-f16-stage-timing-20261129/row_job.py
  --complete
non_goals:
- No serving route, GEMM/model timing, production promotion or served throughput claim.
tier: sol
grounded:
  at: '2026-11-29'
  blobs:
    epyc-root:artifacts/analysis/v11-currentboot-20261128/I8PC-STAGE-CPU-BUILD-RECEIPT.json: 60ba3246a3cf23cbe6a7958e97c20209dfc51ea3
---
