#!/usr/bin/env python3
"""AKPL-P1 / AKPL-P5 coordination wiring (D9-ack 2026-12-08). Temp dirs and stubs only."""
import json
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

_COORD = Path(__file__).resolve().parents[1]
_SKILL = _COORD.parents[1] / ".claude" / "skills" / "row-owner-loop" / "scripts"
for _p in (_COORD / "akloop", _COORD / "rowflow", _SKILL):
    sys.path.insert(0, str(_p))
import ak_runend as AR  # noqa: E402
import failclass as FC  # noqa: E402
import handback_verify as HV  # noqa: E402
import runend as RE  # noqa: E402

WATCH = _SKILL / "watch_rows.sh"


class Notify:
    def __init__(self):
        self.calls = []

    def emit(self, *a, **k):
        self.calls.append((a, k))
        return {"ok": True}


# ---- runend.py


def test_manifest_path_reads_flags_at_call_time(tmp_path, monkeypatch):
    monkeypatch.setattr(RE, "FLAGS", str(tmp_path))
    assert RE._manifest_path("r") is None
    withdrawn = tmp_path / "ready" / ".withdrawn" / "r.json"
    withdrawn.parent.mkdir(parents=True)
    withdrawn.write_text("{}")
    assert RE._manifest_path("r") == str(withdrawn)
    ready = tmp_path / "ready" / "r.json"
    ready.write_text("{}")
    assert RE._manifest_path("r") == str(ready)


@pytest.mark.parametrize("present", [True, False])
def test_gate_eval_draft_prefers_p1_evaluator(tmp_path, monkeypatch, present):
    flags, rnd = tmp_path / "flags", tmp_path / "rnd"
    (flags / "ready").mkdir(parents=True)
    (flags / "ready" / "r.json").write_text("{}")
    mod = rnd / "autokernel" / "history_replay" / "akpl_p1_gate_evaluator.py"
    mod.parent.mkdir(parents=True)
    if present:
        mod.write_text("")
    monkeypatch.setattr(RE, "FLAGS", str(flags))
    monkeypatch.setattr(RE, "row_dir", lambda row: str(tmp_path))
    monkeypatch.setattr(RE, "successor", lambda row: None)
    seen = []
    out = {"filed_verdict": "pass", "gate_id": "g", "verdict": "PASS", "rationale": "x=1", "policy_decided": True}
    monkeypatch.setattr(RE.subprocess, "run",
                        lambda cmd, **k: seen.append(cmd) or SimpleNamespace(stdout=json.dumps(out)))
    v = RE.gate_eval_draft("r", kernel_rnd=str(rnd))
    assert v["llm_turns"] == 0 and v["policy_decided"] is True
    if present:
        assert seen[0][2] == "autokernel.history_replay.akpl_p1_gate_evaluator"
        assert seen[0][seen[0].index("--manifest") + 1] == str(flags / "ready" / "r.json")
    else:
        assert seen[0][2] == "autokernel.loop.gate_eval" and "--manifest" not in seen[0]


# ---- watch_rows.sh


def test_watch_rows_bash_syntax():
    subprocess.run(["bash", "-n", str(WATCH)], check=True)


@pytest.mark.parametrize("rid", ["ak-x-op-20261208", "akx-x-op-20261208", "other-row-20261208"])
@pytest.mark.parametrize("flag", ["--auto-file", "--gate-eval"])
def test_watch_rows_routing(tmp_path, rid, flag):
    flags, akloop, scripts = tmp_path / "flags", tmp_path / "akloop", tmp_path / "scripts"
    for d in (flags / "grants", akloop, scripts):
        d.mkdir(parents=True)
    calls = tmp_path / "calls"
    stub = f"import sys\nopen({str(calls)!r}, 'a').write(' '.join(sys.argv) + '\\n')\n"
    (akloop / "ak_runend.py").write_text(stub)
    (scripts / "runend.py").write_text(stub)
    (scripts / "watch_rows.sh").write_text(WATCH.read_text())
    (flags / "grants" / f"{rid}.ended").write_text("owner=me\nrc=0 reason=complete\n")
    env = {**os.environ, "WATCH_ROWS_AKLOOP": str(akloop), "WATCH_ROWS_STATE": str(tmp_path / "state")}
    subprocess.run(["bash", str(scripts / "watch_rows.sh"), "--owner", "me", "--flags", str(flags),
                    "--since", "2000-01-01 00:00", "--once", flag], env=env, check=True, capture_output=True, timeout=30)
    got = calls.read_text().splitlines()
    ak = [c for c in got if "ak_runend.py" in c]
    direct = [c for c in got if "/runend.py" in c]
    if rid.startswith(("ak-", "akx-")):
        assert len(ak) == 1 and ("--auto-file-gated" in ak[0]) == (flag == "--auto-file")
        if flag == "--auto-file":
            assert not direct   # a direct runend --file would bypass the harness-strike hold
        else:
            assert len(direct) == 1 and "--file" not in direct[0]
    else:
        assert not ak and len(direct) == 1
        assert ("--file --owner me" in direct[0]) == (flag == "--auto-file")


