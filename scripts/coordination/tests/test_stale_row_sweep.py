"""PM-STALE-ROW-SWEEP tests: rows stopped or smoke-queued > 6 h emit owner alerts; <= 6 h are not flagged."""
from __future__ import annotations

import datetime as dt
import json
import os
import subprocess
import sys
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
ROWFLOW_DIR = HERE.parent / "rowflow"
sys.path.insert(0, str(ROWFLOW_DIR))

import notify
import owner_watch
import rowflow as rf


def _wj(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data))


def _iso(epoch: float) -> str:
    return dt.datetime.fromtimestamp(epoch, dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def test_smoke_queued_boundary_6h_not_flagged_and_over_6h_alerts_owner(tmp_path: Path) -> None:
    flags = str(tmp_path)
    t0 = 1_800_000_000.0
    rid_cpu = "cpu-sq-row"
    rid_gpu = "gpu-sq-row"
    _wj(tmp_path / "dryrun" / rid_cpu / "SMOKE-QUEUED.json", {
        "id": rid_cpu,
        "queued_at": _iso(t0),
        "spec": {"owner": "autokernel"},
    })
    _wj(tmp_path / "dryrun" / rid_gpu / "GPU-SMOKE-QUEUED.json", {
        "id": rid_gpu,
        "queued_at": _iso(t0),
        "spec": {"owner": "eval-owner"},
    })

    sent = []
    emit = lambda *a, **k: sent.append((a[1], a[2], a[4], a[6], a[7])) or {"ok": True}

    # Exactly 6 h (<= 6 h): must NOT flag
    assert owner_watch.stale_row_sweep(flags, now=t0 + 6 * 3600, log=lambda _: None, emit=emit) == []
    assert sent == []

    # 6 h + 1 s (> 6 h): MUST emit explicit owner alerts for both
    res = owner_watch.stale_row_sweep(flags, now=t0 + 6 * 3600 + 1, log=lambda _: None, emit=emit)
    assert {(r["id"], r["state"], r["owner"]) for r in res} == {
        (rid_cpu, "smoke-queued", "autokernel"),
        (rid_gpu, "smoke-queued", "eval-owner"),
    }
    assert len(sent) == 2
    for kind, rid, summary, owner, detail in sent:
        assert kind == "stale-row"
        assert owner in ("autokernel", "eval-owner")
        assert owner in summary
        assert detail["state"] == "smoke-queued"
        assert detail["age_s"] == 6 * 3600 + 1


def test_stopped_row_boundary_6h_not_flagged_and_over_6h_alerts_owner(tmp_path: Path) -> None:
    flags = str(tmp_path)
    t0 = 1_800_000_000.0

    # 1) Stopped via literal stop_file in ready/<id>.json
    rid1 = "stopped-literal"
    sf1 = tmp_path / "row1.STOP"
    sf1.write_text("stop\n")
    os.utime(sf1, (t0, t0))
    _wj(tmp_path / "ready" / f"{rid1}.json", {
        "schema": rf.SCHEMA,
        "id": rid1,
        "owner": "autokernel",
        "stop_file": str(sf1),
    })

    # 2) Stopped via $D/x.STOP launcher idiom
    rid2 = "stopped-dollar-d"
    row2_dir = tmp_path / "row2"
    row2_dir.mkdir()
    launcher2 = row2_dir / "run.sh"
    launcher2.write_text('#!/bin/bash\nD=$(cd "$(dirname "$0")" && pwd)\nexec filler --stop "$D/x.STOP"\n')
    sf2 = row2_dir / "x.STOP"
    sf2.write_text("stop\n")
    os.utime(sf2, (t0, t0))
    _wj(tmp_path / "ready" / f"{rid2}.json", {
        "schema": rf.SCHEMA,
        "id": rid2,
        "owner": "kernel-team",
        "launcher": {"path": str(launcher2)},
    })

    # 3) Stopped via resumable grants/<id>.ended rc=75 reason=stopped
    rid3 = "stopped-resumable"
    _wj(tmp_path / "ready" / f"{rid3}.json", {
        "schema": rf.SCHEMA,
        "id": rid3,
        "owner": "resumable-owner",
        "resumable": True,
    })
    (tmp_path / "grants").mkdir(exist_ok=True)
    (tmp_path / "grants" / f"{rid3}.ended").write_text(
        f"rc=75 time={_iso(t0)} reason=stopped\nowner=resumable-owner\n"
    )

    sent = []
    emit = lambda *a, **k: sent.append((a[1], a[2], a[4], a[6], a[7])) or {"ok": True}

    # At <= 6 h: nothing flagged
    assert owner_watch.stale_row_sweep(flags, now=t0 + 6 * 3600, log=lambda _: None, emit=emit, rf_mod=rf) == []
    assert sent == []

    # At > 6 h: all three stopped rows emit owner alerts
    res = owner_watch.stale_row_sweep(flags, now=t0 + 6 * 3600 + 10, log=lambda _: None, emit=emit, rf_mod=rf)
    assert {(r["id"], r["state"], r["owner"]) for r in res} == {
        (rid1, "stopped", "autokernel"),
        (rid2, "stopped", "kernel-team"),
        (rid3, "stopped", "resumable-owner"),
    }
    assert len(sent) == 3
    for kind, _rid, summary, owner, detail in sent:
        assert kind == "stale-row"
        assert detail["state"] == "stopped"
        assert owner in summary


def test_real_notify_emit_writes_alert_inbox_and_deduplicates(tmp_path: Path) -> None:
    flags = str(tmp_path)
    t0 = 1_800_000_000.0
    rid = "stale-real-notify"
    sf = tmp_path / "real.STOP"
    sf.write_text("stop\n")
    os.utime(sf, (t0, t0))
    _wj(tmp_path / "ready" / f"{rid}.json", {
        "schema": rf.SCHEMA,
        "id": rid,
        "owner": "autokernel",
        "stop_file": str(sf),
    })

    assert "stale-row" in notify.PUSH_KINDS

    with mock.patch.object(notify, "_bus_send", return_value="skipped:test"):
        first = owner_watch.stale_row_sweep(
            flags, now=t0 + 7 * 3600, notify_mod=notify, log=lambda _: None, rf_mod=rf
        )
        second = owner_watch.stale_row_sweep(
            flags, now=t0 + 7 * 3600 + 120, notify_mod=notify, log=lambda _: None, rf_mod=rf
        )

    assert len(first) == 1
    assert first[0]["id"] == rid
    assert first[0]["owner"] == "autokernel"
    assert second == []  # deduplicated per episode

    alerts = [json.loads(line) for line in (tmp_path / "rowflow-alerts.jsonl").read_text().splitlines()]
    assert [(a["kind"], a["row_id"], a["row_owner"], a["detail"]["state"]) for a in alerts] == [
        ("stale-row", rid, "autokernel", "stopped")
    ]
    inbox = [json.loads(line) for line in Path(notify.inbox_path(flags)).read_text().splitlines()]
    assert [(a["kind"], a["row_id"], a["owner"]) for a in inbox] == [("stale-row", rid, "autokernel")]


def test_withdrawn_done_or_live_running_rows_not_flagged_and_cli_works(tmp_path: Path) -> None:
    flags = str(tmp_path)
    old_t = 1_000_000_000.0  # far older than 6h

    # Withdrawn smoke-queued -> ignored
    _wj(tmp_path / "dryrun" / "sq-withdrawn" / "SMOKE-QUEUED.json", {
        "id": "sq-withdrawn", "queued_at": _iso(old_t), "spec": {"owner": "autokernel"},
    })
    (tmp_path / "dryrun" / "sq-withdrawn" / ".withdrawn").mkdir(parents=True)

    # Live running smoke -> ignored
    _wj(tmp_path / "dryrun" / "sq-live" / "SMOKE-QUEUED.json", {
        "id": "sq-live", "queued_at": _iso(old_t), "spec": {"owner": "autokernel"},
    })
    _wj(tmp_path / "dryrun" / "sq-live" / "RUNNING.json", {"id": "sq-live", "pid": os.getpid()})

    # Done stopped row -> ignored
    sf_done = tmp_path / "done.STOP"
    sf_done.write_text("stop\n")
    os.utime(sf_done, (old_t, old_t))
    _wj(tmp_path / "ready" / "done-row.json", {
        "schema": rf.SCHEMA, "id": "done-row", "owner": "autokernel", "stop_file": str(sf_done),
    })
    (tmp_path / "grants").mkdir(exist_ok=True)
    (tmp_path / "grants" / "done-row.complete").write_text("complete\n")

    # One real stale smoke-queued row -> flagged via CLI
    _wj(tmp_path / "dryrun" / "sq-stale-cli" / "SMOKE-QUEUED.json", {
        "id": "sq-stale-cli", "queued_at": _iso(old_t), "spec": {"owner": "cli-owner"},
    })

    proc = subprocess.run(
        [sys.executable, str(ROWFLOW_DIR / "owner_watch.py"), "--flags", flags, "--json"],
        env=dict(os.environ, ROWFLOW_SESSION_BUS="/nonexistent"),
        check=False,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    payload = json.loads(proc.stdout)
    assert [(r["id"], r["state"], r["owner"]) for r in payload["stale_rows"]] == [
        ("sq-stale-cli", "smoke-queued", "cli-owner")
    ]


def test_keeper_check_runs_both_branches_once_and_under_6h_is_silent(tmp_path: Path) -> None:
    flags = str(tmp_path)
    t0 = 1_800_000_000.0
    sf = tmp_path / "k.STOP"
    sf.write_text("stop\n")
    os.utime(sf, (t0, t0))
    row = {"schema": rf.SCHEMA, "id": "k-stopped", "owner": "autokernel", "stop_file": str(sf)}
    _wj(tmp_path / "ready" / "k-stopped.json", row)
    _wj(tmp_path / "dryrun" / "k-queued" / "SMOKE-QUEUED.json", {
        "id": "k-queued", "queued_at": _iso(t0), "spec": {"owner": "eval-owner"}})
    # an .ended from an EARLIER run does not hide a later queueing
    old = tmp_path / "grants" / "k-queued.ended"
    old.parent.mkdir()
    old.write_text("rc=1 reason=job-rc-1\n")
    os.utime(old, (t0 - 60, t0 - 60))

    def tick(now):
        owner_watch.check(flags, {"k-stopped": row}, notify_mod=notify, log=lambda _: None, now=now)
        p = tmp_path / "rowflow-alerts.jsonl"
        recs = [json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []
        return sorted((r["row_id"], r["detail"]["state"]) for r in recs if r["kind"] == "stale-row")

    with mock.patch.object(notify, "_bus_send", return_value="skipped:test"):
        assert tick(t0 + 6 * 3600 - 60) == []
        both = [("k-queued", "smoke-queued"), ("k-stopped", "stopped")]
        assert tick(t0 + 6 * 3600 + 60) == both
        assert tick(t0 + 9 * 3600) == both
