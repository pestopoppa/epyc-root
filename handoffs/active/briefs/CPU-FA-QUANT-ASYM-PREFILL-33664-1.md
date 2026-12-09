---
schema: epyc.brief.v1
id: CPU-FA-QUANT-ASYM-PREFILL-33664-1
box_text_sha: t:9360a38403b8d50f
author: intake
written: '2026-12-09'
accepted: auto
where:
- epyc-llama:ggml/src/ggml-cpu/ops.cpp@fdfabc802
- epyc-root:research/deep-dives/intake-20261209-dec9/d04-spec-sass-and-cpu-fa-ckpt-prs.md
approach: 'Post-v12, lift the float-only tile guard in ops.cpp using upstream PR 33664 generic to_float dequantization while
  preserving local sparse-mask handling and keeping single-token split-KV decode completely untouched.

  '
acceptance: Experimental branch passes FLASH_ATTN_EXT TBO (incl. q8_0/q4_0 asymmetric + QSA masks), KLD parity, and Zen 5
  48T ABBA prefill receipt with KEEP/DROP verdict.
non_goals:
- Do not touch frozen fdfabc802 pre-v12 or alter decode split-KV dispatch.
tier: terra
grounded:
  at: '2026-12-09'
  blobs:
    epyc-llama:ggml/src/ggml-cpu/ops.cpp@fdfabc802: de05595c80e36844744540b760ad1c128ea0dc28
    epyc-root:research/deep-dives/intake-20261209-dec9/d04-spec-sass-and-cpu-fa-ckpt-prs.md: 1b64ac7dd2c2df889364e4c16bfb9f8758fe3058
---
