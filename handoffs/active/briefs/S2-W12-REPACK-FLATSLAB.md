---
schema: epyc.brief.v1
id: S2-W12-REPACK-FLATSLAB
box_text_sha: t:da8007815fa19a40
author: wrap-up
written: '2026-12-02'
accepted: owner
where:
- repos/epyc-llama/ggml/src/ggml-cpu/repack.cpp
- handoffs/active/cpu-decode-roofline-program.md
approach: 'For nt=1 (ids->ne[1]==1, ne12==1, ne01%NB_COLS==0, nbw1<=4096), flatten n_ids*(ne01/NB_COLS) blocks across nth
  with lazy stack quantization (0 barriers, 48 streams vs 480); for nt>1 flatten active (expert,row) pairs across NB_COLS
  slabs.

  '
acceptance: test-backend-ops test -b CPU -o MUL_MAT_ID -p type_a=iq4_nl exits 0 and 48T Q38FN ABBA receipt confirms speedup
  with 0 greedy diffs.
non_goals:
- No GPU/HIP/27B changes; keep IQ4_NL repack format unchanged.
tier: local
grounded:
  at: '2026-12-02'
  blobs:
    epyc-root:repos/epyc-llama/ggml/src/ggml-cpu/repack.cpp: 957ddb47afd6fcd565d3d1d25473a08297630978
    epyc-root:handoffs/active/cpu-decode-roofline-program.md: bf30cef60c1823aafc010df1009657d23f3fe9da
---
