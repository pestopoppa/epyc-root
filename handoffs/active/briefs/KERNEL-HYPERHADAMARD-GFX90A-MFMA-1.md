---
schema: epyc.brief.v1
id: KERNEL-HYPERHADAMARD-GFX90A-MFMA-1
box_text_sha: t:ab15732f048a0541
author: intake
written: '2026-12-25'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cuda/exl3.cu@b50185a54
- epyc-llama:ggml/src/ggml-cuda/mma.cuh@b50185a54
- epyc-root:research/deep-dives/intake-20261225-dec25/w0a.md
approach: '1) Derive the commuting radix-2 butterfly permutation for N=128 and N=256 aligning directly to CDNA2 wave64 16x16x16
  FP16/BF16 MFMA register fragments with zero inter-lane shuffles and zero shared-memory transpose. 2) Implement both the
  MFMA-reordered transform and a register-only 7-step __shfl_xor fwht128 comparator inside an isolated experimental HIP kernel
  benchmark alongside our existing EXL3-6 output epilogue. 3) Validate elementwise accuracy against an FP64 reference matrix
  product and collect rocprofv3 VGPR, LDS bank-conflict, and kernel-cycle profiles on MI210.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_hyperhadamard_gfx90a_mfma.py
new_tests:
- tests/test_hyperhadamard_gfx90a_mfma.py
non_goals:
- Do not mutate frozen v13.1/v14 production serving binaries before paired ABBA clears promotion gates.
tier: terra
grounded:
  at: '2026-12-25'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/exl3.cu@b50185a54: 8979d5823159d628a8402054f7434af8dcf3dd0e
    epyc-llama:ggml/src/ggml-cuda/mma.cuh@b50185a54: 7a0f7d69f18e138bfb49cae2074d49aa25f03e81
    epyc-root:research/deep-dives/intake-20261225-dec25/w0a.md: d7624ab137b3a73f12a5ed7901e50f9a1fb597d1
---
