---
schema: epyc.brief.v1
id: HARNESS-QWEN4-SAMPLER-AB-1
box_text_sha: t:24452fdb1dc8af89
author: intake
written: '2026-12-06'
accepted: auto
where:
- epyc-orchestrator:src
approach: 'The public harness board shows one harness that hardcodes temperature 0.2 hanging on Qwen4 (16 of 48 long calls
  against 2 of 48 at 1.0); the official card recommends temperature 1.0 with min_p 0; a social post recommends min_p 0.05-0.15
  without measurements; a blog reports a template error on a bare reasoning-off request. Lane worker sampling today is temperature
  0.3 on Qwen3.x. The low-temperature arm is a known-bad control. The winning setting is the sampler the harness-adapter boxes
  use for any Qwen4 rollout.

  '
acceptance: 'a JSON receipt records the temperature seen in the request tap for a 10-turn session, the HTTP status and output
  of a bare reasoning-off request on the Qwen4 template, and per arm the resolved rate with a paired interval, the hang rate
  (call past 600 s or 30k tokens), mean output tokens and wall-clock on the same tasks, with a default sampler chosen or the
  official one kept. Stop rule: model Qwen4-35B-A3B Q8_0 · build the bring-up build · metric resolved rate (higher) and hang
  rate (lower) · question: which sampler should the Qwen4 slot default to · effect vs error: at 198 tasks x 3 attempts the
  interval is about +/- 6.7 points, so only gaps above about 9 points are resolved; the hang-rate contrast (about 33% vs 4%)
  is resolved by 48 long calls per arm · checkpoints: hang-rate screen on 48 long tasks for all 6 arms, then the full suite
  for the surviving arms · stop on answer: drop any arm with hang rate above 10% at the screen · futility: if the two min_p
  arms differ by < 3 points at 100 tasks keep min_p 0'
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-orchestrator:src: tree:557959dae930a34450a7c10ab6d8dbab8f53f66c
---
