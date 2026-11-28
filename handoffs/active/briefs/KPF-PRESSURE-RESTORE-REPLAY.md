---
schema: epyc.brief.v1
id: KPF-PRESSURE-RESTORE-REPLAY
box_text_sha: t:7d37a877cc26bbc3
author: intake
written: '2026-11-28'
accepted: auto
where:
- epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3044.md
- epyc-llama:tools/server/server-context.cpp@b1e1864cb
approach: 'Root 1f30474ac. epyc-llama C22 tools/server/server-context.cpp::select_slot and cache_idle_slots handling; kv-cache-program
  KVU-16; prior idle-save stall intake-2809. Replay recorded return-turn timelines under identical unified KV and RAM limits,
  distinguishing save-before-purge, candidate replacement and bounded restore retry.

  Returning-turn TTFT depends on the eager idle pass, RAM cache, eligible unified capacity and target survival. W66 used split
  slots, with a different symptom.

  Pin return episodes, idle policy, cache identity and source/store. Compare baseline pass-on, baseline pass-off and candidate
  pass-off; add candidate pass-on if testing production interaction. Keep cache-disabled and split-slot controls. Hold out
  a later pressure trace. Record every attempted save/restore/retry, bytes, blocked tick, misses, p50 TTFT/p99 visible gap,
  full recomputes and total wall. Stop for no eligible failed restores or if transfer stalls erase the gain.

  '
acceptance: KPF-PRESSURE-RESTORE-REPLAY.json contains the pinned incumbent, inputs, per-item outcomes, missing cases and disposition
  under the acceptance conditions above.
non_goals: []
tier: local
grounded:
  at: '2026-11-28'
  blobs:
    epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3044.md: 456e55ac5b506cde46df3f83bc023c34000e7abf
    epyc-llama:tools/server/server-context.cpp@b1e1864cb: 3aba10bbefb6a7ae854a25a7c0b910005d2264d7
---
