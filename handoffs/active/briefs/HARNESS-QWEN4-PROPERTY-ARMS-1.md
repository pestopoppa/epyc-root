---
schema: epyc.brief.v1
id: HARNESS-QWEN4-PROPERTY-ARMS-1
box_text_sha: t:f122a524bf8c7b19
author: intake
written: '2026-12-06'
accepted: auto
where:
- epyc-orchestrator:src
approach: 'On the public board Qwen4''s harness order barely correlates with other models'' (0.05), and the harnesses differ
  in tool count, edit format, compaction and reasoning replay. Only the temperature effect is documented as causal there.
  These arms test the three properties our shell can change, on tasks the client spike already freezes.

  '
acceptance: 'a JSON receipt holds resolved rate and tool-call validity per arm on the frozen spike tasks with 3 seeds, paired
  by task, and names any property that moves the resolved rate by more than 20 points for extension to at least 30 tasks.
  Stop rule: model Qwen4-35B-A3B Q8_0 · build as the spike · metric resolved rate and tool-call validity (higher) · question:
  does any single harness property matter on Qwen4 · effect vs error: 8-10 tasks x 3 seeds only resolves gaps above about
  20 points · checkpoints: after each property · stop on answer: a property under 20 points is closed · futility: none'
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-orchestrator:src: tree:557959dae930a34450a7c10ab6d8dbab8f53f66c
---
