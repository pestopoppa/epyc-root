---
schema: epyc.brief.v1
id: V141-JEPA-SWM-RETRIEVAL-AB-FLIP-1
box_text_sha: t:92ae397200cbc631
author: intake
written: '2026-12-26'
accepted: owner
where:
- epyc-root:handoffs/active/memory-program.md
- epyc-orchestrator:orchestration/repl_memory/swm_lite.py@a1500e2d0
- epyc-orchestrator:orchestration/repl_memory/skill_bank.py@a1500e2d0
- epyc-orchestrator:src/features.py@a1500e2d0
approach: '1) Once warm-fleet AutoPilot resumes post-v14, run a pre-registered three-arm online shadow/A-B comparison contrasting
  no-memory control (UTM-M9), baseline cosine retrieval, and the wired permanent JEPA reranker.

  2) Compare paired task success, retrieval precision, and wall-clock overhead across frozen traffic slices with bootstrap
  confidence bounds.

  3) Flip ORCHESTRATOR_JEPA_SWM_RETRIEVAL to enabled by default on a clean win, or archive a KEEP_OFF verdict without leaving
  the wired checkpoint orphaned.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_jepa_swm_retrieval_ab_flip.py
new_tests:
- tests/unit/test_jepa_swm_retrieval_ab_flip.py
non_goals:
- Do not run live multi-tier traffic before the v14 epyc-web serving matrix sprint finishes or wire heavy-SIGReg weights into
  escalation.
tier: sol
grounded:
  at: '2026-12-26'
  blobs:
    epyc-root:handoffs/active/memory-program.md: 3aa91f29c6c441da5f875da0f625bdef2361fd59
    epyc-orchestrator:orchestration/repl_memory/swm_lite.py@a1500e2d0: 9ee09d48b59b4d970deb53d25885eb55c0f07b56
    epyc-orchestrator:orchestration/repl_memory/skill_bank.py@a1500e2d0: 5879ee1084e075631d86740547ff60ace3acadfb
    epyc-orchestrator:src/features.py@a1500e2d0: c773c348ce00122a3dd6e6572c68e7fead1582da
---
