"""FILING-OWNER-LESS-LOCK: both writers of filing-owner-less.jsonl (churn/auto_file.py and rowflow2.py)
take an exclusive flock on `<flags>/filing-owner-less.jsonl.lock` across read-dedup-append so
concurrent writers cannot race and append duplicate rows.
"""

from __future__ import annotations

import fcntl
import json
import multiprocessing
import os
import sys
import time
from types import SimpleNamespace

import pytest

COORD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(COORD, "churn"))
sys.path.insert(0, os.path.join(COORD, "rowflow2"))

import auto_file
import rowflow2 as rf


def _worker_append(flags: str, rids: list[str], writer: str, barrier, result_q) -> None:
    """Concurrent worker that races to append all `rids` via either auto_file or rowflow2."""
    barrier.wait()
    appended = 0
    for rid in rids:
        if writer == "auto_file":
            rec = {
                "id": rid,
                "queued_at": auto_file.now_iso(),
                "owner": None,
                "owner_state": "no owner",
                "decision_rule": "prose rule",
                "writer": "auto_file",
            }
            if auto_file.append_owner_less(flags, rec):
                appended += 1
        else:
            rec = rf.owner_less_record(
                rid,
                {"owner": "", "decision_rule": "prose rule", "handoff_task": "t"},
                "no owner",
                1_700_000_000.0,
            )
            if rf._append_owner_less(flags, rec):
                appended += 1
    result_q.put((writer, appended))


def _worker_blocked_append(flags: str, rid: str, ready_ev, result_q) -> None:
    ready_ev.set()
    rec = {"id": rid, "queued_at": auto_file.now_iso(), "writer": "child"}
    appended = auto_file.append_owner_less(flags, rec)
    result_q.put(appended)


def _worker_run_pass(flags: str, bus: str, barrier, result_q) -> None:
    barrier.wait()
    rep = auto_file.run_pass(flags, bus, dry_run=False, min_age_s=60)
    result_q.put(("auto_file", rep["queued"]))


def _worker_file_step(flags: str, rids: list[str], barrier, result_q) -> None:
    now = 1_700_000_000.0
    ended_at = now - rf.FILE_OWNERLESS_S - 120
    e_rec = {"rc": 0, "reason": "complete", "base": "complete", "time": ended_at, "busy_p95": None, "cpus": None}
    w = SimpleNamespace(
        ended={rid: (e_rec, ended_at) for rid in rids},
        specs={rid: {"decision_rule": "operator judges", "owner": "", "handoff_task": "h:t"} for rid in rids},
    )
    barrier.wait()
    rf.file_step(flags, w, now, lambda _msg: None)
    result_q.put(("rowflow2", len(rids)))


def test_single_process_dedup_across_both_writers(tmp_path):
    flags = str(tmp_path / "flags")
    os.makedirs(flags)
    rec_a = {"id": "row-1", "queued_at": "2026-12-01T00:00:00Z", "writer": "auto_file"}
    rec_b = rf.owner_less_record("row-1", {"decision_rule": "prose"}, "no owner", 1_700_000_000.0)
    rec_c = rf.owner_less_record("row-2", {"decision_rule": "prose"}, "no owner", 1_700_000_000.0)
    rec_d = {"id": "row-2", "queued_at": "2026-12-01T00:00:00Z", "writer": "auto_file"}

    assert auto_file.append_owner_less(flags, rec_a) is True
    assert auto_file.append_owner_less(flags, rec_a) is False
    assert rf._append_owner_less(flags, rec_b) is False

    assert rf._append_owner_less(flags, rec_c) is True
    assert auto_file.append_owner_less(flags, rec_d) is False

    q_path = os.path.join(flags, auto_file.OWNER_LESS_QUEUE)
    with open(q_path, encoding="utf-8") as f:
        rows = [json.loads(line) for line in f if line.strip()]
    assert [r["id"] for r in rows] == ["row-1", "row-2"]


def test_append_owner_less_rejects_missing_id(tmp_path):
    flags = str(tmp_path / "flags")
    with pytest.raises(ValueError, match="non-empty string"):
        auto_file.append_owner_less(flags, {})
    with pytest.raises(ValueError, match="non-empty string"):
        auto_file.append_owner_less(flags, {"id": ""})


