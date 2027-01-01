---
schema: epyc.brief.v1
id: KRN-HIP-FUSED-RADIX-TOPK-WAVE64-1
box_text_sha: t:3cdbdcb4a81ebf4b
author: intake
written: '2027-01-01'
accepted: owner
where:
- epyc-root:handoffs/active/autokernel-akx-program.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w0_llamacpp_topk_int64.md
approach: '1) Translate the single-block three-pass radix selection kernel onto 64-lane CDNA2 wavefronts using vectorized
  16-byte loads, compact eight-kibibyte LDS histogram bins, parallel suffix scans, and early completion exits.

  2) Verify deterministic lowest-index tie resolution against reference CPU sorts across edge row widths, duplicate values,
  and NaN/Inf inputs while eliminating multi-megabyte scratch buffers.

  3) Measure post-soak GPU microsecond latency and peak temporary VRAM across vocabulary sampling, draft-tree pruning, and
  sparse-attention indexing workloads.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_krn_hip_fused_radix_topk_wave64.py
new_tests:
- tests/test_krn_hip_fused_radix_topk_wave64.py
non_goals:
- Experimental HIP branch only; keep fallback selection path intact until TBO passes 100%.
tier: sol
grounded:
  at: '2027-01-01'
  blobs:
    epyc-root:handoffs/active/autokernel-akx-program.md: 467329cd23b1b918ee763e0d89f58511aba397f9
    epyc-root:research/deep-dives/intake-20270101-jan01/w0_llamacpp_topk_int64.md: b1ed44fc9bbcea83848b65103168f075066c5d26
---
