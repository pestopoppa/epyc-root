---
schema: epyc.brief.v1
id: INF50-FREELONG-DISTANCE-DIAG-1
box_text_sha: t:dd3b13986f4b4d20
author: intake
written: '2026-12-03'
accepted: owner
where:
- epyc-inference-research:scripts/benchmark
approach: 'Add a needle-distance diagnostic harness (varying retrieval distance across d4k, d8k, d16k, d32k at fixed 32K prompt
  length) for INF-50 DFlash2 evaluations on Qwen3.6/3.8 hybrids. Run post-v11 under region-lock to check whether mean accepted
  tokens drop >15% with distance before prototyping any runtime 2K sentence working set.

  '
acceptance: 'Verified: diagnostic JSON records DFlash2 mean accepted tokens across needle depths d4k..d32k at fixed context
  length on MI210 or EPYC with an explicit GO/NO-GO verdict on the >15% distance-drop gate.'
non_goals:
- Do not implement runtime FreeLong drafter changes unless the >15% distance-drop gate triggers.
tier: local
grounded:
  at: '2026-12-03'
  blobs:
    epyc-inference-research:scripts/benchmark: tree:88d1a88dc310bc37cf79d0935bc27f85bacc0df2
---
