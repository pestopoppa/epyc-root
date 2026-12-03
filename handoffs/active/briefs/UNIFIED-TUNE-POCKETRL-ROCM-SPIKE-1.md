---
schema: epyc.brief.v1
id: UNIFIED-TUNE-POCKETRL-ROCM-SPIKE-1
box_text_sha: t:77e0bb2d44357554
author: intake
written: '2026-12-03'
accepted: owner
where:
- epyc-root:docs/design
- epyc-orchestrator:scripts/eval
approach: 'Perform a static ROCm 6.2 gfx90a portability audit of dualverse-ai/pocketrl (isolating CUDA-12.8-only ops from
  portable QR-projected ActGRA and BF16+4-bit-remainder updates, sizing 7B on 1x MI210 vs 27B ~70 GiB on 2x MI210), and implement
  an offline 4-cell checkpoint x prompt paired bootstrap helper separating prompt elicitation from weight-update gain.

  '
acceptance: 'Verified: feasibility report inventories every CUDA-specific op in pocketrl with ROCm gfx90a status and 1x/2x
  MI210 memory math, and 4-cell checkpoint x prompt bootstrap unit tests pass.'
non_goals:
- Do not run live RLVR training before the second MI210 arrives and stack finalizes.
tier: local
grounded:
  at: '2026-12-03'
  blobs:
    epyc-root:docs/design: tree:ea84938d01450836d0ec2b5c25da34e956b0007a
    epyc-orchestrator:scripts/eval: tree:1b6d5e1a68308cae68688eb2029fbad39aa1cae4
---
