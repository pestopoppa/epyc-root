---
schema: epyc.brief.v1
id: DF2-DRAFT-SHARED-COMPUTE-BUF-1
box_text_sha: t:ce566704c27d0938
author: intake
written: '2026-12-17'
accepted: owner
where:
- epyc-root:handoffs/active/speculative-decoding.md
approach: 'On the v14 rebase, adopt upstream llama.cpp PR #34202 (d316259) child-scheduler compute-buffer sharing between
  draft and target contexts; certify identical greedy output, unchanged acceptance, and VRAM savings on :8070 MTP/DFlash2.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_df2_shared_compute_buf.py
new_tests:
- tests/test_df2_shared_compute_buf.py
non_goals:
- Do not mutate production v13.1; stage strictly on experimental v14 rebase.
tier: local
grounded:
  at: '2026-12-17'
  blobs:
    epyc-root:handoffs/active/speculative-decoding.md: 35e151a3b13a51fb86369e47c1a81e687d6c243b
quality_override: intake-stage4-new-box-brief
---
