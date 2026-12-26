---
schema: epyc.brief.v1
id: V141-HIP-VARSHAPE-VRAM-LEAK-AUDIT-1
box_text_sha: t:515eca0a6ab036ef
author: intake
written: '2026-12-26'
accepted: owner
where:
- epyc-root:handoffs/active/kernel-champion-and-promotion.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_gcc_misc.md
approach: '1) Audit llama.cpp v14 HIP backend scratch buffers, per-ubatch allocations, MRoPE caches, and HIP-graph pools for
  per-shape retention across varying prompt/decode lengths (vLLM-Ascend PR #27801 class).

  2) Build a 200-request variable-shape replay test recording per-step MI210 VRAM and host RSS after warmup.

  3) Fix any positive-slope retention leak and assert post-warmup VRAM drift <=0 MiB across all 200 variable-shape requests.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_v141_hip_varshape_vram_audit.py
new_tests:
- tests/test_v141_hip_varshape_vram_audit.py
non_goals:
- Do not mutate the sealed production v14 binary directly; target v14.1 worktree only.
tier: sol
grounded:
  at: '2026-12-26'
  blobs:
    epyc-root:handoffs/active/kernel-champion-and-promotion.md: 43d416568df09b44ce1f1565866856f23deaca5b
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_gcc_misc.md: 2c6ce3c4aa978c09ed7974f94fbbd02077a1fcf0
---
