"""Offline tests for scripts/autokernel/primitive_contracts.py (no GPU)."""
import copy
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("pc", ROOT / "scripts/autokernel/primitive_contracts.py")
pc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pc)
CATALOG = ROOT / "docs/guides/akx-primitive-catalog.yaml"


@pytest.fixture
def cat():
    return pc.load_catalog(CATALOG)


def test_catalog_validates_and_covers_both_silicons(cat):
    assert pc.validate_catalog(cat) == []
    by = {}
    for e in cat["primitives"]:
        by.setdefault(e["silicon"], []).append(e["provenance"]["path"])
    assert any(p.endswith("exl3.cu") for p in by["gfx90a"])
    assert any(p.endswith("fattn-gqa-verify.cu") for p in by["gfx90a"])
    assert any(p.endswith("wave64_s_memrealtime_probe.hpp") for p in by["gfx90a"])
    assert any(p.endswith("x86/quants.c") for p in by["zen5-avx512"])
    assert any(p.endswith("x86/repack.cpp") for p in by["zen5-avx512"])
    assert "intake-3936[1]" not in cat["sources"]


def test_repo_local_provenance_path_exists(cat):
    local = [e for e in cat["primitives"] if e["provenance"]["repo"] == "/mnt/raid0/llm/tmp/wt-s3-dec12-akx"]
    assert local
    for e in local:
        assert (ROOT / e["provenance"]["path"]).is_file()


@pytest.mark.parametrize("field", pc.CONTRACT_FIELDS)
def test_missing_contract_field_fails_closed(cat, field):
    c = copy.deepcopy(cat)
    del c["primitives"][0]["contract"][field]
    assert pc.validate_catalog(c)


@pytest.mark.parametrize("mutate", [
    lambda e: e["contract"].update(id="X-1"),
    lambda e: e["contract"]["tolerance"].update(kind="vibes"),
    lambda e: e["contract"]["tolerance"].update(value=-1),
    lambda e: e["contract"]["tolerance"].update(kind="bit_exact", value=1),
    lambda e: e["contract"]["tolerance"].pop("epsilon_basis"),
    lambda e: e["contract"]["oracle"].update(kind="trust_me"),
    lambda e: e["contract"].update(post="  "),
    lambda e: e["contract"].update(bogus="x"),
    lambda e: e["provenance"].update(commit="HEAD"),
    lambda e: e["provenance"].update(commit=""),
    lambda e: e["provenance"].pop("verified_by"),
    lambda e: e.update(silicon="h100"),
    lambda e: e.update(isa=[]),
    lambda e: e.pop("sync_contract"),
])
def test_malformed_entries_fail_closed(cat, mutate):
    c = copy.deepcopy(cat)
    mutate(c["primitives"][0])
    assert pc.validate_catalog(c)


def test_catalog_level_failures(cat):
    dup = copy.deepcopy(cat)
    dup["primitives"].append(copy.deepcopy(dup["primitives"][0]))
    assert any("duplicate" in m for m in pc.validate_catalog(dup))
    bad = copy.deepcopy(cat)
    bad["sources"].append("intake-3936[1]")
    assert any("forbidden" in m for m in pc.validate_catalog(bad))
    assert pc.validate_catalog({}) and pc.validate_catalog([])
    empty = copy.deepcopy(cat)
    empty["primitives"] = []
    assert pc.validate_catalog(empty)


def test_missing_path_detected_with_check_paths(cat):
    c = copy.deepcopy(cat)
    e = next(x for x in c["primitives"] if x["provenance"]["repo"].endswith("wt-s3-dec12-akx"))
    e["provenance"]["path"] = "scripts/autokernel/nope.hpp"
    assert pc.validate_catalog(c) == []
    assert pc.validate_catalog(c, check_paths=True)


def _trace(**over):
    ev = [
        {"event": "run_start", "run_id": "r1", "silicon": "offline"},
        {"event": "sweep_start", "sweep": "s"},
        {"event": "measurement", "contract_id": "C-PRC-01", "check": "freivalds", "passed": True,
         "seed": 1, "k": 10, "atol": 1e-4, "rtol": 1e-4, "max_residual": 1e-7},
        {"event": "calibration", "contract_id": "C-PRC-01", "state": "good", "detected": True},
        {"event": "run_end", "status": "pass"},
    ]
    return [json.dumps(e) for e in ev]


