#!/usr/bin/env python3
"""Unit tests for scripts/coordination/churn/disk_forecast.py (LOOP-25)."""
from __future__ import annotations

import datetime as dt
import json
import os
import sys
from pathlib import Path

_COORD = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_COORD / "churn"))
import disk_forecast as df

NOW = dt.datetime(2026, 12, 1, 20, 0, tzinfo=dt.UTC)


def _filler_row(rid: str, status: str = "ARMED", notes: str = "") -> str:
    cells = ["x"] * 18
    cells[0] = rid
    cells[7] = status
    cells[17] = notes
    return "| " + " | ".join(cells) + " |"


def _setup_flags(tmp_path: Path) -> Path:
    flags = tmp_path / "flags"
    (flags / "ready").mkdir(parents=True)
    (flags / "grants").mkdir(parents=True)
    return flags


def _write_ready(flags: Path, rid: str, data: dict) -> Path:
    p = flags / "ready" / f"{rid}.json"
    p.write_text(json.dumps(data), encoding="utf-8")
    return p


def _write_trend(flags: Path, rows: list[tuple[str, float]]) -> Path:
    p = flags / "disk-trend.tsv"
    p.write_text("".join(f"{ts}\t{val}\t-\t-\n" for ts, val in rows), encoding="utf-8")
    return p


def test_parse_gib_rejects_invalid_and_bool():
    assert df._parse_gib(0) == 0.0
    assert df._parse_gib("12.5") == 12.5
    assert df._parse_gib(True) is None
    assert df._parse_gib(False) is None
    assert df._parse_gib(-1) is None
    assert df._parse_gib("nan") is None
    assert df._parse_gib("inf") is None
    assert df._parse_gib("bad") is None


def test_ready_filtering_excludes_inactive_rows(tmp_path):
    flags = _setup_flags(tmp_path)
    stop_marker = tmp_path / "stop.flag"
    stop_marker.write_text("stop", encoding="utf-8")

    # Active rows with various estimate sources
    _write_ready(flags, "active-est", {"id": "active-est", "est_output_GiB": 12.5})
    _write_ready(flags, "active-budget", {"id": "active-budget", "budget_gib": 3.0})
    _write_ready(flags, "active-notes", {"id": "active-notes", "notes": "foo=1; est_output_GiB=4.5"})
    _write_ready(flags, "active-unknown", {"id": "active-unknown", "supersedes": "old-superseded"})

    # Excluded rows
    _write_ready(flags, "held-row", {"id": "held-row", "hold": True, "est_output_GiB": 99})
    _write_ready(flags, "parked-row", {"id": "parked-row", "parked": True, "est_output_GiB": 99})
    _write_ready(flags, "stopped-file", {"id": "stopped-file", "stop_file": str(stop_marker), "est_output_GiB": 99})
    _write_ready(flags, "old-superseded", {"id": "old-superseded", "est_output_GiB": 99})
    _write_ready(flags, "ended-row", {"id": "ended-row", "est_output_GiB": 99})
    (flags / "grants" / "ended-row.ended").write_text("", encoding="utf-8")
    _write_ready(flags, "complete-row", {"id": "complete-row", "est_output_GiB": 99})
    (flags / "grants" / "complete-row.complete").write_text("", encoding="utf-8")
    _write_ready(flags, "withdrawn-row", {"id": "withdrawn-row", "withdrawn": True, "est_output_GiB": 99})
    (flags / "ready" / "malformed.json").write_text("{not-json", encoding="utf-8")

    # Subdirectory manifests must be ignored
    (flags / "ready" / "withdrawn").mkdir()
    (flags / "ready" / "withdrawn" / "sub.json").write_text(json.dumps({"est_output_GiB": 99}), encoding="utf-8")

    rows, excl, sup_ids, _ = df.collect_ready_rows(str(flags))
    by_id = {r["id"]: r for r in rows}
    assert set(by_id) == {"active-est", "active-budget", "active-notes", "active-unknown"}
    assert by_id["active-est"]["est_gib"] == 12.5
    assert by_id["active-budget"]["est_gib"] == 3.0
    assert by_id["active-notes"]["est_gib"] == 4.5
    assert by_id["active-unknown"]["est_gib"] is None
    assert "old-superseded" in sup_ids
    assert excl["held"] == 1
    assert excl["parked"] == 1
    assert excl["stopped"] == 1
    assert excl["superseded"] == 1
    assert excl["ended"] == 2
    assert excl["withdrawn"] == 1
    assert excl["malformed"] == 1


