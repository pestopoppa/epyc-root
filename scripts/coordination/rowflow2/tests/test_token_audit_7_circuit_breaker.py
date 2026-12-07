"""TOKEN-AUDIT-7: the 3rd consecutive smoke failure of a row parks it and alerts its owner; it never loops."""
import json
import os

import pytest
from rf2 import Sim, rf, spec

RID = "breaker-row"


@pytest.fixture
def sim(tmp_path, monkeypatch):
    """A Sim whose rowflow2 writes carry the simulated time, as verdict and SMOKE mtimes do live (one clock)."""
    s, write = Sim(tmp_path), rf.write_text

    def clocked(path, text, append=False):
        write(path, text, append)
        os.utime(path, (s.now, s.now))

    monkeypatch.setattr(rf, "write_text", clocked)
    return s


def _alerts(sim):
    p = os.path.join(sim.flags, "rowflow2-alerts.jsonl")
    if not os.path.exists(p):
        return []
    with open(p) as f:
        return [a for a in map(json.loads, f) if a["kind"] == "breaker"]


def _state(sim):
    return rf.load_world(sim.flags, sim.now).state[RID]


def _run(sim, n=60):
    for _ in range(n):
        sim.step()


def _republish(sim, rank, outcome):
    """A changed manifest and launcher: the row is eligible for another smoke."""
    assert sim.publish(spec(RID, cpus="q1", threads=12, rank=rank), launcher_text=f"#!/bin/bash\n# revision {rank}\n",
                       smoke_outcome=outcome) == []
    _run(sim)


def _fail_three_times(sim, outcome="fail"):
    for rank in (1, 2):
        _republish(sim, rank, outcome)
        assert _state(sim) == "failed" and _alerts(sim) == []
    _republish(sim, 3, outcome)


def test_third_consecutive_failure_parks_and_alerts_owner(sim):
    _fail_three_times(sim)
    assert _state(sim) == "parked"
    _run(sim)
    (a,) = _alerts(sim)
    assert a["row_id"] == RID and a["owner"] == "test-owner" and a["attempt"] == 3


def test_deadline_kills_count(sim):
    _fail_three_times(sim, "hang")
    assert _state(sim) == "parked" and len(_alerts(sim)) == 1


def test_unpark_resets_the_count(sim):
    _fail_three_times(sim)
    rf.unpark(sim.flags, RID, log=lambda m: None)
    assert not os.path.exists(os.path.join(sim.flags, "dryrun", RID, "BREAKER.json"))
    assert _state(sim) == "needs-smoke"


def test_changed_row_gets_one_attempt_then_parks_again(sim):
    _fail_three_times(sim)
    _republish(sim, 4, "fail")
    assert _state(sim) == "parked" and [a["attempt"] for a in _alerts(sim)] == [3, 4]


def test_pass_resets_the_count(sim):
    _republish(sim, 1, "fail")
    _republish(sim, 2, "fail")
    _republish(sim, 3, "pass")
    assert not os.path.exists(os.path.join(sim.flags, "dryrun", RID, "BREAKER.json"))
    assert _alerts(sim) == []
