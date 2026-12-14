import copy
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import fpa_gfx90a as f


def test_spec_fail_closed():
    for bad in (None, {}, {**f.SPEC, "cu": 0}, {**f.SPEC, "hbm_bps": float("nan")}, {**f.SPEC, "wave": 32}):
        with pytest.raises(f.FPAError):
            f.validate_spec(bad)
    s = copy.deepcopy(f.SPEC)
    del s["lds_bytes"]
    with pytest.raises(f.FPAError):
        f.occupancy(f.Launch("k", 256, 1024), s)


def test_invalid_launch():
    for bad in (f.Launch("k", 0, 64), f.Launch("k", 2048, 64), f.Launch("k", 64, 0),
                f.Launch("k", 64, 64, lds=70000), f.Launch("k", 64, 64, vgprs=0)):
        with pytest.raises(f.FPAError):
            f.occupancy(bad)


def test_occupancy_lds_and_rounds():
    o = f.occupancy(f.Launch("k", 256, 256 * 208, lds=32768))
    assert o["wg_per_cu"] == 2 and o["rounds"] == 1
    assert f.occupancy(f.Launch("k", 256, 256 * 209, lds=32768))["rounds"] == 2
    assert f.occupancy(f.Launch("k", 64, 64, vgprs=256))["waves_per_simd"] == 2


def test_fit_nonneg_deterministic():
    rows = [(f.Launch(f"k{i}", 64, 64 * 1000 * (i + 1)), 5.0 + i) for i in range(8)]
    c = f.fit(rows[:6])
    assert (c >= 0).all() and (c == f.fit(rows[:6])).all()


def test_split_deterministic_disjoint():
    rows = [(f.Launch(f"k{i}", 64, 64), 1.0) for i in range(40)]
    a, b = f.split_by_kernel(rows)
    assert {x.name for x, _ in a}.isdisjoint({x.name for x, _ in b}) and len(a) + len(b) == 40
    assert f.split_by_kernel(rows)[0] == a
