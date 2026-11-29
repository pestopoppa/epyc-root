---
schema: epyc.brief.v1
id: PERF20-C22-RF7-PREC0-FULL
box_text_sha: t:23c3692fd4f2d267
author: owner
written: '2026-11-29'
accepted: owner
where:
- epyc-root:docs/reports/perf20-c22-rf7-correctness-20261129.md
- epyc-root:artifacts/analysis/v11-currentboot-20261128/perf20-screen/rf7-ce6-attempts/README.md
approach: 'Select the same 102-occurrence frozen C22 GQA operator inventory used in
  the complete PREC2 experiment. Run one independent PREC0 readiness singleton, then
  three fresh OFF, RF1 and PREC0 processes with seed 42 and the frozen selector. Keep
  exact source and live artifact, exclusive GPU and CPU mask, positive process-level
  route and captured PID/birth retirement. Retain every result, report complete finite
  or nonfinite failures with both controls passing, and classify control failure and
  partial evidence separately. Verify source, raw arm receipt and retirement hashes
  before rolling up the explicit verdict.

  '
acceptance: /usr/bin/python3 -I -B /mnt/raid0/llm/tmp/v11-native-matrix-packet-20261128/perf20-screen/rf7-prec0-full-oracle-r3-keeper-20261129/check_complete.py
non_goals:
- No served timing, production fold, new numerical rule, per-occurrence route assertion
  or 128K coverage.
tier: terra
grounded:
  at: '2026-11-29'
  blobs:
    epyc-root:docs/reports/perf20-c22-rf7-correctness-20261129.md: d0da4f2ef4991ebb4e83a492cddf62970adb6b83
    epyc-root:artifacts/analysis/v11-currentboot-20261128/perf20-screen/rf7-ce6-attempts/README.md: fde07c39e6b8dd20117c873cae44930ef217fdac
---
