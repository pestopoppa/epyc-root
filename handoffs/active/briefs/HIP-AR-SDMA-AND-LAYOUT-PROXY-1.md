---
schema: epyc.brief.v1
id: HIP-AR-SDMA-AND-LAYOUT-PROXY-1
box_text_sha: t:4211ab38e11910df
author: intake
written: '2026-12-12'
accepted: auto
where:
- epyc-inference-research:scripts/benchmark
- epyc-llama:ggml/src/ggml-cuda
approach: 'Step 1: Construct a 10-layer real-weight proxy slice and time layer-split, tensor-split, and data-parallel-2 configurations
  over cached-prefix agent prompts to identify the optimal topology before kernel edits. Step 2: Sweep activation payload
  sizes (16 KiB to 16 MiB) while concurrently executing MoE GEMMs, toggling CU-mapped, host-pinned staged, and SDMA copy paths
  under rocprofv3 queue traces to attribute exact engine execution.

  '
acceptance: Paired 2x MI210 layout proxy receipt (-sm layer vs -sm tensor vs DP2) + rocprofv3 engine-attributed AllReduce/SDMA
  crossover receipt filed with KEEP/DROP decision against >=3% latency and <=2% p95 thresholds.
new_tests:
- Engine-attributed rocprofv3 hardware queue trace verifying SDMA vs CU execution + paired latency/p95 table.
non_goals:
- Do not adopt multi-node UCCL or MSCCL++ frameworks or alter frozen v12 binaries.
tier: local
grounded:
  at: '2026-12-12'
  blobs:
    epyc-inference-research:scripts/benchmark: tree:16cf6d7b947a678d9a1454db1f683d836548b31a
    epyc-llama:ggml/src/ggml-cuda: tree:cb454f8b721b73df8f5ad30495ba484216fa290a
---