# ---- ak_runend.py


def _row(tmp_path, rid):
    flags = tmp_path / "flags"
    (flags / "ready").mkdir(parents=True)
    rp = tmp_path / "RESULT.json"
    rp.write_text(json.dumps({"complete": True, "verdict": "PASS", "polar": "PASS"}))
    (flags / "ready" / f"{rid}.json").write_text(json.dumps({"id": rid, "result_path": str(rp)}))
    return str(flags)


@pytest.mark.parametrize("rid", ["ak-x-20261208", "akx-x-20261208"])
@pytest.mark.parametrize("gated,strike", [(False, ""), (True, ""), (True, "harness boom")])
def test_auto_file_gated(tmp_path, monkeypatch, rid, gated, strike):
    monkeypatch.setattr(AR, "harness_strike_check", lambda *a, **k: strike)
    seen = []
    rep = AR.handle(rid, _row(tmp_path, rid), auto_file_gated=gated, notify_mod=Notify(), census=lambda r, p: "c",
                    runend_run=lambda a, **k: seen.append(a) or SimpleNamespace(stdout="AUTO-FILE ok", returncode=0))
    if not gated:
        assert not seen and "filed" not in rep
    elif strike:
        assert not seen and rep["filed"].startswith("held: harness strike")
    else:
        assert seen[0][-3:] == [rid, "--gate-eval", "--file"]


@pytest.mark.parametrize("argv,env,want", [([], None, False), (["--auto-file-gated"], None, True), ([], "1", True)])
def test_auto_file_gated_cli_and_env(monkeypatch, argv, env, want):
    monkeypatch.delenv("AK_AUTO_FILE_GATED", raising=False)
    if env:
        monkeypatch.setenv("AK_AUTO_FILE_GATED", env)
    got = {}
    monkeypatch.setattr(AR, "handle", lambda rid, flags, **k: got.update(k) or {"row": rid})
    AR.main(["ak-x", *argv])
    assert got["auto_file_gated"] is want


# ---- handback_verify.py / AK-FAILRULE-1


@pytest.mark.parametrize("require,line,ok", [(False, "- [x] T-1 done", True), (True, "- [x] T-1 done", False),
                                             (True, "- [x] T-1 done [belief: cc]", True),
                                             (False, "- [ ] T-1 open", False)])
def test_ticked_belief_tag(monkeypatch, require, line, ok):
    kw = {"require_belief_tag": True} if require else {}
    ctx = HV.Ctx(**kw)
    monkeypatch.setattr(ctx, "git", lambda *a: (0, line + "\n", ""))
    stamp = HV.verify([{"type": "ticked", "id": "T-1", "file": "h.md"}], ctx)
    assert stamp["stamp"] == ("VERIFIED" if ok else "UNVERIFIED")


def test_stamp_is_mechanical(tmp_path):
    claim = {"type": "file_exists", "path": str(tmp_path)}
    assert HV.verify([claim])["stamp"] == "VERIFIED"
    assert HV.verify([])["stamp"] == "UNVERIFIED"
    assert HV.verify([claim, {"type": "nonsense"}])["stamp"] == "UNVERIFIED"


def test_harness_failure_routes_to_pipeline_mgmt(tmp_path):
    c = FC.classify_result({"complete": True, "verdict": "FUTILITY_RESIDENCY (proof)"})
    assert c.side == "harness" and FC.ROUTE_OWNER == "pipeline-mgmt"
    nm = Notify()
    assert FC.route(c, str(tmp_path), notify_mod=nm, rid="ak-x")
    assert "pipeline-mgmt" in repr(nm.calls)
