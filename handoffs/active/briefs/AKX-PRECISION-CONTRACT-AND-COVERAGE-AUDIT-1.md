---
schema: epyc.brief.v1
id: AKX-PRECISION-CONTRACT-AND-COVERAGE-AUDIT-1
box_text_sha: t:d3b06a3330fa20a6
author: intake
written: '2026-12-11'
accepted: auto
where:
- epyc-root:handoffs/active/autokernel-akx-program.md
- epyc-root:scripts/kernel/champion.py
approach: 'Audit historical receipts for precision/tolerance drift and add adversarial numeric and stream-mutation fixtures.
  Require strict pass-over-total speedup denominators and matched-precision residency disclosure without copying non-commercial
  external code.

  '
acceptance: Offline audit receipt + deterministic contract/canary fixture tests pass (rejecting altered tolerances, missing
  precision/residency witnesses, or 1.0-floored denominators) with zero loop launch.
non_goals:
- Do not lift op-ak-hold, do not launch autonomous kernel search, do not copy CC BY-NC ammo code, and do not add hardware
  GPU benchmarks here.
tier: local
grounded:
  at: '2026-12-11'
  blobs:
    epyc-root:handoffs/active/autokernel-akx-program.md: d2bc9eef4a3c4d58a84b4bad723990763e517a70
    epyc-root:scripts/kernel/champion.py: 4fe692fae00435a00db5247566ef4bd0f2599a02
---
