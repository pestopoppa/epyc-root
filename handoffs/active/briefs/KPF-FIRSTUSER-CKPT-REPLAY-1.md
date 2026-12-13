---
schema: epyc.brief.v1
id: KPF-FIRSTUSER-CKPT-REPLAY-1
box_text_sha: t:82d1f388a7983269
author: intake
written: '2026-12-13'
accepted: owner
where:
- epyc-llama:tools/server/server-context.cpp
approach: 'Launch an 8-slot two-wave server trace sharing a system prompt to observe whether wave two recomputes prefix tokens;
  if confirmed, merge the upstream checkpoint offset fix cleanly around our custom fork slot logic.

  '
acceptance: np=8 shared-system-prompt 2-wave replay measures cache_n misses on v13.1; if >0, ported first-user + pre-batch
  prompt-end checkpoint fix clears 5/5 hits and KPF regression tests.
non_goals: []
tier: local
grounded:
  at: '2026-12-13'
  blobs:
    epyc-llama:tools/server/server-context.cpp: 7937f1c1985574e9e3869875e281ab02c13a3361
---
