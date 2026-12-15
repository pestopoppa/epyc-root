---
schema: epyc.brief.v1
id: HARNESS-INTERWHEN-VERIFY-MONITOR-1
box_text_sha: t:54c31d5dc030ed94
author: intake
written: '2026-12-15'
accepted: owner
where:
- epyc-orchestrator:src/api/routes/chat_pipeline/stream_adapter.py
approach: 'Add a feature-flagged streaming step_extractor/verify/fix hook to stream_adapter.py restricted initially to deterministic
  compiler/pytest/JSON-schema/tool-policy checks so mid-trace errors trigger immediate correction without LLM judge noise.

  '
acceptance: Default-OFF parity and deterministic verifier intervention unit tests pass pytest + ruff clean, plus frozen coder-slice
  AA-repeat pass@1 and latency receipt.
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-orchestrator:src/api/routes/chat_pipeline/stream_adapter.py: 3639069e111582101edd209207c028da9a7ba746
---
