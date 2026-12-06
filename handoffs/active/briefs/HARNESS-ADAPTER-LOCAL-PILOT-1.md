---
schema: epyc.brief.v1
id: HARNESS-ADAPTER-LOCAL-PILOT-1
box_text_sha: t:472bccf1c45ac75e
author: intake
written: '2026-12-06'
accepted: auto
where:
- epyc-inference-research:scripts/benchmark/
- epyc-orchestrator:src/
approach: 'Synchronous GRPO with trainer-side rescoring; screen tasks by base pass rate; temperature-only sampling; 150-task
  paired held-out readout; apply the approved go rule (>= +10 pp and paired-CI low >= +5 pp); hold the sampler and harness
  properties fixed across arms; never Qwen4 RL inside this box.

  '
acceptance: 'A pilot JSON records the paired held-out pass@1 with 95% CI, tokens and tool calls per commonly solved task,
  the complete denominator, measured seconds per step, and the projected Qwen4 120-step wall time, with the go/no-go computed
  by the approved rule: go only if the point estimate is >= +10 pp and the paired-CI lower bound is >= +5 pp on the 150 held-out
  tasks. Stop rule: stop-on-answer at the 150-task readout; stop-on-futility if fewer than 30 training tasks survive the base
  pass-rate screen. Build: experimental llama.cpp CPU build with a Q8_0 GGUF of the pilot model.'
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-inference-research:scripts/benchmark/: tree:16cf6d7b947a678d9a1454db1f683d836548b31a
    epyc-orchestrator:src/: tree:557959dae930a34450a7c10ab6d8dbab8f53f66c
---
