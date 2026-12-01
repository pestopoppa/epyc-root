#!/usr/bin/env python3
"""Tests for rowflow/submit_wait.py - the one-command row owner loop.

Temp flags dir only, fabricated state files, a stub publish command (SUBMIT_WAIT_PUBLISH_CMD). Filing runs the REAL
churn/file_result.py against the temp flags dir (with --no-reclaim and RECLAIM_TMP_ROOT pointed at the temp dir).
Never touches the live compute-flags, never launches inference.
Run: python3 -m pytest -q -p no:cacheprovider scripts/coordination/tests/test_submit_wait.py
"""
import json
import os
import sys
import textwrap
from pathlib import Path

import pytest

_COORD = Path(__file__).resolve().parents[1]
for p in (str(_COORD), str(_COORD / "churn"), str(_COORD / "rowflow")):
    if p not in sys.path:
        sys.path.insert(0, p)

import filing  # noqa: E402
import submit_wait as sw  # noqa: E402

RID = "sw-test-row-20261201"

STUB = textwrap.dedent("""\
    #!/usr/bin/env python3
    # stub publish_row.py: argv = <spec> --flags <dir>; behaviour from $SW_SCENARIO
    import json, os, sys
    spec, flags = sys.argv[1], sys.argv[sys.argv.index("--flags") + 1]
    s = json.load(open(spec)); rid = s["id"]; sc = os.environ.get("SW_SCENARIO", "cpu-queue")
    dd = os.path.join(flags, "dryrun", rid); os.makedirs(dd, exist_ok=True)
    if sc == "refuse":
        print("REFUSED: task lint: box names no stop rule"); sys.exit(2)
    if sc == "crash":
        print("Traceback: boom", file=sys.stderr); sys.exit(1)
    if sc == "silent":
        print("PUBLISHED but wrote nothing"); sys.exit(0)
    m = dict(s, schema="epyc.row.v3")
    if sc == "ready":
        os.makedirs(os.path.join(flags, "ready"), exist_ok=True)
        json.dump(m, open(os.path.join(flags, "ready", rid + ".json"), "w"))
        json.dump({"id": rid, "passed_at": "2026-12-01T00:00:00Z"}, open(os.path.join(dd, "PASS.json"), "w"))
        print("PUBLISHED " + rid); sys.exit(0)
    json.dump(m, open(os.path.join(dd, "unpublished.json"), "w"))
    json.dump({"id": rid, "spec": m, "smoke_s": 300}, open(os.path.join(dd, "SMOKE-QUEUED.json"), "w"))
    print("queued for smoke; move to your next task (" + rid + ")")
""")


@pytest.fixture
def env(tmp_path, monkeypatch):
    flags = tmp_path / "flags"
    for d in ("ready", "grants", "dryrun", "filing-done"):
        (flags / d).mkdir(parents=True)
    scratch = tmp_path / "scratch" / RID
    (scratch / "out").mkdir(parents=True)
    stub = tmp_path / "publish_stub.py"
    stub.write_text(STUB)
    monkeypatch.setenv("SUBMIT_WAIT_PUBLISH_CMD", f"{sys.executable} {stub}")
    monkeypatch.setenv("RECLAIM_TMP_ROOT", str(tmp_path))
    monkeypatch.delenv("ROWFLOW_BUS_ROOT", raising=False)
    monkeypatch.delenv("SUBMIT_WAIT_FILE_CMD", raising=False)
    monkeypatch.setenv("TMPDIR", str(tmp_path / "tmp"))
    (tmp_path / "tmp").mkdir()
    monkeypatch.setattr(sw.tempfile, "tempdir", str(tmp_path / "tmp"))
    monkeypatch.setattr(sw, "QUEUE_GRACE_S", 0.5)
    # never consult the real keeper code paths that need a live host; each test overrides when it needs them
    monkeypatch.setattr(sw, "rowflow_status", lambda flags, rid: {"state": "grantable", "reason": "stub"})
    monkeypatch.setattr(sw, "autorequeue_decision", lambda flags, rid: (None, ""))
    monkeypatch.setattr(sw, "gate_eval", lambda flags, rid, m: None)
    spec = {"id": RID, "owner": "sw-owner", "lane": "cpu", "launcher": str(tmp_path / "launch.sh"),
            "result_path": str(scratch / "out" / "RESULT.json"), "result_format": "json",
            "decision_rule": "tok_s > 10", "estimate_s": 600, "handoff_task": "h.md:SW-1",
            "scratch_root": str(scratch), "workdir": str(scratch)}
    sp = tmp_path / "spec.json"
    sp.write_text(json.dumps(spec))
    return {"flags": str(flags), "scratch": scratch, "spec": sp, "spec_obj": spec, "tmp": tmp_path}


