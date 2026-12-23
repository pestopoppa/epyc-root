---
schema: epyc.brief.v1
id: HYG-SSE-COMPOSITIONAL-TCP-BYTE-BUDGET-1
box_text_sha: t:e3b4fe8b08a09317
author: intake
written: '2026-12-23'
accepted: owner
where:
- epyc-orchestrator:src/api/routes/passthrough.py@9e51af06e
- epyc-orchestrator:src/api/routes/openai_compat.py@9e51af06e
- epyc-orchestrator:src/api/streaming_bridge.py@9e51af06e
- epyc-orchestrator:tests/unit/test_cs14_token_streaming.py@9e51af06e
- epyc-root:research/deep-dives/intake-20261223-dec23/w0i.md
approach: '1) Fix two confirmed code observations in src/api/routes/passthrough.py: add streaming early-refusal staged shutdown
  (half-close + bounded drain before close so HTTP clients actually receive 413 during large uploads) and make body_iter inspect
  run_upstream end-event exception payloads instead of exiting cleanly as EOF. 2) Enforce cumulative encoded-byte admission
  caps and cancellation-aware byte-bounded queues in streaming_bridge.py so slow consumers or aborted connections cannot bloat
  host RAM or leak upstream reservations. 3) Build a model-free loopback TCP socket test suite + extend test_cs14_token_streaming.py
  to replay compositional chat/voice SSE boundaries.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_cs14_token_streaming.py tests/unit/test_sse_compositional_tcp_budget.py
new_tests:
- tests/unit/test_sse_compositional_tcp_budget.py
non_goals:
- Do not replace httpx/uvicorn with Rattle engines or touch live serving ports.
tier: luna
grounded:
  at: '2026-12-23'
  blobs:
    epyc-orchestrator:src/api/routes/passthrough.py@9e51af06e: e734f3a8aa660a7370e589a02b78f9c01e218782
    epyc-orchestrator:src/api/routes/openai_compat.py@9e51af06e: 03861315103e7219dbe1301164609c5415c75201
    epyc-orchestrator:src/api/streaming_bridge.py@9e51af06e: 37376d480ee0b60360f6ead5fbc4847832f56bcc
    epyc-orchestrator:tests/unit/test_cs14_token_streaming.py@9e51af06e: bdaf78c7c0227e469be1c369607c2869c7cc90ea
    epyc-root:research/deep-dives/intake-20261223-dec23/w0i.md: e071c511a517a07a498089df64080400743a7ccc
---
