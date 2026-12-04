---
schema: epyc.brief.v1
id: ROUTING-EMEANS-SPHERICAL-AB-1
box_text_sha: t:f19e129b005f91f3
author: intake
written: '2026-12-04'
accepted: owner
where:
- epyc-orchestrator:orchestration/repl_memory/routing_graph.py
- epyc-orchestrator:tests/
approach: 'Add a clustering-backend switch to routing_graph.py, vendor NumpyEmeans spherical, and replay held-out routing
  decisions with both backends over 5 seeds.

  '
acceptance: 'Verified: Offline report over 5 seeds per arm gives held-out routing replay accuracy, cosine purity and runtime
  for spherical e-means vs MiniBatchKMeans with an A/A floor, and a keep/close verdict (embedders unchanged).'
non_goals: []
tier: local
grounded:
  at: '2026-12-04'
  blobs:
    epyc-orchestrator:orchestration/repl_memory/routing_graph.py: 2f9b4edeee1ba936b2a732e90829f4de0e568207
    epyc-orchestrator:tests/: tree:7c042ab999bd5e885f2abedeb93127967782b5e4
---
