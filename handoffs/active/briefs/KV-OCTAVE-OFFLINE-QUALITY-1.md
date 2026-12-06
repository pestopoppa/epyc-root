---
schema: epyc.brief.v1
id: KV-OCTAVE-OFFLINE-QUALITY-1
box_text_sha: t:f3a79171b4ea6b12
author: intake
written: '2026-12-06'
accepted: auto
where:
- epyc-llama:src/llama-kv-cache.cpp
approach: 'The PR ships tests on random Gaussian data only; no real-K/V quality script exists. Dump K, V and Q through the
  eval callback, rotate, quantize and dequantize in numpy on the Zen 5 host, and inject the dequantized tensors for the KLD
  arm. No GPU kernel is written. The fp16-denormal V widening used by the MI300 decode kernel cannot run on gfx90a (fp16 MFMA
  flushes denormals); the port note in the monitor keeps the 1024+b form.

  '
acceptance: 'a JSON receipt holds per-layer attention-output relative error and next-token KLD for octave k3v3-compact, k3v3
  and k3v4 against q8_0 K with q4_0 V on K/V dumped at 32k and 64k from at least 3 held-out long documents, bytes per token
  per KV head for each format, and a verdict: meets the served-cache KLD at fewer bytes, or does not. Stop rule: model Qwen3.8-27B
  Q8_0 · build Super-Champion 97163a1a5 · metric KLD vs f16 KV (lower) at equal or fewer bytes · question: does a 3-bit rotated
  codebook KV meet the served cache quality on our model · effect vs error: served cache mean KLD 0.001482 at d128k; synthetic-data
  error is 0.19 (3-bit) vs 0.10 (4-bit), so expect 3-bit V to be the weak arm · checkpoints: one layer, then 4 layers, then
  KLD · stop on answer: any format at or below served KLD with fewer bytes passes · futility: stop if per-layer error of every
  Octave format exceeds 2x the served cache error on the first 4 layers'
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-llama:src/llama-kv-cache.cpp: 2226a0545125c20050c8c7617582db55090528d5
---
