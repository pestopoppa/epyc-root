---
schema: epyc.brief.v1
id: HARNESS-ADAPTER-QWEN4-OWN-RL-EXPLORE-1
box_text_sha: t:4f8de13eaced484b
author: intake
written: '2026-12-06'
accepted: auto
where:
- epyc-inference-research:scripts/benchmark/
- epyc-orchestrator:src/
approach: 'Projection only: take seconds-per-step from the pilot, the Qwen4 rollout rate at 32K from the np curve (SPEC-NP-ONOFF-CURVE-1)
  and the sampler from HARNESS-QWEN4-SAMPLER-AB-1; no Qwen4 training step in this box.

  '
acceptance: 'A feasibility note with the measured per-step time and the projected 120-step wall time is recorded in the handoff.
  Stop rule: stop-on-answer when the projection is recorded; stop-on-futility if the projected 120-step wall time exceeds
  two weeks, in which case no run is scoped. Build: the Qwen4-35B-A3B Q8_0 serving build timed in SPEC-NP-ONOFF-CURVE-1.'
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-inference-research:scripts/benchmark/: tree:16cf6d7b947a678d9a1454db1f683d836548b31a
    epyc-orchestrator:src/: tree:557959dae930a34450a7c10ab6d8dbab8f53f66c
---
