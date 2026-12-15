---
schema: epyc.brief.v1
id: HARNESS-KSTABLE-EARLY-STOP-1
box_text_sha: t:207df0dcbe3d6337
author: intake
written: '2026-12-15'
accepted: owner
where:
- epyc-orchestrator:src/api/routes/chat_pipeline/routing_decision.py
approach: 'Extract interwhen''s lightweight K-Stable answer-convergence stop criterion into an offline trace evaluator behind
  repl_thinking_budget and quantify token savings vs premature-exit accuracy regressions on persisted math/QA logs.

  '
acceptance: Offline K-Stable evaluator passes targeted pytest + ruff clean and files frozen trace token-savings vs accuracy
  Pareto table with GO/DROP verdict.
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-orchestrator:src/api/routes/chat_pipeline/routing_decision.py: 80cb916195ea49d1f14cc576a73ff68797bb94ce
---
