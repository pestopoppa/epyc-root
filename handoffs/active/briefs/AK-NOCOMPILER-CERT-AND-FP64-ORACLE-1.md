---
schema: epyc.brief.v1
id: AK-NOCOMPILER-CERT-AND-FP64-ORACLE-1
box_text_sha: t:f10b46983a158e3f
author: intake
written: '2026-12-25'
accepted: owner
where:
- epyc-inference-research:scripts/analysis/gfx90a_hazard_gate.py@478a77892
- epyc-inference-research:scripts/analysis/akx_lachesis_litmus_and_sentryward.py@478a77892
- epyc-root:handoffs/active/autokernel-akx-program.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w0b.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w0c.md
approach: '1) Add a fast C/NumPy exhaustive 65,536-bit-pattern verifier covering all BF16/FP16 encodings (normals, subnormals,
  signed zero, infinities, NaNs) to replace stochastic checks on unary/rounding transforms such as R7 bf16 CAS rounding. 2)
  Introduce a structured contract-first precondition and bit-vector lemma schema for generated integer/loop kernels alongside
  an FP64 reference oracle asserting that candidate error never exceeds the eager baseline ceiling. 3) Emit machine-readable
  accumulator-precision diagnostic receipts comparing FP32 vs reduced-precision accumulation paths and cover all gates with
  unit tests.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_ak_nocompiler_cert_fp64_oracle.py
new_tests:
- tests/test_ak_nocompiler_cert_fp64_oracle.py
non_goals:
- Do not build a full Lean 4 x86-64/gfx90a backend (monitored in M6) or promote unanchored PDF claims from intake-4559/4560.
tier: luna
grounded:
  at: '2026-12-25'
  blobs:
    epyc-inference-research:scripts/analysis/gfx90a_hazard_gate.py@478a77892: 5f34f47b2d70fdae6ca83dd8903806e9966469e1
    epyc-inference-research:scripts/analysis/akx_lachesis_litmus_and_sentryward.py@478a77892: e105549fb32d4b198d12bd1835ab1595bba86d86
    epyc-root:handoffs/active/autokernel-akx-program.md: 16da34e935a2a88999d6691a947db3371276dbb2
    epyc-root:research/deep-dives/intake-20261225-dec25/w0b.md: c1caf5648eb25dd8ae26134e7a8b6ddc13ead50d
    epyc-root:research/deep-dives/intake-20261225-dec25/w0c.md: 1beb2511e814d33bd8fcd35cb82d416ec0a76acb
---
