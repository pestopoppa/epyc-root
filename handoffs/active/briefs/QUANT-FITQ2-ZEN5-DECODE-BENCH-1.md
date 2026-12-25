---
schema: epyc.brief.v1
id: QUANT-FITQ2-ZEN5-DECODE-BENCH-1
box_text_sha: t:2cbc8a9ce57d2df0
author: intake
written: '2026-12-25'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cpu/arch/x86/quants.c@b50185a54
- epyc-root:research/deep-dives/intake-20261225-dec25/w0a.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w1a.md
approach: '1) Implement the scalar C99 FITQ 2.0 trellis decoder and §2.2 factored-centre epilogue directly from the normative
  specification and verify 100% bit-exact output against check_spec_20.py test vectors. 2) Vectorize the LUT-free 32-bit integer
  state transitions and unsigned-INT8 dot accumulation using AVX-512 VNNI (vpdpbusd) on EPYC 9655 Nodes 2+3 (48T cooling-safe
  band). 3) Benchmark effective GB/s, instructions/weight, and GEMV latency at ~3 bpw side-by-side against Q4_K, IQ3_XS, and
  EXL3 to emit a clear GO/NO_GO gate for COLAB-FITQ2-QWEN4-CALIB-PILOT-1.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_fitq2_zen5_decode_bench.py
new_tests:
- tests/test_fitq2_zen5_decode_bench.py
non_goals:
- Do not use 96T full-box CPU runs while cooling-constrained and do not write gfx90a INT8 MFMA kernels here (held in M1).
tier: terra
grounded:
  at: '2026-12-25'
  blobs:
    epyc-llama:ggml/src/ggml-cpu/arch/x86/quants.c@b50185a54: 5a9ca24a4d6b34e996ea3ebac2e4dfc9a7f5d4cc
    epyc-root:research/deep-dives/intake-20261225-dec25/w0a.md: d7624ab137b3a73f12a5ed7901e50f9a1fb597d1
    epyc-root:research/deep-dives/intake-20261225-dec25/w1a.md: 1b57a8c110327d243bc5b8a012904079b9460dea
---
