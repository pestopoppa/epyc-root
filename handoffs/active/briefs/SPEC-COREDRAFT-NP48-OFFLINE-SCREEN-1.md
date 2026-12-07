---
schema: epyc.brief.v1
id: SPEC-COREDRAFT-NP48-OFFLINE-SCREEN-1
box_text_sha: t:492a9db000488cd7
author: intake
written: '2026-12-07'
accepted: auto
where:
- epyc-root:handoffs/active/speculative-decoding.md
approach: 'Code the Dinkelbach fractional optimizer in a small standalone script with an explicit lower-bound latency floor
  guard that eliminates the degenerate step-size counterexample proven in D08; calibrate affine batch latency on training
  traces, evaluate predicted net tok/s on held-out np=4/8 MI210 and CPU traces against fixed-depth/p_min baselines, and abort
  live integration below +5%.

  '
acceptance: Unit tests verify floor-guarded solver optimality and < 50 us per-step runtime, and offline replay JSON on held-out
  trace splits reports predicted throughput delta vs incumbent with predeclared GO/DROP rule (prototype live server hook only
  if >= 5% net gain after solver overhead).
non_goals: []
tier: local
grounded:
  at: '2026-12-07'
  blobs:
    epyc-root:handoffs/active/speculative-decoding.md: dbc2a28373b49116f5cf5dc36222061c4f930712
---
