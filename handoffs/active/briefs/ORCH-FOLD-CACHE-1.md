---
schema: epyc.brief.v1
id: ORCH-FOLD-CACHE-1
box_text_sha: t:0d0840082490606c
author: planning
written: '2026-12-02'
accepted: owner
where:
- epyc-orchestrator:src/context_compression.py
- epyc-orchestrator:src/api/routes/openai_compat.py
- epyc-orchestrator:src/features.py
approach: 'First register default-False session_keyed_fold_cache in src/features.py and orchestration/runtime_flags.spec.yaml.
  Second add a bounded LRU/TTL SessionFoldCache in src/context_compression.py keyed on (x_session_id, fold_watermark) that
  stores the canonical folded prefix bytes and only re-folds when post-watermark token growth crosses the configured boundary.
  Third wire openai_compat.py to reuse the cached folded prefix verbatim across turns, route summarization through LLMPrimitives,
  increment an explicit fold-failure metric on errors instead of silently ignoring them, and expose true post-fold prompt_tokens
  in usage.

  '
acceptance: 'Verified unit tests: byte-identical folded prefixes across 5 consecutive post-fold turns, fail-loud error counter
  on simulated fold failure, x_session_id isolation across concurrent sessions, and byte-identical flag-off behavior.'
non_goals:
- Do not enable session_keyed_fold_cache by default or modify client-side shell code.
tier: local
grounded:
  at: '2026-12-02'
  blobs:
    epyc-orchestrator:src/context_compression.py: 323a8b8920213929feea749afbdbe4f84c23ed3c
    epyc-orchestrator:src/api/routes/openai_compat.py: 72ca704d859912b9a5aaccf345054d7a21af1501
    epyc-orchestrator:src/features.py: 6a6521b5b885295b84810e3df4f246b1607ef2f8
---
