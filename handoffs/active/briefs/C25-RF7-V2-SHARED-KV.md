---
schema: epyc.brief.v1
id: C25-RF7-V2-SHARED-KV
box_text_sha: t:eb210af46dcb6394
author: wrap-up
written: '2026-11-30'
accepted: owner
where:
- epyc-root:handoffs/active/rocm-kernel-authoring.md
- epyc-root:progress/2026-11/2026-11-30-c25-overnight.md
approach: 'Share each fetched Q8_0 K/V tile across all 3 query tiles (R=48 = 6 GQA heads x nb=8) inside gv7_kernel in fattn-gqa-verify.cu
  on llama.cpp-experimental-c24-tier1-20261129 (off 742a43516), keeping scalar uint32_t m01/m23 bitcast fix and 0 VGPR spills.
  Gate on 110/110 TBO in PREC=0/2, kv=128k nb=8 op speedup >= 1.40x vs RF7-v1 (>= 650 GB/s), and paired MI210 27B DFlash2
  d32k/d128k A/B under GGML_HIP_VATTN_RF=7.

  '
acceptance: test-backend-ops -o FLASH_ATTN_EXT (110/110 PASS PREC=0/2) + MI210 paired 27B DFlash2 d32k/d128k ABBA verdict
non_goals:
- Do not modify frozen production-consolidated-v10 or regress RF7-v1 nb=1 bandwidth (897 GB/s at kv=128k).
tier: local
grounded:
  at: '2026-11-30'
  blobs:
    epyc-root:handoffs/active/rocm-kernel-authoring.md: 1f574eaa6fd700ad2a0d9aab3b670a00e4870d5b
    epyc-root:progress/2026-11/2026-11-30-c25-overnight.md: c0378e92038171e0d66d9773599075f9f7fa46a0
---