def write_json(p, obj):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    Path(p).write_text(json.dumps(obj))


def script(monkeypatch, steps):
    """Run steps[i](...) before the i-th classify() call, so the 'keeper' advances one step per poll."""
    real = sw.classify
    calls = {"n": 0}

    def wrapped(flags, rid, t0=None):
        i = calls["n"]
        calls["n"] += 1
        if i < len(steps) and steps[i] is not None:
            steps[i]()
        return real(flags, rid, t0)
    monkeypatch.setattr(sw, "classify", wrapped)


def go(env, capsys, *extra, spec=True):
    argv = ([str(env["spec"])] if spec else []) + ["--flags", env["flags"], "--poll-s", "0.01", "--no-reclaim", *extra]
    code = sw.run(argv)
    out = capsys.readouterr().out.strip().splitlines()
    assert len(out) == 1, f"stdout must be ONE line, got {out!r}"
    rec = json.loads(out[0])
    assert rec["exit_code"] == code
    for k in ("row_id", "state", "verdict", "result_path", "filed", "reason", "elapsed_s", "needs_judgment"):
        assert k in rec
    return code, rec


def pass_and_run(env, rc=0, result=None, complete=False):
    """Fabricate: smoke PASS (row ready), then a grant, then the run end."""
    f, dd = env["flags"], os.path.join(env["flags"], "dryrun", RID)
    m = dict(env["spec_obj"], schema="epyc.row.v3")

    def smoke_pass():
        os.replace(os.path.join(dd, "unpublished.json"), os.path.join(f, "ready", RID + ".json"))
        os.remove(os.path.join(dd, "SMOKE-QUEUED.json"))
        write_json(os.path.join(dd, "PASS.json"), {"id": RID, "passed_at": "2026-12-01T00:00:00Z"})

    def grant():
        Path(f, "grants", RID + ".grant").write_text("regions=q2 end=2026-12-01T10:00Z\n")

    def end():
        if result is not None:
            write_json(env["scratch"] / "out" / "RESULT.json", result)
        os.remove(os.path.join(f, "grants", RID + ".grant"))
        Path(f, "grants", RID + ".ended").write_text(f"rc={rc} reason={'complete' if rc == 0 else 'job-rc-' + str(rc)}\n"
                                                     f"owner=sw-owner\n")
        if complete:
            Path(f, "grants", RID + ".complete").write_text("rc=0 reason=complete\n")
    return [None, smoke_pass, None, grant, None, end]


# ---------------------------------------------------------------- publish outcomes
def test_publish_refused(env, capsys, monkeypatch):
    monkeypatch.setenv("SW_SCENARIO", "refuse")
    code, rec = go(env, capsys)
    assert (code, rec["state"]) == (10, "publish-refused")
    assert "no stop rule" in rec["reason"]


def test_publish_crash_is_publish_error(env, capsys, monkeypatch):
    monkeypatch.setenv("SW_SCENARIO", "crash")
    code, rec = go(env, capsys)
    assert (code, rec["state"]) == (11, "publish-error")


def test_publish_exit0_without_proof_is_not_queued(env, capsys, monkeypatch):
    monkeypatch.setenv("SW_SCENARIO", "silent")
    code, rec = go(env, capsys)
    assert (code, rec["state"]) == (11, "not-queued")


# ---------------------------------------------------------------- full loop, real file_result.py
def test_full_loop_machine_rule_pass_files(env, capsys, monkeypatch):
    script(monkeypatch, pass_and_run(env, rc=0, result={"tok_s": 12.5, "complete": True}, complete=True))
    code, rec = go(env, capsys)
    assert (code, rec["state"], rec["verdict"], rec["filed"]) == (0, "ended-ok", "pass", True)
    assert rec["queued_proof"].endswith("SMOKE-QUEUED.json")
    assert os.path.exists(os.path.join(env["flags"], "filing-done", RID + ".FILED"))
    assert rec["needs_judgment"] is False
    assert os.path.exists(os.path.join(env["flags"], "state", "owner-watch", "sw-owner.hb"))   # we ARE the watcher


def test_machine_rule_fail_is_still_decided(env, capsys, monkeypatch):
    script(monkeypatch, pass_and_run(env, rc=0, result={"tok_s": 3.0, "complete": True}, complete=True))
    code, rec = go(env, capsys)
    assert (code, rec["verdict"], rec["filed"]) == (0, "fail", True)


def test_crashed_run_no_result_files_withdrawn(env, capsys, monkeypatch):
    script(monkeypatch, pass_and_run(env, rc=1, result=None))
    code, rec = go(env, capsys)
    assert (code, rec["state"], rec["verdict"], rec["filed"]) == (5, "ended-failed", "WITHDRAWN", True)


