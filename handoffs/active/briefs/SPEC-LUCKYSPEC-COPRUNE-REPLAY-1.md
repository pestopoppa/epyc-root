---
schema: epyc.brief.v1
id: SPEC-LUCKYSPEC-COPRUNE-REPLAY-1
box_text_sha: t:75a11851743bf3ad
author: intake
written: '2026-12-17'
accepted: owner
where:
- epyc-root:handoffs/active/speculative-decoding.md
approach: 'Run offline Qwen4/DS41F router-union replay comparing unpruned target, core-only CoPrune, and residency-aware CoPrune-Cost
  arms (logging unique experts, DDR/HBM/PCIe bytes, CPU experts, full-denominator task changes); keep DriftGuard isolated
  and default-off.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_luckyspec_coprune_replay.py
new_tests:
- tests/test_luckyspec_coprune_replay.py
non_goals:
- Do not enable approximate DriftGuard acceptance without separate held-out JSON/code gates.
tier: local
grounded:
  at: '2026-12-17'
  blobs:
    epyc-root:handoffs/active/speculative-decoding.md: 35e151a3b13a51fb86369e47c1a81e687d6c243b
quality_override: intake-stage4-new-box-brief
---
