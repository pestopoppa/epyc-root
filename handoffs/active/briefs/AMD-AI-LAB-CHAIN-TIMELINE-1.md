---
schema: epyc.brief.v1
id: AMD-AI-LAB-CHAIN-TIMELINE-1
box_text_sha: t:478b0b99ebde38a7
author: intake
written: '2026-12-06'
accepted: owner
where:
- epyc-root:data/serving_scoreboard.json
- epyc-root:dashboard/static/amd-ai-lab/app.js
- epyc-root:scripts/dashboard/export_amd_ai_lab.py
approach: 'Add the optional field to the scoreboard (internal trace paths under `internal`, stripped on export); render a
  static SVG under the lever row; measured values only.

  '
acceptance: At least one lever row (Wave 5 Ink2) renders a before/after strip whose saved_us equals the measured GPU-ms delta
  of that row from its preserved trace pair, the export round-trips through export_amd_ai_lab.py, and no strip contains gap
  or prologue segments.
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-root:data/serving_scoreboard.json: 60508ed495a4d55ac35874126d2ab7caeeb48028
    epyc-root:dashboard/static/amd-ai-lab/app.js: 3784c096ca9826b655ba9cc64a012ca9f4968629
    epyc-root:scripts/dashboard/export_amd_ai_lab.py: 2aa04fee34da0fcd08948744373a331c67a8510d
---
