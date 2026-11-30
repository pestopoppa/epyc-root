---
schema: epyc.brief.v1
id: C26-CPU-FA-SPLITKV-MAXN-SMOKE
box_text_sha: t:e49ab635bdc64d43
author: intake
written: '2026-11-30'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cpu/common.h
- epyc-llama:ggml/src/ggml-cpu/ops.cpp
- epyc-root:scripts/session/preflight_membw.sh
- epyc-root:research/deep-dives/intake-nov30-mega-batch/sweep2-kernels-fa-gdn-rewind.md
approach: 'Raise the hard GGML_CPU_FA_SPLIT_KV_MAX_N = 8 ceiling in common.h/ops.cpp and balance KV splits over

  active mask blocks so batched np4/np8 or block-16 verify (neq1 >= 9) retains 48T/96T parallelism on Zen 5.

  Run preflight_membw.sh and measure paired np4 d32k + np1 regression guard on Q38FN and A3B.

  '
acceptance: FLASH_ATTN_EXT TBO passes across neq1 in {1,4,8,16,32} and paired Q38FN + A3B np4 d32k KEEP/DROP verdict is filed
  under preflight_membw.sh with DIMM < 80C.
non_goals:
- Do not regress np1 decode below 0.995x or modify frozen production v10 binaries.
tier: luna
grounded:
  at: '2026-11-30'
  blobs:
    epyc-llama:ggml/src/ggml-cpu/common.h: b284ac8a2131c3cce2a1a6603200273f069f8d4d
    epyc-llama:ggml/src/ggml-cpu/ops.cpp: 17ede663b8c2d81516073412c7dc13fa0d0d70ce
    epyc-root:scripts/session/preflight_membw.sh: 7786aa36d75624800f171080ef67ab6391321960
    epyc-root:research/deep-dives/intake-nov30-mega-batch/sweep2-kernels-fa-gdn-rewind.md: d68f429428812c8952aa67983f211967299ab8eb
---
