---
schema: epyc.brief.v1
id: C24-CPUSHARE-IDLE-GAP-AND-SYNC-PROBE-1
box_text_sha: t:5b09df51d887dddc
author: intake
written: '2026-12-08'
accepted: owner
where:
- epyc-root:research/deep-dives/intake-20261208-dec8/d03-reglut-cpu-expert-offload.md
- epyc-root:handoffs/active/deepseek-v41-flash-evaluation.md
approach: 'Instrument C24-MOE-CACHE-CPUSHARE-SMOKE with a 3-pair idle-gap vs continuous-CPU timing control and per-layer host-device
  sync microsecond counter; close the uncore/sync branch immediately if gap slowdown <1.05x and sync <15.5 us/layer.

  '
acceptance: Idle-gap ratio + per-layer sync us JSON receipt filed.
non_goals:
- Do not modify production serving configs or run unapproved full-scale reproductions before local smoke/KLD gates pass.
tier: terra
grounded:
  at: '2026-12-08'
  blobs:
    epyc-root:research/deep-dives/intake-20261208-dec8/d03-reglut-cpu-expert-offload.md: edd25e54030fbf4308ee6de32d2d1e5d32ac0458
    epyc-root:handoffs/active/deepseek-v41-flash-evaluation.md: 101c7e7390f762b66ffce6002cfab85c0fe9a417
---
