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
