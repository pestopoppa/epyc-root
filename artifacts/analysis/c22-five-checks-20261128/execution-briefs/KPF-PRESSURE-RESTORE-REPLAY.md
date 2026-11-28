---
schema: epyc.brief.v1
id: KPF-PRESSURE-RESTORE-REPLAY
box_text_sha: t:1ce09715280e2bb7
author: owner
written: '2026-11-28'
accepted: auto
where:
- epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3044.md
- epyc-root:artifacts/operator/ratify_c22_champion_20261126.json
approach: 'Find actual unified-KV plus RAM-cache returning-request failures before replay. Preserve current eager-idle ON
  and OFF controls, cache-disabled and split-slot negatives, and source continuity from historical incidents to C22. Use a
  source-bound tiny-model functional screen before any justified target replay; do not transfer tiny-model timing to the served
  model.

  '
acceptance: KPF-PRESSURE-RESTORE-REPLAY.json binds eligible original episodes and source/recipe, records baseline and candidate
  controls, restore/recompute and peer-stall outcomes or explicit missing evidence, and gives a scoped carry, stop or inconclusive
  disposition.
non_goals:
- production changes or a qualified speed/default claim from source or discovery evidence
tier: local
grounded:
  at: '2026-11-28'
  blobs:
    epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3044.md: 456e55ac5b506cde46df3f83bc023c34000e7abf
    epyc-root:artifacts/operator/ratify_c22_champion_20261126.json: cd69201c9860801c52761d1418646dd4499c8dd0
---