def test_armed_filtering_and_deduplication(tmp_path):
    flags = _setup_flags(tmp_path)
    stop_marker = tmp_path / "armed.stop"
    stop_marker.write_text("1", encoding="utf-8")

    (flags / "grants" / "armed-ended.ended").write_text("", encoding="utf-8")
    (flags / "grants" / "armed-complete.complete").write_text("", encoding="utf-8")
    _write_ready(flags, "both-row", {"id": "both-row", "est_output_GiB": 8.0})
    _write_ready(flags, "held-in-ready", {"id": "held-in-ready", "hold": True, "est_output_GiB": 50.0})

    fillers_text = "\n".join(
        [
            "| filler-id | " + " | ".join(["c"] * 17) + " |",
            _filler_row("armed-ok", "ARMED", "est_output_GiB=6.5"),
            _filler_row("armed-no-est", "ARMED", "requested_window_s=600"),
            _filler_row("armed-ended", "ARMED", "est_output_GiB=40"),
            _filler_row("armed-complete", "ARMED", "est_output_GiB=40"),
            _filler_row("armed-held-status", "ARMED (held)", "est_output_GiB=40"),
            _filler_row("armed-parked-status", "ARMED PARKED", "est_output_GiB=40"),
            _filler_row("armed-stopped-note", "ARMED", f"est_output_GiB=40; stop_file={stop_marker}"),
            _filler_row("armed-superseded-note", "ARMED", "est_output_GiB=40; superseded=true"),
            _filler_row("done-row", "COMPLETE", "est_output_GiB=40"),
            _filler_row("both-row", "ARMED", "est_output_GiB=5.0"),
            _filler_row("held-in-ready", "ARMED", "est_output_GiB=50.0"),
        ]
    )
    (flags / "FILLERS.md").write_text(fillers_text, encoding="utf-8")

    rows, excl, readable = df.collect_active_rows(str(flags))
    assert readable is True
    by_id = {r["id"]: r for r in rows}
    assert set(by_id) == {"armed-ok", "armed-no-est", "both-row"}
    assert by_id["armed-ok"]["est_gib"] == 6.5
    assert by_id["armed-no-est"]["est_gib"] is None
    # Deduplicated: conservative max(5.0, 8.0) == 8.0, not 13.0
    assert by_id["both-row"]["est_gib"] == 8.0
    assert by_id["both-row"]["source"] == "FILLERS+ready"
    assert excl["ended"] == 2
    assert excl["held"] == 2  # one from ready, one from FILLERS status
    assert excl["parked"] == 1
    assert excl["stopped"] == 1
    assert excl["superseded"] == 1
    assert excl["excluded_in_ready"] == 1


def test_drain_rate_scenarios(tmp_path):
    flags = _setup_flags(tmp_path)

    # Missing file
    r_missing = df.compute_drain_rate(str(flags / "nope.tsv"), NOW)
    assert r_missing["status"] == "missing" and r_missing["rate_gib_per_h"] is None

    # Normal positive drain: 200 -> 188 over 6h => 2.0 GiB/h
    tp = _write_trend(
        flags,
        [
            ("2026-12-01T10:00:00Z", 200.0),
            ("2026-12-01T16:00:00Z", 188.0),
            ("2026-12-01T22:00:00Z", 10.0),  # future sample ignored
        ],
    )
    r_ok = df.compute_drain_rate(str(tp), NOW)
    assert r_ok["status"] == "ok"
    assert r_ok["rate_gib_per_h"] == 2.0
    assert r_ok["span_h"] == 6.0

    # Stale samples (older than 12h window)
    tp_stale = _write_trend(
        flags,
        [
            ("2026-11-29T10:00:00Z", 215.0),
            ("2026-11-29T16:00:00Z", 213.0),
        ],
    )
    r_stale = df.compute_drain_rate(str(tp_stale), NOW)
    assert r_stale["status"] == "stale"
    assert r_stale["rate_gib_per_h"] is None
    assert r_stale["latest_sample_utc"] == "2026-11-29T16:00:00Z"

    # Short span (< 3h)
    tp_short = _write_trend(
        flags,
        [
            ("2026-12-01T18:30:00Z", 200.0),
            ("2026-12-01T19:30:00Z", 198.0),
        ],
    )
    r_short = df.compute_drain_rate(str(tp_short), NOW)
    assert r_short["status"] == "short_span"
    assert r_short["rate_gib_per_h"] is None


