---
schema: epyc.brief.v1
id: LC-BM25-REPLAY-HARNESS-SCREEN-1
box_text_sha: t:d1e44b01a3b4dfe8
author: intake
written: '2026-12-07'
accepted: auto
where:
- epyc-root:handoffs/active/long-context-program.md
approach: 'Split long documents into ~512-token chunks outside the inference engine, score chunks with rank-BM25 against the
  query, deduplicate overlapping spans, append top-k excerpts immediately before the question, and measure held-out accuracy
  and latency against plain full-context, length-matched padding, and thinking-on baselines without touching model kernels.

  '
acceptance: Paired JSON receipt over frozen held-out long-context tasks (thinking-on control included) reports accuracy, end-to-end
  latency, added tokens, and complete error/abstention denominators with GO/DROP threshold (>= 3 pp accuracy gain at <= 15%
  latency overhead).
non_goals: []
tier: local
grounded:
  at: '2026-12-07'
  blobs:
    epyc-root:handoffs/active/long-context-program.md: a7cb7af14d3a80a35a7d9ed7640795750f116ce2
---
