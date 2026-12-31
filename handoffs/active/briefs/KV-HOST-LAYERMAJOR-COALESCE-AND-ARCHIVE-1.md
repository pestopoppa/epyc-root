---
schema: epyc.brief.v1
id: KV-HOST-LAYERMAJOR-COALESCE-AND-ARCHIVE-1
box_text_sha: t:21244be40917abaa
author: intake
written: '2026-12-31'
accepted: owner
where:
- epyc-root:handoffs/active/kv-cache-program.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w0_sglang_vllm_prs.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w0_tundra_commits.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w1_kernel_prs_aiter_vllm.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w2_vllm_kv_offload.md
approach: '1) Refactor our experimental host-side KV cache storage module to lay out tensors sequentially per transformer
  layer, align slab strides to system page boundaries, bind allocations to the CPU socket closest to the GPU PCIe root, and
  merge adjacent transfer spans while respecting registered memory boundaries.

  2) Write a standalone host planning benchmark sweeping tens of layer regions across thousands of fragmented block runs with
  an identical-control check, and compare single-shot versus segmented restore throughput for suspended chat sessions.

  3) Execute four-slot concurrent serving runs comparing synchronized versus offset eviction schedules, logging tail token-to-token
  stalls and capping asynchronous write chunks at sixty-four mebibytes whenever worst-case stalls widen beyond baseline noise.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_kv_host_layermajor_coalesce_archive.py
new_tests:
- tests/test_kv_host_layermajor_coalesce_archive.py
non_goals:
- Keep sealed production servers untouched; never coalesce across distinct pinned host registrations.
tier: sol
grounded:
  at: '2026-12-31'
  blobs:
    epyc-root:handoffs/active/kv-cache-program.md: e923ecf746026dc1ef1666a878b6aaa0f6805486
    epyc-root:research/deep-dives/intake-20261231-dec31/w0_sglang_vllm_prs.md: 03b56a9c8395b45fe39b4fd7f750ceb38a59eac7
    epyc-root:research/deep-dives/intake-20261231-dec31/w0_tundra_commits.md: 8461d205e2315ef6e46a9a8d9b318ca347c38d5a
    epyc-root:research/deep-dives/intake-20261231-dec31/w1_kernel_prs_aiter_vllm.md: 7b4343b9b611a8dfb7fd6e4688923f29cbbeff4c
    epyc-root:research/deep-dives/intake-20261231-dec31/w2_vllm_kv_offload.md: 64f5b2b4f80f8357084715ee664e7e8904d2eaab
---
