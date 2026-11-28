"""Offline replay of local acceptance through the ordinary Taskflow dispatcher."""

import json
import subprocess

import pytest


def _git(repo, *args):
    return subprocess.check_output(
        ["git", "-C", str(repo), "-c", "user.name=Fixture", "-c", "user.email=fixture@localhost", *args],
        text=True,
    ).strip()


@pytest.fixture
def draft(tmp_path, monkeypatch, fixture_sandbox_checks):
    from taskflow import dispatch, schema

    lane = tmp_path / "lane"
    lane.mkdir()
    _git(lane, "init", "-q")
    (lane / "answer.py").write_text("answer = 0\n")
    (lane / "check.py").write_text("from answer import answer\nassert answer == 42, 'expected answer == 42'\n")
    _git(lane, "add", ".")
    _git(lane, "commit", "-qm", "fixture")
    base = _git(lane, "rev-parse", "HEAD")

    monkeypatch.setattr(dispatch, "make_lane", lambda *a: (lane, lane, base))
    monkeypatch.setattr(dispatch, "drop_lane", lambda *a: None)
    monkeypatch.setattr(dispatch, "keep_lane", lambda *a: None)
    monkeypatch.setattr(dispatch, "sweep_lanes", dict)
    calls = []
    monkeypatch.setattr(dispatch, "reviewer_for",
                        lambda *a, **kw: lambda *args: calls.append("review") or {"verdict": "done"})
    monkeypatch.setattr(dispatch, "apply_tick", lambda *a: calls.append("tick") or "ticked")
    task = {"key": "FIXTURE", "id": "FIXTURE", "handoff": "h.md", "repo": "epyc-root",
            "budget": dict(schema.DEFAULT_BUDGET), "goal": "Set the answer to 42", "brief_mode": "off",
            "inputs": ["answer.py", "check.py"], "test_cmds": ["python3 check.py"],
            "done_when": "`python3 check.py`"}
    return dispatch, task, lane, calls


def _worker(*, hard_stop=False, claimed_done=True):
    return {"usage": {"input": 20, "cache_read": 30, "output": 40, "steps": 2}, "model": "fixture",
            "wall_s": 0.5, "rc": 1 if hard_stop else 0, "timed_out": hard_stop,
            "hard_stop": hard_stop, "tools": [], "errors": [],
            "result": {"claimed_done": claimed_done, "summary": "PASS"}}


@pytest.mark.parametrize("succeeds", [True, False])
def test_dispatch_checks_then_applies_at_most_one_bounded_correction(tmp_path, monkeypatch, draft, succeeds):
    dispatch, task, lane, calls = draft

    def spawn(packet, cwd, run_dir, endpoint, family, *, prior_run=None):
        assert cwd == lane
        attempt = run_dir.name
        calls.append(attempt)
        if attempt == "correction":
            assert prior_run == run_dir.parent / "worker"
            assert _git(lane, "show", "HEAD:answer.py") == "answer = 11"
            assert "expected answer == 42" in packet["local_verification_feedback"]
            assert packet["budget"]["turns"] <= 12
            assert packet["budget"]["tokens"] <= 32768
            assert packet["budget"]["wall_s"] <= 300
            (cwd / "answer.py").write_text(f"answer = {42 if succeeds else 12}\n")
        else:
            (cwd / "answer.py").write_text("answer = 11\n")
        return _worker()

    monkeypatch.setattr(dispatch.local_llm, "spawn", spawn)
    out = tmp_path / "out"
    row, = dispatch.run([task], "http://127.0.0.1:1/v1", out, True, True, check_fresh=False, gnx_trigger=False)
    version = "verified" if succeeds else "rejected"
    assert row["verdict"] == version
    assert calls == (["worker", "correction", "tick"] if succeeds else ["worker", "correction"])
    assert row["tokens"] == {"prompt": 100, "cached": 60, "uncached": 40, "output": 80}
    assert row["worker_wall_s"] == 1
    assert row["local_verification"][0]["reason"] == "tests-fail"
    assert row["paid_diagnostic"] == {"state": "not-requested", "attempts": 0, "packet_bytes": 0,
                                      "exported_fields": [], "usage": dict.fromkeys(
                                          dispatch.paid_diagnostic.USAGE_KEYS, 0)}
    assert not (out / "t00" / "paid-diagnostic.json").exists()
    assert "+answer = 11" in (out / "t00" / "worker.patch").read_text()
    assert json.loads((out / "t00" / "status.json").read_text())["verdict"] == version