def test_no_file_decides_but_writes_nothing(env, capsys, monkeypatch):
    script(monkeypatch, pass_and_run(env, rc=0, result={"tok_s": 12.5, "complete": True}, complete=True))
    code, rec = go(env, capsys, "--no-file")
    assert (code, rec["verdict"], rec["filed"]) == (0, "pass", False)
    assert os.listdir(os.path.join(env["flags"], "filing-done")) == []


def test_prose_rule_without_policy_needs_judgment(env, capsys, monkeypatch):
    env["spec_obj"]["decision_rule"] = "KEEP iff the curve looks flatter than baseline"
    env["spec"].write_text(json.dumps(env["spec_obj"]))
    script(monkeypatch, pass_and_run(env, rc=0, result={"tok_s": 12.5, "complete": True, "verdict": "ANSWERED"},
                                     complete=True))
    code, rec = go(env, capsys)
    assert (code, rec["state"], rec["needs_judgment"], rec["filed"]) == (3, "ended-ok", True, False)
    ji = rec["judgment_input"]
    assert ji["rule"].startswith("KEEP iff") and all(os.path.exists(p) for p in ji["files"])
    assert "--verdict-json" in ji["file_with"]


def test_prose_rule_policy_decided_gate_eval_files(env, capsys, monkeypatch):
    env["spec_obj"]["decision_rule"] = "KEEP iff ci_lower > 1.01 (prose)"
    env["spec"].write_text(json.dumps(env["spec_obj"]))
    monkeypatch.setattr(sw, "gate_eval", lambda f, r, m: {"filed_verdict": "fail", "verdict": "NO_KEEP", "gate_id": "g1",
                                                          "rationale": "ci_lower=0.98 < 1.01", "policy_decided": True})
    script(monkeypatch, pass_and_run(env, rc=0, result={"ci_lower": 0.98, "complete": True, "verdict": "NO_KEEP"},
                                     complete=True))
    code, rec = go(env, capsys)
    assert (code, rec["verdict"], rec["filed"], rec["needs_judgment"]) == (0, "fail", True, False)
    assert "gate_eval" in rec["filed_by"]


def test_already_filed_by_auto_file(env, capsys, monkeypatch):
    steps = pass_and_run(env, rc=0, result={"tok_s": 12.5, "complete": True}, complete=True)
    orig_end = steps[-1]

    def end_and_autofile():
        orig_end()
        rec = {"row_verdict": "pass", "filed_by": "file_result.py", "result_path": "x"}
        assert filing.write_filed(env["flags"], RID, f"FILED {RID}: pass", rec)
    steps[-1] = end_and_autofile
    script(monkeypatch, steps)
    code, rec = go(env, capsys)
    assert (code, rec["filed"], rec["file_outcome"], rec["verdict"]) == (0, True, "already-filed", "pass")


# ---------------------------------------------------------------- other terminal states
def test_smoke_fail(env, capsys, monkeypatch):
    dd = os.path.join(env["flags"], "dryrun", RID)

    def fail():
        os.remove(os.path.join(dd, "SMOKE-QUEUED.json"))
        write_json(os.path.join(dd, "FAIL-1.json"), {"id": RID, "reason": "no unit in 300 s", "fix_task": "fix it"})
    script(monkeypatch, [None, fail])
    code, rec = go(env, capsys)
    assert (code, rec["state"], rec["fix_task"]) == (20, "smoke-fail", "fix it")


def test_stale_fail_from_before_publish_is_ignored(env, capsys, monkeypatch):
    dd = os.path.join(env["flags"], "dryrun", RID)
    write_json(os.path.join(dd, "FAIL-1.json"), {"id": RID, "reason": "OLD attempt"})
    os.utime(os.path.join(dd, "FAIL-1.json"), (1, 1))
    code, rec = go(env, capsys, "--timeout", "0.05")
    assert (code, rec["state"], rec["state_at_timeout"]) == (30, "timeout", "smoke-queued")


def test_smoke_dropped(env, capsys, monkeypatch):
    dd = os.path.join(env["flags"], "dryrun", RID)

    def drop():
        os.remove(os.path.join(dd, "SMOKE-QUEUED.json"))
        write_json(os.path.join(dd, "QUEUED-DROPPED-1.json"), {"id": RID, "reason": "ended WAIT", "fix_task": "republish"})
    script(monkeypatch, [None, drop])
    code, rec = go(env, capsys)
    assert (code, rec["state"]) == (20, "smoke-dropped")


