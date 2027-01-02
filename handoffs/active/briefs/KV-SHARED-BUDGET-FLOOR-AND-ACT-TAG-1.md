---
schema: epyc.brief.v1
id: KV-SHARED-BUDGET-FLOOR-AND-ACT-TAG-1
box_text_sha: t:e1ca7c809c4bf750
author: intake
written: '2027-01-02'
accepted: owner
where:
- epyc-root:handoffs/active/kv-cache-program.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w0_tundra_paged_kv.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w0_tundra_v032.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w1_tundra_v032_prs.md
approach: '1) Implement a shared HBM budget allocator that reserves a strict single-context KV floor from measured free VRAM
  before admitting cached hybrid experts.

  2) Attach explicit host-and-device validated layout tags separating 72-byte verify from 80-byte prompt activation structs
  alongside deterministic non-timing-dependent expert routing and fail-fast routed-LoRA guards.

  3) Run unit OOM-floor tests, mismatched-tag abort tests, and 8-run greedy determinism checks once the prerequisite FROST
  port lands.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_kv_shared_budget_act_tag.py
new_tests:
- tests/test_kv_shared_budget_act_tag.py
non_goals:
- Exclude NVIDIA PTX FTZ inline instructions; remain gated behind KRN-FROST-GFX90A-ZEN5-PORT-AND-OVERFLOW-1.
tier: sol
grounded:
  at: '2027-01-02'
  blobs:
    epyc-root:handoffs/active/kv-cache-program.md: 84a89f0f881d1f3a723c4d1508143d79ce2b8a5c
    epyc-root:research/deep-dives/intake-20270102-jan02/w0_tundra_paged_kv.md: 667949cbc52864c38d6a5443f6ebca49c7c797b3
    epyc-root:research/deep-dives/intake-20270102-jan02/w0_tundra_v032.md: 04ee6a43c603d22502ab43912c60f88574070ca5
    epyc-root:research/deep-dives/intake-20270102-jan02/w1_tundra_v032_prs.md: bbc8814a9aab83920ad283dd3e645d6b5ae998ff
---
