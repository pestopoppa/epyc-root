---
schema: epyc.brief.v1
id: QUANT-BP211-DERPK-AND-EQ-OFFLINE-SCREEN-1
box_text_sha: t:1856cd1510e7951c
author: intake
written: '2027-01-01'
accepted: owner
where:
- epyc-root:handoffs/active/quantization-and-low-bit.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w0_mxfp4_bp211.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w0_llamacpp_vnni_eq.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w1_quant_repos_codex.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w2_derpk31_hermes_ext.md
approach: '1) Write a host-side Python reference implementing page-aligned progressive bit-plane storage (three separate nibble
  planes plus residency-aware recovery) and evaluate two-, three-, and four-bit reconstruction using our full-vocabulary KLD,
  total-variation, worst-percentile CVaR, and confident-flip metrics.

  2) Build an analytical PCIe Gen4 streaming crossover model contrasting host-to-device bandwidth savings for cold experts
  against single-request launch overhead and warp-level mixed-precision safety rules.

  3) Add a matched trellis-codebook comparison for Magnitude elastic formats (1024-entry table with Hadamard input rotation)
  against EXL3 and FROST so any downstream HIP kernel investment has an explicit GO or DROP verdict.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_quant_bp211_derpk_eq_offline_screen.py
new_tests:
- tests/test_quant_bp211_derpk_eq_offline_screen.py
non_goals:
- Pure-CPU zero-CU offline feasibility screen only; zero C++/HIP kernel edits prior to GO.
tier: sol
grounded:
  at: '2027-01-01'
  blobs:
    epyc-root:handoffs/active/quantization-and-low-bit.md: cec637a9788953e380960e4f2ad3de1c84e1506f
    epyc-root:research/deep-dives/intake-20270101-jan01/w0_mxfp4_bp211.md: 2994667b1bdbb8c3bdd612a6e774a85a05bad394
    epyc-root:research/deep-dives/intake-20270101-jan01/w0_llamacpp_vnni_eq.md: 0a9078957454110dd1aba31850cd4425acc9b04c
    epyc-root:research/deep-dives/intake-20270101-jan01/w1_quant_repos_codex.md: 58448a4225686583da27fab97ed07e9b9337c346
    epyc-root:research/deep-dives/intake-20270101-jan01/w2_derpk31_hermes_ext.md: 4770bc53a7e53a5f0265a7c090087d83dfba3163
---
