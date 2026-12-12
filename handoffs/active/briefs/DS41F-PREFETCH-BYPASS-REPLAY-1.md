---
schema: epyc.brief.v1
id: DS41F-PREFETCH-BYPASS-REPLAY-1
box_text_sha: t:b640720b05e2a479
author: intake
written: '2026-12-12'
accepted: auto
where:
- epyc-inference-research:scripts/benchmark
approach: 'Step 1: Load recorded DS41F expert-selection traces into a byte-conserving cache simulator that tracks both demand
  misses and speculative prefetch transfers explicitly. Step 2: Benchmark four cache policies (baseline LRU, staging-buffer
  bypass without LRU eviction, second-touch admission, and causal next-layer routing forecast) across realistic HBM capacity
  fractions. Step 3: Overlay measured NUMA1/2 PCIe Gen4 and Zen 5 AVX-512 expert latencies to compute the CPU overflow break-even
  point.

  '
acceptance: Offline DS41F trace replay script + unit test + demand+prefetch byte-accounting comparison table (LRU vs bypass
  vs second-touch vs predictor + CPU overflow crossover) filed with KEEP/DROP verdict (>=5% byte reduction gate).
new_tests:
- Deterministic pytest checking byte conservation and bypass/LRU invariants across synthetic and recorded traces.
non_goals:
- Do not edit llama.cpp GPU/CPU MoE kernels unless offline simulation beats LRU by at least five percent total bytes.
tier: local
grounded:
  at: '2026-12-12'
  blobs:
    epyc-inference-research:scripts/benchmark: tree:16cf6d7b947a678d9a1454db1f683d836548b31a
---
