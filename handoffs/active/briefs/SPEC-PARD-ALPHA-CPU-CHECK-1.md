---
schema: epyc.brief.v1
id: SPEC-PARD-ALPHA-CPU-CHECK-1
box_text_sha: t:5540b69f83e52a3f
author: intake
written: '2026-12-02'
accepted: auto
where:
- epyc-root:handoffs/active/speculative-decoding.md
- epyc-llama:common/speculative.cpp
approach: 'Enforce our measure-alpha-first rule on EPYC CPU (zero MI210 queue contention for alpha scoring) using published
  AMD-AGI/PARD Qwen3 weights and statically/sandbox-check parallel_draft_model compatibility with ROCm 6.2 before considering
  any MI210 or llama.cpp port.

  '
acceptance: Offline CPU acceptance JSON reports exact PARD alpha across K in {4,8,12,16} vs DFlash2/MTP baseline on frozen
  prompts (complete denominator) plus ROCm 6.2 build-check log, with clear GO (alpha competitive within 10% of DFlash2 at
  K>=8 and ROCm 6.2 feasible) or stop-on-futility verdict.
non_goals: []
tier: local
grounded:
  at: '2026-12-02'
  blobs:
    epyc-root:handoffs/active/speculative-decoding.md: 3c79e6a3d9629beb8bf6a88aa06d4b1dd846cdb1
    epyc-llama:common/speculative.cpp: 2b365cf37a40c789c52fc38a2ec2420ce5b4a858
---
