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
    assert len(SCOREBOARD["lever_history_eras"]) == len(CATALOG["lever_history_eras"]) == 15
    assert_no_exporter_drift(SCOREBOARD, CATALOG)


def test_wave5_and_era_c27_present():
    for src in (SCOREBOARD, CATALOG):
        assert any(lv["step"] == "Wave 5 (Ink2+35g)" for lv in src["levers"])
        assert "era-c27" in [e["id"] for e in src["lever_history_eras"]]


def test_era_v13_leads_lever_history():
    for src in (SCOREBOARD, CATALOG):
        eras = src["lever_history_eras"]
        assert eras[0]["id"] == "era-v13"
        assert {"b50185a54", "940a961bf"} <= {item["commit"] for item in eras[0]["items"]}
        assert "b50185a54" in eras[0]["title"] and "b11518" in eras[0]["title"]
        # Prior eras stay as immutable history.
        assert "era-v12" in [e["id"] for e in eras]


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


ROSTER_V13P1 = [
    "gpu-qwen4-35b-a3b", "gpu-qwen38-flash-next", "gpu-qwen38-27b", "gpu-qwen3-vl-30b",
    "gpu-whisper-turbo", "gpu-qwen3-tts", "cpu-qwen4-35b-a3b", "cpu-qwen38-flash-next",
    "cpu-deepseek-v41-flash", "cpu-qwen3-vl-30b", "cpu-lighton-ocr", "cpu-ernie-image",
    "hybrid-deepseek-v41-flash", "hybrid-qwen38-flash-next",
]


def test_curated_v13p1_scoreboard_and_matrices_preserved():
    sb = CATALOG["scoreboard"]
    assert [row["id"] for row in sb] == ROSTER_V13P1, "expected the exact 14-card v13.1 roster"
    ids = {row["id"] for row in sb}
    assert ids.isdisjoint({"gpu-inkling2-mini", "cpu-inkling2-mini", "gpu-qwen36-35b-a3b", "cpu-qwen36-35b-a3b"})
    for row in sb:
        hv = row.get("headline_value")
        assert isinstance(hv, str) and 1 <= len(hv) <= 20, f"missing/overflow headline_value on {row['id']}: {hv!r}"
        assert "candidate_display" not in row, f"stale pre-v11 candidate_display leaked onto {row['id']}"
    # Spot-check complete measured matrices did not get wiped by exporter.
    by_id = {row["id"]: row for row in sb}
    expected = {
        "gpu-qwen38-flash-next": 14, "gpu-qwen38-27b": 14, "cpu-qwen3-vl-30b": 12,
        "cpu-deepseek-v41-flash": 12, "cpu-qwen38-flash-next": 12,
        "hybrid-deepseek-v41-flash": 12, "hybrid-qwen38-flash-next": 12,
    }
    for card_id, count in expected.items():
        cells = [c for r in by_id[card_id]["ctx_np_matrix"]["rows"] for c in r["cells"]]
        filled = sum(c.get("num") is not None for c in cells)
        assert filled == count, f"{card_id} matrix regressed to {filled}/{count} cells"
        assert all(c["num"] is not None or c["value"] in ("64 GiB OOM", "Not measured") for c in cells)



def test_wave1_shapes_and_pending_cells():
    by_id = {row["id"]: row for row in CATALOG["scoreboard"]}
    vl = by_id["gpu-qwen3-vl-30b"]["ctx_np_matrix"]
    assert len(vl["columns"]) == 5
    assert sum(c["num"] is not None for r in vl["rows"] for c in r["cells"]) == 15
    assert "era-v13" in [e["id"] for e in CATALOG["lever_history_eras"]]


COLS_1M = ["Short", "d32k", "d64k", "d128k", "d256k", "d512k", "d1M"]
COLS_256K = ["Short", "d32k", "d64k", "d128k", "d256k"]


def _assert_matrix(matrix, measured, oom, columns=COLS_1M, rows=4, unmeasured=0):
    assert matrix["columns"] == columns
    assert len(matrix["rows"]) == rows
    cells = [c for r in matrix["rows"] for c in r["cells"]]
    assert len(cells) == rows * len(columns)
    assert sum(c["num"] is not None for c in cells) == measured
    assert sum(c["num"] is None and c["value"] == "64 GiB OOM" for c in cells) == oom
    assert sum(c["num"] is None and c["value"] == "Not measured" for c in cells) == unmeasured
    assert measured + oom + unmeasured == len(cells)
    assert all("Pending" not in c["value"] for c in cells)
    assert len(matrix["prefill_by_col"]) == len(columns)


