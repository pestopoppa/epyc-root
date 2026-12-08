---
schema: epyc.brief.v1
id: QWEN4-HC-OVERLAP-AND-ALLOC-GUARD-1
box_text_sha: t:b441ff706a52d010
author: intake
written: '2026-12-08'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-alloc.c
- epyc-root:research/deep-dives/intake-20261208-dec8/d10-photon-basalt-hc-overlap.md
approach: 'Extend ggml-alloc and HIP topk tests on an experimental branch with adversarial HC row-write overlap buffers at
  1965/2048/2222/4096/8192-tok ubatch cuts plus an all-NaN row case for topk-moe-asm-gfx90a; document #34030 prerequisite
  before any #33721 sync.

  '
acceptance: 'Adversarial HC overlap + all-NaN unit tests PASS; #34030->#33721 guard recorded.'
non_goals:
- Do not modify production serving configs or run unapproved full-scale reproductions before local smoke/KLD gates pass.
tier: terra
grounded:
  at: '2026-12-08'
  blobs:
    epyc-llama:ggml/src/ggml-alloc.c: 5dc8c5d16bcc08d919a574c9abf61100c69a0514
    epyc-root:research/deep-dives/intake-20261208-dec8/d10-photon-basalt-hc-overlap.md: 270863a3b483fbbbb690ecb52f092ebd6e7a030b
---
