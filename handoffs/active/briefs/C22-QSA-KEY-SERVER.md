---
schema: epyc.brief.v1
id: C22-QSA-KEY-SERVER
box_text_sha: t:fe356424e777b0c4
author: owner
written: '2026-11-29'
accepted: owner
where:
- epyc-root:artifacts/analysis/v11-currentboot-20261128/CPU-QSA-KEY-LIVE-R2.md
approach: 'Compare stock C22 with one diagnostic image OFF, then OFF with ON on that same image. Require exact frozen greedy
  IDs plus actual queue/epoch/view publication, retained-prefix reuse after rejection and same-slot epoch reset. A declined
  cache or missing real scheduler coverage cannot pass on output parity.

  '
acceptance: python3 -I -B /mnt/raid0/llm/tmp/v11-native-matrix-packet-20261128/perf20-screen/qsa-key-live-server-oracle-PROPOSED/row_job.py
  --verify
non_goals:
- No timing, accepted-work, production or signed matrix qualification from six fixed responses.
tier: sol
grounded:
  at: '2026-11-29'
  blobs:
    epyc-root:artifacts/analysis/v11-currentboot-20261128/CPU-QSA-KEY-LIVE-R2.md: b5179da58d07f56a66d7cbd770c68d1f7df59683
---