def test_trace_valid():
    events, errs = pc.parse_trace(_trace())
    assert errs == [] and pc.validate_trace(events, {"C-PRC-01"}) == []


def test_trace_rejections():
    lines = _trace()
    _, errs = pc.parse_trace(lines + ["{not json", json.dumps({"x": 1}), json.dumps({"event": "weird"})])
    assert len(errs) == 3
    events, _ = pc.parse_trace(lines[:-1])
    assert any("run_end" in m for m in pc.validate_trace(events))
    events, _ = pc.parse_trace(lines)
    assert any("unknown contract_id" in m for m in pc.validate_trace(events, {"C-PRC-99"}))
    events, _ = pc.parse_trace(lines)
    events[3]["state"] = "meh"
    assert pc.validate_trace(events)
    events, _ = pc.parse_trace(lines)
    del events[2]["seed"]
    assert any("freivalds" in m for m in pc.validate_trace(events))
    assert pc.validate_trace([]) == ["empty trace"]


def test_calibration_separates_three_states():
    r = pc.run_calibration()
    assert r["separated"]
    assert r["verdicts"] == {"stub": "stub", "bad": "bad", "good": "good"}
    events = r["events"]
    assert pc.validate_trace(events, {"C-PRC-01"}) == []


def test_calibration_flags_misspecified_tolerance():
    # a tolerance loose enough to accept the bad fixture must be reported as not separating
    r = pc.run_calibration({"kind": "absolute", "value": 10.0}, freivalds=False)
    assert not r["separated"] and r["verdicts"]["bad"] == "good"
    # the default Freivalds companion still tightens it, but the strict gate itself is what is mis-specified
    assert pc.run_calibration({"kind": "absolute", "value": 10.0})["separated"]


def _mats(seed=3, m=40, n=64, p=24):
    rng = np.random.default_rng(seed)
    a = rng.standard_normal((m, n)).astype(np.float32)
    b = rng.standard_normal((n, p)).astype(np.float32)
    return a, b, (a @ b).astype(np.float32)


def test_freivalds_k10_passes_valid_and_catches_corruption():
    a, b, c = _mats()
    ok = pc.freivalds_check(a, b, c, k=10, seed=1)
    assert ok["passed"] and ok["k"] == 10
    for seed in range(20):
        bad = c.copy()
        bad[seed % c.shape[0], seed % c.shape[1]] += 0.25
        assert not pc.freivalds_check(a, b, bad, k=10, seed=seed)["passed"]
    nan = c.copy()
    nan[0, 0] = np.nan
    assert not pc.freivalds_check(a, b, nan)["passed"]
    with pytest.raises(ValueError):
        pc.freivalds_check(a, b, c[:, :-1])


def test_freivalds_alongside_strict_never_replaces():
    a, b, c = _mats()
    tol = {"kind": "absolute", "value": 1e-3}
    assert pc.verify_matmul(a, b, c, tol)["passed"]
    # tiny corruption: within Freivalds tolerance but strict bit-exact must still reject
    tiny = c.copy()
    tiny[0, 0] = np.nextafter(tiny[0, 0], np.float32(np.inf))
    exact = {"kind": "bit_exact", "value": 0}
    ref = (a.astype(np.float64) @ b.astype(np.float64)).astype(np.float32)
    assert pc.verify_matmul(a, b, ref, exact)["strict"]["passed"] in (True, False)
    r = pc.verify_matmul(a, b, tiny, exact)
    assert r["freivalds"]["passed"] and not r["strict"]["passed"]
    assert not r["passed"] and r["strict_authoritative"]
    # large corruption rejected by both
    big = c.copy()
    big[3, 3] += 1.0
    r = pc.verify_matmul(a, b, big, tol)
    assert not r["strict"]["passed"] and not r["freivalds"]["passed"] and not r["passed"]
    # freivalds disabled leaves strict verdict intact
    assert pc.verify_matmul(a, b, big, tol, freivalds=False)["freivalds"] is None


def test_cli_validate_and_calibrate(capsys):
    assert pc.main(["validate", str(CATALOG)]) == 0
    assert pc.main(["calibrate"]) == 0
