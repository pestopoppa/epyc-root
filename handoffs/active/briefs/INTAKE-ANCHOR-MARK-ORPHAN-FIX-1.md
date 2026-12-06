---
schema: epyc.brief.v1
id: INTAKE-ANCHOR-MARK-ORPHAN-FIX-1
box_text_sha: t:8a9618d23e50c4db
author: intake
written: '2026-12-06'
accepted: auto
where:
- epyc-root:.claude/skills/research-intake/scripts/validate_intake.py::write_anchor_marks
- epyc-root:.claude/skills/research-intake/scripts/tests/test_anchor_gates.py
approach: 'Delete block-style mark children (more-indented lines) before inserting the flow-style mark; add a regression fixture;
  memoise extraction per raw artifact and index the sha back-fill by (entry, index).

  '
acceptance: A new test in test_anchor_gates.py writes marks over a block-style anchor_mark and the result parses with zero
  duplicate keys and no orphan lines, and a full --check-anchors --write-marks run on a copy of research/intake_index.yaml
  leaves validate_intake.sh at exit 0 with no line changes outside the rewritten marks.
new_tests:
- .claude/skills/research-intake/scripts/tests/test_anchor_gates.py
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-root:.claude/skills/research-intake/scripts/validate_intake.py: db768b9a5d1991e468e18390f31f73aa44a9126d
    epyc-root:.claude/skills/research-intake/scripts/tests/test_anchor_gates.py: 7ae59015f011d8e8f9bfa0e983e087e6b424f6c5
---