def _assert_dual_quant(card_id, quant, ids, labels, default_shape, alt_shape):
    row = {r["id"]: r for r in CATALOG["scoreboard"]}[card_id]
    assert row["quant"] == quant
    first, second = row["quant_variants"]
    assert [first["id"], second["id"]] == ids
    assert [first["label"], second["label"]] == labels
    _assert_matrix(row["ctx_np_matrix"], **default_shape)
    _assert_matrix(first["ctx_np_matrix"], **default_shape)
    _assert_matrix(second["ctx_np_matrix"], **alt_shape)
    assert all(row[k] == first[k] for k in first if k not in ("id", "label"))
    for existing in (CATALOG, {}):
        out = build_public_catalog(SCOREBOARD, existing)
        assert {r["id"]: r for r in out["scoreboard"]}[card_id] == row
    return row, first, second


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


def test_qwen38_27b_dual_quant_q8_default_and_exl3():
    _, q8, exl3 = _assert_dual_quant(
        "gpu-qwen38-27b", "Q8_0", ["q8_0", "exl3_4p00bpw"], ["Q8_0", "EXL3-4.00bpw"],
        dict(measured=14, oom=1, columns=COLS_256K, rows=3),
        dict(measured=15, oom=0, columns=COLS_256K, rows=3))
    assert exl3["quant"] == "EXL3-4.00bpw"


def test_cpu_qwen4_dual_quant_cool_48t_with_declared_unmeasured_cells():
    row, q8, q4 = _assert_dual_quant(
        "cpu-qwen4-35b-a3b", "Q8_0", ["q8_0", "q4_k_m"], ["Q8_0", "Q4_K_M"],
        dict(measured=15, oom=0, columns=COLS_1M, rows=3, unmeasured=6),
        dict(measured=15, oom=0, columns=COLS_1M, rows=3, unmeasured=6))
    for target in (row, q8, q4):
        rows = [r["row"] for r in target["ctx_np_matrix"]["rows"]]
        assert rows == ["np=1 (1x48T · cool 2-node)", "np=2 (2x24T · cool 2-node)", "np=4 (4x12T · cool 2-node)"]


def test_gpu_qwen38_flash_next_single_mi210_card():
    row = {r["id"]: r for r in CATALOG["scoreboard"]}["gpu-qwen38-flash-next"]
    assert row["surface"] == "gpu" and row["quant"] == "EXL3-3.05bpw" and row["spec"] == "DFlash2"
    assert row["model"] == "Qwen3.8-Flash-Next 125B-A10B"
    _assert_matrix(row["ctx_np_matrix"], 14, 1, columns=COLS_256K, rows=3)
    assert all("single-MI210" in c["sub"] for r in row["ctx_np_matrix"]["rows"] for c in r["cells"]
               if c["num"] is not None)


def test_no_v12_or_v11_refs_on_active_surfaces():
    pattern = re.compile(r"v12|fdfabc802|b11498|v11|32a68f07a|b10944", re.IGNORECASE)
    surfaces = [(CATALOG, "scoreboard"), (SCOREBOARD, "rows")]
    for doc, cards_key in surfaces:
        for key in ("kernel_policy", "hardware_envelope", cards_key):
            if key == "kernel_policy" and doc is SCOREBOARD:
                continue  # kernel_policy lives only in the published catalog
            assert doc[key], f"missing active surface {key}"
            hits = pattern.findall(json.dumps(doc[key], ensure_ascii=False))
            assert not hits, f"stale refs in {key}: {hits}"


def test_release_identity_on_active_surfaces():
    assert "production-consolidated-v13.1 (b50185a54, b11518)" in CATALOG["kernel_policy"]
    for doc in (CATALOG, SCOREBOARD):
        prod = doc["tracks"]["production"]
        assert (prod["id"], prod["commit"], prod["binary_id"]) == ("v13.1", "b50185a54", "11518")
