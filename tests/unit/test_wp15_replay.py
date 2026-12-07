import importlib.util
import json
from pathlib import Path

import pytest

_PATH = Path(__file__).resolve().parents[2] / "scripts" / "analysis" / "wp15_replay.py"
_SPEC = importlib.util.spec_from_file_location("wp15_replay", _PATH)
wp = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(wp)


def ts(s):
    return f"2026-10-23T00:00:{s:06.3f}+00:00"


def dispatch(rid, start, end, port=8070, session=None, chars=358, budget=10, record=None):
    return {"schema": wp.DISPATCH, "kind": "dispatch", "record_id": record or f"d-{rid}-{start}",
            "request_id": rid, "ts_arrival": ts(start), "ts_dispatch": ts(start), "ts_end": ts(end),
            "instance": {"port": port}, "session": {"key": session},
            "request": {"prompt_chars": chars, "n_tokens_budget": budget}}


def serving(rid, end, prompt=100, cached=0, port=8070, record=None):
    return {"schema": wp.SERVING, "record_id": record or f"s-{rid}-{end}", "ts_start": ts(0),
            "ts_end": ts(end), "caller": {"request_id": rid}, "server": {"port": port},
            "result": {"prompt_tokens": prompt, "cached_prompt_tokens": cached}}


def write(path, records, extra=""):
    path.write_text("".join(json.dumps(r) + "\n" for r in records) + extra)
    return path


def req(arrival, end, prompt=100, budget=0, session=None, cached=0, port=8070):
    return {"id": str(arrival), "arrival": arrival, "start": arrival, "end": end, "port": port,
            "prompt": prompt, "budget": budget, "cached": cached, "session": session, "joined": True}


def state(requests=(0, 0, 0), prompt=(0, 0, 0), total=(0, 0, 0), speeds=(1.0, 1.0, 1.0)):
    return {"requests": list(requests), "prompt": list(prompt), "total": list(total),
            "speeds": list(speeds)}


def test_multi_worker_merge_sorts_dedupes_and_counts_bad_lines(tmp_path):
    one = write(tmp_path / "w1", [dispatch("c", 3, 4), dispatch("a", 1, 2)], "{broken\n")
    two = write(tmp_path / "w2", [dispatch("b", 2, 3), dispatch("a", 1, 2),
                                  {"schema": wp.DISPATCH, "kind": "config"}])
    stats = wp.Counter()
    got = wp.load_records([one, two], wp.DISPATCH, stats)
    assert [r["request_id"] for r in got] == ["a", "b", "c"]
    assert stats == {"malformed_lines": 1, "duplicate_records": 1, "non_dispatch_kind": 1}


def test_join_is_one_to_one_by_port_then_end_time():
    ds = [dispatch("r", 1, 2), dispatch("r", 3, 4), dispatch("none", 1, 2)]
    calls = [serving("r", 4, prompt=2), serving("r", 2, prompt=1), serving("r", 2, port=9)]
    pairs = wp.join(ds, calls)
    assert [c and c["result"]["prompt_tokens"] for _, c in pairs] == [1, 2, None]


def test_lengths_fall_back_and_undispatched_rows_drop():
    denied = dispatch("x", 1, 2)
    denied.update(ts_dispatch=None, instance=None)
    nolen = dispatch("y", 1, 2, chars=None)
    stats = wp.Counter()
    pairs = [(dispatch("a", 1, 2), serving("a", 2, prompt=7)), (dispatch("b", 1, 2), None),
             (denied, None), (nolen, None)]
    got = wp.to_requests(pairs, stats=stats)
    assert [r["prompt"] for r in got] == [7, 100]
    assert stats["dropped_not_dispatched_or_bad_time"] == 1
    assert stats["dropped_no_length"] == 1


def test_timeline_per_instance_releases_before_acquire_on_tie():
    steps = wp.timeline([req(0, 2, 100, 5), req(1, 3, 50), req(2, 4, 30),
                         req(1, 3, 9, port=8080), req(5, 5, 999)])
    full = [(s["ts"], s["requests"], s["total_tokens"]) for s in steps if s["port"] == 8070]
    assert full == [(0, 1, 105), (1, 2, 155), (2, 1, 50), (2, 2, 80), (3, 1, 30), (4, 0, 0)]
    assert max(s["total_tokens"] for s in steps if s["port"] == 8080) == 9


