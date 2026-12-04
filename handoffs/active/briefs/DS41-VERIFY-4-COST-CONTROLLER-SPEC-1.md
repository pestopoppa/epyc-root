---
schema: epyc.brief.v1
id: DS41-VERIFY-4-COST-CONTROLLER-SPEC-1
box_text_sha: t:2f2f998a6da34974
author: intake
written: '2026-12-04'
accepted: owner
where:
- epyc-llama:src/llama-sync-plan.h
approach: 'Write a trace-driven simulator comparing four training-free schedulers (renewal goodput with zero-depth sunk cost,
  batch-aware per-request depth, sliding-window route history, and next-layer gate probe) against static lookup tables, scoring
  only top-k recall, F1, latency overhead, and wall-time regret.

  '
acceptance: Offline controller simulation + unit tests report held-out renewal-rate throughput, p95 latency, depth-choice
  regret, and controller overhead across all 4 zero-training baselines vs corrected static SpecFit and no-spec, issuing a
  GO/NO-GO verdict before any runtime or trained-predictor work.
non_goals: []
tier: local
grounded:
  at: '2026-12-04'
  blobs:
    epyc-llama:src/llama-sync-plan.h: 9198779a1847f0cd1031d494b11b50dd08f2df85
---
