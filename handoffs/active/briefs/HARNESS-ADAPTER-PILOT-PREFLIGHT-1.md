---
schema: epyc.brief.v1
id: HARNESS-ADAPTER-PILOT-PREFLIGHT-1
box_text_sha: t:ef2b05a744c0a6b0
author: intake
written: '2026-12-06'
accepted: auto
where:
- epyc-inference-research:scripts/benchmark/
- epyc-orchestrator:src/
approach: 'Use an experimental llama.cpp CPU build (never the frozen v11 store) and an isolated ROCm venv; capture rollouts
  in TrainingTrace shape; rescore the same tokens on the MI210; report drift and adapter-swap time; stop before any training
  step.

  '
acceptance: 'A preflight JSON records load success on both devices, a TrainingTrace sample with token ids and logprobs, the
  per-token |dlogp| drift distribution (mean, p99, max) on >=20 fixed prompts with a complete denominator, and the measured
  seconds per adapter update for the chosen delivery path. Stop rule: stop-on-answer when the preflight JSON is complete on
  both devices; stop-on-futility if the model cannot load on either device or llama-server cannot return token ids with logprobs;
  no training step runs in this box.'
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-inference-research:scripts/benchmark/: tree:16cf6d7b947a678d9a1454db1f683d836548b31a
    epyc-orchestrator:src/: tree:557959dae930a34450a7c10ab6d8dbab8f53f66c
---
