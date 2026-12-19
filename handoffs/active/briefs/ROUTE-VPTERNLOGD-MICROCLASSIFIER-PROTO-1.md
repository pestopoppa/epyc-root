---
schema: epyc.brief.v1
id: ROUTE-VPTERNLOGD-MICROCLASSIFIER-PROTO-1
box_text_sha: t:c96ffd3f92f741ad
author: intake
written: '2026-12-19'
accepted: owner
where:
- epyc-root:handoffs/active/routing-program.md
approach: 'Port export_imm8 truth tables to an AVX-512 vpternlogd kernel, patch the two layers.py defects, prove parity by
  enumerating every input, then time it against the current rule baseline on frozen telemetry.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_vpternlogd_microclassifier.py
new_tests:
- tests/test_vpternlogd_microclassifier.py
non_goals:
- Do not change live routing.
tier: local
grounded:
  at: '2026-12-19'
  blobs:
    epyc-root:handoffs/active/routing-program.md: 2dd0a51e34ceb67011a44ee1ba13d6aac2a0907d
---