def test_withdrawn_before_smoke_files_withdrawn_no_run(env, capsys, monkeypatch):
    dd = os.path.join(env["flags"], "dryrun", RID)

    def withdraw():
        os.makedirs(os.path.join(dd, ".withdrawn"))
        os.replace(os.path.join(dd, "SMOKE-QUEUED.json"), os.path.join(dd, ".withdrawn", "SMOKE-QUEUED.json"))
        Path(env["flags"], "grants", RID + ".ended").write_text("rc=75 reason=superseded\n")
    script(monkeypatch, [None, withdraw])
    code, rec = go(env, capsys)
    assert (code, rec["state"], rec["verdict"], rec["filed"]) == (21, "withdrawn", "WITHDRAWN-NO-RUN", True)


def test_parked_by_keeper_status(env, capsys, monkeypatch):
    monkeypatch.setenv("SW_SCENARIO", "ready")
    monkeypatch.setattr(sw, "rowflow_status", lambda f, r: {"state": "parked", "reason": "precond-cmd refused",
                                                            "fix_task": "fix precond"})
    code, rec = go(env, capsys)
    assert (code, rec["state"]) == (22, "parked")


def test_parked_fallback_without_rowflow(env, capsys, monkeypatch):
    monkeypatch.setenv("SW_SCENARIO", "ready")
    monkeypatch.setattr(sw, "rowflow_status", lambda f, r: None)
    dd = os.path.join(env["flags"], "dryrun", RID)

    def armfails():
        for i in (1, 2, 3):
            write_json(os.path.join(dd, f"FAIL-{i}.json"), {"id": RID, "kind": "launch", "reason": "admission refused"})
    script(monkeypatch, [None, armfails])
    code, rec = go(env, capsys)
    assert (code, rec["state"]) == (22, "parked")


def test_stop_parked_end_is_parked_not_filed(env, capsys, monkeypatch):
    monkeypatch.setattr(sw, "autorequeue_decision", lambda f, r: ("stop-parked", "resumable owner stop"))
    monkeypatch.setattr(filing, "capcut_pending", lambda f, r: True)

    def end():
        Path(env["flags"], "grants", RID + ".ended").write_text("rc=75 reason=stopped\n")
    script(monkeypatch, [None, end])
    code, rec = go(env, capsys)
    assert (code, rec["state"], rec["filed"]) == (22, "parked", False)


def test_requeue_pending_keeps_waiting(env, capsys, monkeypatch):
    pending = {"v": True}
    monkeypatch.setattr(sw, "autorequeue_decision", lambda f, r: ("requeue", "1/3"))
    monkeypatch.setattr(filing, "capcut_pending", lambda f, r: pending["v"])
    ended = Path(env["flags"], "grants", RID + ".ended")

    def partial():
        ended.write_text("rc=75 reason=partial-native-incomplete\n")

    def finished():
        pending["v"] = False
        write_json(env["scratch"] / "out" / "RESULT.json", {"tok_s": 20, "complete": True})
        ended.write_text("rc=0 reason=complete\n")
    smoke_pass = pass_and_run(env)[1]
    script(monkeypatch, [None, smoke_pass, partial, None, None, finished])
    code, rec = go(env, capsys)
    assert (code, rec["state"], rec["verdict"]) == (0, "ended-ok", "pass")


def test_smoke_result_decided_but_unfiled(env, capsys, monkeypatch):
    dd = os.path.join(env["flags"], "dryrun", RID)
    res = env["scratch"] / "out-smoke" / "RESULT.json"

    def smoke_result():
        write_json(res, {"complete": True, "verdict": "FAIL_CORRECTNESS", "polar": "FAIL"})
        write_json(os.path.join(dd, "SMOKE-RESULT.json"), {"id": RID, "verdict": "FAIL_CORRECTNESS", "result_path": str(res)})
    script(monkeypatch, [None, smoke_result])
    code, rec = go(env, capsys)
    assert (code, rec["state"], rec["verdict"], rec["filed"]) == (23, "smoke-result", "fail", False)


def test_attach_no_file_on_ended_row(env, capsys, monkeypatch):
    f = env["flags"]
    write_json(os.path.join(f, "ready", RID + ".json"), dict(env["spec_obj"], schema="epyc.row.v3"))
    write_json(env["scratch"] / "out" / "RESULT.json", {"tok_s": 99, "complete": True})
    Path(f, "grants", RID + ".ended").write_text("rc=0 reason=complete\n")
    code, rec = go(env, capsys, "--attach", RID, "--no-file", spec=False)
    assert (code, rec["mode"], rec["verdict"], rec["filed"]) == (0, "attach", "pass", False)


def test_attach_absent_row(env, capsys):
    code, rec = go(env, capsys, "--attach", "no-such-row", spec=False)
    assert (code, rec["state"]) == (2, "absent")


def test_usage_needs_exactly_one_mode(env, capsys):
    code, rec = go(env, capsys, "--attach", RID)
    assert (code, rec["state"]) == (2, "usage")
