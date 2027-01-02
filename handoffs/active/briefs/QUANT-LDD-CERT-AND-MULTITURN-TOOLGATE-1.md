---
schema: epyc.brief.v1
id: QUANT-LDD-CERT-AND-MULTITURN-TOOLGATE-1
box_text_sha: t:44614f5441759496
author: intake
written: '2027-01-02'
accepted: owner
where:
- epyc-root:handoffs/active/quantization-and-low-bit.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w0_xspace_main.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w0_xspace_runs.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w1_xspace_q4.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w1_xspace_q3.md
approach: '1) Add strict-argmax certificate checking and whole-response stability reporting to our offline quantization verifier.

  2) Author clean-room EPYC multi-turn tool-calling fixtures scoring turn-10+ schema validity, raw XML tag leaks, reasoning-buried
  invocations, and silent stops.

  3) Record verified Q4_K_XL versus GSQ-RCO Q3_K reference baselines for gating local stock and dynamic quants.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_quant_ldd_multiturn_toolgate.py
new_tests:
- tests/test_quant_ldd_multiturn_toolgate.py
non_goals:
- Clean-room EPYC fixtures only; copy zero code or prompts from unlicensed xpid-dev/x-space; zero GPU spend.
tier: sol
grounded:
  at: '2027-01-02'
  blobs:
    epyc-root:handoffs/active/quantization-and-low-bit.md: 8a881269d2286a428eff70f563f2ab5a35c117b6
    epyc-root:research/deep-dives/intake-20270102-jan02/w0_xspace_main.md: 54ef755068a1459d971252d329cc541607c05a64
    epyc-root:research/deep-dives/intake-20270102-jan02/w0_xspace_runs.md: 264b80dfd0ef91e43546906c122a099e14127775
    epyc-root:research/deep-dives/intake-20270102-jan02/w1_xspace_q4.md: 17d81673354cf38edd12d1b0462261de63710e31
    epyc-root:research/deep-dives/intake-20270102-jan02/w1_xspace_q3.md: 681f2c5a5d9729b4993e8d1a9524a8ba4935e62d
---
