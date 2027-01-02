---
schema: epyc.brief.v1
id: KRN-HIP-DFLASH-SPLITKV128-AND-STAGE2-1
box_text_sha: t:8519724038cb16bb
author: intake
written: '2027-01-02'
accepted: owner
where:
- epyc-root:handoffs/active/speculative-decoding.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w0_sglang_amd_qwen.md
approach: '1) Parameterize experimental gfx90a draft sliding-window split-KV dispatch with occupancy-scaled partition counts
  up to 128 capped by window-tile count and guarded off for MLA and short windows.

  2) Implement a parallel per-row 32-split reduction kernel for the second-stage combine step to lift wave occupancy on small
  decode batches.

  3) Run paired 32K/64K context latency and exact-greedy parity measurements against our live DFlash2 baseline on MI210.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_krn_hip_dflash_splitkv128.py
new_tests:
- tests/test_krn_hip_dflash_splitkv128.py
non_goals:
- Do not touch production :8070/:8083 servers or MLA attention kernels.
tier: sol
grounded:
  at: '2027-01-02'
  blobs:
    epyc-root:handoffs/active/speculative-decoding.md: 7bddff5793ec196d8d42b98a8a59a3dccb154ee7
    epyc-root:research/deep-dives/intake-20270102-jan02/w0_sglang_amd_qwen.md: a3500f3de07346a08ceecbb19b447410be8759f4
---
