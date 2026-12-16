---
schema: epyc.brief.v1
id: QSA-LEASE-AND-QUEST-OFFLINE-SCREEN-1
box_text_sha: t:2abd39af696862ca
author: intake
written: '2026-12-16'
accepted: owner
where:
- epyc-root:handoffs/active/long-context-program.md
- epyc-llama:src/models/deepseek32.cpp
approach: 'Inside existing QSA-GVR-TOPK-1 LLAMA_QSA_TOPK_SCORE_DUMP offline replay (zero extra GPU), evaluate Lease ReLU-weighted
  Lipschitz certified-step fraction at 32K/256K/704K (DROP if <30%) alongside matched-budget Quest channel-extrema page selection
  vs dense/QSA/LSA.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_qsa_lease_quest_replay.py
new_tests:
- tests/test_qsa_lease_quest_replay.py
non_goals:
- Do not run live GPU captures or modify LSA-COVERAGE-PROXY-SCREEN-1 GO criteria.
tier: local
grounded:
  at: '2026-12-16'
  blobs:
    epyc-root:handoffs/active/long-context-program.md: 8d7dce35000eea3e6cd59e967d2ad21c9a56d601
    epyc-llama:src/models/deepseek32.cpp: 12cc4ab2ac5aed992d4d5efc2134de4ffb698614
quality_override: intake-stage4-new-box-brief
---
