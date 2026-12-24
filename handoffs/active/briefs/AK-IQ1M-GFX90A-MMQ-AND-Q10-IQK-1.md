---
schema: epyc.brief.v1
id: AK-IQ1M-GFX90A-MMQ-AND-Q10-IQK-1
box_text_sha: t:653296b490a0b7cc
author: intake
written: '2026-12-24'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cuda/mmq.cu@b50185a54
- epyc-llama:ggml/src/ggml-cuda/mmvq.cu@b50185a54
- epyc-llama:ggml/src/ggml-cpu/arch/x86/quants.c@b50185a54
- epyc-root:research/deep-dives/intake-20261224-dec24/w0a.md
approach: '1) Implement a gfx90a HIP MMQ (or fused batched MMID dequant) dispatch path for GGML_TYPE_IQ1_M so batched verification
  and prefill on DS41F and GLM-5.4 avoid mmvq/fp16 fallback. 2) Add an AVX-512 iqk Q8_K_R8-repacked tiled GEMM kernel for
  GGML_TYPE_Q1_0 replacing row-wise ggml_vec_dot_q1_0_q8_0 across 52 DS41F IQ1_S expert tensors. 3) Verify TBO numerical parity
  on both paths and collect paired MI210 batched-MMID and Zen 5 prefill microbenchmark + VGPR/occupancy diffs.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_ak_iq1m_gfx90a_mmq_q10_iqk.py
new_tests:
- tests/test_ak_iq1m_gfx90a_mmq_q10_iqk.py
non_goals:
- Do not mutate v13.1 frozen serving binaries or introduce new ggml serialization formats.
tier: terra
grounded:
  at: '2026-12-24'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/mmq.cu@b50185a54: 06df47741da609324c2f716d75e5ed6788e56355
    epyc-llama:ggml/src/ggml-cuda/mmvq.cu@b50185a54: d8a754d9231d6b4101232afa7dd086af2d16681b
    epyc-llama:ggml/src/ggml-cpu/arch/x86/quants.c@b50185a54: 5a9ca24a4d6b34e996ea3ebac2e4dfc9a7f5d4cc
    epyc-root:research/deep-dives/intake-20261224-dec24/w0a.md: d38491f995f6ec8981df930c3949119a5a1e98d0
---
