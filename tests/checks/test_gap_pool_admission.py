"""Unit tests for scripts/handoffs/gap_pool_admission.py and gap-filler-pool.yaml (GAP-POOL-1)."""
from __future__ import annotations

import copy
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "handoffs"))

import gap_pool_admission as gpa  # noqa: E402


def _sample_row(**overrides: object) -> gpa.GapFillerRow:
    base = {
        "id": "gap-test-cpu-q1",
        "priority": 1,
        "status": "armed",
        "handoff_box": "handoffs/active/cpu-decode-roofline-program.md#POST1129-CPU-REBASELINE",
        "handoff_file": "cpu-decode-roofline-program.md",
        "box_id": "POST1129-CPU-REBASELINE",
        "substrate": "cpu",
        "shape": "quarter",
        "region": "q1",
        "est_duration_s": 300,
        "max_duration_s": 600,
        "ram_gib": 42.0,
        "model": "Qwen3.6-35B-A3B-MTP-Q8_0",
        "model_path": "/mnt/raid0/llm/models/Qwen3.6-35B-A3B-MTP-Q8_0.gguf",
        "build": "C27-r3 (dc7f6eb49, build 10829)",
        "build_dir": "/mnt/raid0/llm/kernels/builds/cpu-20261201-dc7f6eb49-c27r3",
        "metric": "pp512_tg128_tok_s (higher=better)",
        "stop_rule": "stop-on-answer at 3 reps CV < 2%",
        "command": "echo dry-run",
    }
    base.update(overrides)
    return gpa.GapFillerRow.from_mapping(base)


def test_real_pool_manifest_valid_on_disk() -> None:
    pool = gpa.load_pool(gpa.DEFAULT_POOL_PATH)
    holds = gpa.load_holds(gpa.DEFAULT_HOLDS_PATH)
    assert holds is not None
    assert 6 <= len(pool) <= 10

    substrates = {r.substrate for r in pool}
    assert substrates == {"cpu", "gpu"}

    cpu_regions = {r.region for r in pool if r.substrate == "cpu"}
    assert "q1" in cpu_regions
    assert "q2+q3" in cpu_regions

    gpu_shapes = {r.shape for r in pool if r.substrate == "gpu"}
    assert "gpu" in gpu_shapes or "gpu-q1" in gpu_shapes

    errors = gpa.validate_pool(pool, holds=holds, check_paths=True, check_handoffs=True)
    assert errors == []

    for r in pool:
        assert Path(r.model_path).is_file()
        assert Path(r.build_dir).is_dir()
        if r.drafter_path:
            assert Path(r.drafter_path).is_file()
        if r.dataset_path:
            assert Path(r.dataset_path).is_file()
        assert not gpa.is_frozen_v10_row(r)
        assert gpa.is_approved_experimental_champion(r)
        assert r.max_duration_s <= 900
        for val in (r.command, r.model_path, r.build_dir, r.stop_rule):
            assert not gpa.STANDALONE_TMP_RX.search(val)


@pytest.mark.parametrize(
    "margin_s,expected_admit",
    [
        (299, False),
        (300, True),
        (301, True),
    ],
)
def test_quiet_not_before_300s_boundary(margin_s: int, expected_admit: bool) -> None:
    now = datetime(2026, 12, 1, 12, 0, 0, tzinfo=timezone.utc)
    row = _sample_row(max_duration_s=600)
    # Row ends at 12:10:00Z; quiet_not_before = 12:10:00Z + margin_s.
    quiet_dt = datetime.fromtimestamp(now.timestamp() + 600 + margin_s, tz=timezone.utc)
    holds = [{"id": "HOLD_QUIET_WINDOW", "quiet_not_before": quiet_dt.strftime("%Y-%m-%dT%H:%M:%SZ")}]

    decision = gpa.admit_gap_filler(row, now_utc=now, active_holds=holds, busy_regions=[])
    assert decision.admitted is expected_admit
    if expected_admit:
        assert decision.reason == "admitted_within_hold_margin"
        assert decision.min_margin_s == pytest.approx(float(margin_s))
    else:
        assert decision.reason.startswith("insufficient_quiet_margin:HOLD_QUIET_WINDOW")


