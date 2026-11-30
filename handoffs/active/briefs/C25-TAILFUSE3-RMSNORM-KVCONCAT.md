---
schema: epyc.brief.v1
id: C25-TAILFUSE3-RMSNORM-KVCONCAT
box_text_sha: t:2430ecb92bf249d2
author: wrap-up
written: '2026-11-30'
accepted: owner
where:
- epyc-root:handoffs/active/rocm-kernel-authoring.md
- epyc-root:progress/2026-11/2026-11-30-c25-overnight.md
approach: 'Build second tail-fusion wave off C25 e75eea124 on llama.cpp-experimental-c24-tier1-20261129: fuse q8mf_pre_i8
  quantization into rms_norm (norm.cu / mmq-q8-mf.cu), evaluate attn_k+v weight concat, and verify stderr witnesses plus 100%
  ROCm0 TBO. Run paired MI210 27B DFlash2 np1 and np4 burst A/B stacking GGML_HIP_VATTN_RF=7 with G2/G3/G5/G6.

  '
acceptance: test-backend-ops 100% PASS + stderr witnesses + MI210 paired 27B DFlash2 np1/np4 ABBA verdict
non_goals:
- Do not modify frozen production-consolidated-v10 or re-open already-landed G2/G3/G5/G6 (e75eea124).
tier: local
grounded:
  at: '2026-11-30'
  blobs:
    epyc-root:handoffs/active/rocm-kernel-authoring.md: 1f574eaa6fd700ad2a0d9aab3b670a00e4870d5b
    epyc-root:progress/2026-11/2026-11-30-c25-overnight.md: c0378e92038171e0d66d9773599075f9f7fa46a0
---
