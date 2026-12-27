---
schema: epyc.brief.v1
id: MEM-TMEM-SUPERSESSION-AND-CONFIDENCE-1
box_text_sha: t:6e87bec28f96dc07
author: intake
written: '2026-12-27'
accepted: owner
where:
- epyc-root:handoffs/active/memory-program.md
- epyc-orchestrator:orchestration/repl_memory/skill_evolution.py@ac86af640
- epyc-orchestrator:src/retrieval/kb_rag.py@ac86af640
- epyc-root:research/deep-dives/intake-20261227-dec27/k0_tmem.md
approach: '1) Wrap CompressiveRuleStore with a scoped slot-lineage index keying facts by entity, predicate, type, and validity
  scope so updates emit explicit confirm, coexist, or supersede links without deleting history.

  2) Attach a lightweight claim-family validity filter to kb_rag search results and add a dev-calibrated four-factor confidence
  scorer compatible with JEPA candidate ranking.

  3) Validate deterministic zero-false-supersession unit fixtures on 60 chronological microhistories, then run a 60-item paired
  local evaluation across both reader models at matched token budgets.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_mem_tmem_supersession.py
new_tests:
- tests/unit/test_mem_tmem_supersession.py
non_goals:
- Do not depend on external hosted API backbones or suppress valid coexisting scoped/historical facts.
tier: sol
grounded:
  at: '2026-12-27'
  blobs:
    epyc-root:handoffs/active/memory-program.md: d50ad96f45dae70e237a4b7ad8bbdb461eb4992a
    epyc-orchestrator:orchestration/repl_memory/skill_evolution.py@ac86af640: 464370070c8d3c635e42daf502bb33195a4b18c5
    epyc-orchestrator:src/retrieval/kb_rag.py@ac86af640: b75b334920a4a6e38783bec99a5ab89385a57896
    epyc-root:research/deep-dives/intake-20261227-dec27/k0_tmem.md: ace13db644d0fb28f20657fc8b482653e29749f7
---
