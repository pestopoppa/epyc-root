---
schema: epyc.brief.v1
id: SPEC-TUNDRA-PASTREE16-AND-INVARIANCE-1
box_text_sha: t:1a1b84e151f0c5d9
author: intake
written: '2026-12-30'
accepted: owner
where:
- epyc-root:handoffs/active/speculative-decoding.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_tundra_a.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_tundra_b.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w1_bracekv_tundra_spec.md
approach: '1) Prototype fixed-shape 16-node PASTree-16 parent/depth/ancestor-mask verification over unchanged DFlash2 weights
  (~0.87 MiB extra) on experimental MI210 and Cool-48T builds, validating tree visibility and sampler parity across KV dtypes
  and SWA boundaries.

  2) Wire real F32 RMSNorm and residual outputs across verification widths 1..16 into our serial-vs-grouped invariance comparator
  to check fixed-order reduction determinism, and audit df2_select_tree16 shared-memory lifetimes.

  3) Audit packed Q4_K token-embedding row gather vs ubatch workspace overhead, and run an ABBA throughput comparison of PASTree-16
  vs live linear DFlash2 explicitly testing our Dec-25 INF-50 tree-policy DROP counterevidence.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_spec_tundra_pastree16_invariance.py
new_tests:
- tests/test_spec_tundra_pastree16_invariance.py
non_goals:
- Do not retrain DFlash2 weights or depend on Windows sm_86 CUDA binaries.
tier: sol
grounded:
  at: '2026-12-30'
  blobs:
    epyc-root:handoffs/active/speculative-decoding.md: 9506b4c1e7d1a63b9fa0d7c022c0e5ad0d3c9cd7
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_tundra_a.md: 27112d01f8055b3161be22683e99c11ea4f658e0
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_tundra_b.md: b5d86a0d2ff8bf6879750057379f5c8d78d1cfb1
    epyc-root:research/deep-dives/intake-20261230-dec30/w1_bracekv_tundra_spec.md: 79052e054b5bd87c1f863e770a334bbc396acec1
---
