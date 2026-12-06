---
schema: epyc.brief.v1
id: HIP-GRAPH-REUSE-TAIL-PROBE-1
box_text_sha: t:15c733af5947c748
author: intake
written: '2026-12-06'
accepted: auto
where:
- epyc-llama:src/llama-context.cpp
approach: 'Wave 31 found reuse breaks at llama-context.cpp:1850 and llama-graph.h:865-935 when the active slot count changes
  (progress/2026-12/2026-12-05-s1.md:L46). Two earlier pool attempts regressed np=4. This probe only counts and times: host
  counters per step, no new pool. The tail share decides between a narrow N-to-1 promotion and the keyed cache in the gated
  design box.

  '
acceptance: 'a JSON receipt lists per-step active slot count, graph reused yes/no and step time for one np=4 and one np=8
  burst on Qwen3.8-27B with DFlash2 and on Qwen4-35B-A3B without speculation, gives the wall-time share of post-change steps
  and of one-slot steps, and records the paired step time of the one-slot tail with and without np=1 graph promotion, with
  a verdict: promote, key the cache, or close below 5% of wall time. Stop rule: model Qwen3.8-27B Q8_0 + DFlash2 and Qwen4-35B-A3B
  Q8_0 · build Super-Champion 97163a1a5 · metric step time ms (lower) and rebuild count (lower) · question: how much wall
  time follows a slot-count change · effect vs error: Wave 31 saw 31.99 to 63.63 ms per step after the break; a share under
  5% of burst wall time is not worth a branch · checkpoints: np=4 burst, then np=8 · stop on answer: share < 5% on both closes
  the box · futility: none beyond two bursts per model'
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-llama:src/llama-context.cpp: f8dc1b4f3af182dd6eaf8ae269e1b27856dead5b
---