@pytest.mark.parametrize(
    "bad_hold",
    [
        {"id": "HOLD_MISSING_QNB"},
        {"id": "HOLD_NONE_QNB", "quiet_not_before": None},
        {"id": "HOLD_EMPTY_QNB", "quiet_not_before": "   "},
        {"id": "HOLD_BAD_FORMAT", "quiet_not_before": "not-a-timestamp"},
        {"id": "HOLD_NAIVE", "quiet_not_before": "2026-12-01T12:30:00"},
        {"id": "HOLD_DATE_ONLY", "quiet_not_before": "2026-12-01"},
    ],
)
def test_fail_closed_on_malformed_or_missing_quiet_not_before(bad_hold: dict[str, object]) -> None:
    now = datetime(2026, 12, 1, 12, 0, 0, tzinfo=timezone.utc)
    row = _sample_row(max_duration_s=300)
    decision = gpa.admit_gap_filler(row, now_utc=now, active_holds=[bad_hold], busy_regions=[])
    assert not decision.admitted
    assert "quiet_not_before" in decision.reason


def test_fail_closed_on_none_holds_and_non_positive_duration() -> None:
    now = datetime(2026, 12, 1, 12, 0, 0, tzinfo=timezone.utc)
    row = _sample_row()
    assert not gpa.admit_gap_filler(row, now, active_holds=None, busy_regions=[]).admitted

    zero_dur = _sample_row(max_duration_s=0)
    dec_zero = gpa.admit_gap_filler(zero_dur, now, active_holds=[], busy_regions=[])
    assert not dec_zero.admitted
    assert dec_zero.reason == "non_positive_max_duration"

    neg_dur = _sample_row(max_duration_s=-10)
    dec_neg = gpa.admit_gap_filler(neg_dur, now, active_holds=[], busy_regions=[])
    assert not dec_neg.admitted
    assert dec_neg.reason == "non_positive_max_duration"


def test_fail_closed_on_overlapping_busy_region() -> None:
    now = datetime(2026, 12, 1, 12, 0, 0, tzinfo=timezone.utc)
    cpu_q1 = _sample_row(region="q1")
    cpu_half = _sample_row(id="gap-half", region="q2+q3")
    gpu_row = _sample_row(
        id="gap-gpu",
        substrate="gpu",
        shape="gpu-q1",
        region="mi210_0,40-47,136-143",
        build_dir="/mnt/raid0/llm/kernels/builds/gpu-20261201-dc7f6eb49-c27r3",
    )

    assert not gpa.admit_gap_filler(cpu_q1, now, [], busy_regions=["q1"]).admitted
    assert not gpa.admit_gap_filler(cpu_q1, now, [], busy_regions=["24-47"]).admitted
    assert not gpa.admit_gap_filler(cpu_q1, now, [], busy_regions=["gpu-q1"]).admitted
    assert gpa.admit_gap_filler(cpu_q1, now, [], busy_regions=["q2+q3"]).admitted

    assert not gpa.admit_gap_filler(cpu_half, now, [], busy_regions=["48-95"]).admitted
    assert gpa.admit_gap_filler(cpu_half, now, [], busy_regions=["gpu-q1"]).admitted

    assert not gpa.admit_gap_filler(gpu_row, now, [], busy_regions=["mi210_0"]).admitted
    assert not gpa.admit_gap_filler(gpu_row, now, [], busy_regions=["gpu"]).admitted
    assert gpa.admit_gap_filler(gpu_row, now, [], busy_regions=["q2+q3"]).admitted


def test_fail_closed_on_explicitly_held_row_in_holds_yaml() -> None:
    now = datetime(2026, 12, 1, 12, 0, 0, tzinfo=timezone.utc)
    holds = copy.deepcopy(gpa.load_holds(gpa.DEFAULT_HOLDS_PATH) or [])

    row_by_id = _sample_row(id="v11-should-be-held")
    dec_prefix = gpa.admit_gap_filler(row_by_id, now, holds, busy_regions=[])
    assert not dec_prefix.admitted
    assert dec_prefix.reason == "held_by_policy:rowprefix-v11-"

    row_by_box = _sample_row(id="gap-router-splitk", box_id="F32-ROUTER-SPLITK-CENSUS")
    dec_box = gpa.admit_gap_filler(row_by_box, now, holds, busy_regions=[])
    assert not dec_box.admitted
    assert dec_box.reason == "held_by_policy:a3b-standalone-two-pass-gate"

    row_direct_id = _sample_row(id="gap-explicit-hold")
    holds.append({"id": "manual-row-hold", "scope": "all-rows", "rows": ["gap-explicit-hold"]})
    dec_row = gpa.admit_gap_filler(row_direct_id, now, holds, busy_regions=[])
    assert not dec_row.admitted
    assert dec_row.reason == "held_by_policy:manual-row-hold"


