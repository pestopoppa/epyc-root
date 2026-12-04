import pytest

from scripts.benchmark.rlvr_multiseed_eval import (
    aggregate_multiseed,
    cohens_kappa,
    emit_report,
    pass_at_k,
    tag_agent_behavior,
)


def test_seeded_regression_and_legacy_schema():
    # Candidate wins on the selected seed, but concentrates successes on one
    # problem; base solves both problems at least once in 64 samples.
    report = emit_report(
        pass_at_1=0.54,
        seeds={"11": 0.54, "12": 0.50, "13": 0.48},
        candidate={"a": {"n": 100, "c": 100}, "b": {"n": 100, "c": 0}},
        base={"a": {"n": 100, "c": 50}, "b": {"n": 100, "c": 50}},
        ks=[1, 8, 64], traces={"run": [{"action": "edit"}, {"action": "verify", "status": "passed"}]},
    )
    assert report["pass_at_1"] == pytest.approx(0.50 + 0.04)
    assert report["multiseed"]["spread"] == pytest.approx(0.06)
    assert report["pass_at_k_vs_base"]["64"]["candidate"] < report["pass_at_k_vs_base"]["64"]["base"]
    assert report["regression_flags"]["pass_at_k_regression"] is True
    assert report["behavior_taxonomy"]["run"] == ["clean_verification"]


def test_seed_minimum_and_estimator():
    with pytest.raises(ValueError, match="three"):
        aggregate_multiseed({"1": 0.5, "2": 0.6})
    assert pass_at_k(10, 2, 1) == pytest.approx(0.2)
    assert pass_at_k(10, 2, 9) == 1
    with pytest.raises(ValueError):
        pass_at_k(10, 2, 11)


def test_kappa_and_taxonomy():
    assert cohens_kappa(["yes", "yes", "no", "no"], ["yes", "no", "yes", "no"]) == pytest.approx(0)
    assert cohens_kappa(["yes", "no"], ["yes", "no"]) == 1
    trace = ([{"action": "backtrack"}] * 3 + [{"action": "tool", "target": "x"}] * 3
             + [{"action": "edit", "out_of_scope": True}, {"action": "timeout"}])
    assert set(tag_agent_behavior(trace)) == {"excessive_backtracking", "tool_loop", "unverified_edit",
                                               "scope_creep", "timeout_exhaustion"}
