# MEM-BM25F-FIELD-WEIGHT-SCREEN-1 — offline receipt (2026-12-13)

**Verdict: DROP (not evaluable) — no GO. No MRR/Recall/latency numbers were measured.**

## What landed
`scripts/vidya/adapters/repl_retrieval_eval.py` (additive; incumbent readers untouched): `bm25f_rank` (pure-Python BM25F,
weights title 3 / aliases 3 / answers 2 / body 1, k1 1.2, b 0.75), `fts5_bm25f_rank` (SQLite FTS5 `bm25(t,w...)`),
`flat_bm25_rank` (unweighted control), `rrf_fuse` (for a dense ranking, if supplied), `screen_metrics` (MRR, R@5, R@10, p50/p95 ms).
Tests: `tests/vidya/test_repl_retrieval_bm25f.py` + existing adapter tests, 24 passed; ruff clean.

## Why no comparison table
1. The frozen REPL-EMB-2.2 corpus/queries (`/mnt/raid0/llm/tmp/repl-emb-22-20261020/run/queries-labelled.jsonl`, pinned in
   `FROZEN-AT-LAUNCH.sha256`) are absent from disk; only sidecars/analysis remain in `data/repl_retrieval_eval/`.
2. That eval is code-span retrieval (gold = file line spans). It has no title/aliases/answers fields, so BM25F field
   weights have nothing to act on there. `repl_retrieval_eval.py` is a sidecar reader and holds no incumbent ranker or dense arm.
3. The incumbent FTS5+dense+RRF hybrid (MEMRL-RAW-LOG-HYBRID-FTS5) was not reachable from this worktree, so no A/B was run.

| arm | MRR | R@5 | R@10 | p50 ms | p95 ms |
|---|---|---|---|---|---|
| incumbent | not measured | | | | |
| BM25F / FTS5-BM25F | not measured | | | | |

Synthetic unit fixtures show the mechanism works (field hit outranks body-only hit) but are not evidence of retrieval gain.
Re-open if a memory-recall corpus with title/alias/answer fields and labelled queries is frozen; the harness above is ready.
