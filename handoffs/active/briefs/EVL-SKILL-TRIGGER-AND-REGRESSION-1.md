---
schema: epyc.brief.v1
id: EVL-SKILL-TRIGGER-AND-REGRESSION-1
box_text_sha: t:0d7d26c4342225da
author: intake
written: '2026-12-13'
accepted: owner
where:
- epyc-root:scripts/vidya/adapters/skillbank_ab.py
- epyc-root:tests/skills/test_skill_interpreters.py
approach: 'Verify headless Claude JSONL logs record invoked skill names, author a balanced trigger test suite scoring precision/recall,
  and add a small CLI appending failed trace hashes into a versioned regression table.

  '
acceptance: Skill-trigger CSV + trace scorer (reporting FP/FN for research-intake) and failure-trace-to-regression promotion
  CLI pass targeted pytest and ruff clean without Codex-specific coupling.
non_goals: []
tier: local
grounded:
  at: '2026-12-13'
  blobs:
    epyc-root:scripts/vidya/adapters/skillbank_ab.py: 4c8be5d0b69c9997595026b4593a7773594adcfc
    epyc-root:tests/skills/test_skill_interpreters.py: bc2d56670cf61f0c9af0ce5bf6e5c48e575c7d3f
---
