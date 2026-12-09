---
schema: epyc.brief.v1
id: EVL14-MEMDELTA-CONTROLLED-MATRIX-1
box_text_sha: t:76ba18f914e7222e
author: intake
written: '2026-12-09'
accepted: auto
where:
- epyc-orchestrator:scripts/autopilot/skill_efficacy_paired_ab.py
- epyc-root:research/deep-dives/intake-20261209-dec9/w2d-kv-recomp-and-memory-bench.md
approach: 'Create a strict fail-closed Python schema/matrix validator for memory benchmark receipts requiring matched embedders,
  verbatim-RAG baselines, per-category confidence intervals, complete abstention denominators, and pinned judge versions.

  '
acceptance: Controlled memory-eval matrix validator and unit tests pass (rejecting unmatched embedders, omitted verbatim-RAG
  arms, missing failure denominators, or pooled cross-judge scores) with 0 ruff errors.
non_goals:
- Do not run full LongMemEval inference campaigns as part of this validator build.
tier: terra
grounded:
  at: '2026-12-09'
  blobs:
    epyc-orchestrator:scripts/autopilot/skill_efficacy_paired_ab.py: c4cff0117fd19ae2cc1e21f92cff3741b697e52a
    epyc-root:research/deep-dives/intake-20261209-dec9/w2d-kv-recomp-and-memory-bench.md: 27134d6d6f4474d2c43e62c2ccf63ed2b2ae9171
---
