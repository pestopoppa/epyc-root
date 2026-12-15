---
schema: epyc.brief.v1
id: ROUTE-PANDORA-VOI-REPLAY-1
box_text_sha: t:6775dad707403637
author: intake
written: '2026-12-15'
accepted: owner
where:
- epyc-orchestrator:src/api/routes/chat_pipeline/routing_decision.py
approach: 'Fit per-route Gaussian residuals mapping cheap Venn/episodic scores to costly typed-sidecar outcomes on persisted
  routing logs, compute reservation-price VoI decisions across cost ratios, and compare against URE-1 conformal abstention
  offline.

  '
acceptance: Offline VoI replay passes targeted pytest + ruff clean and files regret-vs-inspection-cost curves across >=3 cost
  levels plus URE-1 abstention-precision verdict.
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-orchestrator:src/api/routes/chat_pipeline/routing_decision.py: 80cb916195ea49d1f14cc576a73ff68797bb94ce
---
