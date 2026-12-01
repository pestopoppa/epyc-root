---
schema: epyc.brief.v1
id: AKX-QD-NICHE-ARCHIVE-1
box_text_sha: t:732b3cb1229e014e
author: intake
written: '2026-12-01'
accepted: auto
where:
- epyc-root:handoffs/active/autokernel-akx-program.md
approach: 'Build a deterministic offline MAP-Elites niche-archive scorer and replay it over retained C26/C27 campaign artifacts.

  '
acceptance: Unit tests + replay over retained data/c26-campaign-20261130 logs pass cleanly, emit niche-level elite table distinguishing
  MI210 vs Zen 5 and short vs 32K context winners, and verify zero AGPL-3.0 code copied from codegraff.
non_goals: []
tier: local
grounded:
  at: '2026-12-01'
  blobs:
    epyc-root:handoffs/active/autokernel-akx-program.md: 5cf01773981ed991b12eba51a3bc1d4bb7d8b285
---
