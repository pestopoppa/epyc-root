---
schema: epyc.brief.v1
id: HIP-TABLE16-IQ4XS-CONVERT-1
box_text_sha: t:e0bd4e656f72e681
author: intake
written: '2026-12-13'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cuda/convert.cu
- epyc-llama:ggml/src/ggml-cuda/getrows.cu
approach: 'Adapt PR #34534 packed 16-entry LUT lookups onto v13.1 convert.cu and IQ4_NL getrows.cu keeping unaligned-safe
  loads and BF16 fallback; certify TBO parity, 0 spills, and paired MI210 pp512/get_rows ABBA.

  '
acceptance: MI210 test-backend-ops passes with 0 spills and paired ABBA receipt reports VGPR/global-load delta and pp512/get_rows
  speedup (>=2% to GO, else DROP) plus separate estimate for IQ4_XS/MXFP4 GET_ROWS.
non_goals: []
tier: local
grounded:
  at: '2026-12-13'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/convert.cu: 9ba43b08f829eca9ed224bd5c546abc1dda958a9
    epyc-llama:ggml/src/ggml-cuda/getrows.cu: e5c3cb17ca9e241acb88ae59fe3e770ee4c656b7
---
