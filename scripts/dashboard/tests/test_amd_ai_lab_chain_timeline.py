"""AMD-AI-LAB-CHAIN-TIMELINE-1: measured chain_timeline schema, trace match, export round-trip."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts" / "dashboard"))
import build_chain_timeline as bct  # noqa: E402
import export_amd_ai_lab as exp  # noqa: E402

SB = json.loads((ROOT / "data/serving_scoreboard.json").read_text())
CAT = json.loads((ROOT / "dashboard/static/amd-ai-lab/data/catalog.json").read_text())
APP_JS = (ROOT / "dashboard/static/amd-ai-lab/app.js").read_text()
STEP = "Wave 5 (Ink2+35g)"


def _lever(doc):
    return next(item for item in doc["levers"] if item["step"] == STEP)


def _walk(o):
    if isinstance(o, dict):
        for k, v in o.items():
            yield k
            yield from _walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from _walk(v)
    elif isinstance(o, str):
        yield o


def test_schema_and_saved_us_matches_trace_pair():
    ct = _lever(SB)["chain_timeline"]
    assert ct["schema"] == "amd-ai-lab.chain_timeline.v1"
    assert ct["unit"] == "us"
    assert ct["n_windows"] == 1
    assert ct["saved_us"] == pytest.approx(ct["before"]["span_us"] - ct["after"]["span_us"], abs=0.01)
    for lane in ("before", "after"):
        assert sum(k["dur_us"] for k in ct[lane]["kernels"]) == pytest.approx(ct[lane]["span_us"], abs=0.1)
        assert sum(k["launches"] for k in ct[lane]["kernels"]) == ct[lane]["launches"]
    assert ct["before"]["span_us"] / 1000 == pytest.approx(3581.827, abs=0.01)
    assert ct["after"]["span_us"] / 1000 == pytest.approx(3346.206, abs=0.01)


def test_saved_us_recomputed_from_preserved_xz_pair():
    ct = _lever(SB)["chain_timeline"]
    if not (bct.RETAINED / bct.WAVE5["before"]).exists():
        pytest.skip("retained traces not mounted")
    fresh = bct.build()
    assert fresh["saved_us"] == pytest.approx(ct["saved_us"], abs=0.01)
    assert fresh["internal"]["before_sha256"] == ct["internal"]["before_sha256"]
    assert fresh["internal"]["after_sha256"] == ct["internal"]["after_sha256"]


def test_internal_present_in_scoreboard_and_stripped_in_catalog():
    assert set(_lever(SB)["chain_timeline"]["internal"]) == {
        "before_trace", "after_trace", "before_sha256", "after_sha256"}
    assert "internal" not in list(_walk(CAT))
    assert "before_sha256" not in list(_walk(CAT))
    assert "internal" not in _lever(CAT)["chain_timeline"]


def test_round_trip_preserves_timeline_and_counts():
    pub = exp.strip_internal(SB)
    assert len(pub["levers"]) == 39 and len(pub["lever_history_eras"]) == 14
    want = {k: v for k, v in _lever(SB)["chain_timeline"].items() if k != "internal"}
    assert _lever(pub)["chain_timeline"] == want
    assert _lever(CAT)["chain_timeline"] == want
    assert len(CAT["levers"]) == 39 and len(CAT["lever_history_eras"]) == 14


def test_no_gap_or_prologue_anywhere():
    ct = _lever(CAT)["chain_timeline"]
    for lane in ("before", "after"):
        for k in ct[lane]["kernels"]:
            assert not re.search(r"gap|prologue", k["name"], re.I)
            assert not any(re.search(r"gap|prologue", key, re.I) for key in k)
    assert not any(re.search(r"gap|prologue", key, re.I) for key in ct)
    m = re.search(r"function chainTimelineSvg.*?\n}\n", APP_JS, re.S)
    assert m and not re.search(r"gap|prologue", m.group(0), re.I)
