---
schema: epyc.brief.v1
id: AMD-AI-LAB-EXPORTER-LEVER-DRIFT-1
box_text_sha: t:bc0ccaac7873172d
author: intake
written: '2026-12-06'
accepted: auto
where:
- epyc-root:data/serving_scoreboard.json
- epyc-root:scripts/dashboard/export_amd_ai_lab.py
- epyc-root:scripts/dashboard/tests/
approach: 'Diff catalog levers/eras against the scoreboard, back-fill the 20 missing levers and 6 eras into the scoreboard,
  re-export, and add a count-drift test.

  '
acceptance: Running export_amd_ai_lab.py reproduces catalog.json with 28 levers and 12 eras (no lever lost), and a new test
  fails on any lever/era count drift between data/serving_scoreboard.json and the exported catalog.
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-root:data/serving_scoreboard.json: 60508ed495a4d55ac35874126d2ab7caeeb48028
    epyc-root:scripts/dashboard/export_amd_ai_lab.py: 2aa04fee34da0fcd08948744373a331c67a8510d
    epyc-root:scripts/dashboard/tests/: tree:54d63595aad9613972a1cd9625b361d47becde5f
---