def test_read_owner_less_ids_tolerates_missing_and_corrupt_lines(tmp_path):
    q_path = str(tmp_path / "filing-owner-less.jsonl")
    assert auto_file.read_owner_less_ids(q_path) == set()
    with open(q_path, "w", encoding="utf-8") as f:
        f.write("\n{bad json\n" + json.dumps({"id": "ok-1"}) + "\n" + json.dumps({"no_id": 1}) + "\n")
    assert auto_file.read_owner_less_ids(q_path) == {"ok-1"}


def test_rowflow2_requires_canonical_writer(tmp_path, monkeypatch):
    flags = str(tmp_path / "flags")
    monkeypatch.setitem(sys.modules, "auto_file", None)
    rec = rf.owner_less_record("row-fb", {"decision_rule": "prose"}, "no owner", 1_700_000_000.0)
    with pytest.raises(ImportError):
        rf._append_owner_less(flags, rec)
    assert not os.path.exists(flags)


def test_rowflow2_delegates_to_canonical_writer(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(auto_file, "append_owner_less", lambda flags, rec, writer: calls.append((flags, rec, writer)) or True)
    rec = {"id": "row-delegate"}
    assert rf._append_owner_less(str(tmp_path), rec)
    assert calls == [(str(tmp_path), rec, "rowflow2")]


def test_rowflow2_shadow_guard_refuses_append(tmp_path):
    flags = str(tmp_path / "flags")
    os.makedirs(flags)
    rf.guard_readonly(flags)
    try:
        rec = rf.owner_less_record("row-shadow", {"decision_rule": "prose"}, "no owner", 1_700_000_000.0)
        with pytest.raises(rf.ShadowWriteRefused):
            rf._append_owner_less(flags, rec)
        assert not os.path.exists(os.path.join(flags, auto_file.OWNER_LESS_QUEUE))
        assert not os.path.exists(os.path.join(flags, auto_file.OWNER_LESS_LOCK))
    finally:
        rf.unguard()


def test_rowflow2_constant_classification_unchanged():
    upper = {k for k, v in vars(rf).items() if k.isupper() and not k.startswith("_") and not callable(v)}
    assert upper == set(rf.TUNABLES) | set(rf.CONFIG) | set(rf.FACTS)


def test_flock_blocks_second_writer_and_rechecks_after_release(tmp_path):
    flags = str(tmp_path / "flags")
    os.makedirs(flags)
    lock_path = os.path.join(flags, auto_file.OWNER_LESS_LOCK)
    queue_path = os.path.join(flags, auto_file.OWNER_LESS_QUEUE)

    ctx = multiprocessing.get_context("fork")
    ready_ev = ctx.Event()
    result_q = ctx.Queue()

    with open(lock_path, "a", encoding="utf-8") as lock_fh:
        fcntl.flock(lock_fh.fileno(), fcntl.LOCK_EX)
        proc = ctx.Process(target=_worker_blocked_append, args=(flags, "r-race", ready_ev, result_q))
        proc.start()
        assert ready_ev.wait(timeout=5)
        time.sleep(0.15)
        # Child must still be blocked waiting for LOCK_EX.
        assert proc.is_alive()
        with open(queue_path, "a", encoding="utf-8") as qf:
            qf.write(json.dumps({"id": "r-race", "writer": "parent"}, sort_keys=True) + "\n")
            qf.flush()
        fcntl.flock(lock_fh.fileno(), fcntl.LOCK_UN)

    proc.join(timeout=10)
    assert proc.exitcode == 0
    assert result_q.get(timeout=5) is False

    with open(queue_path, encoding="utf-8") as f:
        rows = [json.loads(line) for line in f if line.strip()]
    assert len(rows) == 1
    assert rows[0]["id"] == "r-race"
    assert rows[0]["writer"] == "parent"


def test_concurrent_cross_writer_append_zero_duplicates(tmp_path):
    flags = str(tmp_path / "flags")
    os.makedirs(flags)
    rids = [f"row-{i:02d}" for i in range(25)]
    writers = ["auto_file", "rowflow2"] * 4  # 8 concurrent processes (4 auto_file + 4 rowflow2)

    ctx = multiprocessing.get_context("fork")
    barrier = ctx.Barrier(len(writers))
    result_q = ctx.Queue()
    procs = [
        ctx.Process(target=_worker_append, args=(flags, rids, w, barrier, result_q))
        for w in writers
    ]
    for p in procs:
        p.start()
    for p in procs:
        p.join(timeout=30)
        assert p.exitcode == 0

    total_appended = 0
    for _ in writers:
        _, count = result_q.get(timeout=5)
        total_appended += count

    with open(os.path.join(flags, auto_file.OWNER_LESS_QUEUE), encoding="utf-8") as f:
        rows = [json.loads(line) for line in f if line.strip()]

    ids = [r["id"] for r in rows]
    assert len(ids) == len(rids)
    assert len(set(ids)) == len(rids)
    assert set(ids) == set(rids)
    assert total_appended == len(rids)


def test_concurrent_run_pass_and_file_step_zero_duplicates(tmp_path):
    flags = str(tmp_path / "flags")
    bus = str(tmp_path / "bus")
    for sub in ("ready", "grants", "filing-done"):
        os.makedirs(os.path.join(flags, sub))
    os.makedirs(os.path.join(bus, "heartbeats"))

    rids = [f"prose-{i:02d}" for i in range(12)]
    old_t = time.time() - 3600
    for rid in rids:
        res_path = os.path.join(str(tmp_path), rid + ".json")
        with open(res_path, "w", encoding="utf-8") as f:
            json.dump({"tps": 1.0}, f)
        with open(os.path.join(flags, "ready", rid + ".json"), "w", encoding="utf-8") as f:
            json.dump(
                {
                    "schema": "epyc.row.v3",
                    "id": rid,
                    "owner": "dead-owner",
                    "decision_rule": "operator judges",
                    "result_path": res_path,
                    "result_format": "json",
                    "scratch_root": os.path.join(str(tmp_path), "scratch", rid),
                },
                f,
            )
        ended = os.path.join(flags, "grants", rid + ".ended")
        with open(ended, "w", encoding="utf-8") as f:
            f.write("rc=0 time=2026-11-05T00:00:00Z reason=complete\n")
        os.utime(ended, (old_t, old_t))
        with open(os.path.join(flags, "filing-due.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps({"id": rid, "ended_file": ended, "seen_at": "2026-11-05T00:00:00Z"}) + "\n")

    ctx = multiprocessing.get_context("fork")
    barrier = ctx.Barrier(4)
    result_q = ctx.Queue()
    procs = [
        ctx.Process(target=_worker_run_pass, args=(flags, bus, barrier, result_q)),
        ctx.Process(target=_worker_run_pass, args=(flags, bus, barrier, result_q)),
        ctx.Process(target=_worker_file_step, args=(flags, rids, barrier, result_q)),
        ctx.Process(target=_worker_file_step, args=(flags, rids, barrier, result_q)),
    ]
    for p in procs:
        p.start()
    for p in procs:
        p.join(timeout=30)
        assert p.exitcode == 0

    with open(os.path.join(flags, auto_file.OWNER_LESS_QUEUE), encoding="utf-8") as f:
        rows = [json.loads(line) for line in f if line.strip()]
    ids = [r["id"] for r in rows]
    assert len(ids) == len(rids)
    assert set(ids) == set(rids)


if __name__ == "__main__":
    raise SystemExit("REFUSING: pytest-fixture suite; run: python -m pytest scripts/coordination/tests/test_filing_owner_less_lock.py -q")


def test_both_writers_share_one_record_schema(tmp_path):
    import json
    import sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "churn"))
    import auto_file
    flags = str(tmp_path)
    assert auto_file.append_owner_less(flags, {"id": "a", "queued_at": "T", "owner": "o"})
    assert auto_file.append_owner_less(flags, {"id": "b", "at": "T2"}, writer="rowflow2")
    assert not auto_file.append_owner_less(flags, {"id": "a"})
    recs = [json.loads(x) for x in open(os.path.join(flags, "filing-owner-less.jsonl"))]
    assert [r["id"] for r in recs] == ["a", "b"]
    for r in recs:
        assert set(auto_file.OWNER_LESS_KEYS) <= set(r)
    assert recs[0]["writer"] == "auto_file" and recs[1]["writer"] == "rowflow2"
    assert recs[1]["queued_at"] == "T2"
