---
schema: epyc.brief.v1
id: V141-FLYDSL-GFX90A-A16W16-PROBE-1
box_text_sha: t:cd4d0ee54b1e3fc1
author: intake
written: '2026-12-26'
accepted: owner
where:
- epyc-root:handoffs/active/kernel-champion-and-promotion.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_flydsl.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k1_layout_olive.md
- epyc-inference-research:scripts/analysis/gfx90a_hazard_gate.py@478a77892
approach: '1) Probe ROCm/FlyDSL convert-gpu-to-rocdl{chipset=gfx90a} lowering for wave64 FP16/BF16 MFMA dense prefill GEMM
  (M,N,K>=2048), bypassing CDNA3/4 FP8 copy atoms absent on MI210.

  2) Cross-check tensor layout algebra against ColfaxResearch/layout-categories (Tract) invariants before compiling to HSACO.

  3) Benchmark paired against stock rocBLAS/HIP on isolated MI210 and stop cleanly with a compiler-gap receipt if speedup
  is <2%.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_v141_flydsl_gfx90a_probe.py
new_tests:
- tests/test_v141_flydsl_gfx90a_probe.py
non_goals:
- Do not block v14@3be46ad2a production serving or attempt native FP8 MFMA lowering on gfx90a.
tier: sol
grounded:
  at: '2026-12-26'
  blobs:
    epyc-root:handoffs/active/kernel-champion-and-promotion.md: 43d416568df09b44ce1f1565866856f23deaca5b
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_flydsl.md: 60c11793a88da9c3e7a6fcbe1aa70d7e4884e458
    epyc-root:research/deep-dives/intake-20261226-dec26/k1_layout_olive.md: cd25604dc56529739c8d66d3fe9c1ffecdfa3c08
    epyc-inference-research:scripts/analysis/gfx90a_hazard_gate.py@478a77892: 5f34f47b2d70fdae6ca83dd8903806e9966469e1
---