@pytest.mark.parametrize(("hard_stop", "claimed_done", "reason"),
                         [(True, True, "worker-stopped"), (False, False, "worker-refused")])
def test_worker_stop_blocks_correction_and_review(tmp_path, monkeypatch, draft, hard_stop, claimed_done, reason):
    dispatch, task, _lane, calls = draft
    monkeypatch.setattr(dispatch.local_llm, "spawn", lambda *a, **kw: _worker(hard_stop=hard_stop, claimed_done=claimed_done))
    row, = dispatch.run([task], "http://127.0.0.1:1/v1", tmp_path / "out", True, True,
                        check_fresh=False, gnx_trigger=False)
    assert row["reason"] == reason
    assert row["verdict"] == "rejected"
    assert len(row["local_verification"]) == 1
    assert calls == []


@pytest.mark.parametrize("case", ["success", "timeout", "partial", "wrong-check", "wrong-task", "wrong-base",
                                  "wrong-repo", "wrong-text", "tampered-task", "local-timeout", "local-pass"])
def test_paid_diagnostic_is_bound_and_exports_only_the_category(tmp_path, monkeypatch, draft, case):
    from dataclasses import replace

    dispatch, task, lane, calls = draft
    paid = dispatch.paid_diagnostic
    prompt = "private-prompt-marker"
    command = "python3 check.py private-command-marker"
    session = "private-session-marker"
    patch = "private-patch-marker"
    log = "private-raw-log-marker"
    grep = "grep -q expected check.py"
    task.update(goal=prompt, text_sha=dispatch.schema.text_sha(prompt),
                test_cmds=[command, grep], done_when=f"`{command}`")
    base = _git(lane, "rev-parse", "HEAD")
    approval = paid.ApprovedCheck(task["key"], task["repo"], task["text_sha"], base, command)
    mismatches = {"wrong-check": {"command": "python3 other.py"}, "wrong-task": {"task_key": "OTHER"},
                  "wrong-base": {"base": "old-revision"}, "wrong-repo": {"repo": "other-repo"},
                  "wrong-text": {"text_sha": "t:other-task"}}
    approval = replace(approval, **mismatches.get(case, {}))
    if case == "tampered-task":
        task["goal"] = "tampered task with copied text hash"
    out = tmp_path / "out"

    def spawn(packet, cwd, run_dir, endpoint, family, *, prior_run=None):
        calls.append(run_dir.name)
        if prior_run:
            assert log in packet["local_verification_feedback"]
        value = 42 if case == "local-pass" and prior_run else (12 if prior_run else 11)
        (cwd / "answer.py").write_text(f"# {patch}\nanswer = {value}\n")
        run_dir.mkdir()
        (run_dir / "session.json").write_text(json.dumps({"private": session}))
        return _worker()

    def checks(cwd, commands, timeout_s, **kwargs):
        calls.append("check")
        results = dispatch.verify.run_tests(cwd, commands)
        assert results[-1]["cmd"] == grep and results[-1]["rc"] == 0
        for result in results:
            result["tail"] += log
            if case == "local-timeout":
                result["rc"] = 124
        return results

    receipt_path = out / "t00" / "paid-diagnostic.json"
    sent = []

    def request(wire, timeout):
        calls.append("provider")
        sent.append(wire)
        assert timeout > 0
        pending = json.loads(receipt_path.read_text())
        assert pending["accounting"]["state"] == "request-started"
        assert pending["accounting"]["usage"] == dict.fromkeys(paid.USAGE_KEYS)
        if case == "timeout":
            raise TimeoutError("provider-sensitive-response")
        if case == "partial":
            return {"usage": {"input_tokens": 24, "output_tokens": 8}}
        return {"usage": {"input_tokens": 24, "cached_input_tokens": 4, "output_tokens": 8},
                "guidance": "Ask the local owner to inspect the check.", "extra": "not a receipt field"}

    monkeypatch.setattr(dispatch.local_llm, "spawn", spawn)
    monkeypatch.setattr(dispatch, "sandbox_checks", checks)
    row, = dispatch.run([task], "http://127.0.0.1:1/v1", out, True, True, check_fresh=False, gnx_trigger=False,
                        paid_diagnostics=paid.PaidDiagnostics((approval,), request))
    accounting = row["paid_diagnostic"]
    assert json.loads((out / "ledger.jsonl").read_text())["paid_diagnostic"] == accounting
    expected_calls = ["worker", "check"]
    if case != "local-timeout":
        expected_calls += ["correction", "check"]
    if case == "local-pass":
        expected_calls += ["tick"]
    if case not in ("success", "timeout", "partial"):
        assert accounting == paid.no_request()
        assert not sent and not receipt_path.exists()
        assert calls == expected_calls
        return

    assert row["verdict"] == "rejected"
    assert row["reason"] == "tests-fail"
    assert calls == expected_calls + ["provider"]
    wire, = sent
    packet = json.loads(wire)
    assert packet == {"schema": "epyc.taskflow.paid-diagnostic.v1", "packet_id": packet["packet_id"],
                      "outcome": "local-check-failed-after-correction"}
    assert len(packet["packet_id"]) == 32 and int(packet["packet_id"], 16) >= 0
    assert all(value.encode() not in wire for value in (prompt, session, patch, log, command, base, task["text_sha"],
                                                       "check.py", task["key"], task["repo"]))
    assert accounting["attempts"] == 1 and accounting["packet_bytes"] == len(wire)
    assert accounting["exported_fields"] == list(packet)
    assert receipt_path.stat().st_mode & 0o777 == 0o600
    receipt = json.loads(receipt_path.read_text())
    assert receipt["packet"] == packet
    assert receipt["accounting"] == accounting
    assert receipt["binding"] == {"task_key": task["key"], "repo": task["repo"], "text_sha": task["text_sha"],
                                  "base": base, "command": command, "scope": "check-failure-category-v1"}
    if case == "timeout":
        assert accounting["state"] == "timeout"
        assert accounting["usage"] == dict.fromkeys(paid.USAGE_KEYS)
        assert "provider-sensitive-response" not in receipt_path.read_text()
    elif case == "partial":
        assert accounting["state"] == "completed"
        assert accounting["usage"] == {"input_tokens": 24, "cached_input_tokens": None,
                                       "uncached_input_tokens": None, "output_tokens": 8}
    else:
        assert accounting["state"] == "completed"
        assert accounting["usage"] == {"input_tokens": 24, "cached_input_tokens": 4,
                                       "uncached_input_tokens": 20, "output_tokens": 8}
        assert receipt["guidance"] == "Ask the local owner to inspect the check."


