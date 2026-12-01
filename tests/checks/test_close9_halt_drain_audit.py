"""CLOSE-9 halt/drain & execution-time build-announcement regression audit tests.

Offline, single-process deterministic tests verifying:
1. Compute-calendar allocator (`rowflow.allocate`) + `diskpause.admission_gate` +
   `smoke_batch_blocked` refuse to start already-queued `ready/` rows, queued
   GPU smokes, and queued `claim-requests` once an operator halt (`HOLD_<NAME>`)
   or `HOLD-ADMISSIONS` is raised.
2. Already-armed `filler_run15.sh` pollers honour per-row `STOP` while waiting
   for a grant (`stopped-while-waiting`) and before launch after a grant arrives
   (`stopped-before-start`) without executing the underlying job command.
3. `gpu_window_executor.Executor` fails closed on pending stack change
   (`stack_change_pending`), drains in-flight `/slots` before stopping servers
   (`drain_timeout` restores to production), and honours `preempt_requested_at`
   on watchdog `tick()`.
4. `build_locked.sh` + `region-lock run` announce builds at *execution time*
   (lock payload `role="build"`, `lock_events.jsonl` `"event": "acquire"`,
   `cpu_region.occupancy.json`, and `[region-lock] held ... running: ...`),
   not only at FIFO queue-entry time.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import textwrap
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
ROWFLOW_DIR = ROOT / "scripts" / "coordination" / "rowflow"
ORCH_ROOT = ROOT / "repos" / "epyc-orchestrator"
BUILD_LOCKED = ROOT / "repos" / "epyc-inference-research" / "scripts" / "lib" / "build_locked.sh"
REGION_LOCK = ORCH_ROOT / "scripts" / "region-lock"
ORCH_PY = ORCH_ROOT / ".venv" / "bin" / "python3"
FILLER_RUN15 = ROWFLOW_DIR / "filler_run15.sh"
FILLER_LIB = ROWFLOW_DIR / "filler_lib.sh"

for p in (str(ROWFLOW_DIR), str(ORCH_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

import diskpause  # noqa: E402
import rowflow as rf  # noqa: E402
from src.runtime import gpu_window as gw  # noqa: E402
from src.runtime import gpu_window_executor as gwe  # noqa: E402


def _write_exe(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    path.chmod(0o755)
    return path


def _setup_rowflow_fixture(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, Path, str]:
    """Create an isolated flags tree with one runnable queued row, queued claim, and queued GPU smoke."""
    root = tmp_path / "rf_root"
    flags = root / "compute-flags"
    (flags / "grants").mkdir(parents=True)
    (flags / "ready").mkdir(parents=True)
    bin_rf = flags / "bin" / "rowflow"
    bin_rf.mkdir(parents=True)
    shutil.copy2(FILLER_RUN15, bin_rf / "filler_run15.sh")
    shutil.copy2(FILLER_LIB, bin_rf / "filler_lib.sh")

    rl_stub = _write_exe(
        root / "region-lock",
        textwrap.dedent("""\
            #!/bin/bash
            if [ "${1:-}" = "status" ]; then
              printf '  q0  free\\n  q1  free\\n  q2  free\\n  q3  free\\ngpu-quiet  free\\n'
              exit 0
            fi
            while [ $# -gt 0 ]; do [ "$1" = "--" ] && { shift; break; }; shift; done
            exec "$@"
        """),
    )

    monkeypatch.setattr(rf, "TMP", str(root) + "/")
    monkeypatch.setattr(rf, "FLAGS", str(flags))
    monkeypatch.setattr(rf, "RL", str(rl_stub))
    monkeypatch.setenv("ROWFLOW_FLAGS", str(flags))
    monkeypatch.setenv("FILLER_RL", str(rl_stub))
    monkeypatch.setenv("FILLER_DISK_FLOOR_GIB", "0")

    rid = "close9-queued-row-20261201"
    job_dir = root / rid
    (job_dir / "out").mkdir(parents=True)
    marker = job_dir / "JOB_EXECUTED"
    _write_exe(
        job_dir / "job.sh",
        f"#!/bin/bash\ntouch '{marker}'\nexit 0\n",
    )
    launch = _write_exe(
        job_dir / "launch.sh",
        textwrap.dedent(f"""\
            #!/bin/bash
            set -euo pipefail
            D="{job_dir}"
            exec bash "{bin_rf / 'filler_run15.sh'}" --id "{rid}" --class cpu --min-window 300 \\
              --stop "$D/STOP" --complete-cmd "test -e '$D/out/COMPLETE'" --workdir "$D" \\
              --cmd "bash '$D/job.sh'"
        """),
    )
    spec = {
        "id": rid,
        "owner": "close9-audit",
        "launcher": str(launch),
        "lane": "cpu",
        "result_path": str(job_dir / "out" / "results.jsonl"),
        "decision_rule": "score >= 1",
        "estimate_s": 600,
        "handoff_task": "handoffs/active/cpu-decode-roofline-program.md:CLOSE-9",
        "priority_rank": 5,
        "dryrun_timeout_s": 60,
    }
    rf.publish(spec, str(flags))
    pass_file = Path(rf.pass_path(str(flags), rid))
    pass_file.parent.mkdir(parents=True, exist_ok=True)
    pass_file.write_text(
        json.dumps({"id": rid, "launcher_sha256": rf.sha256(str(launch)), "passed_at": rf.now_iso(), "units": 1}),
        encoding="utf-8",
    )

    # Also stage a queued GPU smoke marker and a queued claim request.
    gpu_smoke_dir = flags / "dryrun" / "close9-gpu-smoke"
    gpu_smoke_dir.mkdir(parents=True)
    (gpu_smoke_dir / "GPU-SMOKE-QUEUED.json").write_text(json.dumps({"smoke_s": 60}), encoding="utf-8")

    claim_dir = flags / "grants" / "claim-requests"
    claim_dir.mkdir(parents=True)
    (claim_dir / "claim-req-close9.json").write_text(
        json.dumps(
            {
                "id": "claim-req-close9",
                "owner": "close9-audit",
                "cpus": "24",
                "minutes": 10,
                "light": False,
                "rank": 5.0,
                "requested_at": time.time(),
                "pid": os.getpid(),
            }
        ),
        encoding="utf-8",
    )
    return flags, marker, rid


def test_rowflow_halt_hold_blocks_all_queued_work(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """HOLD_<NAME> prevents already-queued rows, claim requests, and GPU smokes from starting."""
    flags, marker, rid = _setup_rowflow_fixture(tmp_path, monkeypatch)

    # Pre-check without hold: the queued row is runnable and planned for placement.
    pre_logs: list[str] = []
    assert rf.status(str(flags), rid)["state"] == "grantable"
    rf.allocate(str(flags), log=pre_logs.append, dry=True)
    assert any(f"PLAN grant {rid}" in line for line in pre_logs), f"expected queued row to be placeable before halt: {pre_logs}"

    # Renamed/lifted holds must NOT falsely match operator_holds (exact HOLD_<NAME> semantics).
    (flags / "HOLD_OPERATOR.lifted-symlink").write_text("stale\n", encoding="utf-8")
    assert rf.operator_holds(str(flags)) == []

    # Raise real operator halt file.
    (flags / "HOLD_OPERATOR").write_text("operator halt\n", encoding="utf-8")
    assert rf.operator_holds(str(flags)) == ["HOLD_OPERATOR"]

    halt_logs: list[str] = []
    out = rf.allocate(str(flags), log=halt_logs.append, dry=False)
    assert out == []
    assert halt_logs == ["HOLD present (HOLD_OPERATOR); nothing allocated"]
    assert not (flags / "grants" / f"{rid}.grant").exists()
    assert not (flags / "dryrun" / rid / "ARMED.json").exists()
    assert not (flags / "grants" / "claim-requests" / "claim-req-close9.result.json").exists()
    assert not (flags / "dryrun" / "GPU-SMOKE-BATCH.lock").exists()
    assert not marker.exists()

    # Queued GPU smoke batch entrypoints also refuse under HOLD_<NAME>.
    assert rf.smoke_batch_blocked(str(flags)) == "HOLD_OPERATOR"
    gpu_logs: list[str] = []
    assert rf.gpu_batch(str(flags), log=gpu_logs.append) == 3
    assert any("HOLD present (HOLD_OPERATOR)" in line for line in gpu_logs)


def test_rowflow_hold_admissions_blocks_queued_rows_and_smokes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """HOLD-ADMISSIONS clears candidate admissions and blocks queued GPU smoke batches."""
    flags, marker, rid = _setup_rowflow_fixture(tmp_path, monkeypatch)
    (flags / diskpause.HOLD_FILE).write_text("owner=operator\nreason=close9-drain\n", encoding="utf-8")

    logs: list[str] = []
    out = rf.allocate(str(flags), log=logs.append, dry=True)
    assert out == []
    assert not any(f"PLAN grant {rid}" in line for line in logs)
    assert any("HOLD-ADMISSIONS" in line for line in logs)
    assert rf.smoke_batch_blocked(str(flags)) == diskpause.HOLD_FILE
    assert not marker.exists()


@pytest.mark.parametrize("grant_present", [False, True])
def test_armed_poller_honours_stop_without_starting_job(tmp_path: Path, grant_present: bool) -> None:
    """Armed filler_run15.sh exits cleanly on STOP whether waiting for a grant or right at grant arrival."""
    flags = tmp_path / "compute-flags"
    grants = flags / "grants"
    state = tmp_path / "state"
    workdir = tmp_path / "workdir"
    grants.mkdir(parents=True)
    state.mkdir(parents=True)
    workdir.mkdir(parents=True)

    rid = f"close9-stop-{'granted' if grant_present else 'waiting'}"
    stop_file = tmp_path / f"{rid}.STOP"
    stop_file.write_text("halt\n", encoding="utf-8")
    executed_marker = tmp_path / "JOB_RAN"

    rl_stub = _write_exe(
        tmp_path / "region-lock",
        "#!/bin/bash\nwhile [ $# -gt 0 ]; do [ \"$1\" = -- ] && { shift; break; }; shift; done\nexec \"$@\"\n",
    )

    if grant_present:
        now = time.time()
        start_s = time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime(now - 60))
        end_s = time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime(now + 1200))
        (grants / f"{rid}.grant").write_text(f"regions=0-23 start={start_s} end={end_s} holds=q0\n", encoding="utf-8")

    env = dict(
        os.environ,
        FILLER_FLAGS_DIR=str(flags),
        FILLER_GRANTS_DIR=str(grants),
        FILLER_STATE_DIR=str(state),
        FILLER_RL=str(rl_stub),
        FILLER_POLL="1",
        FILLER_DISK_FLOOR_GIB="0",
    )
    res = subprocess.run(
        [
            "bash",
            str(FILLER_RUN15),
            "--id",
            rid,
            "--class",
            "cpu",
            "--min-window",
            "300",
            "--stop",
            str(stop_file),
            "--complete-cmd",
            f"test -e '{tmp_path / 'COMPLETE'}'",
            "--workdir",
            str(workdir),
            "--cmd",
            f"touch '{executed_marker}'",
        ],
        env=env,
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )
    assert res.returncode == 0, res.stderr
    ended = (grants / f"{rid}.ended").read_text(encoding="utf-8")
    assert not executed_marker.exists()
    if grant_present:
        assert "stopped-before-start" in ended
    else:
        assert "stopped-while-waiting" in ended


def test_gpu_window_executor_halt_and_drain(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """gpu_window_executor blocks on stack_change_pending, drains /slots before stop, and honours preempt."""
    window = tmp_path / "mi210.json"
    schedule = tmp_path / "schedule.json"
    pending = tmp_path / "stack_change_pending.json"
    monkeypatch.setenv(gwe.SCHEDULE_ENV, str(schedule))
    monkeypatch.setenv(gwe.PENDING_ENV, str(pending))
    monkeypatch.setenv("ORCHESTRATOR_TMP_DIR", str(tmp_path))

    now = 1_800_000_000.0
    gw._atomic_write(window, {"holder": "production", "since": gwe._iso(now - 600)})
    gw._atomic_write(
        schedule,
        {
            "schema": gwe.SCHEDULE_SCHEMA,
            "entries": [
                {
                    "id": "sched-close9",
                    "device_id": "mi210_0",
                    "holder": "autokernel",
                    "campaign_id": "close9",
                    "purpose": "audit",
                    "start": gwe._iso(now - 60),
                    "end": gwe._iso(now + 1800),
                }
            ],
        },
    )

    stopped: list[str] = []
    reloaded: list[str] = []
    slots_busy = [1]

    ops = gwe.StackOps(
        stop=lambda c: stopped.append(c) or True,
        reload=lambda c: reloaded.append(c) or True,
        get_json=lambda url, _t: (
            (200, [{"is_processing": bool(slots_busy[0])}])
            if url.endswith("/slots")
            else (200, {"data": [{"id": "m"}]})
            if url.endswith("/v1/models")
            else (200, {})
        ),
        post_json=lambda _url, _body, _t: (200, {"choices": [{"text": "Paris"}]}),
        pids_on_port=lambda _p: [os.getpid()] if not stopped else [],
        proc_maps=lambda _pid: ["/opt/bin/libggml.so", "/opt/bin/libggml-hip.so"],
        proc_exe=lambda _pid: "/opt/bin/llama-server",
        device_held=lambda _d: False,
        now=lambda: now,
        sleep=lambda _s: None,
        kfd_pids=list,
        gpu_quiet_exclusive=list,
        pid_alive=lambda _p: True,
    )
    ex = gwe.Executor(window=window, ops=ops)
    auth = gwe.Authority("stack_owner", gwe.DEFAULT_STACK_OWNER, "grant-close9")

    # 1. Pending stack change marker halts open() before touching production.
    gwe.set_pending("chg-close9", "apply", by="operator")
    with pytest.raises(gwe.WindowRefused, match="stack_change_pending"):
        ex.open(
            roles=["coder"],
            ports=[8083],
            components=["server_8083"],
            expected_end=gwe._iso(now + 1200),
            authority=auth,
            schedule_ref="sched-close9",
            campaign_id="close9",
        )
    assert stopped == []
    assert gwe.clear_pending() is True

    # 2. Busy /slots drain timeout refuses open() without stopping servers and restores production.
    with pytest.raises(gwe.WindowRefused, match="drain_timeout"):
        ex.open(
            roles=["coder"],
            ports=[8083],
            components=["server_8083"],
            expected_end=gwe._iso(now + 1200),
            authority=auth,
            schedule_ref="sched-close9",
            campaign_id="close9",
            drain_timeout_s=0.0,
        )
    assert stopped == []
    assert gw._read_raw(window)["holder"] == "production"

    # 3. Clean drain opens window, and preempt_requested_at closes it on tick().
    slots_busy[0] = 0
    lease = ex.open(
        roles=["coder"],
        ports=[8083],
        components=["server_8083"],
        expected_end=gwe._iso(now + 1200),
        authority=auth,
        schedule_ref="sched-close9",
        campaign_id="close9",
    )
    assert lease["state"] == "open"
    assert stopped == ["server_8083"]

    ex._set_window(preempt_requested_at=gwe._iso(now + 10), preempt_reason="operator_halt")
    stopped.clear()  # simulate reloaded server listening on port during serving proof
    status = ex.tick()
    assert status["last_action"] == "close_preempt"
    assert status["detail"] == "restored"
    assert gw._read_raw(window)["holder"] == "production"


def test_build_locked_announces_at_execution_time_not_only_queue_time(tmp_path: Path) -> None:
    """build_locked.sh queues behind a held bench lock and announces build:<agent> when execution acquires."""
    lock_tmp = tmp_path / "orch_tmp"
    log_dir = tmp_path / "orch_logs"
    bin_dir = tmp_path / "bin"
    build_dir = tmp_path / "build-cpu"
    lock_tmp.mkdir()
    log_dir.mkdir()
    bin_dir.mkdir()
    build_dir.mkdir()

    cmake_started = tmp_path / "cmake_started"
    exec_status_json = tmp_path / "exec_status.json"
    exec_occupancy_json = tmp_path / "exec_occupancy.json"
    exec_events_jsonl = tmp_path / "exec_events.jsonl"

    _write_exe(
        bin_dir / "cmake",
        textwrap.dedent(f"""\
            #!/bin/bash
            set -euo pipefail
            touch "{cmake_started}"
            "{REGION_LOCK}" status --json > "{exec_status_json}"
            cp "{lock_tmp / 'cpu_region.occupancy.json'}" "{exec_occupancy_json}"
            cp "{lock_tmp / 'lock_events.jsonl'}" "{exec_events_jsonl}"
            exit 0
        """),
    )

    env = dict(
        os.environ,
        PATH=f"{bin_dir}:{os.environ.get('PATH', '')}",
        ORCHESTRATOR_TMP_DIR=str(lock_tmp),
        ORCHESTRATOR_PATHS_TMP_DIR=str(lock_tmp),
        ORCHESTRATOR_PATHS_LOG_DIR=str(log_dir),
        ORCHESTRATOR_CROSS_ROLE_DISJOINT_PLACEMENT="1",
        ORCHESTRATOR_INFERENCE_LOCK_POLL_MS="20",
        EPYC_LOCK_FIFO="1",
        REGION_LOCK=str(REGION_LOCK),
        AGENT_ID="close9-audit",
    )

    # Pre-hold q0 as a bench blocker in a subprocess so build_locked.sh must wait in the FIFO queue.
    blocker_code = textwrap.dedent("""\
        import os, signal, sys, time
        from src.runtime.cpu_region_lock import cpu_region_lock
        stop = False
        signal.signal(signal.SIGTERM, lambda *_: globals().__setitem__("stop", True))
        with cpu_region_lock("bench", {"q0"}, timeout_s=10.0, request_tag="bench:close9-blocker"):
            print("BLOCKER_HELD", flush=True)
            while not stop:
                time.sleep(0.02)
    """)
    blocker = subprocess.Popen(
        [str(ORCH_PY), "-c", blocker_code],
        cwd=str(ORCH_ROOT),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    build_proc: subprocess.Popen[str] | None = None
    try:
        assert blocker.stdout is not None
        assert blocker.stdout.readline().strip() == "BLOCKER_HELD"

        build_proc = subprocess.Popen(
            ["bash", str(BUILD_LOCKED), str(build_dir), "-j", "4"],
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

        # Wait until the build is visibly queued in FIFO (queue-time ticket exists).
        qdir = lock_tmp / "queue"
        deadline = time.monotonic() + 10.0
        build_tickets: list[dict] = []
        while time.monotonic() < deadline:
            tickets = []
            for p in sorted(qdir.glob("*.json")):
                try:
                    tickets.append(json.loads(p.read_text(encoding="utf-8")))
                except (OSError, ValueError):
                    pass
            build_tickets = [t for t in tickets if t.get("tag") == "build:close9-audit"]
            if build_tickets:
                break
            time.sleep(0.02)
        assert build_tickets, "expected build:close9-audit FIFO queue ticket while bench holds q0"
        assert build_tickets[0]["regions"] == ["q0", "q1", "q2", "q3"]

        # While still queued behind bench: cmake MUST NOT have started and NO build acquire event exists yet.
        assert not cmake_started.exists()
        events_path = lock_tmp / "lock_events.jsonl"
        pre_events = [json.loads(ln) for ln in events_path.read_text(encoding="utf-8").splitlines()] if events_path.exists() else []
        assert not any(ev.get("tag") == "build:close9-audit" and ev.get("event") == "acquire" for ev in pre_events)

        st_queued = subprocess.run(
            [str(REGION_LOCK), "status", "--json"],
            env=env,
            capture_output=True,
            text=True,
            timeout=10,
            check=True,
        )
        rows_queued = json.loads(st_queued.stdout)
        q0_holders = next(r["holders"] for r in rows_queued if r["region"] == "q0")
        assert any(h.get("role") == "bench" and h.get("request_tag") == "bench:close9-blocker" for h in q0_holders)
        assert not any(h.get("role") == "build" for r in rows_queued for h in r["holders"])

        # Release bench blocker; build_locked.sh should acquire q0..q3, announce at execution time, and run cmake.
        blocker.terminate()
        blocker.wait(timeout=10)
        _stdout, stderr = build_proc.communicate(timeout=15)
        assert build_proc.returncode == 0, stderr
        assert cmake_started.exists()

        # Execution-time announcements observed INSIDE the running cmake command:
        exec_rows = json.loads(exec_status_json.read_text(encoding="utf-8"))
        for reg in ("q0", "q1", "q2", "q3"):
            reg_row = next(r for r in exec_rows if r["region"] == reg)
            assert reg_row["global_held"] is True
            assert any(
                h.get("role") == "build" and h.get("request_tag") == "build:close9-audit"
                for h in reg_row["holders"]
            ), f"missing execution-time build announcement on {reg}: {reg_row}"

        occ = json.loads(exec_occupancy_json.read_text(encoding="utf-8"))
        assert any(
            e.get("role") == "build" and e.get("request_tag") == "build:close9-audit"
            for e in occ.get("entries", [])
        )

        exec_events = [json.loads(ln) for ln in exec_events_jsonl.read_text(encoding="utf-8").splitlines()]
        acq = [ev for ev in exec_events if ev.get("tag") == "build:close9-audit" and ev.get("event") == "acquire"]
        assert len(acq) == 1
        assert acq[0]["regions"] == ["q0", "q1", "q2", "q3"]
        assert acq[0]["wait_s"] > 0.0

        # Stderr announces acquisition -> running transition right before spawning cmake.
        assert "[region-lock] held ['q0', 'q1', 'q2', 'q3'] after " in stderr
        assert "running: cmake --build" in stderr

        # Post-exit release event recorded.
        post_events = [json.loads(ln) for ln in events_path.read_text(encoding="utf-8").splitlines()]
        assert any(ev.get("tag") == "build:close9-audit" and ev.get("event") == "release" for ev in post_events)
    finally:
        if blocker.poll() is None:
            blocker.kill()
            blocker.wait(timeout=5)
        if build_proc is not None and build_proc.poll() is None:
            build_proc.kill()
            build_proc.wait(timeout=5)
