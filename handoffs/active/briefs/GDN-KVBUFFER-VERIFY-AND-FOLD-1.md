---
schema: epyc.brief.v1
id: GDN-KVBUFFER-VERIFY-AND-FOLD-1
box_text_sha: t:41da496de241c3ff
author: intake
written: '2026-12-15'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cuda/gated_delta_net.cu
- epyc-llama:src/models/qwen35.cpp
approach: 'Buffer per-token GDN decay/key/delta factors against a frozen recurrent state for parallel draft verification and
  cross-step folding, validating bit-exact rollback and multi-sequence isolation before benchmarking complete flush cycles.

  '
acceptance: Exact rollback/multi-seq/save-load parity tests pass on MI210 and Zen 5 reference and paired receipt reports throughput,
  peak state memory, and full-flush p99 vs snapshots and RS_REPLAY.
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/gated_delta_net.cu: 70a6c056f799cec796115532ef6df83b1fba1bf8
    epyc-llama:src/models/qwen35.cpp: 6153747fe160ff9929cb68f774a2437e134dd649
---
