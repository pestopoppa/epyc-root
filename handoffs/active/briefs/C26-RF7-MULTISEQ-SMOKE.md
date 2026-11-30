---
schema: epyc.brief.v1
id: C26-RF7-MULTISEQ-SMOKE
box_text_sha: t:517843fd5d91a210
author: intake
written: '2026-11-30'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cuda/fattn.cu
- epyc-llama:ggml/src/ggml-cuda/fattn-common.cuh
- epyc-root:handoffs/active/rocm-kernel-authoring.md
- epyc-root:research/deep-dives/intake-nov30-mega-batch/sweep2-kernels-fa-gdn-rewind.md
approach: 'On the C26 experimental branch (fattn-gqa-verify.cu), lift the n_vseq == 1 restriction using row_tok/row_head

  tile packing (#30190) and mask-summary active-block split-K balancing (#32585). Enforce a same-split control

  for bit-identity on np=4 plus 16-chunk KLD on MI210 27B Q8_0 + DFlash2 at d4k/d32k.

  '
acceptance: FLASH_ATTN_EXT TBO passes 100%, same-split bit-identity holds on np=4, KLD stays within A/A band, and paired np=4
  d4k/d32k KEEP/DROP verdict is filed.
non_goals:
- Do not accept altered split-K reductions without first passing the same-split bit-identity check.
tier: terra
grounded:
  at: '2026-11-30'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/fattn.cu: f0661dc65131db25cf836a7f6cab3b621e39ce8e
    epyc-llama:ggml/src/ggml-cuda/fattn-common.cuh: e67cc7fdf784c18bc4ce93918005cbf048148c26
    epyc-root:handoffs/active/rocm-kernel-authoring.md: 2618571f5a2d22e1b919933b3e1dea7b17467a4c
    epyc-root:research/deep-dives/intake-nov30-mega-batch/sweep2-kernels-fa-gdn-rewind.md: d68f429428812c8952aa67983f211967299ab8eb
---
