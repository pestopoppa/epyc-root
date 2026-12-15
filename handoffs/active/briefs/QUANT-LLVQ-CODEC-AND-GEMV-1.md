---
schema: epyc.brief.v1
id: QUANT-LLVQ-CODEC-AND-GEMV-1
box_text_sha: t:6165860142e69a22
author: intake
written: '2026-12-15'
accepted: owner
where:
- epyc-llama:tools/quantize/quantize.cpp
approach: 'Build a clean-room extended-Golay 24-dim LLVQ CPU codec with exact effective-BPW accounting, then implement an
  experimental wave64 integer-ALU HIP GEMV kernel and benchmark matched-storage KLD and throughput vs IQ2/IQ3.

  '
acceptance: Codec identity and fused-vs-decoded arithmetic parity tests pass and paired MI210/CPU benchmark logs matched-storage
  KLD and tok/s vs IQ2/IQ3/EXL3 with GO/DROP verdict.
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-llama:tools/quantize/quantize.cpp: 15ef64c4b0edc8ab0934277df3f7f449aa0861d9
---
