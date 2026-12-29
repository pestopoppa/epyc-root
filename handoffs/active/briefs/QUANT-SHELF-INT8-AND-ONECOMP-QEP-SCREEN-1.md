---
schema: epyc.brief.v1
id: QUANT-SHELF-INT8-AND-ONECOMP-QEP-SCREEN-1
box_text_sha: t:97e1a73b2320ca42
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/quantization-and-low-bit.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k0_xray_shelf.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k1_xray_shelf_internals.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k1_dspine_photon_tala_lit.md
- epyc-inference-research:scripts/benchmark/quant_loopchk.py@520484fcb
approach: '1) Write a clean-room reference decoder in scalar C/Python alongside an AVX-512 VNNI microkernel implementing the
  published integer trellis-unpack arithmetic, verify edge-case sign/overflow equivalence, inspect published model tensor
  layouts for drafter alignment, and document CDNA2 INT8 matrix-instruction tiling constraints.

  2) Run the open-source error-propagation quantization pipeline on a 4B reference checkpoint entirely on CPU, convert the
  compensated weights to 4-bit GGUF using identical calibration matrices, and score KL divergence plus long-generation repetition
  stability against an uncompensated baseline.

  3) Persist structured JSON comparison tables and pytest suites validating bit-exact unpack behavior and quality gate verdicts.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_quant_shelf_int8_onecomp_qep.py
new_tests:
- tests/test_quant_shelf_int8_onecomp_qep.py
non_goals:
- Pure CPU screen (0 GPU, 0 CU); do not write HIP kernels until MFMA feasibility and KLD gates pass.
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/quantization-and-low-bit.md: b6f7518da720212bbc14a93ea6b6292ac8b713de
    epyc-root:research/deep-dives/intake-20261229-dec29/k0_xray_shelf.md: ae8a1f0675de7bd94cab8b53b42d0194ed0f9904
    epyc-root:research/deep-dives/intake-20261229-dec29/k1_xray_shelf_internals.md: 7faadba66c0841f5c8f9403c0eebb16218af7805
    epyc-root:research/deep-dives/intake-20261229-dec29/k1_dspine_photon_tala_lit.md: 2476eb78f49df8c9d058a4bdb6dc45427fd4f75f
    epyc-inference-research:scripts/benchmark/quant_loopchk.py@520484fcb: 3be2fdd9e86b4c5a47f083892924c6e3f0aed799
---
