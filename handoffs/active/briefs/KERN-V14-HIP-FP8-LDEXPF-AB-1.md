---
schema: epyc.brief.v1
id: KERN-V14-HIP-FP8-LDEXPF-AB-1
box_text_sha: t:e5de399fe0ca7b55
author: intake
written: '2026-12-23'
accepted: owner
where:
- epyc-root:handoffs/active/kernel-champion-and-promotion.md
- epyc-root:research/deep-dives/intake-20261223-dec23/w0a.md
- epyc-root:research/deep-dives/intake-20261223-dec23/w2a.md
approach: '1) Create a clean CoW worktree off experimental/v14-consolidated-20261221 (never touching frozen v13.1 live binaries).
  2) Because git merge-base confirmed GGML_TYPE_F8_E4M3 and common-float.cuh are absent from v14, port only the CDNA UE4M3
  guard+ldexpf snippet directly into ggml_cuda_ue4m3_to_fp32 at ggml/src/ggml-cuda/common.cuh line 894. 3) Build on spare
  S1 build cores and compare compiled kernel register/spill tables across all 7,233 HIP kernels, then run an isolated MI210
  paired benchmark swapping our Wave 29 bit-construct helper inside vecdotq.cuh against the ldexpf variant under GGML_HIP_NVFP4_WPR=1
  while checking exhaustive finite-input parity via test-backend-ops. 4) Fetch upstream GitHub issue #33359 comments via gh
  CLI and save the JSON/markdown receipt under EIR for future FP8-KV gating.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_ue4m3_cdna2_ab.py
new_tests:
- tests/test_ue4m3_cdna2_ab.py
non_goals:
- 'Do not modify frozen v13.1 live binaries, do not cherry-pick unmerged PR #35594, and do not enable f8_e4m3 KV caches before
  #27512 and #33359 clear.'
tier: terra
grounded:
  at: '2026-12-23'
  blobs:
    epyc-root:handoffs/active/kernel-champion-and-promotion.md: d82a7849c66d5758d0f89881a51c079b504c71b2
    epyc-root:research/deep-dives/intake-20261223-dec23/w0a.md: d29734f77884054ea5d50355e202ecf35fef127b
    epyc-root:research/deep-dives/intake-20261223-dec23/w2a.md: dd841dc53bdd828559cdb307498cb3fd386e7f82
---
