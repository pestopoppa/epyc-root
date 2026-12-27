---
schema: epyc.brief.v1
id: TERNARY-T3P5-ZEN5-GFX90A-SCREEN-1
box_text_sha: t:9d865baf01fdc72e
author: intake
written: '2026-12-27'
accepted: owner
where:
- epyc-root:handoffs/active/quantization-and-low-bit.md
- epyc-root:research/deep-dives/intake-20261227-dec27/k0_ternarynet.md
- epyc-root:research/deep-dives/intake-20261227-dec27/k1_misc_a.md
- epyc-root:research/deep-dives/intake-20261227-dec27/k2_serving_prs.md
approach: '1) Compile the pinned MIT fork commit in an isolated build tree targeting AVX-512 VNNI and execute its full vector-dot
  and sub-block repacking test binaries before running any model weights.

  2) Time repacked ternary/quinary routed-expert execution on Nodes 2 and 3 (48 threads) alongside lazy page-cache embedding
  reads versus resident RAM, and inspect the fork''s GPU directory to map CDNA2 kernel coverage.

  3) Score surviving configurations through the newly extended deep-reasoning collapse harness across three output budgets
  and stop immediately if retention or hybrid throughput falls below threshold.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_ternary_t3p5_zen5_gfx90a_screen.py
new_tests:
- tests/test_ternary_t3p5_zen5_gfx90a_screen.py
non_goals:
- Never run 96T benchmarks (strict Cool-48T Nodes 2+3) and do not promote any ternary arm failing the paired long-reasoning
  collapse gate.
tier: sol
grounded:
  at: '2026-12-27'
  blobs:
    epyc-root:handoffs/active/quantization-and-low-bit.md: c0e76fa706b8545c92f3229c5b975d93c89ebe40
    epyc-root:research/deep-dives/intake-20261227-dec27/k0_ternarynet.md: 2695f79878fad10c8f301167f174670476ab186f
    epyc-root:research/deep-dives/intake-20261227-dec27/k1_misc_a.md: 205ec5984b6a2979be1e3b8bbd70772ac235d083
    epyc-root:research/deep-dives/intake-20261227-dec27/k2_serving_prs.md: 5401cba1406eb3fa7ea60a4daef64fc8984e7875
---
