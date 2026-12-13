"""Read producer-authored UFH-12 retrieval-eval and embedder-speed sidecars.

Tasks VB-UFH12-RETR (REPL-EMB-2.2/2.4) and VB-UFH12-EMBSPEED (REPL-EMB-2.7 speed block). The
producer is the eval harness in ``epyc-orchestrator`` ``scripts/benchmark``; its write side,
``scripts/benchmark/repl_retrieval_capture.py`` (``RetrievalRun`` / ``SpeedRun``), emits
``<run_id>.belief_measurements.jsonl`` (offline recall) and ``<run_id>.speed.belief_measurements.jsonl``
(speed) beside the immutable record each ``finalize()`` writes. This reader loads that capture module
pinned by sha256 and uses ITS ``validate_row`` / ``validate_rows``, so writer and reader share one
definition of a well-formed row.

Two source kinds, one module, ONE ladder: ``repl-retrieval-eval`` (instrument ``offline_recall``)
and ``repl-embedder-speed`` (instrument ``offline_speed``) both register a projection into the
shared ``measurement`` class and are graded by ``claim_tuple.grade()`` alone. The two instruments
never pool: each source accepts only its own, and a sidecar holding anything else -- an online
``spill_pointer_follows`` row, the other offline instrument, a mix -- is refused whole. One malformed
row voids the whole sidecar. ``protocol_id`` is empty (no protocol is codified), so every row is an
observation until the constitution gains one.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import stat
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from claim_tuple import ClaimTuple, ProjectionError, register

ADAPTER_ID = "vidya.adapters.repl_retrieval_eval/v1"
AUTHORITY = "measurement"
SOURCE_KIND = "repl-retrieval-eval"
SPEED_SOURCE_KIND = "repl-embedder-speed"
ORCHESTRATOR_ROOT = Path("/workspace/repos/epyc-orchestrator")
PRODUCER_PATH = ORCHESTRATOR_ROOT / "scripts/benchmark/repl_retrieval_capture.py"
PRODUCER_SHA256 = "be6a0499a1e53307ee6cb6ff1200d6e5d7e29a46e4bfe859c7652c3513dd800e"
DEFAULT_ROOT = Path("/mnt/raid0/llm/epyc-orchestrator/data/repl_retrieval_eval")


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _producer() -> ModuleType:
    try:
        metadata = PRODUCER_PATH.lstat()
    except OSError as exc:
        raise ProjectionError(
            f"retrieval-eval capture module unavailable: {exc}"
        ) from exc
    if not stat.S_ISREG(metadata.st_mode) or metadata.st_nlink != 1:
        raise ProjectionError(
            "retrieval-eval capture module must be a regular single-link file"
        )
    if _sha256(PRODUCER_PATH) != PRODUCER_SHA256:
        raise ProjectionError(
            "retrieval-eval capture module bytes differ from reviewed sha256"
        )
    name = "_epyc_repl_retrieval_capture"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, PRODUCER_PATH)
    if spec is None or spec.loader is None:
        raise ProjectionError("retrieval-eval capture module cannot be loaded")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    except Exception as exc:
        sys.modules.pop(name, None)
        raise ProjectionError(
            f"retrieval-eval capture module cannot be loaded: {exc}"
        ) from exc
    return module


def _check_row(row: Any, producer: ModuleType, source_kind: str) -> None:
    try:
        problems = producer.validate_row(row)
    except Exception as exc:
        raise ProjectionError(f"retrieval-eval row validator failed: {exc}") from exc
    if problems:
        raise ProjectionError("retrieval-eval row refused: " + "; ".join(problems))
    if row["source_kind"] != source_kind:
        raise ProjectionError(
            f"{source_kind} was offered a {row['source_kind']} row "
            f"(instrument {row['instrument']}): the offline instruments never pool"
        )


def _record_path(sidecar: Path, row: dict, producer: ModuleType) -> Path:
    record = sidecar.parent / row["record_file"]
    if producer.sidecar_path(record).name != sidecar.name:
        raise ProjectionError(
            "retrieval-eval sidecar is not the sidecar of its named record"
        )
    return record


def _native(sidecar_path: str | Path, source_kind: str) -> tuple[dict, ...]:
    path = Path(sidecar_path)
    if not path.is_file():
        return ()
    producer = _producer()
    try:
        rows = [
            json.loads(line)
            for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ProjectionError(f"retrieval-eval sidecar unreadable: {exc}") from exc
    if not rows:
        return ()
    for row in rows:
        _check_row(row, producer, source_kind)
    try:
        set_problems = producer.validate_rows(rows)
    except Exception as exc:
        raise ProjectionError(
            f"retrieval-eval sidecar validator failed: {exc}"
        ) from exc
    if set_problems:
        raise ProjectionError(
            "retrieval-eval sidecar refused: " + "; ".join(set_problems)
        )
    _record_path(path, rows[0], producer)
    return tuple({"row": row, "sidecar_path": str(path)} for row in rows)


def native_rows(sidecar_path: str | Path) -> tuple[dict, ...]:
    """Recall, paired-diff and cost rows of one ``offline_recall`` sidecar (all or nothing)."""
    return _native(sidecar_path, SOURCE_KIND)


def speed_native_rows(sidecar_path: str | Path) -> tuple[dict, ...]:
    """Speed rows of one ``offline_speed`` sidecar (all or nothing)."""
    return _native(sidecar_path, SPEED_SOURCE_KIND)


def _project(native: Any, source_kind: str) -> ClaimTuple:
    if not isinstance(native, dict) or not isinstance(native.get("row"), dict):
        raise ProjectionError("retrieval-eval native capture row missing")
    row = native["row"]
    producer = _producer()
    _check_row(row, producer, source_kind)
    sidecar = Path(native.get("sidecar_path") or "")
    record = _record_path(sidecar, row, producer)
    present = record.is_file()
    verified = present and _sha256(record) == row["record_sha256"]
    extra = row["extra"]
    prov = extra["provenance"]
    detail: dict[str, Any] = {
        "schema": row["schema"],
        "producer": row["producer"],
        "emitted_at": row["emitted_at"],
        "row_sha256": row["row_sha256"],
        "sidecar_path": str(sidecar),
        "instrument": row["instrument"],
        "run_id": row["run_id"],
        "kind": row["kind"],
        "arm_id": row["arm_id"],
        "arm": extra["arm"],
        "mode": row["mode"],
        "query_category": row["query_category"],
        "k": row["k"],
        "locator": extra["locator"],
        "config_echo": extra["config_echo"],
        "samples": row["samples"],
        "digests": prov["digests"],
        "host_context": prov["host_context"],
        "provenance_sha256": extra["provenance_sha256"],
        "provenance": prov,
    }
    if row["kind"] == "paired_diff":
        detail["against"] = extra["against"]
    if source_kind == SOURCE_KIND:
        detail["rule"] = prov["rule"]
        detail["rule_amended"] = prov["rule"].get("amendment") is not None
    else:
        detail["noise_floor"] = row["samples"]["noise_floor"]
    return ClaimTuple(
        measurement_id=row["measurement_id"],
        metric=row["metric"],
        value=row["value"],
        date=row["date"],
        category=row["category"],
        claim=row["claim"],
        metric_direction=row["metric_direction"],
        protocol_id=row["protocol_id"],
        reps=row["reps"],
        reps_basis=row["reps_basis"],
        unit=row["unit"],
        attestation_path=str(record),
        attestation_sha256=row["record_sha256"],
        attestation_locator=f"{extra['locator']}|{record}#sha256={row['record_sha256']}",
        attestation_present=present,
        attestation_verified=True if verified else None,
        source_kind=source_kind,
        extra=detail,
    )


@register(SOURCE_KIND)
def project(native: Any) -> ClaimTuple:
    return _project(native, SOURCE_KIND)


@register(SPEED_SOURCE_KIND)
def project_speed(native: Any) -> ClaimTuple:
    return _project(native, SPEED_SOURCE_KIND)


# ---------------------------------------------------------------------------
# MEM-BM25F-FIELD-WEIGHT-SCREEN-1: offline BM25F field-weighting arm (additive; the readers above
# are untouched). Pure-stdlib so it runs CPU-only with no model. ``bm25f_rank`` is the candidate
# arm; ``flat_bm25_rank`` is the single-field incumbent-style control over the same documents.
# ---------------------------------------------------------------------------
import math
import re
import sqlite3
import time

BM25F_FIELDS = ("title", "aliases", "answers", "body")
BM25F_WEIGHTS = {"title": 3.0, "aliases": 3.0, "answers": 2.0, "body": 1.0}
BM25F_K1 = 1.2
BM25F_B = 0.75
_TOKEN = re.compile(r"[A-Za-z0-9_]+")


def _tokens(text: Any) -> list[str]:
    return _TOKEN.findall(str(text or "").lower())


def bm25f_rank(
    docs: dict[str, dict[str, str]],
    query: str,
    weights: dict[str, float] | None = None,
    k1: float = BM25F_K1,
    b: float = BM25F_B,
) -> list[str]:
    """Rank doc ids by BM25F (Robertson/Zaragoza): weighted pseudo-tf, per-field length norm."""
    w = weights or BM25F_WEIGHTS
    toks = {d: {f: _tokens(doc.get(f)) for f in BM25F_FIELDS} for d, doc in docs.items()}
    n = len(docs)
    avg = {f: (sum(len(t[f]) for t in toks.values()) / n or 1.0) if n else 1.0 for f in BM25F_FIELDS}
    df: dict[str, int] = {}
    for t in toks.values():
        for term in {x for f in BM25F_FIELDS for x in t[f]}:
            df[term] = df.get(term, 0) + 1
    scores: dict[str, float] = {}
    for d, t in toks.items():
        score = 0.0
        for term in set(_tokens(query)):
            if term not in df:
                continue
            tf = 0.0
            for f in BM25F_FIELDS:
                c = t[f].count(term)
                if c:
                    tf += w.get(f, 1.0) * c / (1 - b + b * len(t[f]) / avg[f])
            idf = math.log(1 + (n - df[term] + 0.5) / (df[term] + 0.5))
            score += idf * tf / (k1 + tf)
        scores[d] = score
    return [d for d, _ in sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))]


def flat_bm25_rank(docs: dict[str, dict[str, str]], query: str) -> list[str]:
    """Control: every field flattened into one body (equal weights, i.e. no field weighting)."""
    flat = {d: {"body": " ".join(str(doc.get(f) or "") for f in BM25F_FIELDS)} for d, doc in docs.items()}
    return bm25f_rank(flat, query, {"body": 1.0})


def fts5_bm25f_rank(
    docs: dict[str, dict[str, str]], query: str, weights: dict[str, float] | None = None
) -> list[str]:
    """SQLite FTS5 multi-column ``bm25(tbl, w_title, w_aliases, w_answers, w_body)`` variant."""
    w = weights or BM25F_WEIGHTS
    terms = sorted(set(_tokens(query)))
    if not terms:
        return sorted(docs)
    con = sqlite3.connect(":memory:")
    try:
        con.execute("CREATE VIRTUAL TABLE t USING fts5(doc_id UNINDEXED, title, aliases, answers, body)")
        con.executemany(
            "INSERT INTO t VALUES (?,?,?,?,?)",
            [(d, *(str(doc.get(f) or "") for f in BM25F_FIELDS)) for d, doc in sorted(docs.items())],
        )
        match = " OR ".join(f'"{x}"' for x in terms)
        args = [w[f] for f in BM25F_FIELDS]
        rows = con.execute(
            "SELECT doc_id FROM t WHERE t MATCH ? ORDER BY bm25(t, 0.0, ?, ?, ?, ?), doc_id", (match, *args)
        ).fetchall()
    finally:
        con.close()
    hit = [r[0] for r in rows]
    return hit + [d for d in sorted(docs) if d not in set(hit)]


def rrf_fuse(rankings: list[list[str]], k: int = 60) -> list[str]:
    """Reciprocal-rank fusion (e.g. BM25F + a dense ranking, when dense output is supplied)."""
    s: dict[str, float] = {}
    for r in rankings:
        for i, d in enumerate(r, 1):
            s[d] = s.get(d, 0.0) + 1.0 / (k + i)
    return [d for d, _ in sorted(s.items(), key=lambda kv: (-kv[1], kv[0]))]


def screen_metrics(ranker, docs, queries: list[tuple[str, str]]) -> dict[str, float]:
    """MRR, Recall@5, Recall@10 and per-query latency p50/p95 (ms) over ``(query, gold_id)``."""
    rr, r5, r10, lat = [], 0, 0, []
    for q, gold in queries:
        t0 = time.perf_counter()
        ranked = ranker(docs, q)
        lat.append((time.perf_counter() - t0) * 1000.0)
        pos = ranked.index(gold) + 1 if gold in ranked else 0
        rr.append(1.0 / pos if pos else 0.0)
        r5 += 1 if 0 < pos <= 5 else 0
        r10 += 1 if 0 < pos <= 10 else 0
    n = len(queries) or 1
    lat.sort()
    def pick(p: float) -> float:
        return lat[min(len(lat) - 1, int(p * len(lat)))] if lat else 0.0

    return {"n": len(queries), "mrr": sum(rr) / n, "recall@5": r5 / n, "recall@10": r10 / n,
            "p50_ms": pick(0.5), "p95_ms": pick(0.95)}