def test_mutable_check_is_held_even_if_reviewer_passes(tmp_path, monkeypatch, draft):
    dispatch, task, lane, calls = draft

    def spawn(*a, **kw):
        (lane / "check.py").write_text("assert True\n")
        return _worker()

    monkeypatch.setattr(dispatch.local_llm, "spawn", spawn)
    row, = dispatch.run([task], "http://127.0.0.1:1/v1", tmp_path / "out", True, True,
                        check_fresh=False, gnx_trigger=False)
    assert row["reason"] == "reviewer-done"
    assert row["held"] == "mutable-acceptance"
    assert calls == ["review"]


def test_worker_pass_summary_is_not_local_verdict_evidence(tmp_path, monkeypatch, draft):
    dispatch, task, lane, calls = draft

    def spawn(*a, **kw):
        (lane / "answer.py").write_text("answer = 42\n")
        return _worker()

    monkeypatch.setattr(dispatch.local_llm, "spawn", spawn)
    task["done_when"] = "verdict: PASS"
    row, = dispatch.run([task], "http://127.0.0.1:1/v1", tmp_path / "out", True, False,
                        check_fresh=False, gnx_trigger=False)
    assert row["verdict"] == "unchecked"
    assert calls == []


def test_uncertain_output_charge_can_exhaust_budget(tmp_path, monkeypatch, draft):
    dispatch, task, lane, calls = draft

    def spawn(*a, **kw):
        (lane / "answer.py").write_text("answer = 42\n")
        return dict(_worker(), generated_charged=task["budget"]["tokens"] + 1, model_requests=4)

    monkeypatch.setattr(dispatch.local_llm, "spawn", spawn)
    row, = dispatch.run([task], "http://127.0.0.1:1/v1", tmp_path / "out", True, True,
                        check_fresh=False, gnx_trigger=False)
    assert row["reason"] == "budget-exhausted"
    assert row["tokens"]["output"] == 40
    assert row["local_budget_charged"] == {"output_tokens": task["budget"]["tokens"] + 1, "turns": 4}
    assert calls == []


