---
schema: epyc.brief.v1
id: UFH14-TOOLS-AA-POWER-GATE-1
box_text_sha: t:97b2c849ea2cd130
author: intake
written: '2026-12-11'
accepted: auto
where:
- epyc-inference-research:scripts/benchmark/ufh14_tools1_ab_driver.py
approach: 'Add an identical-arm rerun discordance estimator and exact binomial/McNemar sample-size threshold to the existing
  tool-cap benchmark driver so underpowered trials fail closed before claiming a tool-surface winner.

  '
acceptance: Targeted pytest on test_ufh14_tools1_ab_driver.py + ruff passes, proving driver refuses GO/DROP when n is below
  measured-discordance McNemar power floor.
non_goals:
- Do not add a new bash-only tool arm from unverified inline intake-3893, and do not hardcode vLLM/API 2-6 pp constants into
  local gates.
tier: local
grounded:
  at: '2026-12-11'
  blobs:
    epyc-inference-research:scripts/benchmark/ufh14_tools1_ab_driver.py: 40308d8e30a017f7c4369406663bc111e3b9e13c
---
