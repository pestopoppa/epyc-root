"""Guard: exported AMD AI Lab catalog must be a lossless projection of the scoreboard."""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts" / "dashboard"))

from export_amd_ai_lab import build_public_catalog  # noqa: E402

SCOREBOARD = json.loads((ROOT / "data" / "serving_scoreboard.json").read_text(encoding="utf-8"))
CATALOG = json.loads((ROOT / "dashboard/static/amd-ai-lab/data/catalog.json").read_text(encoding="utf-8"))


def _lever_keys(levers):
    return [(lv["step"], lv["commit"], lv["title"]) for lv in levers]


def assert_no_exporter_drift(scoreboard, exported):
    assert len(scoreboard["levers"]) == len(exported["levers"]), "lever count drift"
    assert _lever_keys(scoreboard["levers"]) == _lever_keys(exported["levers"]), "lever identity drift"
    sb_eras = [e["id"] for e in scoreboard["lever_history_eras"]]
    ex_eras = [e["id"] for e in exported["lever_history_eras"]]
    assert len(sb_eras) == len(ex_eras), "era count drift"
    assert sb_eras == ex_eras, "era id drift"


def test_counts_and_identity():
    assert len(SCOREBOARD["levers"]) == len(CATALOG["levers"]) == 36
    assert len(SCOREBOARD["lever_history_eras"]) == len(CATALOG["lever_history_eras"]) == 13
    assert_no_exporter_drift(SCOREBOARD, CATALOG)


def test_wave5_and_era_c27_present():
    for src in (SCOREBOARD, CATALOG):
        assert any(lv["step"] == "Wave 5 (Ink2+35g)" for lv in src["levers"])
        assert "era-c27" in [e["id"] for e in src["lever_history_eras"]]


def test_roundtrip_identical():
    assert build_public_catalog(SCOREBOARD, CATALOG) == CATALOG


def test_helper_fails_on_lever_drift():
    bad = copy.deepcopy(CATALOG)
    bad["levers"].pop()
    with pytest.raises(AssertionError):
        assert_no_exporter_drift(SCOREBOARD, bad)


def test_helper_fails_on_era_drift():
    bad = copy.deepcopy(CATALOG)
    bad["lever_history_eras"].pop()
    with pytest.raises(AssertionError):
        assert_no_exporter_drift(SCOREBOARD, bad)