def test_cached_and_uncached_prompt_are_observed_outside_generation_budget(tmp_path, monkeypatch, draft):
    dispatch, task, lane, calls = draft
    task["budget"]["tokens"] = 100

    def spawn(packet, cwd, run_dir, endpoint, family, *, prior_run=None):
        calls.append(run_dir.name)
        (lane / "answer.py").write_text("answer = 42\n" if prior_run else "answer = 11\n")
        assert packet["budget"]["tokens"] == (60 if prior_run else 100)
        w = _worker()
        w["usage"].update(input=12000, cache_read=24000)
        return w

    monkeypatch.setattr(dispatch.local_llm, "spawn", spawn)
    row, = dispatch.run([task], "http://127.0.0.1:1/v1", tmp_path / "out", True, True,
                        check_fresh=False, gnx_trigger=False)
    assert row["verdict"] == "verified"
    assert row["tokens"] == {"prompt": 72000, "cached": 48000, "uncached": 24000, "output": 80}
    assert calls == ["worker", "correction", "tick"]


def test_resumed_output_uses_a_fresh_private_receipt_directory(tmp_path, monkeypatch, draft):
    dispatch, task, lane, _ = draft
    out = tmp_path / "out"
    earlier = out / "t00" / "worker"
    earlier.mkdir(parents=True)
    original = earlier / "receipt.json"
    original.write_text("previous receipt")

    def spawn(packet, cwd, run_dir, endpoint, family, *, prior_run=None):
        assert prior_run is None
        assert not run_dir.exists()
        assert run_dir.parent.parent == earlier.parent
        assert run_dir.parent.stat().st_mode & 0o777 == 0o700
        (lane / "answer.py").write_text("answer = 42\n")
        return _worker()

    monkeypatch.setattr(dispatch.local_llm, "spawn", spawn)
    row, = dispatch.run([task], "http://127.0.0.1:1/v1", out, False, False, check_fresh=False, gnx_trigger=False)
    assert row["verdict"] == "verified"
    assert (out / "ledger.jsonl").stat().st_mode & 0o777 == 0o600
    assert earlier.parent.stat().st_mode & 0o777 == 0o700
    assert original.read_text() == "previous receipt"
    assert row["receipt_dir"].split("/")[-1].startswith("attempt-")

def test_paid_invariant_uses_only_explicit_owner_text(tmp_path):
    import json
    import time
    from taskflow import paid_diagnostic as paid, schema

    goal = "Keep a public output table well formed"
    task = {"key": "case", "goal": goal, "repo": "private", "text_sha": schema.text_sha(goal)}
    approved = paid.ApprovedCheck("case", "private", task["text_sha"], "rev", "check",
                                  "Each public table row must contain four cells.")
    received = []
    def request(data, timeout):
        received.append(json.loads(data))
        return {}

    verdict = {"reason": "tests-fail", "evidence": {"commands": [
        {"cmd": "check", "rc": 1, "tail": "private source and failure details"}]}}
    result = paid.diagnose(paid.PaidDiagnostics((approved,), request), task, "rev", verdict,
                           tmp_path, time.monotonic() + 30)
    assert result["state"] == "completed"
    assert set(received[0]) == {"schema", "packet_id", "outcome", "expected_invariant"}
    assert received[0]["expected_invariant"] == approved.public_invariant
    assert "private" not in json.dumps(received)
    with pytest.raises(ValueError):
        paid.ApprovedCheck("case", "repo", "sha", "rev", "check", "first\nsecond")
    with pytest.raises(ValueError):
        paid.ApprovedCheck("case", "repo", "sha", "rev", "check", "é" * 129)


@pytest.mark.parametrize("case", ["repair", "persistent-failure", "missing", "tampered", "wrong-base", "wrong-scope",
                                  "timeout", "missing-marker", "tampered-during-correction"])
