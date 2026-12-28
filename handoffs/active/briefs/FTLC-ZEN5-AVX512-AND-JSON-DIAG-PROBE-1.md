---
schema: epyc.brief.v1
id: FTLC-ZEN5-AVX512-AND-JSON-DIAG-PROBE-1
box_text_sha: t:f9c8f4b36bc271cf
author: intake
written: '2026-12-28'
accepted: owner
where:
- epyc-root:handoffs/active/cpu-decode-roofline-program.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k0_ftlc.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k1_harness_table_ftlc.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k2_ocd_rhe_ftlc.md
approach: '1) Build an isolated source-complete standalone CPU kernel suite covering eight AVX2, AVX-512, VNNI, and BF16 microkernels
  and check numerical parity plus instruction disassembly against pinned GCC and Clang builds.

  2) Implement a strict stderr parser enforcing JSON-lines decoding only on exit codes 0 and 1 while preserving plain-text
  fault capture on exit codes 2 and 4 across six diagnostic and three optimization-diff fixtures.

  3) Time up to twenty randomized single-edit compile-plus-test cycles under Cool-48T affinity against GCC/Clang, halting
  on the first semantic mismatch or if runtime regresses past 5%.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_ftlc_zen5_avx512_diag_probe.py
new_tests:
- tests/test_ftlc_zen5_avx512_diag_probe.py
non_goals:
- Never attempt to replace hipcc/ROCm device compilation and never execute 96-thread benchmarks (strict D3 policy).
tier: sol
grounded:
  at: '2026-12-28'
  blobs:
    epyc-root:handoffs/active/cpu-decode-roofline-program.md: 0bdc0d4ef919541de20e8ab1079537acda189c2d
    epyc-root:research/deep-dives/intake-20261228-dec28/k0_ftlc.md: 57b8f63e934f55c51d4479be74238c72fb1b1b92
    epyc-root:research/deep-dives/intake-20261228-dec28/k1_harness_table_ftlc.md: c96d1238dc67fd5fe7cd2f9562d109b3a0760f59
    epyc-root:research/deep-dives/intake-20261228-dec28/k2_ocd_rhe_ftlc.md: 89692a846393adc074b3376e2e20668a6c428500
---
