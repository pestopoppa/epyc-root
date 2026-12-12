---
schema: epyc.brief.v1
id: QSA-1M-CEILING-AND-CLOCK-REPLAY-1
box_text_sha: t:3387eb00813145e2
author: intake
written: '2026-12-12'
accepted: auto
where:
- epyc-inference-research:scripts/benchmark
- epyc-llama:ggml/src/ggml-cuda
approach: 'Step 1 (offline CPU): Feed archived 32K and 130K QSA top-k index traces into a 1,024-pool CLOCK residency simulator
  to calculate per-step host-to-device miss bytes under PCIe Gen4 (~24 GB/s sustained). Step 2 (single MI210): Sweep Qwen4-35B-A3B-Q4_K_M
  with q8_0 K and q4_0 V from 256K through 1M tokens to record exact HBM2e exhaustion depth, decode tok/s, and top-k kernel
  wall share.

  '
acceptance: Stage 0 offline CLOCK miss-rate/PCIe-budget receipt + Stage 1 MI210 Q4_K_M 256K/512K/1M resident ceiling and top-k
  share receipt filed with GO/DROP gate for any BasinKV/Strata offload port.
new_tests:
- Unit tests for CLOCK simulator accounting + Stage-0 miss-rate JSON + Stage-1 MI210 256K-1M sweep receipt.
non_goals:
- Do not port BasinKV or Strata offload patches unless single-card HBM2e exhausts AND offline miss latency fits <=2 ms/tok.
tier: local
grounded:
  at: '2026-12-12'
  blobs:
    epyc-inference-research:scripts/benchmark: tree:16cf6d7b947a678d9a1454db1f683d836548b31a
    epyc-llama:ggml/src/ggml-cuda: tree:cb454f8b721b73df8f5ad30495ba484216fa290a
---