def test_owner_hidden_check_catches_false_green_and_preserves_sealed_feedback(tmp_path, monkeypatch, draft, case):
    from dataclasses import replace
    import hashlib
    import shlex
    from types import SimpleNamespace
    from taskflow import owner_checks

    dispatch, task, lane, calls = draft
    task["text_sha"] = dispatch.schema.text_sha(task["goal"])
    # The narrow preflight is already green on the baseline. The configured owner gate is still required.
    task["acceptance"] = "python3 -c 'assert True'"
    task["budget"]["wall_s"] = 7
    clock = [100]
    monkeypatch.setattr(dispatch, "time", SimpleNamespace(monotonic=lambda: clock[0], time=lambda: clock[0]))
    base = _git(lane, "rev-parse", "HEAD")
    private = "PRIVATE_OWNER_PARITY_FIXTURE"
    feedback = "Preserve the backslash adjacent to a pipe within one Markdown cell."
    marker = "OWNER_CONTRACT_RAN"
    source = tmp_path / "owner_validator.py"
    source.write_text(
        "import pathlib, sys\nsys.path.insert(0, str(pathlib.Path.cwd()))\nfrom answer import escape\n"
        f"assert escape(chr(92) + '|') == chr(92) * 3 + '|', '{private}'\nprint('{marker}')\n"
    )
    pin = hashlib.sha256(source.read_bytes()).hexdigest()
    command = f"python3 /taskflow-validators/{source.name}"
    config = owner_checks.OwnerChecks(task["key"], task["repo"], task["text_sha"], base, ("answer.py",),
                                      (owner_checks.ValidatorFile(source, pin),),
                                      (owner_checks.OwnerCommand(command, marker),), feedback)
    if case == "missing":
        source.unlink()
    elif case == "tampered":
        source.write_text("print('unexpected owner check bytes')\n")
    elif case == "wrong-base":
        config = replace(config, base="invalid")
    elif case == "wrong-scope":
        config = replace(config, paths=("check.py",))

    def spawn(packet, cwd, run_dir, endpoint, family, *, prior_run=None):
        calls.append(run_dir.name)
        assert str(source) not in json.dumps(packet)
        assert private not in json.dumps(packet)
        assert command not in json.dumps(packet)
        if prior_run:
            assert prior_run == run_dir.parent / "worker"
            assert packet["budget"]["wall_s"] == 5
            assert packet["local_verification_feedback"] == feedback
            assert _git(cwd, "show", "HEAD:answer.py").startswith("answer = 42")
            if case == "tampered-during-correction":
                source.write_text("print('changed after first phase')\n")
        else:
            assert "local_verification_feedback" not in packet
        expression = "value.upper()" if prior_run else "value"
        if case in {"repair", "tampered-during-correction"} and prior_run:
            expression = "value.replace(chr(92), chr(92) * 2)"
        (cwd / "answer.py").write_text(f"answer = 42\ndef escape(value):\n    return {expression}.replace('|', chr(92) + '|')\n")
        return _worker()

    def sandbox(cwd, commands, timeout_s, *, run_dir, task, validator_files=()):
        if not validator_files:
            calls.append("ordinary")
            assert run_dir.parent.name.endswith("-checks")
            return dispatch.verify.run_tests(cwd, commands)
        calls.append("hidden")
        snapshot, = validator_files
        assert snapshot != source and snapshot.read_bytes() == source.read_bytes()
        assert snapshot.parent.stat().st_mode & 0o777 == 0o700
        assert not snapshot.is_relative_to(cwd)
        assert commands == [command]
        assert timeout_s == (7 if len([call for call in calls if call == "hidden"]) == 1 else 5)
        if case == "missing-marker":
            return [{"cmd": command, "rc": 0, "tail": private}]
        if case == "timeout":
            return [{"cmd": command, "rc": 124, "tail": private}]
        executed, = dispatch.verify.run_tests(cwd, [f"python3 {shlex.quote(str(snapshot))}"])
        clock[0] += 2
        return [dict(executed, cmd=command)]

    monkeypatch.setattr(dispatch.local_llm, "spawn", spawn)
    monkeypatch.setattr(dispatch, "sandbox_checks", sandbox)
    out = tmp_path / "out"
    row, = dispatch.run([task], "http://127.0.0.1:1/v1", out, True, False, gnx_trigger=False,
                        owner_checks={task["key"]: config})
    assert private not in (out / "ledger.jsonl").read_text()
    assert command not in (out / "ledger.jsonl").read_text()
    if case == "wrong-base":
        assert row["verdict"] == "error" and row["owner_check_binding"] == "mismatch"
        assert row["reason"] == owner_checks.UNAVAILABLE and calls == []
        return
    first = row["owner_checks"][0]
    receipt_file = out / "t00/worker-owner-check/receipt.json"
    assert receipt_file.stat().st_mode & 0o777 == 0o600
    receipt = json.loads(receipt_file.read_text())
    assert receipt["base"] == base and receipt["candidate"] != base
    assert first["mechanical"] == {"verdict": "verified", "reason": "mechanical"}
    assert first["wall_s"] >= 0 and row["wall_s"] == clock[0] - 100
    if case in {"repair", "persistent-failure", "tampered-during-correction"}:
        assert row["correction"] == "dispatched"
        assert row["local_verification"][0] == {"verdict": "rejected", "reason": owner_checks.FAILED}
        assert receipt["validators"] == [{"filename": source.name, "expected_sha256": pin, "actual_sha256": pin}]
        assert private in receipt["checks"][0]["tail"]
        assert row["owner_checks"][1]["mechanical"] == {"verdict": "verified", "reason": "mechanical"}
        correction_receipt = json.loads((out / "t00/correction-owner-check/receipt.json").read_text())
        assert receipt["candidate"] != correction_receipt["candidate"]
        if case == "repair":
            assert correction_receipt["state"] == "passed"
            assert row["verdict"] == "verified" and row["applied"] == "ticked"
            assert calls == ["worker", "ordinary", "hidden", "correction", "ordinary", "hidden", "tick"]
        elif case == "persistent-failure":
            assert correction_receipt["state"] == "failed"
            assert row["reason"] == owner_checks.FAILED and "applied" not in row
            assert calls == ["worker", "ordinary", "hidden", "correction", "ordinary", "hidden"]
        else:
            assert correction_receipt["state"] == "unavailable"
            assert correction_receipt["validators"][0]["actual_sha256"] != pin
            assert row["reason"] == owner_checks.UNAVAILABLE and "applied" not in row
            assert calls == ["worker", "ordinary", "hidden", "correction", "ordinary"]
    else:
        assert row["verdict"] == "rejected" and row["reason"] == owner_checks.UNAVAILABLE
        assert "applied" not in row and first["state"] == "unavailable"
        assert calls == (["worker", "ordinary", "hidden"] if case in {"timeout", "missing-marker"} else ["worker", "ordinary"])
        if case in {"missing", "tampered"}:
            assert receipt["validators"][0]["expected_sha256"] == pin
            assert receipt["validators"][0]["actual_sha256"] != pin


