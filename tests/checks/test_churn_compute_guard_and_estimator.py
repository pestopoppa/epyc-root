"""Unit tests for compute_row_guard.py and row_duration_estimator.py (RTG-100)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "handoffs"))

import compute_row_guard as crg  # noqa: E402
import row_duration_estimator as rde  # noqa: E402

POOL_PATH = ROOT / "docs" / "guides" / "agent-workflows" / "gap-filler-pool.yaml"
C26_RECEIPTS_DIR = ROOT / "repos" / "epyc-inference-research" / "data" / "c26-campaign-20261130"


@pytest.mark.parametrize(
    "row_id,region,command,expected_tool",
    [
        ("gx-96t", "whole-host", "gitnexus analyze --workers 1", "gitnexus"),
        ("gx-cores", "0-95", "taskset -c 0-95 gitnexus analyze", "gitnexus"),
        ("py-q1", "q1", "pytest -q tests/checks/", "pytest"),
        ("py-mod", "q2+q3", "python3 -m pytest -q tests/unit/", "pytest"),
        ("ruff-gpu", "gpu", "/workspace/repos/epyc-orchestrator/.venv/bin/ruff check .", "ruff"),
        ("mypy-q0", "q0", "mypy src/", "mypy"),
        ("idx-host", "host", "python3 scripts/handoffs/index_state.py --check", "index_state"),
        ("intake-q2", "q2", "bash scripts/validate/validate_intake.sh", "validate_intake"),
        ("rg-q3", "q3", "rg -n NON_INFERENCE scripts/", "ripgrep_grep"),
        ("grep-half", "half", "grep -rn llama-bench docs/", "ripgrep_grep"),
        ("static-q1", "q1", "clang-tidy src/main.cpp", "static_analysis"),
        ("docgen-q0", "q0", "python3 scripts/handoffs/build_handoff_timeline.py", "doc_index_gen"),
        ("git-audit", "q1", "git status --short", "git_disk_audit"),
        ("disk-audit", "whole-host", "du -sh /mnt/raid0/llm/models", "git_disk_audit"),
    ],
)
def test_non_inference_payloads_rejected_fail_closed(
    row_id: str, region: str, command: str, expected_tool: str
) -> None:
    dec = crg.classify_row({"id": row_id, "region": region, "command": command})
    assert not dec.admitted
    assert dec.row_class == "non-inference"
    assert dec.code == crg.NON_INFERENCE_CODE
    assert dec.compute_region is True
    assert expected_tool in dec.matched_tools
    as_dict = dec.to_dict()
    assert as_dict["class"] == "non-inference"


def test_real_gap_filler_pool_8_of_8_admitted() -> None:
    res = crg.check_pool(POOL_PATH)
    assert res["total"] == 8
    assert res["admitted"] == 8
    assert res["rejected"] == 0
    assert res["all_admitted"] is True
    for item in res["results"]:
        assert item["admitted"] is True
        assert item["class"] == "inference"
        assert item["code"] == crg.ADMITTED_CODE


@pytest.mark.parametrize(
    "command,region,expected_workload",
    [
        ("llama-server -m model.gguf -ngl 99 --port 8080", "gpu", "abba_served"),
        ("llama-bench -m model.gguf -t 24 -p 512 -n 128", "q1", "llamabench"),
        ("llama-perplexity -m model.gguf -f wiki.test.raw --chunks 16", "q2+q3", "ppl"),
        ("test-backend-ops -o MUL_MAT -b ROCm0", "gpu-q1", "tbo"),
        ("rocprofv3 --hip-trace -- llama-bench -m model.gguf", "mi210_0", "llamabench"),
        ("whisper-server -m ggml-large.bin --port 8081", "gpu-q3", "abba_served"),
        ("tts-server -m qwentts.gguf --port 8082", "q0", "abba_served"),
        ("taskset -c 16-23 cmake --build build-hip -j 8", "16-23", "build_hip"),
        ("# gitnexus analyze in comment only\nllama-bench -m model.gguf", "q1", "llamabench"),
        ("llama-bench -m model.gguf | grep pp512", "q1", "llamabench"),
    ],
)
def test_genuine_inference_and_pinned_builds_admitted(
    command: str, region: str, expected_workload: str
) -> None:
    dec = crg.classify_row({"id": "valid-row", "region": region, "command": command})
    assert dec.admitted is True
    assert dec.row_class == "inference"
    assert dec.code == crg.ADMITTED_CODE
    assert dec.workload_class == expected_workload


def test_unpinned_build_and_unknown_commands_fail_closed() -> None:
    unpinned_build = crg.classify_row(
        {"id": "build-unpinned", "region": "whole-host", "command": "cmake --build build -j 96"}
    )
    assert not unpinned_build.admitted
    assert unpinned_build.code == crg.UNPINNED_BUILD_CODE

    unknown_cmd = crg.classify_row(
        {"id": "mystery", "region": "q1", "command": "mystery_custom_binary --flag 1"}
    )
    assert not unknown_cmd.admitted
    assert unknown_cmd.row_class == "unknown"
    assert unknown_cmd.code == crg.UNKNOWN_PAYLOAD_CODE

    empty_cmd = crg.classify_row({"id": "empty", "region": "q1", "command": "   # only comment\n"})
    assert not empty_cmd.admitted
    assert empty_cmd.code == crg.UNKNOWN_PAYLOAD_CODE


def test_launcher_script_inspection_and_cli_exit_codes(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    bad_sh = tmp_path / "launch_bad.sh"
    bad_sh.write_text("#!/bin/bash\ngitnexus analyze --workers 1\n", encoding="utf-8")
    row_json = tmp_path / "bad_row.json"
    row_json.write_text(
        json.dumps({"id": "gx-row", "regions": "0-95", "launcher": str(bad_sh)}),
        encoding="utf-8",
    )
    rc_bad = crg.main(["--check-row", str(row_json), "--json"])
    assert rc_bad == 2
    out_bad = json.loads(capsys.readouterr().out)
    assert out_bad["admitted"] is False
    assert out_bad["class"] == "non-inference"
    assert out_bad["code"] == crg.NON_INFERENCE_CODE

    rc_pool = crg.main(["--check-pool", str(POOL_PATH), "--json"])
    assert rc_pool == 0
    out_pool = json.loads(capsys.readouterr().out)
    assert out_pool["admitted"] == 8
    assert out_pool["rejected"] == 0


@pytest.mark.parametrize(
    "model,region",
    [
        ("Qwen3.8-27B", "gpu"),
        ("Q38FN", "q2+q3"),
        ("Qwen3.6-35B-A3B", "q1"),
    ],
)
def test_estimator_calibration_monotonicity_and_p90_safety(model: str, region: str) -> None:
    ppl_16c = rde.estimate_row_duration_s("16c PPL", model=model, region=region)
    abba_3 = rde.estimate_row_duration_s("3-ABBA", model=model, region=region)
    abba_4 = rde.estimate_row_duration_s("4-ABBA", model=model, region=region)

    for est in (ppl_16c, abba_3, abba_4):
        assert est["p90_s"] >= est["p50_s"] > 0
        assert est["est_s"] >= est["p90_s"]
        assert est["book_s"] >= est["p90_s"]
        assert "basis" in est and est["basis"]

    assert ppl_16c["p50_s"] < abba_3["p50_s"] < abba_4["p50_s"]
    assert ppl_16c["p90_s"] < abba_3["p90_s"] < abba_4["p90_s"]
    assert ppl_16c["est_s"] < abba_3["est_s"] < abba_4["est_s"]
    assert ppl_16c["book_s"] < abba_3["book_s"] < abba_4["book_s"]


def test_estimator_workloads_and_overestimation_guard() -> None:
    for w in ("tbo", "ppl", "llamabench", "abba_served", "build_hip"):
        est = rde.estimate_row_duration_s(w, model="Qwen3.8-27B", region="gpu", legacy_estimate_s=3600)
        assert est["p90_s"] >= est["p50_s"] > 0
        assert est["est_s"] < 3600
        assert est["overestimation_guard_applied"] is True
        assert est["reduction_factor"] > 1.5

    noninf = rde.estimate_row_duration_s("non_inference", model="Qwen3.8-27B", region="whole-host")
    assert noninf["p50_s"] == 0
    assert noninf["p90_s"] == 0
    assert noninf["est_s"] == 0
    assert noninf["book_s"] == 0
    assert noninf["overestimation_guard_applied"] is True

    with pytest.raises(ValueError, match="unsupported workload class"):
        rde.estimate_row_duration_s("unknown_workload")


def test_real_campaign_receipt_calibration_beats_flat_3600s() -> None:
    report = rde.calibrate_from_dir(C26_RECEIPTS_DIR)
    assert report["usable_records"] >= 15
    flat = report["flat_3600s_over_actual"]
    cal = report["calibrated_est_over_actual"]
    assert flat["median"] > 5.0
    assert cal["median"] < flat["median"]
    assert cal["p90"] < flat["p90"]
    assert report["mae_s"]["calibrated"] < report["mae_s"]["flat_3600s"]
    assert report["mae_s"]["improvement_vs_flat3600_factor"] >= 2.0


def test_estimator_cli_json_outputs(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    receipt = tmp_path / "sample_ppl.json"
    receipt.write_text(
        json.dumps({"workload_class": "ppl", "model": "Qwen3.8-27B", "region": "gpu", "wall_s": 44.0, "estimate_s": 3600}),
        encoding="utf-8",
    )
    rc_cal = rde.main(["--calibrate-from", str(tmp_path), "--json"])
    assert rc_cal == 0
    cal_out = json.loads(capsys.readouterr().out)
    assert cal_out["usable_records"] == 1
    assert cal_out["mae_s"]["calibrated"] < cal_out["mae_s"]["flat_3600s"]

    rc_est = rde.main(["--estimate", "--workload", "3-ABBA", "--model", "Qwen3.8-27B", "--region", "gpu", "--json"])
    assert rc_est == 0
    est_out = json.loads(capsys.readouterr().out)
    assert est_out["workload_class"] == "abba_served"
    assert est_out["p90_s"] >= est_out["p50_s"]
