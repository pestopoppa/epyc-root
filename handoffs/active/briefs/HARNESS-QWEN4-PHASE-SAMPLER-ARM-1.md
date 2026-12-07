---
schema: epyc.brief.v1
id: HARNESS-QWEN4-PHASE-SAMPLER-ARM-1
box_text_sha: t:4a58a391fe963345
author: intake
written: '2026-12-07'
accepted: auto
where:
- epyc-root:handoffs/active/harness-program.md
approach: 'Plug the new phase-switching arm into the existing sampler A/B runner once bring-up and seam prerequisites close;
  keep top_p, top_k, min_p, prompts, and 3 seeds identical across arms, log every reasoning-tag transition and timeout/cap
  hit, screen 48 long tasks first to prune looping arms, then finish surviving arms on the held-out suite separately per device.

  '
acceptance: Paired JSON receipt on MI210 and CPU (separately reported) compares phase-aware vs flat 0.6 and 1.0 with paired
  intervals, complete failure/cap/loop denominators, and predeclared GO/DROP verdict (drop if hang > 10% at 48-task screen
  or < 3 pp gain without loop reduction).
non_goals: []
tier: local
grounded:
  at: '2026-12-07'
  blobs:
    epyc-root:handoffs/active/harness-program.md: d3894f87593f0bdec87ac4074b44801ebcde60f0
---
