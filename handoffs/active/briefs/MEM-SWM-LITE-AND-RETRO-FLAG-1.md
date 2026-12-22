---
schema: epyc.brief.v1
id: MEM-SWM-LITE-AND-RETRO-FLAG-1
box_text_sha: t:dd8a4b3848d34a45
author: intake
written: '2026-12-22'
accepted: owner
where:
- epyc-orchestrator:orchestration/repl_memory/skill_bank.py
- epyc-orchestrator:orchestration/repl_memory/skill_evolution.py
- epyc-orchestrator:orchestration/repl_memory/distillation/memory_probes.py
approach: 'Extend SkillBank behind a default-OFF feature flag to support executable Python skills with pre()/post() validation
  hooks executed inside the existing REPL sandbox. In EvolutionMonitor, replace append-only prose accumulation with byte-budgeted
  compressive updates tracking effective_from/superseded_by links and retroactively flagging affected episodic memories after
  2 confirming observations. Add held-out counterfactual and copyable-vs-induced splits in memory_probes.py, implement the
  2-hook ServeLearnBench Method adapter (context()/update() per 12-episode window obeying isolation rules), and write an offline
  learning-dynamics analyzer computing AULC_10, AUC_E, AUC_KA, and learn-vs-drop ratios.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_swm_lite_and_retro_flag.py
new_tests:
- tests/unit/test_swm_lite_and_retro_flag.py
non_goals:
- Do not build the structured software-environment map (deferred to monitor M4 until skills+facts lift is proved).
- Do not run live inference or enable SWM-lite by default in production.
tier: luna
grounded:
  at: '2026-12-22'
  blobs:
    epyc-orchestrator:orchestration/repl_memory/skill_bank.py: bd6c83585348552a7441252e078dbccbe5516584
    epyc-orchestrator:orchestration/repl_memory/skill_evolution.py: 0b70d1b6b1449513576c7bd47724b6b2539b50f4
    epyc-orchestrator:orchestration/repl_memory/distillation/memory_probes.py: ca6a9f1287d9d7bafe7412d850f5d7e3ad57c974
---
