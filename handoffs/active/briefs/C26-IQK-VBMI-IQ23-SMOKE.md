---
schema: epyc.brief.v1
id: C26-IQK-VBMI-IQ23-SMOKE
box_text_sha: t:26f41279f75cfca0
author: intake
written: '2026-11-30'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cpu/iqk/iqk_gemm_iquants.cpp
- epyc-llama:ggml/src/ggml-cpu/iqk/iqk_dispatch.cpp
- epyc-root:scripts/session/preflight_membw.sh
- epyc-root:research/deep-dives/intake-nov30-mega-batch/kernels-fa-rtaq-iqk-linear-attn.md
approach: 'Implement zero-gather AVX-512 VBMI/VNNI (vpermi2b + vpmultishiftqb + vpdpwssd) directly inside

  iqk_gemm_iquants.cpp (not just arch/x86/quants.c, which GGML_IQK=1 bypasses). Upgrade IQ3_XXS/IQ2_* to

  ZMM, A/B IQ3_S vpermi2b vs vpgatherdd plus 512-1024 B SW prefetch under preflight_membw.sh on Zen 5 E22.

  '
acceptance: MUL_MAT and MUL_MAT_ID TBO pass bit-identically across IQ2/IQ3 types and paired Zen 5 48T/96T op GFLOP/s + decode
  KEEP/DROP verdicts are filed.
non_goals:
- Do not rely on arch/x86/quants.c alone or alter IQ1 stubs.
tier: terra
grounded:
  at: '2026-11-30'
  blobs:
    epyc-llama:ggml/src/ggml-cpu/iqk/iqk_gemm_iquants.cpp: 45946a790f45f5ffd04558ab8076a268a87f561d
    epyc-llama:ggml/src/ggml-cpu/iqk/iqk_dispatch.cpp: 9e4c7c3376e7eb16d40dfe9c70937d045e1c9bed
    epyc-root:scripts/session/preflight_membw.sh: 7786aa36d75624800f171080ef67ab6391321960
    epyc-root:research/deep-dives/intake-nov30-mega-batch/kernels-fa-rtaq-iqk-linear-attn.md: 99cda08ad851bc08c3917af73a5d9f5d75a1d522
---
