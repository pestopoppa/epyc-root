---
schema: epyc.brief.v1
id: AK-AGENTV-FORUM-LINEAGE-1
box_text_sha: t:a258dbcc845d6054
author: intake
written: '2026-12-26'
accepted: owner
where:
- epyc-root:handoffs/active/autokernel-akx-program.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_flydsl.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_inline1.md
approach: '1) Add a run-scoped JSONL investigation forum allowing parallel AutoKernel workers to post failed/passed kernel
  hypotheses with deterministic replay IDs.

  2) Track demand-sensitive GPU-credit budgets that explicitly debit verification runs so speculative unverified edits cannot
  starve the verification queue.

  3) Score verified speedups along Git-ancestry lineage so ancestor improvements receive monotonic credit without double-counting.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_ak_agentv_forum_lineage.py
new_tests:
- tests/test_ak_agentv_forum_lineage.py
non_goals:
- Do not couple standalone AutoKernel campaigns to hosted Inferact services or MI355X-specific vLLM forks.
tier: luna
grounded:
  at: '2026-12-26'
  blobs:
    epyc-root:handoffs/active/autokernel-akx-program.md: 1013a02589b50fd60c765e01b304acc6183d16d2
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_flydsl.md: 60c11793a88da9c3e7a6fcbe1aa70d7e4884e458
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_inline1.md: a7d0ae542e9faca33c4f7fbeade95eb834b50b61
---
