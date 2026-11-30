---
schema: epyc.brief.v1
id: C25-CPU-P0-STACK-CONFIRM
box_text_sha: t:012d3ba8b055373f
author: wrap-up
written: '2026-11-30'
accepted: owner
where:
- epyc-root:handoffs/active/cpu-decode-roofline-program.md
- epyc-root:progress/2026-11/2026-11-30-c25-overnight.md
approach: 'Run 3-pair interleaved ABBA comparing C25 CPU P0 snapshot bins/step16b_cpu_p0_final/bin (fccdd1f10) against C24
  anchor cpu-20261129-a9c9562ed-c24-tier1 at 48T half and 96T whole-socket across d1k/d26k/d64k under preflight_membw.sh,
  run 16-chunk fail-closed KLD vs f32 reference logits, and flip verified KEEP env knobs (notably GGML_CPU_FA_SPARSE_TOPK,
  GGML_CPU_TOPK_EXACT, LLAMA_QSA_IDXK_CACHE, LLAMA_MTP_KV_ONLY_CATCHUP, LLAMA_MTP_DRAFT_FA_SPLIT_KV, GGML_STATIC_CHUNKS) to
  default-ON or model_registry.yaml kernel_env.

  '
acceptance: 3-pair ABBA 48T+96T (d1k/d26k/d64k) + 16-chunk KLD Pinsker PASS + default-ON/model_registry.yaml verdict filed
non_goals:
- Do not modify frozen production-consolidated-v10 or re-enable rejected LLAMA_MTP_DRAFT_WINDOW=4096 in default profile.
tier: local
grounded:
  at: '2026-11-30'
  blobs:
    epyc-root:handoffs/active/cpu-decode-roofline-program.md: 3871ec53c003e579f27d98ab9b8604fcf8206d56
    epyc-root:progress/2026-11/2026-11-30-c25-overnight.md: a78de85422491ad8eafef20a753049bf1aacf7e3
---
