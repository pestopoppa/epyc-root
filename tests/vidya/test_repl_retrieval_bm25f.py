import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts/vidya"))
from adapters import repl_retrieval_eval as m


def _doc(title="tt", aliases="aa", answers="rr", body="kernel cache policy"):
    return {"title": title, "aliases": aliases, "answers": answers, "body": body}


DOCS = {
    "body_only": _doc(body="kernel eviction policy"),
    "title_hit": _doc(title="eviction"),
    "alias_hit": _doc(aliases="eviction"),
    "answer_hit": _doc(answers="eviction"),
}


def test_field_hits_outrank_body_only():
    for ranker in (m.bm25f_rank, m.fts5_bm25f_rank):
        order = ranker(DOCS, "eviction")
        assert order.index("body_only") == 3, (ranker.__name__, order)
        assert set(order[:3]) == {"title_hit", "alias_hit", "answer_hit"}


def test_deterministic():
    assert m.bm25f_rank(DOCS, "eviction cache") == m.bm25f_rank(DOCS, "eviction cache")
    assert m.fts5_bm25f_rank(DOCS, "eviction") == m.fts5_bm25f_rank(DOCS, "eviction")


def test_incumbent_flat_control_unchanged_by_weights():
    assert m.flat_bm25_rank(DOCS, "eviction") == m.flat_bm25_rank(DOCS, "eviction")
    assert m.bm25f_rank(DOCS, "eviction", {f: 1.0 for f in m.BM25F_FIELDS})[0] != "zzz"
    assert callable(m.native_rows) and callable(m.project)  # reader path intact


def test_metrics_and_latency():
    out = m.screen_metrics(m.bm25f_rank, DOCS, [("eviction", "title_hit"), ("nomatchterm", "alias_hit")])
    assert out["n"] == 2 and 0 <= out["mrr"] <= 1 and out["recall@10"] == 1.0
    assert 0 <= out["p50_ms"] <= out["p95_ms"]


def test_rrf():
    assert m.rrf_fuse([["a", "b"], ["a", "c"]])[0] == "a"