def test_incumbent_sticky_then_preference_then_fewest():
    assert wp.incumbent(state((5, 0, 0)), {}, 0) == 0
    assert wp.incumbent(state((1, 0, 0)), {}, None) == 1
    assert wp.incumbent(state((2, 1, 1)), {}, None) == 1


def test_arm_a_uses_prompt_and_arm_b_uses_total():
    s = state(requests=(1, 1, 1), prompt=(0, 500, 500), total=(900, 500, 500))
    r = {"prompt": 100, "budget": 0}
    assert wp.token_balanced("prompt")(s, r, None) == 0
    assert wp.token_balanced("total")(s, r, None) == 1


def test_token_balanced_cap_prefers_fewest_requests_under_cap_and_weights_speed():
    pick = wp.token_balanced("total")
    r = {"prompt": 10, "budget": 0}
    assert pick(state((3, 1, 0), total=(100, 100, 1000)), r, None) == 1
    assert pick(state(), r, None) == 0  # empty fleet: nobody under cap, tie by index
    assert pick(state(speeds=(0.5, 1.0, 0.5)), r, None) == 1  # fastest wins when none fit


def test_arm_c_weights_trade_tokens_against_requests():
    s = state(requests=(1, 3, 2), total=(9000, 1000, 5000))
    assert wp.weighted(1.0, 0.0)(s, {}, None) == 1
    assert wp.weighted(0.0, 1.0)(s, {}, None) == 0
    assert wp.weighted(0.5, 0.5)(state(), {}, None) == 0


def test_replay_metrics_and_kv_preservation():
    rows = [req(0, 10, 100, session="s"), req(1, 10, 300), req(11, 12, 50, session="s", cached=40)]
    out = wp.replay(rows, wp.incumbent, [1.0, 1.0, 1.0])
    assert out["placements"] == {0: 2, 1: 1}
    assert out["max_imbalance"] == pytest.approx(3.0)
    assert out["max_imbalance_contended"] == pytest.approx(2.25)
    assert out["queue_wait_proxy_tokens_p95"] == 0
    assert out["kv_hit_preservation_rate"] == 1.0
    assert out["cached_tokens_preserved_rate"] == 1.0
    moved = wp.replay(rows, lambda s, r, k: 0 if k is None else 2, [1.0, 1.0, 1.0])
    assert moved["kv_hit_preservation_rate"] == 0.0
    assert moved["queue_wait_proxy_tokens_p95"] == 100


def test_empty_and_zero_token_inputs_report_none():
    out = wp.replay([], wp.incumbent, [1.0])
    assert out["max_imbalance"] is None and out["kv_hit_preservation_rate"] is None
    assert out["queue_wait_proxy_tokens_p50"] is None
    assert wp.replay([req(0, 1, 0)], wp.incumbent, [1.0])["max_imbalance"] is None
    assert wp.percentile([1, 2, 3, 4], 0.5) == 2


def test_report_filters_fleet_ports_and_cli_writes_json(tmp_path):
    d = write(tmp_path / "d", [dispatch("a", 1, 2), dispatch("b", 1, 2, port=18973)])
    s = write(tmp_path / "s", [serving("a", 2)])
    out = tmp_path / "out.json"
    assert wp.main(["--dispatch", str(d), "--serving", str(s), "--out", str(out)]) == 0
    report = json.loads(out.read_text())
    assert report["counts"]["joined_on_request_id"] == 1
    assert report["counts"]["replayed"] == 1 and report["judgeable"] is False
    assert len(report["arms"]) == 3 + len(wp.WEIGHTS)
    assert wp.build_report([d], [s], all_ports=True)["counts"]["replayed"] == 2
    with pytest.raises(ValueError):
        wp.build_report([d], [s], speeds=(1.0,))
