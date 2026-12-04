---
schema: epyc.brief.v1
id: DS41-VERIFY-0-LIVE-COST-CALIB-1
box_text_sha: t:ded62f6314061bec
author: intake
written: '2026-12-04'
accepted: owner
where:
- epyc-root:scripts/emergency_serve.py
approach: 'Execute matched depth sweeps (0 through 4 alongside draft-disabled baseline) under memory-bandwidth preflight and
  locked template dates on both CPU-only and single-GPU tracks, then log 500+ uncensored rounds to calibrate survival probabilities.

  '
acceptance: Signed calibration JSON records complete `d=0..4` + true no-spec ms tables (CV <=4%) for both CPU-only and hybrid
  recipes plus >=500-round uncensored `DS41-CONF.1` Brier/log-loss/regret report, with a clear stop-on-futility verdict for
  CPU-only speculation.
non_goals: []
tier: local
grounded:
  at: '2026-12-04'
  blobs:
    epyc-root:scripts/emergency_serve.py: 60d1f49bac4c77abf1de569fe383fcf526bb7d3e
---