@pytest.mark.parametrize("covered,rc,state", [
    (("markdown",), 0, "unavailable"),
    (("markdown", "json"), 0, "passed"),
    (("markdown", "json"), 1, "failed"),
])
def test_owner_checks_require_all_declared_output_surfaces(tmp_path, covered, rc, state):
    from taskflow.owner_checks import OwnerChecks, OwnerCommand, ValidatorFile, run
    import hashlib

    lane = tmp_path / "lane"
    lane.mkdir()
    validator = tmp_path / "private.py"
    validator.write_text("print('checked')")
    config = OwnerChecks("task", "root", "text", "base", ("report.py",),
                         (ValidatorFile(validator, hashlib.sha256(validator.read_bytes()).hexdigest()),),
                         (OwnerCommand("python3 /taskflow-validators/private.py", surfaces=covered),),
                         required_surfaces=("markdown", "json"))
    calls = []
    def checks(cwd, commands, *, validator_files):
        calls.append(commands)
        return [{"cmd": command, "rc": rc, "tail": "checked"} for command in commands]

    out = tmp_path / "receipt"
    result = run(config, lane, {"verdict": "verified", "reason": "mechanical",
                               "evidence": {"paths": ["report.py"]}}, out, checks, candidate="candidate")
    assert result["state"] == state
    assert bool(calls) == (state != "unavailable")
    receipt = json.loads((out / "receipt.json").read_text())
    assert receipt["required_surfaces"] == ["markdown", "json"]
    if calls:
        assert receipt["checks"][0]["surfaces"] == list(covered)
