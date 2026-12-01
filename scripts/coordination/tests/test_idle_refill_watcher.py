#!/usr/bin/env python3
"""Unit and integration tests for scripts/coordination/churn/idle_refill_watcher.py."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

COORD_DIR = Path(__file__).resolve().parents[1]
CHURN_DIR = COORD_DIR / "churn"
REPO_ROOT = COORD_DIR.parents[1]

for _p in (str(CHURN_DIR), str(COORD_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import idle_refill_watcher as irw
import session_bus


def _write_keeper_log(
    flags: Path,
    *,
    ts: str = "2026-12-01T20:00:00Z",
    free: str = "q0,q1,q2,q3,gpu-quiet",
    busy: str = "-",
    cands: int = 1,
    util: str = "q0=0% q1=0% q2=0% q3=0% gpu=0%",
    idle_why_lines: list[str] | None = None,
) -> Path:
    log_path = flags / irw.DEFAULT_KEEPER_LOG_NAME
    lines = [f"{ts} SNAPSHOT free={free} busy={busy} cands={cands} util {util}"]
    for item in idle_why_lines or []:
        lines.append(f"{ts} {item}")
    log_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return log_path


def _write_ready(flags: Path, rid: str, **fields: object) -> Path:
    ready_dir = flags / "ready"
    ready_dir.mkdir(parents=True, exist_ok=True)
    doc = {"id": rid, "shape": "quarter", "regions": "any-cpu-quarter", "owner": "pipeline-mgmt"}
    doc.update(fields)
    path = ready_dir / f"{rid}.json"
    path.write_text(json.dumps(doc), encoding="utf-8")
    return path


def test_parse_keeper_log_snapshot_and_idle_why_variants():
    text = (
        "2026-12-01T19:58:00Z SNAPSHOT free=q0,gpu-quiet busy=q1:job1,q2:job2 cands=2 util q0=3% q1=92% q2=88% q3=50% gpu=1%\n"
        "2026-12-01T19:58:00Z IDLE-WHY q0: waiting on lane quota\n"
        "2026-12-01T19:58:00Z IDLE-WHY gpu-quiet free=1: held-for row-gpu\n"
    )
    snaps, why = irw.parse_keeper_log(text)
    assert len(snaps) == 1
    assert snaps[0]["free"] == {"q0", "gpu-quiet"}
    assert snaps[0]["busy"] == ["q1:job1", "q2:job2"]
    assert snaps[0]["cands"] == 2
    assert snaps[0]["util"]["q1"] == 92.0
    assert snaps[0]["util"]["gpu"] == 1.0
    assert "q0" in why and "waiting on lane quota" in why["q0"][1]
    assert "gpu-quiet" in why and "held-for row-gpu" in why["gpu-quiet"][1]
    assert irw.is_bin_idle(snaps[0], "q0") is True
    assert irw.is_bin_idle(snaps[0], "gpu-quiet") is True
    assert irw.is_bin_idle(snaps[0], "q1") is False


def test_load_ready_manifests_filters_inactive_and_granted(tmp_path: Path):
    flags = tmp_path / "flags"
    grants = flags / "grants"
    grants.mkdir(parents=True)

    _write_ready(flags, "row-active")
    _write_ready(flags, "row-granted")
    (grants / "row-granted.json").write_text("{}", encoding="utf-8")
    _write_ready(flags, "row-ended")
    (grants / "row-ended.ended").write_text("rc=0\n", encoding="utf-8")
    _write_ready(flags, "row-held", hold=True)
    _write_ready(flags, "row-parked", status="PARKED")
    _write_ready(flags, "row-old")
    _write_ready(flags, "row-new", supersedes="row-old")
    (flags / "ready" / "corrupt.json").write_text("{not-json", encoding="utf-8")

    manifests = irw.load_ready_manifests(flags / "ready", grants)
    ids = {m["id"] for m in manifests}
    assert ids == {"row-active", "row-new"}


def test_ready_rows_for_bin_shapes_and_explicit_regions():
    manifests = [
        {"id": "q-any", "shape": "quarter", "regions": "any-cpu-quarter"},
        {"id": "q-subset", "shape": "quarter", "regions": "any-of q0,q2"},
        {"id": "half-cpu-1", "shape": "half-cpu", "regions": ""},
        {"id": "half-gpu-1", "shape": "half-gpu", "regions": ""},
        {"id": "gpu-only", "shape": "gpu-q1", "regions": "gpu-quiet"},
        {"id": "qh", "shape": "quiet-host", "regions": ""},
    ]
    assert {r["id"] for r in irw.ready_rows_for_bin("q0", manifests)} == {
        "q-any",
        "q-subset",
        "half-cpu-1",
        "half-gpu-1",
        "qh",
    }
    assert {r["id"] for r in irw.ready_rows_for_bin("q1", manifests)} == {
        "q-any",
        "half-gpu-1",
        "qh",
    }
    assert {r["id"] for r in irw.ready_rows_for_bin("q3", manifests)} == {
        "q-any",
        "half-cpu-1",
        "qh",
    }
    assert {r["id"] for r in irw.ready_rows_for_bin("gpu-quiet", manifests)} == {
        "half-gpu-1",
        "gpu-only",
        "qh",
    }


def test_grace_period_emit_flag_and_schema_valid_bus_message(tmp_path: Path):
    flags = tmp_path / "flags"
    flags.mkdir()
    _write_keeper_log(
        flags,
        free="q0",
        busy="q1:a,q2:b,q3:c,gpu-quiet:d",
        util="q0=1% q1=95% q2=95% q3=95% gpu=99%",
        idle_why_lines=["IDLE-WHY q0: ready row waiting on owner"],
    )
    _write_ready(flags, "row-q0-1", shape="quarter", regions="q0")
    state_path = tmp_path / "state.json"
    bus_inbox = tmp_path / "bus" / "pipeline-mgmt.jsonl"
    flag_dir = tmp_path / "nudges"

    # Tick 1: starts timer, below grace
    r1 = irw.run_once(
        flags_dir=flags,
        flag_dir=flag_dir,
        state_path=state_path,
        bus_inbox=bus_inbox,
        grace_s=600.0,
        cooldown_s=1800.0,
        now=1_700_000_000.0,
    )
    assert r1["nudge_count"] == 0
    assert r1["bins"]["q0"]["state"] == "grace_pending"
    assert not (flag_dir / "idle-refill-q0.nudge").exists()
    assert not bus_inbox.exists()

    # Tick 2: still below grace (599s)
    r2 = irw.run_once(
        flags_dir=flags,
        flag_dir=flag_dir,
        state_path=state_path,
        bus_inbox=bus_inbox,
        grace_s=600.0,
        cooldown_s=1800.0,
        now=1_700_000_599.0,
    )
    assert r2["nudge_count"] == 0

    # Tick 3: at grace boundary (600s) -> emits atomic flag + bus message
    r3 = irw.run_once(
        flags_dir=flags,
        flag_dir=flag_dir,
        state_path=state_path,
        bus_inbox=bus_inbox,
        grace_s=600.0,
        cooldown_s=1800.0,
        now=1_700_000_600.0,
    )
    assert r3["nudge_count"] == 1
    assert r3["bins"]["q0"]["state"] == "nudge"

    nudge_flag = flag_dir / "idle-refill-q0.nudge"
    assert nudge_flag.exists()
    flag_doc = json.loads(nudge_flag.read_text(encoding="utf-8"))
    assert flag_doc["schema"] == irw.NUDGE_SCHEMA
    assert flag_doc["bin"] == "q0"
    assert flag_doc["ready_ids"] == ["row-q0-1"]
    assert flag_doc["idle_s"] == 600.0

    bus_lines = bus_inbox.read_text(encoding="utf-8").splitlines()
    assert len(bus_lines) == 1
    msg = json.loads(bus_lines[0])
    assert msg["schema_version"] == "session_bus.msg.v1"
    assert msg["kind"] == "nudge"
    assert msg["to"] == "pipeline-mgmt"
    assert msg["assignee"] == "pipeline-mgmt"
    assert msg["action_required"] is True
    assert msg["payload"]["bin"] == "q0"
    assert msg["id"] == flag_doc["bus_msg_id"]

    # Validate against the repository's live session_bus.schema.json!
    bus_root = REPO_ROOT / "coordination" / "session-bus"
    session_bus.validate_row(bus_root, msg, "msg")


def test_idempotent_within_cooldown_and_reemits_after_cooldown(tmp_path: Path):
    flags = tmp_path / "flags"
    flags.mkdir()
    _write_keeper_log(flags, free="q2", busy="q0:a,q1:b,q3:c,gpu-quiet:d")
    _write_ready(flags, "row-q2", shape="quarter", regions="q2")
    state_path = tmp_path / "state.json"
    bus_inbox = tmp_path / "inbox.jsonl"
    flag_dir = tmp_path / "flags_out"

    irw.run_once(
        flags_dir=flags, flag_dir=flag_dir, state_path=state_path, bus_inbox=bus_inbox,
        grace_s=600.0, cooldown_s=1800.0, now=1000.0,
    )
    r_emit = irw.run_once(
        flags_dir=flags, flag_dir=flag_dir, state_path=state_path, bus_inbox=bus_inbox,
        grace_s=600.0, cooldown_s=1800.0, now=1600.0,
    )
    assert r_emit["nudge_count"] == 1

    # Immediate repeat and mid-cooldown repeat: 0 new nudges
    for ts in (1600.0, 2000.0, 3399.0):
        r_dup = irw.run_once(
            flags_dir=flags, flag_dir=flag_dir, state_path=state_path, bus_inbox=bus_inbox,
            grace_s=600.0, cooldown_s=1800.0, now=ts,
        )
        assert r_dup["nudge_count"] == 0
        assert r_dup["bins"]["q2"]["state"] == "cooldown"

    assert len(bus_inbox.read_text(encoding="utf-8").splitlines()) == 1

    # After cooldown (1600 + 1800 = 3400): emits second nudge
    r_again = irw.run_once(
        flags_dir=flags, flag_dir=flag_dir, state_path=state_path, bus_inbox=bus_inbox,
        grace_s=600.0, cooldown_s=1800.0, now=3400.0,
    )
    assert r_again["nudge_count"] == 1
    assert len(bus_inbox.read_text(encoding="utf-8").splitlines()) == 2
    saved = json.loads(state_path.read_text(encoding="utf-8"))
    assert saved["bins"]["q2"]["nudge_count"] == 2


def test_resets_when_bin_becomes_busy_or_ready_clears(tmp_path: Path):
    flags = tmp_path / "flags"
    flags.mkdir()
    _write_keeper_log(flags, free="q0", busy="q1:a,q2:b,q3:c,gpu-quiet:d")
    _write_ready(flags, "row-1", shape="quarter", regions="q0")
    state_path = tmp_path / "state.json"

    # Start idle at t=1000
    irw.run_once(flags_dir=flags, state_path=state_path, grace_s=600.0, now=1000.0)
    # Bin becomes busy at t=1400 -> timer resets
    _write_keeper_log(flags, free="", busy="q0:job,q1:a,q2:b,q3:c,gpu-quiet:d")
    r_busy = irw.run_once(flags_dir=flags, state_path=state_path, grace_s=600.0, now=1400.0)
    assert r_busy["bins"]["q0"]["state"] == "busy"
    assert json.loads(state_path.read_text(encoding="utf-8"))["bins"]["q0"]["idle_since"] is None

    # Bin goes idle again at t=1500 -> needs full 600s from 1500 (not 1000)
    _write_keeper_log(flags, free="q0", busy="q1:a,q2:b,q3:c,gpu-quiet:d")
    r_idle1 = irw.run_once(flags_dir=flags, state_path=state_path, grace_s=600.0, now=1500.0)
    assert r_idle1["nudge_count"] == 0
    r_idle2 = irw.run_once(flags_dir=flags, state_path=state_path, grace_s=600.0, now=2000.0)
    assert r_idle2["nudge_count"] == 0

    # READY row gets granted -> timer resets
    grants = flags / "grants"
    grants.mkdir(exist_ok=True)
    (grants / "row-1.json").write_text("{}", encoding="utf-8")
    r_clear = irw.run_once(flags_dir=flags, state_path=state_path, grace_s=600.0, now=2100.0)
    assert r_clear["bins"]["q0"]["state"] == "idle_no_ready"
    assert json.loads(state_path.read_text(encoding="utf-8"))["bins"]["q0"]["idle_since"] is None


def test_suppressed_by_hold_admissions_and_active_drain(tmp_path: Path):
    flags = tmp_path / "flags"
    flags.mkdir()
    _write_keeper_log(
        flags,
        ts="2026-12-01T20:00:00Z",
        free="q0,q1",
        busy="q2:b,q3:c,gpu-quiet:d",
        idle_why_lines=["IDLE-WHY q1: draining for quiet-host big-row until 20:30Z"],
    )
    _write_ready(flags, "row-any", shape="quarter", regions="any-cpu-quarter")
    state_path = tmp_path / "state.json"

    t0 = irw._parse_utc("2026-12-01T20:05:00Z")
    assert t0 is not None
    r_drain = irw.run_once(flags_dir=flags, state_path=state_path, grace_s=0.0, now=t0)
    assert r_drain["bins"]["q1"]["state"] == "suppressed"
    assert "active drain" in r_drain["bins"]["q1"]["suppression"]
    assert r_drain["bins"]["q0"]["state"] == "nudge"

    # Global HOLD-ADMISSIONS suppresses all bins
    (flags / "HOLD-ADMISSIONS").write_text("maintenance\n", encoding="utf-8")
    r_hold = irw.run_once(flags_dir=flags, state_path=state_path, grace_s=0.0, now=t0 + 2000.0)
    assert r_hold["nudge_count"] == 0
    assert r_hold["bins"]["q0"]["state"] == "suppressed"


@pytest.mark.parametrize(
    "bad_content",
    [
        "{not valid json",
        "[]",
        json.dumps({"schema": "wrong.v1", "bins": {}}),
        json.dumps({"schema": irw.STATE_SCHEMA, "bins": "not-a-dict"}),
        json.dumps({"schema": irw.STATE_SCHEMA, "bins": {"q0": {"idle_since": "bad"}}}),
        json.dumps({"schema": irw.STATE_SCHEMA, "bins": {"q0": {"nudge_count": -1}}}),
        json.dumps({"schema": irw.STATE_SCHEMA, "bins": {"q0": {"nudge_count": True}}}),
    ],
)
def test_fail_closed_on_malformed_state(tmp_path: Path, bad_content: str, capsys: pytest.CaptureFixture[str]):
    flags = tmp_path / "flags"
    flags.mkdir()
    _write_keeper_log(flags, free="q0", busy="q1:a,q2:b,q3:c,gpu-quiet:d")
    _write_ready(flags, "row-1", shape="quarter", regions="q0")

    state_path = tmp_path / "state.json"
    state_path.write_text(bad_content, encoding="utf-8")
    bus_inbox = tmp_path / "inbox.jsonl"
    flag_dir = tmp_path / "out_flags"

    rc = irw.main(
        [
            "--flags", str(flags),
            "--flag-dir", str(flag_dir),
            "--state-path", str(state_path),
            "--bus-inbox", str(bus_inbox),
            "--grace-s", "0",
            "--json",
        ]
    )
    assert rc == irw.EXIT_STATE_ERROR
    out = json.loads(capsys.readouterr().out)
    assert out["status"] == "state_error"
    assert not flag_dir.exists()
    assert not bus_inbox.exists()
    # Corrupted state file must not be overwritten.
    assert state_path.read_text(encoding="utf-8") == bad_content


def test_dry_run_is_strictly_read_only(tmp_path: Path, capsys: pytest.CaptureFixture[str]):
    flags = tmp_path / "flags"
    flags.mkdir()
    _write_keeper_log(flags, free="gpu-quiet", busy="q0:a,q1:b,q2:c,q3:d")
    _write_ready(flags, "row-gpu", shape="gpu-q1", regions="gpu-quiet")

    state_path = tmp_path / "state.json"
    bus_inbox = tmp_path / "inbox.jsonl"
    flag_dir = tmp_path / "out_flags"

    rc = irw.main(
        [
            "--flags", str(flags),
            "--flag-dir", str(flag_dir),
            "--state-path", str(state_path),
            "--bus-inbox", str(bus_inbox),
            "--grace-s", "0",
            "--now", "2026-12-01T20:15:00Z",
            "--dry-run",
        ]
    )
    assert rc == irw.EXIT_OK
    report = json.loads(capsys.readouterr().out)
    assert report["dry_run"] is True
    assert report["nudge_count"] == 1
    assert report["nudges"][0]["bin"] == "gpu-quiet"
    assert report["nudges"][0]["bus_message"]["kind"] == "nudge"
    assert not state_path.exists()
    assert not flag_dir.exists()
    assert not bus_inbox.exists()


def test_missing_keeper_log_returns_no_snapshot_without_error(tmp_path: Path):
    flags = tmp_path / "empty_flags"
    flags.mkdir()
    report = irw.run_once(
        flags_dir=flags,
        state_path=tmp_path / "state.json",
        dry_run=True,
        now=1_700_000_000.0,
    )
    assert report["status"] == "no_snapshot"
    assert report["nudge_count"] == 0
    assert report["bins"] == {}


if __name__ == "__main__":
    raise SystemExit("REFUSING: pytest-fixture suite; run: python -m pytest scripts/coordination/tests/test_idle_refill_watcher.py -q")
