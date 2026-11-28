---
schema: epyc.brief.v1
id: VB-CC-MERGE-ANCHOR
box_text_sha: t:a34f2856c59e37be
author: wrap-up
written: '2026-11-28'
accepted: auto
where:
- epyc-root:scripts/vidya/adapters/committed_conclusion.py
- epyc-root:tests/vidya/test_committed_conclusion_adapter.py
approach: 'Include actual merge-result diffs in the introduction-history search and retain the native quote, identity and
  grade checks. Exercise a merge-only task and artifact, a later nonmerge verdict correction and the correct introduction
  SHA.

  '
acceptance: python3 -m pytest -q tests/vidya/test_committed_conclusion_adapter.py
non_goals: []
tier: local
grounded:
  at: '2026-11-28'
  blobs:
    epyc-root:scripts/vidya/adapters/committed_conclusion.py: 2ebb3a5b24bbf533d1222040c8419a95d1e57f76
    epyc-root:tests/vidya/test_committed_conclusion_adapter.py: b6aac59502c35ba692029de25fcfe393f0320e6a
---
