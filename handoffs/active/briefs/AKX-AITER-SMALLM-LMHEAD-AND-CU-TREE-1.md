---
schema: epyc.brief.v1
id: AKX-AITER-SMALLM-LMHEAD-AND-CU-TREE-1
box_text_sha: t:2a9ba12eab6fdbb9
author: intake
written: '2026-12-31'
accepted: owner
where:
- epyc-root:handoffs/active/autokernel-akx-program.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w0_aiter_tinyasr.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w1_kernel_prs_aiter_vllm.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w2_aiter_pansophia_codex.md
approach: '1) Spin up a clean experimental kernel branch targeting CDNA2 hardware (104 compute units, 64-lane wavefronts,
  64 KiB local data share) and write a single-body Triton/HIP matrix-multiply kernel loaded column-major along the output
  dimension with register-level transposition and depth-1 pipelining.

  2) Benchmark skinny output-projection batches (two through sixteen rows, large vocabulary widths) and non-aligned routing
  matrices using both scalar FMA and small BF16 matrix-core instructions against our existing decode matmul baselines.

  3) Introduce a compute-unit-partitioned configuration lookup directory with a safe fallback tier, a schema-drift validator,
  and an execution harness comparing graph-captured replay against direct eager launches.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_akx_aiter_smallm_lmhead_cu_tree.py
new_tests:
- tests/test_akx_aiter_smallm_lmhead_cu_tree.py
non_goals:
- Do not attempt FP8 MFMA lowering on gfx90a (CDNA2 lacks native FP8) or perturb live MI210 production services.
tier: sol
grounded:
  at: '2026-12-31'
  blobs:
    epyc-root:handoffs/active/autokernel-akx-program.md: 2c72e39a84d4ae983f7d83b8232757291344a0a2
    epyc-root:research/deep-dives/intake-20261231-dec31/w0_aiter_tinyasr.md: 08eef1d63ed3290c49df442d03371dde2a7b6d76
    epyc-root:research/deep-dives/intake-20261231-dec31/w1_kernel_prs_aiter_vllm.md: 7b4343b9b611a8dfb7fd6e4688923f29cbbeff4c
    epyc-root:research/deep-dives/intake-20261231-dec31/w2_aiter_pansophia_codex.md: 6a50a8691dc795aa9e3ca8125a6d4e753d12f4a9
---
