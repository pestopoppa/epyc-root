---
schema: epyc.brief.v1
id: HIP-E4M3FN-AND-GDP-SKINNY-PROBE-1
box_text_sha: t:3b229e46cb2da31f
author: intake
written: '2026-12-19'
accepted: owner
where:
- epyc-root:handoffs/active/kernel-champion-and-promotion.md
approach: 'Write a CPU reference E4M3FN codec checked against all 256 bytes, mirror it as a HIP device helper for gfx90a,
  then microbench scratch isolation and N<=8 skinny GEMM variants against the v14 baseline.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_e4m3fn_bitwise_ref.py
new_tests:
- tests/test_e4m3fn_bitwise_ref.py
non_goals:
- Do not alter the v13.1 champion.
tier: local
grounded:
  at: '2026-12-24'
  blobs:
    epyc-root:handoffs/active/kernel-champion-and-promotion.md: 21b0dc1940edf0b121dbb9dd0c4db799df62b333
---
