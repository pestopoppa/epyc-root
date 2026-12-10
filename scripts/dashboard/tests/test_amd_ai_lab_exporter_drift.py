"""Guard: exported AMD AI Lab catalog must be a lossless projection of the scoreboard."""
from __future__ import annotations

import copy
import json
import re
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
    assert len(SCOREBOARD["levers"]) == len(CATALOG["levers"]) == 39
    assert len(SCOREBOARD["lever_history_eras"]) == len(CATALOG["lever_history_eras"]) == 14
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


def test_curated_v12_scoreboard_and_matrices_preserved():
    sb = CATALOG["scoreboard"]
    assert len(sb) == 13, f"expected 13 curated Wave 4 cards, got {len(sb)}"
    ids = {row["id"] for row in sb}
    assert "gpu-qwen4-35b-a3b" in ids
    assert ids.isdisjoint({"gpu-inkling2-mini", "cpu-inkling2-mini", "gpu-qwen36-35b-a3b", "cpu-qwen36-35b-a3b"})
    for row in sb:
        hv = row.get("headline_value")
        assert isinstance(hv, str) and 1 <= len(hv) <= 20, f"missing/overflow headline_value on {row['id']}: {hv!r}"
        assert "candidate_display" not in row, f"stale pre-v11 candidate_display leaked onto {row['id']}"
    # Spot-check complete 12/12 matrices did not get wiped by exporter
    by_id = {row["id"]: row for row in sb}
    for card_id in ("gpu-qwen38-27b", "cpu-qwen3-vl-30b", "cpu-deepseek-v41-flash", "cpu-qwen38-flash-next"):
        rows = by_id[card_id]["ctx_np_matrix"]["rows"]
        filled = sum(
            1 for r in rows for c in r.get("cells", [])
            if isinstance(c, dict) and c.get("value") not in (None, "", "—")
        )
        assert filled == 12, f"{card_id} matrix regressed to {filled}/12 cells"



def test_wave1_shapes_and_pending_cells():
    by_id = {row["id"]: row for row in CATALOG["scoreboard"]}
    vl = by_id["gpu-qwen3-vl-30b"]["ctx_np_matrix"]
    assert len(vl["columns"]) == 5
    assert sum(c["num"] is not None for r in vl["rows"] for c in r["cells"]) == 15
    assert "era-v12" in [e["id"] for e in CATALOG["lever_history_eras"]]


def _assert_matrix(matrix, measured, oom):
    assert matrix["columns"] == ["Short", "d32k", "d64k", "d128k", "d256k", "d512k", "d1M"]
    assert len(matrix["rows"]) == 4
    cells = [c for r in matrix["rows"] for c in r["cells"]]
    assert len(cells) == 28
    assert sum(c["num"] is not None for c in cells) == measured
    assert sum(c["num"] is None and c["value"] == "64 GiB OOM" for c in cells) == oom
    assert all("Pending" not in c["value"] for c in cells)
    assert len(matrix["prefill_by_col"]) == 7


def test_qwen4_quant_variants_default_q8_and_lossless_export():
    row = {r["id"]: r for r in CATALOG["scoreboard"]}["gpu-qwen4-35b-a3b"]
    assert row["quant"] == "Q8_0"
    _assert_matrix(row["ctx_np_matrix"], 22, 6)
    q8, q4 = row["quant_variants"]
    assert [q8["id"], q4["id"]] == ["q8_0", "q4_k_m"]
    _assert_matrix(q8["ctx_np_matrix"], 22, 6)
    _assert_matrix(q4["ctx_np_matrix"], 25, 3)
    assert all(row[k] == q8[k] for k in q8 if k not in ("id", "label"))
    # Both the curated and the from-scratch export paths must keep the variants intact.
    for existing in (CATALOG, {}):
        out = build_public_catalog(SCOREBOARD, existing)
        exported = {r["id"]: r for r in out["scoreboard"]}["gpu-qwen4-35b-a3b"]
        assert exported == row


def test_no_v11_refs_on_active_surfaces():
    pattern = re.compile(r"v11|32a68f07a|b10944", re.IGNORECASE)
    surfaces = [(CATALOG, "scoreboard"), (SCOREBOARD, "rows")]
    for doc, cards_key in surfaces:
        for key in ("kernel_policy", "hardware_envelope", cards_key):
            if key == "kernel_policy" and doc is SCOREBOARD:
                continue  # kernel_policy lives only in the published catalog
            assert doc[key], f"missing active surface {key}"
            hits = pattern.findall(json.dumps(doc[key], ensure_ascii=False))
            assert not hits, f"stale refs in {key}: {hits}"
