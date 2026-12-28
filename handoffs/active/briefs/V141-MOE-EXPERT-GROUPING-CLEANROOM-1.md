---
schema: epyc.brief.v1
id: V141-MOE-EXPERT-GROUPING-CLEANROOM-1
box_text_sha: t:43a28b0b4e10c282
author: intake
written: '2026-12-28'
accepted: owner
where:
- epyc-root:handoffs/active/kernel-champion-and-promotion.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k0_llmasm_mitnc.md
approach: '1) Write an independent clean-room specification and prototype that clusters active token routes by expert identifier
  across concurrent decode rows (width 3 to 16) while keeping inverse scatter maps, top-r precision classes, and threadpool
  dispatch predicates intact.

  2) Verify exact route permutation, fallback handling, and numerical agreement across widths 1 through 16 on both CDNA2 wave64
  HIP and Cool-48T AVX-512 host kernels.

  3) Run at most three balanced ABBA blocks at zero and 4K context, keeping the path default-OFF unless aggregate throughput
  clears the 3% paired confidence floor with p99 regression at most 1%.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_v141_moe_expert_grouping_cleanroom.py
new_tests:
- tests/test_v141_moe_expert_grouping_cleanroom.py
non_goals:
- Zero code, assembly, or derivative reuse from MITNC-1.0 alesha-pro/llm.asm (strict D1 license firewall).
tier: sol
grounded:
  at: '2026-12-28'
  blobs:
    epyc-root:handoffs/active/kernel-champion-and-promotion.md: 70d8e73935862951ffff231fff0af64e9c391fdd
    epyc-root:research/deep-dives/intake-20261228-dec28/k0_llmasm_mitnc.md: 5f3c03d6bad332e1e8a53358c0253ed8f5546e14
---
