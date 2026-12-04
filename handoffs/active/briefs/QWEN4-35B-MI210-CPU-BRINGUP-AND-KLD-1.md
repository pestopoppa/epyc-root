---
schema: epyc.brief.v1
id: QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1
box_text_sha: t:8334b5c0eb6c5a7f
author: intake
written: '2026-12-04'
accepted: owner
where:
- epyc-llama:src/models/qwen4exp.cpp
- epyc-inference-research:configs/np_ctx_depth_matrix/argv_a3b_gpu.json
- epyc-inference-research:configs/np_ctx_depth_matrix/argv_a3b_cpu.json
approach: 'Clone the a3b GPU/CPU matrix argv for Qwen4 with --ple host mmap; run BF16-reference KLD first, then np/ctx sweeps
  and MTP depth sweep under same-era preflight; record every number with its shape.

  '
acceptance: 'Verified: Signed bring-up JSON records MI210 and CPU tok/s with full shape (threads/np/ctx/metric/workload),
  HBM residency, built-in MTP acceptance per depth, and a BF16 KLD verdict vs A/A floor for Q8_0 (and Q4_K_M), each with a
  stop-on-futility look.'
non_goals: []
tier: local
grounded:
  at: '2026-12-04'
  blobs:
    epyc-llama:src/models/qwen4exp.cpp: 5c616bc4310a071f45cacbc2b6d530822be836c6
    epyc-inference-research:configs/np_ctx_depth_matrix/argv_a3b_gpu.json: c09f1c22b31208c0301b5a4e9b9461a3e4d52ab2
    epyc-inference-research:configs/np_ctx_depth_matrix/argv_a3b_cpu.json: 419ca700093e0d182aecb2a24c4cccd6f9735d67
---