def test_forecast_bounds_and_historical_1028_alarm():
    # Historical 10-28/29 scenario: free 200 GiB, rows 43 GiB, overnight growth 20 GiB -> 137 GiB < 150 GiB
    rows = [
        {"id": "r1", "est_gib": 40.0},
        {"id": "u1", "est_gib": None},
        {"id": "u2", "est_gib": None},
        {"id": "u3", "est_gib": None},
    ]
    trend = {"rate_gib_per_h": 2.0, "status": "ok", "sample_count": 10, "span_h": 6.0, "latest_sample_utc": "2026-12-01T19:50:00Z"}
    res = df.compute_forecast(200.0, rows, trend, horizon_h=10.0, floor_gib=150.0, unknown_default_gib=1.0, now=NOW)
    assert res["status"] == "alarm"
    assert res["exit_code"] == df.EXIT_ALARM
    assert res["known_est_output_gib"] == 40.0
    assert res["unknown_est_count"] == 3
    assert res["unknown_assumed_gib"] == 3.0
    assert res["committed_est_output_gib"] == 43.0
    assert res["overnight_growth_gib"] == 20.0
    assert res["projected_free_lower_gib"] == 137.0
    assert res["projected_free_upper_gib"] == 140.0
    assert res["projected_free_gib"] == 137.0


def test_forecast_negative_slope_clamped_and_unknown_without_trend():
    rows = [{"id": "r1", "est_gib": 10.0}]
    neg_trend = {"rate_gib_per_h": -5.0, "status": "ok", "sample_count": 5, "span_h": 6.0, "latest_sample_utc": "2026-12-01T19:50:00Z"}
    res_ok = df.compute_forecast(200.0, rows, neg_trend, now=NOW)
    assert res_ok["status"] == "ok"
    assert res_ok["exit_code"] == df.EXIT_OK
    assert res_ok["overnight_growth_gib"] == 0.0
    assert res_ok["projected_free_gib"] == 190.0

    # Missing trend + safe rows -> unknown (exit 3)
    no_trend = {"rate_gib_per_h": None, "status": "stale", "sample_count": 0, "span_h": None, "latest_sample_utc": "2026-11-29T20:00:00Z"}
    res_unk = df.compute_forecast(200.0, rows, no_trend, now=NOW)
    assert res_unk["status"] == "unknown"
    assert res_unk["exit_code"] == df.EXIT_UNKNOWN

    # Missing trend + rows alone breach floor -> alarm (exit 1)
    res_alarm = df.compute_forecast(155.0, rows, no_trend, now=NOW)
    assert res_alarm["status"] == "alarm"
    assert res_alarm["exit_code"] == df.EXIT_ALARM


def test_cli_json_line_exit_codes_and_read_only(tmp_path, capsys):
    flags = _setup_flags(tmp_path)
    _write_ready(flags, "r1", {"id": "r1", "est_output_GiB": 25.0})
    _write_ready(flags, "r2", {"id": "r2"})
    _write_trend(
        flags,
        [
            ("2026-12-01T10:00:00Z", 210.0),
            ("2026-12-01T19:00:00Z", 192.0),  # 2.0 GiB/h -> 20 GiB over 10h
        ],
    )

    before_files = sorted(os.path.relpath(p, flags) for p in flags.rglob("*"))

    # Alarm: 190 - (25 + 1) - 20 = 144 < 150
    rc = df.main(["--flags", str(flags), "--free-gib", "190", "--now", "2026-12-01T20:00:00Z"])
    assert rc == df.EXIT_ALARM
    payload = json.loads(capsys.readouterr().out)
    assert payload["status"] == "alarm"
    assert payload["projected_free_lower_gib"] == 144.0
    assert payload["projected_free_upper_gib"] == 145.0

    # OK with higher free space + line format
    rc_ok = df.main(
        [
            "--flags",
            str(flags),
            "--free-gib",
            "250",
            "--now",
            "2026-12-01T20:00:00Z",
            "--format",
            "line",
        ]
    )
    assert rc_ok == df.EXIT_OK
    line_out = capsys.readouterr().out.strip()
    assert "status=OK" in line_out
    assert "projected=204.0GiB" in line_out
    assert "range=[204.0,205.0]GiB" in line_out

    # Configurable margin pushes 204 < 210 into alarm
    rc_margin = df.main(
        [
            "--flags",
            str(flags),
            "--free-gib",
            "250",
            "--floor-gib",
            "150",
            "--margin-gib",
            "60",
            "--now",
            "2026-12-01T20:00:00Z",
        ]
    )
    assert rc_margin == df.EXIT_ALARM
    capsys.readouterr()

    # Missing flags dir -> exit 3
    rc_missing = df.main(["--flags", str(tmp_path / "missing"), "--free-gib", "250"])
    assert rc_missing == df.EXIT_UNKNOWN
    capsys.readouterr()

    # Verify strictly read-only: no files created or removed in flags
    after_files = sorted(os.path.relpath(p, flags) for p in flags.rglob("*"))
    assert before_files == after_files


if __name__ == "__main__":
    raise SystemExit("REFUSING: pytest-fixture suite; run: python -m pytest scripts/coordination/tests/test_disk_forecast.py -q")
