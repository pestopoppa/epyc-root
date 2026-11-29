---
schema: epyc.brief.v1
id: PERF20-C22-RF7-PREC0-TAIL
box_text_sha: t:200b6ca636e5f7e1
author: owner
written: '2026-11-29'
accepted: owner
where:
- epyc-root:docs/reports/perf20-c22-rf7-correctness-20261129.md
- epyc-root:artifacts/analysis/v11-currentboot-20261128/perf20-screen/rf7-ce6-attempts/README.md
approach: >
  Run a separate 32K width-eight PREC0 readiness singleton under the ordinary publisher and exclusive MI210 grant.
  Preserve its exact live route and retirement. Use the same sealed test image to run each historical header independently
  as three fresh processes in OFF_A, OFF_B and PREC0 order, under suite seed 42 with the same singleton index.
  Both incumbents must pass the unchanged reference. Require exact geometry, artifact linkage and live process receipts.
  Capture verified numeric failures as scoped counterexamples and stop on a technical, control or custody failure.
acceptance: /usr/bin/python3 -I -B /mnt/raid0/llm/tmp/v11-native-matrix-packet-20261128/perf20-screen/rf7-prec0-eightcase-r2-keeper-20261129/check_complete.py
non_goals:
- No timing, broader numeric qualification, threshold change, reboot or production fold.
tier: terra
grounded:
  at: '2026-11-29'
  blobs:
    epyc-root:docs/reports/perf20-c22-rf7-correctness-20261129.md: d0da4f2ef4991ebb4e83a492cddf62970adb6b83
    epyc-root:artifacts/analysis/v11-currentboot-20261128/perf20-screen/rf7-ce6-attempts/README.md: fde07c39e6b8dd20117c873cae44930ef217fdac
---
