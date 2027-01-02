---
schema: epyc.brief.v1
id: DOCS-SINGLE-HW-IDENTITY-BUDGET-TABLES-1
box_text_sha: t:89b3eb016088cb94
author: intake
written: '2027-01-02'
accepted: owner
where:
- epyc-root:handoffs/active/engineering-hygiene-backlog.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w1_tundra_v032_docs.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w0_tundra_v032.md
- epyc-root:data/serving_scoreboard.json
approach: '1) Implement a deterministic Python formatter that ingests verified benchmark receipts and scoreboard metadata
  for our dual-MI210 plus Zen 5 DDR5 platform.

  2) Render standardized Markdown capacity-budget grids covering pure-GPU, pure-CPU, and hybrid offload profiles with explicit
  VRAM ceilings, residency counts, decode medians, and replay-determinism banners.

  3) Add unit fixtures validating formatting stability against current v15.0/v15.1 receipts with zero fabricated numbers.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_docs_single_hw_budget_tables.py
new_tests:
- tests/test_docs_single_hw_budget_tables.py
non_goals:
- Zero GPU execution or benchmark re-runs; consume only existing verified receipts.
tier: sol
grounded:
  at: '2027-01-02'
  blobs:
    epyc-root:handoffs/active/engineering-hygiene-backlog.md: 6a3f1966e3b52e43183c9e8cad1b1a947a99b626
    epyc-root:research/deep-dives/intake-20270102-jan02/w1_tundra_v032_docs.md: ccd6146ceee4aa857669e43616f040d7779ad2da
    epyc-root:research/deep-dives/intake-20270102-jan02/w0_tundra_v032.md: 04ee6a43c603d22502ab43912c60f88574070ca5
    epyc-root:data/serving_scoreboard.json: f260673f182bdd29dc2bfee7b1d9c8e60542f319
---
