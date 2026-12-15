import importlib.util
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location("hygiene", Path(__file__).parents[1] / "colab_selector_litetree_hygiene.py")
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)


def test_swa_epoch_two():
    swa = h.SWA()
    swa.update(1, [9, 8])
    assert swa.count == 0
    swa.update(2, [2, 4])
    swa.update(3, [4, 8])
    assert swa.average == [3, 6]


def test_parameter_groups():
    groups = h.parameter_groups([("shared.weight", 1), ("model.head.weight", 2), ("adapter.bias", 3)])
    assert [(g["lr"], g["params"]) for g in groups] == [(6e-5, [1]), (3e-4, [2, 3])]


def test_split_no_leakage_and_salt():
    ids = [f"p{i}" for i in range(500)]
    a = h.group_split(ids + ids, "a")
    assert sum(map(len, a.values())) == len(ids)
    assert not (a["train"] & a["val"] or a["train"] & a["test"] or a["val"] & a["test"])
    assert a == h.group_split(ids, "a") and a != h.group_split(ids, "b")


def test_buffer_accounting_and_limits():
    b = h.ReplayBuffer(1)
    b.append({"a": "x"})
    assert b.bytes_used == len(b.records[0])
    with pytest.raises(ValueError):
        b.append({"x": "x" * 65000})
    with pytest.raises(ValueError):
        b.append({"x": "x" * 64990})


def test_replay_boundary():
    assert h.replay_gate([1] * 1000, [1] * 999 + [0])["passed"]
    assert not h.replay_gate([1] * 1000, [1] * 998 + [0, 0])["passed"]
    assert not h.replay_gate([], [])["passed"]
    assert not h.replay_gate([1], [1, 2])["passed"]


@pytest.mark.parametrize("delta,latency,outcome", [(0.15, 0.5, "GO"), (0.149, 0.5, "HOLD"), (0.15, 0.501, "HOLD"), (float("nan"), 0.1, "HOLD")])
def test_tree_gate(delta, latency, outcome):
    assert h.tree_gate(delta, latency) == outcome


def test_dry_run():
    result = h.dry_run()
    assert result["heldout_rounds"] > 0 and result["replay"]["passed"]
    assert result["added_colab_g4_hours"] == 0
    assert result["cpp_treehead_port_outcome"].startswith("HOLD")
