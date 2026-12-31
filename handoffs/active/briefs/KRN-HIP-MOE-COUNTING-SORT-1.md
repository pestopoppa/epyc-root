---
schema: epyc.brief.v1
id: KRN-HIP-MOE-COUNTING-SORT-1
box_text_sha: t:4406d2be34aa43f6
author: intake
written: '2026-12-31'
accepted: owner
where:
- epyc-root:handoffs/active/kernel-champion-and-promotion.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w0_llamacpp_prs.md
approach: '1) Create an isolated experimental worktree off llama.cpp v14.2.3, inspect ggml_cuda_mul_mat_id host-side expert
  routing, and backport upstream MIT PR #36189 (879dd6d) replacing the O(E*T*k) per-expert scan with the two-pass O(T*k +
  E) counting sort while preserving output ordering, duplicate expert IDs, and -1 skipped slots.

  2) Add the reviewer-requested GGML_ASSERT bounds check on expert_to_use before indexing prefix buckets and build on spare
  cores 16-23 for gfx90a.

  3) Run ROCm MUL_MAT_ID TBO parity (must pass 100%) and execute paired MI210 ABBA prefill/decode timing on Qwen4-35B-A3B
  and DS41F shapes, filing a GO/DROP receipt in epyc-inference-research without touching sealed production/gpu.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_krn_hip_moe_counting_sort.py
new_tests:
- tests/test_krn_hip_moe_counting_sort.py
non_goals:
- Never mutate /mnt/raid0/llm/kernels/production or live MI210 servers during experimental benchmarking.
tier: sol
grounded:
  at: '2026-12-31'
  blobs:
    epyc-root:handoffs/active/kernel-champion-and-promotion.md: 2dad5b2281b17486e0f70ea6767f84a6f821ca35
    epyc-root:research/deep-dives/intake-20261231-dec31/w0_llamacpp_prs.md: 4a606c0ceb9511e9385a2959a258257a71b62891
---
