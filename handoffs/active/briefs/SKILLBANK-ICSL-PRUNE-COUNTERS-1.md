---
schema: epyc.brief.v1
id: SKILLBANK-ICSL-PRUNE-COUNTERS-1
box_text_sha: t:b38fb335c57608be
author: intake
written: '2026-12-17'
accepted: owner
where:
- epyc-root:handoffs/active/routing-program.md
approach: 'Add ICSL-style offered, picked, and reward counters to SkillBank (referencing icsl-skill-distill SkillStats without
  assuming unablated no-harm) and gate any actual eviction threshold on an offline A/B replay over saved orchestrator traces.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_skillbank_icsl_counters.py
new_tests:
- tests/test_skillbank_icsl_counters.py
non_goals:
- Do not mutate live SkillBank eviction rules until offline A/B clears; zero Nemotron tests.
tier: local
grounded:
  at: '2026-12-17'
  blobs:
    epyc-root:handoffs/active/routing-program.md: 217ead38db6d92e76caff4822436d0ba01e0fb42
quality_override: intake-stage4-new-box-brief
---
