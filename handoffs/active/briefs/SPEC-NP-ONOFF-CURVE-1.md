---
schema: epyc.brief.v1
id: SPEC-NP-ONOFF-CURVE-1
box_text_sha: t:6d64b30fa2ef01a3
author: intake
written: '2026-12-06'
accepted: auto
where:
- epyc-inference-research:scripts/benchmark/bench_sweep_spec_params.sh
approach: 'JS2 switches speculation off above a load threshold; its released code uses a manual threshold (default 64) rather
  than a profiler. Lane data has np=4 confidence-budget arms at 0.968-0.982x of the best baseline and Wave 31 non-spec step
  times, but no spec-on/off pair per np. One curve per model replaces a controller if the crossover is clean. Record the 32K-context
  aggregate rate per np as well; the harness-adapter projection (HARNESS-ADAPTER-QWEN4-OWN-RL-EXPLORE-1) reads it.

  '
acceptance: 'a JSON receipt holds paired ABBA spec-on and spec-off aggregate tok/s, p50 and p95 inter-token latency and acceptance
  at each np for both models on one frozen greedy request set, and states the crossover np per model or that speculation wins
  at every measured np. Stop rule: model Qwen3.8-27B Q8_0 + DFlash2, Qwen4-35B-A3B Q8_0 + MTP · build Super-Champion 97163a1a5
  · metric aggregate tok/s ratio on/off (higher) · question: at which np does speculation stop paying · effect vs error: np=4
  arms sit 2-3% under baseline, so require a ratio outside 1.00 +/- 2x ABBA spread · checkpoints: np 1, 4, 8 first, then 2
  and 6 only if the sign changes between neighbours · stop on answer: same sign at 1, 4 and 8 closes the curve · futility:
  stop a model whose ratio is within spread at all three'
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-inference-research:scripts/benchmark/bench_sweep_spec_params.sh: faea836860454ec6009356118abd74129d34d368
---
