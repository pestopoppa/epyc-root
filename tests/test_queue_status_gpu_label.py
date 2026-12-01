"""QSTATUS-GPU-QUIET-LABEL regression tests for queue_status.py.

Verifies that RUNNING GPU rows display measured hardware GPU utilization and VRAM
(`gpu=..% vram=..%`), never the misleading scheduler lock-token label `gpu-quiet=0%`,
and surface keeper-observed GPU activity rather than falsely raising IDLE-HELD.
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import sys
from pathlib import Path
from unittest import mock

SCRIPTS_DIR = (
    Path(__file__).resolve().parents[1]
    / ".claude"
    / "skills"
    / "inference-backlog-scheduling"
    / "scripts"
)
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import queue_status as qs


def _make_gpu_fixture(tmp_path: Path, rid: str = "codemode-ab-v2-27b-gpu-20261118", regions: str = "mi210_0,184-191") -> str:
    flags = tmp_path / "flags"
    (flags / "ready").mkdir(parents=True)
    (flags / "grants").mkdir(parents=True)
    launcher = flags / "launch.sh"
    launcher.write_text("#!/bin/bash\n")
    rf = qs._rowflow()
    row = {
        "schema": rf.SCHEMA,
        "id": rid,
        "owner": "harness",
        "lane": "gpu",
        "launcher": {"path": str(launcher)},
        "shape": "gpu-q3",
        "priority_rank": 10.0,
        "regions": regions,
    }
    (flags / "ready" / f"{rid}.json").write_text(json.dumps(row))
    (flags / "grants" / f"{rid}.grant").write_text(
        f"regions={regions} start=2026-11-18T10:00Z end=2099-11-18T14:00Z holds=gpu-quiet\n"
    )
    return str(flags)


def _run_qs(flags: str, util: dict, argv_extra: list[str] | None = None, gpu_busy_result=None) -> str:
    argv = ["--flags", flags] + list(argv_extra or [])
    buf = io.StringIO()
    patches = [mock.patch.object(qs, "measure_util", return_value=util)]
    if gpu_busy_result is not None:
        patches.append(mock.patch.object(qs, "_gpu_activity", return_value=gpu_busy_result))
    with contextlib.ExitStack() as stack:
        for p in patches:
            stack.enter_context(p)
        with contextlib.redirect_stdout(buf):
            rc = qs.main(argv)
    assert rc == 0
    return buf.getvalue()


def test_busy_gpu_row_shows_gpu_util_and_vram_never_gpu_quiet_label(tmp_path: Path) -> None:
    """A 36% busy GPU row displays `gpu=36% vram=62%(39.9GiB)` and never `gpu-quiet=` or IDLE-HELD."""
    rid = "codemode-ab-v2-27b-gpu-20261118"
    flags = _make_gpu_fixture(tmp_path, rid=rid)
    util = {
        "q0": 1.0, "q1": 2.0, "q2": 0.5, "q3": 5.0,
        "gpu": {"busy": 36, "vram_pct": 62.4, "vram_gib": 39.9, "card": "card0"},
    }
    out = _run_qs(flags, util)
    row_line = next(ln for ln in out.splitlines() if rid in ln)
    assert "measured gpu=36% vram=62%(39.9GiB)" in row_line
    assert "gpu-quiet=" not in row_line
    assert "IDLE-HELD" not in row_line


def test_gpu_row_between_turns_active_via_kfd_is_not_idle_held(tmp_path: Path) -> None:
    """Instantaneous gpu=0% with resident VRAM / active KFD prints VRAM + [gpu-active: ...], not IDLE-HELD."""
    rid = "codemode-ab-v2-27b-gpu-20261118"
    flags = _make_gpu_fixture(tmp_path, rid=rid)
    util = {
        "q0": 0.0, "q1": 0.0, "q2": 0.0, "q3": 0.0,
        "gpu": {"busy": 0, "vram_pct": 59.4, "vram_gib": 38.0, "card": "card0"},
    }
    out = _run_qs(
        flags,
        util,
        gpu_busy_result=(True, "1 own KFD client(s) 555 hold 38.0 GiB (> 1 GiB VRAM)"),
    )
    row_line = next(ln for ln in out.splitlines() if rid in ln)
    assert "measured gpu=0% vram=59%(38.0GiB)" in row_line
    assert "[gpu-active: 1 own KFD client(s) 555 hold 38.0 GiB (> 1 GiB VRAM)]" in row_line
    assert "gpu-quiet=" not in row_line
    assert "IDLE-HELD" not in row_line


def test_truly_quiet_gpu_row_reports_hardware_util_and_idle_held(tmp_path: Path) -> None:
    """Only when keeper confirms quiet does IDLE-HELD gpu-quiet appear, beside gpu=0% vram=0%."""
    rid = "idle-gpu-row"
    flags = _make_gpu_fixture(tmp_path, rid=rid)
    util = {
        "q0": 0.0, "q1": 0.0, "q2": 0.0, "q3": 0.0,
        "gpu": {"busy": 0, "vram_pct": 0.0, "vram_gib": 0.0, "card": "card0"},
    }
    out = _run_qs(
        flags,
        util,
        gpu_busy_result=(False, "no own KFD client, device 0% busy, last row write ? ago"),
    )
    row_line = next(ln for ln in out.splitlines() if rid in ln)
    assert "measured gpu=0% vram=0%(0.0GiB)" in row_line
    assert "IDLE-HELD gpu-quiet" in row_line
    assert "gpu-quiet=0%" not in row_line
    assert "[gpu-active:" not in row_line


def test_unreadable_gpu_sysfs_fails_closed_without_idle_held(tmp_path: Path) -> None:
    """Missing GPU sysfs prints `gpu=? vram=?` and never raises a false IDLE-HELD."""
    rid = "gpu-unreadable-row"
    flags = _make_gpu_fixture(tmp_path, rid=rid)
    util = {"q0": 0.0, "q1": 0.0, "q2": 0.0, "q3": 0.0, "gpu": None}
    out = _run_qs(flags, util)
    row_line = next(ln for ln in out.splitlines() if rid in ln)
    assert "measured gpu=? vram=?" in row_line
    assert "gpu-quiet=" not in row_line
    assert "IDLE-HELD" not in row_line


def test_gpu_plus_cpu_quarter_and_json_schema(tmp_path: Path) -> None:
    """Mixed CPU-quarter + GPU grant reports q1, gpu, vram, and structured gpu_measured in --json."""
    rid = "mixed-gpu-q1-row"
    flags = _make_gpu_fixture(tmp_path, rid=rid, regions="mi210_0,24-47")
    util = {
        "q0": 0.0, "q1": 85.2, "q2": 0.0, "q3": 0.0,
        "gpu": {"busy": 36, "vram_pct": 62.4, "vram_gib": 39.9, "card": "card0"},
    }
    text = _run_qs(flags, util)
    row_line = next(ln for ln in text.splitlines() if rid in ln)
    assert "measured q1=85% gpu=36% vram=62%(39.9GiB)" in row_line
    assert "gpu-quiet=" not in row_line

    raw_json = _run_qs(flags, util, argv_extra=["--json"])
    doc = json.loads(raw_json[raw_json.index("{"):])
    rec = next(x for x in doc["buckets"]["RUNNING"] if x["id"] == rid)
    assert rec["util"] == {"q1": 85.2, "gpu": 36, "vram": 62.4}
    assert "gpu-quiet" not in rec["util"]
    assert rec["gpu_measured"] == {"busy_pct": 36, "vram_pct": 62.4, "vram_gib": 39.9}
    assert "idle_held" not in rec


def test_gpu_idle_backcompat_helper_preserves_contract() -> None:
    """_gpu_idle() preserves its exact return contract (`[]` vs `['gpu-quiet']`)."""
    fake = mock.Mock()
    fake.open_grants.return_value = [{"id": "r1"}]
    fake.gpu_occupancy.return_value = {"pids": {}, "vram_used": 0}
    fake.gpu_grant_busy.return_value = (True, "active")
    with mock.patch.object(qs, "_rowflow", return_value=fake):
        assert qs._gpu_idle(os.devnull, "r1", {"gpu": {"busy": 0}}) == []
        fake.gpu_grant_busy.return_value = (False, "quiet")
        assert qs._gpu_idle(os.devnull, "r1", {"gpu": {"busy": 0}}) == ["gpu-quiet"]
        fake.gpu_grant_busy.side_effect = OSError("sensor error")
        assert qs._gpu_idle(os.devnull, "r1", {"gpu": {"busy": 0}}) == []
