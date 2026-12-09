---
schema: epyc.brief.v1
id: HARNESS-LOWBIT-TRACE-CENSUS-1
box_text_sha: t:cfb0c7a7b05ed266
author: intake
written: '2026-12-09'
accepted: auto
where:
- epyc-root:handoffs/active/harness-program.md
- epyc-root:research/deep-dives/intake-20261209-dec9/d05-think-budget-and-lowbit-reasoning.md
- epyc-root:research/deep-dives/intake-20261209-dec9/w2c-lowbit-reasoning-and-budget.md
approach: 'Parse existing saved reasoning outputs across weight-only GGUF quants with zero GPU or CPU inference spend to determine
  whether terminator delay or n-gram looping occurs locally before touching live sampler hooks.

  '
acceptance: Offline census JSON receipt filed with per-quant non-termination rate, CTIR, path-finding vs commitment failure
  split, and GO/STOP verdict gating any live CAL48 Think-Budget/No-Rep/s1-cap A/B.
non_goals:
- Do not run live inference sweeps or modify production sampler configs until the census returns GO.
tier: terra
grounded:
  at: '2026-12-09'
  blobs:
    epyc-root:handoffs/active/harness-program.md: 150a347599a623ce17f25d822597f51a2f838ccb
    epyc-root:research/deep-dives/intake-20261209-dec9/d05-think-budget-and-lowbit-reasoning.md: aff94bfebb346838e62511752382ae4201a3b1c4
    epyc-root:research/deep-dives/intake-20261209-dec9/w2c-lowbit-reasoning-and-budget.md: 54f6764f226725b0cdde7036dfe58c591b007ad0
---
