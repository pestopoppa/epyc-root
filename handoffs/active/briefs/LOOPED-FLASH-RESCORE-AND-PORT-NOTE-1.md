---
schema: epyc.brief.v1
id: LOOPED-FLASH-RESCORE-AND-PORT-NOTE-1
box_text_sha: t:5935d0944f18c34a
author: intake
written: '2026-12-02'
accepted: auto
where:
- epyc-root:handoffs/active/briefs/LOOPED-QWEN38-K0-SMOKE.md
- epyc-llama:src/models/qwen35.cpp
approach: 'Verify the Flash-Next adapter''s actual paired per-suite effect sizes and token reductions directly from its published
  10 JSONLs before spending any GPU or C++ port effort, and scope the exact virtual-slot GDN/QSA state isolation cost from
  Strata@aebf1cf (loop_adapter.cu:1017, verify.cpp:1054) and ggml-org/Inkling-2-Mini-GGUF''s per-pass KV confirmation (zero
  unverified intake-3309 claims used).

  '
acceptance: Offline re-score JSON (complete denominator across all 5 suites, paired McNemar/bootstrap CIs and token-length
  deltas) and the bounded llama.cpp port-cost design note are archived under docs/ or research/deep-dives/ with zero GPU usage
  and explicit GO/PARK input to M3.
non_goals: []
tier: local
grounded:
  at: '2026-12-02'
  blobs:
    epyc-root:handoffs/active/briefs/LOOPED-QWEN38-K0-SMOKE.md: 10094476457e25a0344760d6904d5c02e476ef18
    epyc-llama:src/models/qwen35.cpp: af13da0d82f8179c0005dff2c037a6106741edf4
---
