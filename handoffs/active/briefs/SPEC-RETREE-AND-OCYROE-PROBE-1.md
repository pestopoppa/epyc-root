---
schema: epyc.brief.v1
id: SPEC-RETREE-AND-OCYROE-PROBE-1
box_text_sha: t:2de9c51862aea2e0
author: intake
written: '2026-12-17'
accepted: owner
where:
- epyc-root:handoffs/active/speculative-decoding.md
approach: 'Build an offline evaluation comparing ReTree (Adamlong3/ReTree) default-off sibling-branch recovery against exact
  AK-DTREE (frozen config-keyed history, stop/syntax guards, prob floor, GDN rollback parity) and Ocyroe prefix/suffix LSE
  masks in a microprobe.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_retree_ocyroe_probe.py
new_tests:
- tests/test_retree_ocyroe_probe.py
non_goals:
- Do not assume target equivalence or rely on unanchored Ocyroe PDF speedups.
tier: local
grounded:
  at: '2026-12-17'
  blobs:
    epyc-root:handoffs/active/speculative-decoding.md: 35e151a3b13a51fb86369e47c1a81e687d6c243b
quality_override: intake-stage4-new-box-brief
---