@pytest.mark.parametrize(
    "v10_overrides",
    [
        {"build": "production-consolidated-v10 (ffc1bac82, 10303)"},
        {"build_dir": "/mnt/raid0/llm/kernels/production/cpu"},
        {"command": "/mnt/raid0/llm/llama.cpp/build/bin/llama-bench -m model.gguf"},
        {"id": "gap-v10-legacy"},
    ],
)
def test_fail_closed_on_frozen_v10_row(v10_overrides: dict[str, object]) -> None:
    now = datetime(2026, 12, 1, 12, 0, 0, tzinfo=timezone.utc)
    row = _sample_row(**v10_overrides)
    dec = gpa.admit_gap_filler(row, now, active_holds=[], busy_regions=[])
    assert not dec.admitted
    assert dec.reason == "frozen_v10_refused"


def test_select_best_gap_filler_picks_highest_priority_that_fits_gap() -> None:
    now = datetime(2026, 12, 1, 12, 0, 0, tzinfo=timezone.utc)
    # Gap allows max_duration_s <= 600 (ends 12:10:00Z, margin >= 300 s -> quiet_not_before 12:15:00Z).
    holds = [{"id": "HOLD_NEXT_QUIET", "quiet_not_before": "2026-12-01T12:15:00Z"}]
    pool = [
        _sample_row(id="prio1-too-long", priority=1, est_duration_s=500, max_duration_s=601, region="q1"),
        _sample_row(id="prio2-busy-q2", priority=2, est_duration_s=200, max_duration_s=300, region="q2"),
        _sample_row(id="prio3-eligible-second", priority=4, est_duration_s=200, max_duration_s=450, region="q1"),
        _sample_row(id="prio3-eligible-best", priority=3, est_duration_s=300, max_duration_s=600, region="q1"),
    ]
    selected = gpa.select_best_gap_filler(pool, now_utc=now, active_holds=holds, busy_regions=["q2"])
    assert selected is not None
    assert selected.id == "prio3-eligible-best"


def test_cli_validate_pool_and_check_region(capsys: pytest.CaptureFixture[str]) -> None:
    rc = gpa.main(["--validate-pool", "--check-region", "q1", "--json"])
    assert rc == 0
    out = json.loads(capsys.readouterr().out)
    assert out["ok"] is True
    assert 6 <= out["row_count"] <= 10
    assert out["cpu_rows"] >= 1
    assert out["gpu_rows"] >= 1
    assert out["check_region"] == "q1"
    assert len(out["region_evaluations"]) >= 1
    assert out["selected_row_id"] is not None


def test_dict_row_and_text_hold_map_supported() -> None:
    now = datetime(2026, 12, 1, 12, 0, 0, tzinfo=timezone.utc)
    row_dict = {
        "id": "gap-dict-row",
        "priority": 1,
        "status": "armed",
        "region": "q2+q3",
        "max_duration_s": 300,
        "build": "C27-r3 (dc7f6eb49)",
        "build_dir": "/mnt/raid0/llm/kernels/builds/cpu-20261201-dc7f6eb49-c27r3",
    }
    ok_holds = {"HOLD_NIGHT": "reason=quiet\nquiet_not_before=2026-12-01T12:10:00Z\n"}
    assert gpa.admit_gap_filler(row_dict, now, ok_holds, busy_regions=["q0"]).admitted

    tight_holds = {"HOLD_NIGHT": "quiet_not_before=2026-12-01T12:09:59Z\n"}
    assert not gpa.admit_gap_filler(row_dict, now, tight_holds, busy_regions=[]).admitted

    assert gpa.select_best_gap_filler([row_dict], now, tight_holds, busy_regions=[]) is None


def test_validate_pool_rejects_standalone_tmp_and_bad_count() -> None:
    bad_row = _sample_row(command="llama-bench -m /mnt/raid0/llm/models/m.gguf > /tmp/out.json")
    errs = gpa.validate_pool([bad_row], holds=[], check_paths=False, check_handoffs=False)
    assert any("pool size" in e for e in errs)
    assert any("standalone /tmp/" in e for e in errs)
    assert any("both cpu and gpu" in e for e in errs)

