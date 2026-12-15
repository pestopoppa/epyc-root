---
schema: epyc.brief.v1
id: LSA-CPU-COVERAGE-GATE-1
box_text_sha: t:5f6fe9d0a194be0d
author: intake
written: '2026-12-15'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cpu/ops.cpp
approach: 'Wire an opt-in per-head LSE coverage check into GGML_CPU_FA_SPARSE_TOPK so only low-coverage heads expand budget
  or fall back to dense attention while keeping layer 0 dense and default-OFF bit-exact.

  '
acceptance: Default-OFF parity holds, gated sparse CPU attention cuts 32K/128K KLD tail errors at bounded decode latency overhead,
  and paired receipt files GO or DROP.
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-llama:ggml/src/ggml-cpu/ops.cpp: 631d90d0f31a5634d92eaa61e90e3f05ac53e6a0
---
