---
schema: epyc.brief.v1
id: EV-THINKLEAK-PARSER-GUARD-1
box_text_sha: t:cabc4c11cd78a6fc
author: intake
written: '2026-12-01'
accepted: owner
where:
- epyc-orchestrator:scripts/benchmark/debug_scorer.py
approach: 'Patch debug_scorer.py to handle asymmetric stray-</think> and unclosed-<think> tags cleanly and wire MIT think-leakage
  MARKERS + frac_think_close_no_open telemetry lints onto thinking_off() evals.

  '
acceptance: Pytest covers matched, stray-close, unclosed, and nested-tag fixtures with 100% pass, and offline replay over
  retained thinking_off() eval logs reports baseline leakage rate and score deltas.
non_goals: []
tier: local
grounded:
  at: '2026-12-01'
  blobs:
    epyc-orchestrator:scripts/benchmark/debug_scorer.py: 2ad2d664263bec73fc8d4198528e41f84cf43272
---
