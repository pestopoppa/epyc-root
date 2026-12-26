---
schema: epyc.brief.v1
id: CPU-LEANNATIVE-NARROW-ACC-SCREEN-1
box_text_sha: t:eb1524774f6fe285
author: intake
written: '2026-12-26'
accepted: owner
where:
- epyc-root:handoffs/active/cpu-decode-roofline-program.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_lean_gcc.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k1_lean2.md
approach: '1) Prove overflow-free accumulation bounds via SMT for delayed integer widening (vpmaddwd packing before vpaddd)
  on Q4_K, IQ4, and Q8_0 x Q8_K Zen 5 AVX-512 dot kernels.

  2) Benchmark candidate kernels on isolated Cool-48T EPYC Nodes 2+3 with rotating ABBA order against stock v14 kernels and
  verify bit/KLD exactness.

  3) Record a brief packed-int16 VALU vs int8 MFMA design note for MI210 and stop cleanly if Zen 5 gain is <2%.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_cpu_leannative_narrow_acc.py
new_tests:
- tests/test_cpu_leannative_narrow_acc.py
non_goals:
- Never run 96T full-box benchmarks (strict Cool-48T Nodes 2+3 only) and do not port full Lean 4 runtime backends.
tier: sol
grounded:
  at: '2026-12-26'
  blobs:
    epyc-root:handoffs/active/cpu-decode-roofline-program.md: 37806001f369426cae2d1440cf762f8d502994c2
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_lean_gcc.md: db3540766499b725ec0b651749d3598a692b0f84
    epyc-root:research/deep-dives/intake-20261226-dec26/k1_lean2.md: 9e52ee1774474499ed1ba3a823a219c5ee29b967
---
