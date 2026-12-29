---
schema: epyc.brief.v1
id: MEM-PROVGAUGE-LIFT-AND-GRADER-AUDIT-1
box_text_sha: t:3f4e843050b85f0e
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/memory-program.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k0_hapc_slaucb_provgauge.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k1_hapc_slaucb_prov.md
- epyc-orchestrator:scripts/autopilot/memdelta_controlled_matrix.py@ecc70ee5e
- epyc-orchestrator:src/trace/store.py@ecc70ee5e
approach: '1) Extend the controlled memory-evaluation harness with closed-book confidence regimes, token-budget-matched lexical
  and chronological retrieval comparators, and an accounting mode charging offline ingestion/summarization tokens against
  net efficiency.

  2) Implement exact paired significance testing with multiple-hypothesis correction alongside a cross-model grading agreement
  auditor reporting inter-rater reliability and systematic per-arm score skew.

  3) Validate statistical verdicts against synthetic oracle, distractor, and lexical-proxy test fixtures plus a hundred-item
  host smoke run emitting checksummed Markdown and JSON summaries.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_mem_provgauge_lift_grader_audit.py
new_tests:
- tests/unit/test_mem_provgauge_lift_grader_audit.py
non_goals:
- Offline CPU evaluation upgrade only; do not alter production SQLite memory stores.
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/memory-program.md: 0b480080a0b37266a4d873650406888f1e00034a
    epyc-root:research/deep-dives/intake-20261229-dec29/k0_hapc_slaucb_provgauge.md: a9ed0cef8b028cb74fe2190d4dac0d656888df0b
    epyc-root:research/deep-dives/intake-20261229-dec29/k1_hapc_slaucb_prov.md: 46cd87510b9e18f29542dab9e20c52804f6ce0b8
    epyc-orchestrator:scripts/autopilot/memdelta_controlled_matrix.py@ecc70ee5e: a372f2829e5bcd5577066633b85b83b0dcc1b59a
    epyc-orchestrator:src/trace/store.py@ecc70ee5e: ba8569e79efda37d1d2c6d8e0b92148537b5efec
---
