#!/usr/bin/env python3
"""Calibrated row duration estimator and empirical overestimation analyzer (RTG-100).

Replaces ad-hoc 3600s/7200s row `estimate_s` guesses (which historically
overestimated median wall duration by >10x in `compute-flags` and >5x even
after `eeb1a40b3`'s `book_s = 0.75 * estimate_s` clamp) with a deterministic
model-size + region + workload-class estimator preserving p90 safety margins.

Supports:
  - ``estimate_row_duration_s(...)`` returning
    ``{est_s, p50_s, p90_s, book_s, basis, overestimation_guard_applied, ...}``
  - ``calibrate_from_dir(path)`` (read-only) for both ``compute-flags`` trees
    (``grants/*.ended``, ``ready/*.json``) and campaign receipt directories
    (e.g. ``repos/epyc-inference-research/data/c26-campaign-20261130``)
  - CLI: ``--calibrate-from <dir> --json`` and
    ``--estimate --workload <cls> [--model <m>] [--region <r>] --json``
"""
from __future__ import annotations

import argparse
import json
import math
import re
import statistics
from collections.abc import Iterable, Mapping, Sequence
from datetime import datetime
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "epyc.row_duration_estimator.v1"
LEGACY_FLAT_ESTIMATE_S = 3600.0
MAX_CALIBRATED_EST_S = 14400
OVERESTIMATE_GUARD_RATIO = 1.5

VALID_WORKLOAD_CLASSES = frozenset(
    {"tbo", "ppl", "llamabench", "abba_served", "build_hip", "non_inference"}
)

# Empirical calibration table anchored to compute-flags (n=1,646 usable rows)
# and c26-campaign-20261130 receipts.
# Reference anchor: ~27B dense model on 48T CPU half (q2+q3).
WORKLOAD_PRIORS: dict[str, dict[str, float]] = {
    "ppl": {
        "base_p50_s": 62.0,       # 16c PPL baseline at ref (27B GPU ~44s, Q38FN 48T ~79-100s)
        "spread_p90": 1.75,
        "headroom": 1.15,
        "min_p50_s": 25.0,
    },
    "llamabench": {
        "base_p50_s": 280.0,      # Multi-cell pp/tg sweep at ref (pool rows ~240-420s, flags p50=307s)
        "spread_p90": 1.75,
        "headroom": 1.15,
        "min_p50_s": 60.0,
    },
    "tbo": {
        "base_p50_s": 560.0,      # Multi-op test-backend-ops (single op ~60-215s, 6-op ~930s)
        "spread_p90": 1.85,
        "headroom": 1.15,
        "min_p50_s": 60.0,
    },
    "abba_served": {
        "overhead_s": 60.0,       # Server bring-up / teardown + warmup
        "per_rep_p50_s": 135.0,   # Per ABBA rep (3-ABBA ~465s matches compute-flags p50=495s)
        "spread_p90": 1.70,
        "headroom": 1.15,
        "min_p50_s": 120.0,
    },
    "build_hip": {
        "base_p50_s": 150.0,      # compute-flags build_hip n=166: p50=136s, p90=371s
        "spread_p90": 2.65,
        "headroom": 1.15,
        "min_p50_s": 60.0,
    },
}

MODEL_BUCKETS: tuple[tuple[str, float, float], ...] = (
    ("tiny_le4b", 4.0, 0.55),
    ("small_le14b", 14.0, 0.80),
    ("medium_moe_35b_a3b", 40.0, 0.90),
    ("medium_dense_32b", 35.0, 1.00),
    ("large_moe_80b", 120.0, 1.45),
    ("xlarge_gt120b", float("inf"), 2.40),
)

_DATE_TAIL_RX = re.compile(r"-20\d{6}(?:[T-].*)?$")
_PARAM_B_RX = re.compile(r"(?:^|[^0-9.])(\d+(?:\.\d+)?)\s*[bB]\b")
_ABBA_REPS_RX = re.compile(r"(\d+)\s*[-_]?\s*abba\b", re.I)
_PPL_CHUNKS_RX = re.compile(r"(\d+)\s*c\b", re.I)
_TBO_OPS_RX = re.compile(r"(\d+)\s*[-_]?\s*ops?\b", re.I)


def percentile_nearest_rank(values: Sequence[float], q: float) -> float | None:
    """Deterministic nearest-rank percentile on finite non-negative floats."""
    clean = sorted(float(v) for v in values if isinstance(v, (int, float)) and math.isfinite(v))
    if not clean:
        return None
    if q <= 0.0:
        return clean[0]
    idx = min(len(clean) - 1, max(0, math.ceil(q * len(clean)) - 1))
    return clean[idx]


def summarize_ratios(ratios: Iterable[float]) -> dict[str, Any]:
    """Compute distribution summary for ``est / actual`` ratios."""
    clean = sorted(float(r) for r in ratios if isinstance(r, (int, float)) and math.isfinite(r) and r > 0)
    if not clean:
        return {
            "n": 0,
            "median": None,
            "p75": None,
            "p90": None,
            "mean": None,
            "max": None,
            "gt_2x": 0,
            "gt_3x": 0,
            "gt_10x": 0,
            "lt_1x": 0,
        }
    return {
        "n": len(clean),
        "median": round(statistics.median(clean), 3),
        "p75": round(percentile_nearest_rank(clean, 0.75) or 0.0, 3),
        "p90": round(percentile_nearest_rank(clean, 0.90) or 0.0, 3),
        "mean": round(statistics.fmean(clean), 3),
        "max": round(clean[-1], 3),
        "gt_2x": sum(1 for r in clean if r > 2.0),
        "gt_3x": sum(1 for r in clean if r > 3.0),
        "gt_10x": sum(1 for r in clean if r > 10.0),
        "lt_1x": sum(1 for r in clean if r < 1.0),
    }


def parse_model_scale(model: str | float | int | None) -> tuple[str, float]:
    """Map a model identifier or parameter count (B) to ``(bucket_name, scale_factor)``."""
    if model is None:
        return "medium_dense_ref", 1.0
    if isinstance(model, (int, float)) and not isinstance(model, bool):
        params_b = max(0.1, float(model))
        for bucket, limit, scale in MODEL_BUCKETS:
            if bucket == "medium_moe_35b_a3b":
                continue
            if params_b <= limit:
                return bucket, scale
        return "xlarge_gt120b", 2.40

    s = str(model).strip().lower()
    if not s or s in ("none", "na", "n/a", "kernel", "build"):
        return "medium_dense_ref", 1.0
    if any(k in s for k in ("q38fn", "flash-next", "flash_next", "80b")):
        return "large_moe_80b", 1.45
    if any(k in s for k in ("a3b", "35b-a3b", "35b_a3b")):
        return "medium_moe_35b_a3b", 0.90
    if any(k in s for k in ("ds41", "deepseek", "v3", "r1", "236b", "405b", "671b")):
        return "xlarge_gt120b", 2.40
    if any(k in s for k in ("ink2", "inkling", "dspark")):
        return "small_le14b", 1.15
    if any(k in s for k in ("27b", "32b")):
        return "medium_dense_32b", 1.00

    m = _PARAM_B_RX.search(s)
    if m:
        params_b = float(m.group(1))
        for bucket, limit, scale in MODEL_BUCKETS:
            if bucket == "medium_moe_35b_a3b":
                continue
            if params_b <= limit:
                return bucket, scale
    return "medium_dense_ref", 1.00


def parse_region_scale(region: str | None) -> tuple[str, float]:
    """Map region/shape/lane string to ``(region_bucket, scale_factor)``."""
    s = str(region or "").strip().lower()
    if not s:
        return "cpu_half", 1.00
    if any(k in s for k in ("mi210", "rocm", "half-gpu", "gpu-q", "gpu")):
        if "gpu-q" in s or "40-47" in s:
            return "gpu_quarter", 0.90
        return "gpu", 0.85
    if any(k in s for k in ("whole-host", "quiet-host", "host", "0-95", "96t")):
        return "cpu_host", 0.90
    if any(k in s for k in ("half", "q2+q3", "q0+q1", "48-95", "0-47", "48t", "nodes23")):
        return "cpu_half", 1.00
    if any(k in s for k in ("q0", "q1", "q2", "q3", "quarter", "24-47", "16-23", "node1", "24t")):
        return "cpu_quarter", 1.35
    return "cpu_half", 1.00


def normalize_workload(
    workload: str,
    *,
    reps: int | None = None,
    chunks: int | None = None,
    ops: int | None = None,
) -> tuple[str, dict[str, int | None]]:
    """Normalize workload string into canonical class + parsed parameters."""
    raw = str(workload or "").strip().lower()
    if not raw:
        raise ValueError("workload must be a non-empty string")

    parsed_reps = reps
    parsed_chunks = chunks
    parsed_ops = ops

    if raw in VALID_WORKLOAD_CLASSES:
        cls = raw
    elif any(k in raw for k in ("non_inference", "non-inference", "gitnexus", "pytest", "ruff", "mypy", "index_state", "validate_intake")):
        cls = "non_inference"
    elif "abba" in raw or "served" in raw or "llama-server" in raw or "llama-completion" in raw:
        cls = "abba_served"
        m = _ABBA_REPS_RX.search(raw)
        if m and parsed_reps is None:
            parsed_reps = int(m.group(1))
    elif "tbo" in raw or "backend-ops" in raw or "backend_ops" in raw:
        cls = "tbo"
        m = _TBO_OPS_RX.search(raw)
        if m and parsed_ops is None:
            parsed_ops = int(m.group(1))
    elif "ppl" in raw or "perplex" in raw or "kld" in raw:
        cls = "ppl"
        m = _PPL_CHUNKS_RX.search(raw)
        if m and parsed_chunks is None:
            parsed_chunks = int(m.group(1))
    elif "bench" in raw or "llamabench" in raw or "rocprof" in raw:
        cls = "llamabench"
    elif "build" in raw or "hipcc" in raw or "cmake" in raw or "ctest" in raw:
        cls = "build_hip"
    else:
        raise ValueError(f"unsupported workload class: {workload!r}")

    return cls, {"reps": parsed_reps, "chunks": parsed_chunks, "ops": parsed_ops}


def estimate_row_duration_s(
    workload: str,
    *,
    model: str | float | int | None = None,
    region: str | None = None,
    units: int | None = None,
    reps: int | None = None,
    chunks: int | None = None,
    ops: int | None = None,
    legacy_estimate_s: float | int | None = None,
    min_window_s: int | None = None,
    max_window_s: int | None = None,
) -> dict[str, Any]:
    """Compute empirically calibrated row duration quantiles and booking duration.

    Returns ``{est_s, p50_s, p90_s, book_s, basis, overestimation_guard_applied, ...}``.
    """
    cls, parsed = normalize_workload(workload, reps=reps, chunks=chunks, ops=ops)
    model_bucket, model_scale = parse_model_scale(model)
    region_bucket, region_scale = parse_region_scale(region)

    if cls == "non_inference":
        return {
            "schema": SCHEMA_VERSION,
            "workload_class": cls,
            "model_bucket": model_bucket,
            "model_scale": model_scale,
            "region_bucket": region_bucket,
            "region_scale": region_scale,
            "p50_s": 0,
            "p90_s": 0,
            "est_s": 0,
            "book_s": 0,
            "basis": "non_inference: run in owner turn with zero compute-grant booking",
            "overestimation_guard_applied": True,
            "legacy_estimate_s": float(legacy_estimate_s) if legacy_estimate_s is not None else None,
        }

    prior = WORKLOAD_PRIORS[cls]
    detail_parts = [f"class={cls}", f"model={model_bucket}({model_scale:.2f}x)", f"region={region_bucket}({region_scale:.2f}x)"]

    if cls == "abba_served":
        eff_reps = max(1, int(parsed["reps"] if parsed["reps"] is not None else (units if units else 3)))
        raw_p50 = prior["overhead_s"] + eff_reps * prior["per_rep_p50_s"] * model_scale * region_scale
        detail_parts.append(f"reps={eff_reps}")
    elif cls == "ppl":
        eff_chunks = max(1, int(parsed["chunks"] if parsed["chunks"] is not None else (units if units else 16)))
        chunk_scale = eff_chunks / 16.0
        raw_p50 = prior["base_p50_s"] * model_scale * region_scale * (0.4 + 0.6 * chunk_scale)
        detail_parts.append(f"chunks={eff_chunks}")
    elif cls == "tbo":
        eff_ops = max(1, int(parsed["ops"] if parsed["ops"] is not None else (units if units else 3)))
        op_scale = eff_ops / 3.0
        # TBO is kernel-op bound rather than full-model weight bound; dampen model_scale.
        tbo_model_scale = 0.75 + 0.25 * model_scale
        raw_p50 = prior["base_p50_s"] * tbo_model_scale * region_scale * (0.35 + 0.65 * op_scale)
        detail_parts.append(f"ops={eff_ops}")
    elif cls == "build_hip":
        raw_p50 = prior["base_p50_s"] * (1.0 if region_bucket != "cpu_host" else 0.85)
    else:  # llamabench
        unit_scale = max(1.0, float(units) / 3.0) if units and units > 3 else 1.0
        raw_p50 = prior["base_p50_s"] * model_scale * region_scale * unit_scale
        if units:
            detail_parts.append(f"units={units}")

    p50_s = max(int(math.ceil(prior["min_p50_s"])), int(math.ceil(raw_p50)))
    p90_s = max(p50_s, int(math.ceil(p50_s * prior["spread_p90"])))
    raw_est_s = max(p90_s, int(math.ceil(p90_s * prior["headroom"])))

    guard_applied = False
    if raw_est_s > MAX_CALIBRATED_EST_S:
        raw_est_s = MAX_CALIBRATED_EST_S
        guard_applied = True
    if legacy_estimate_s is not None and float(legacy_estimate_s) > raw_est_s * OVERESTIMATE_GUARD_RATIO:
        guard_applied = True

    est_s = raw_est_s
    # book_s preserves p90 safety margin while avoiding 0.75 * inflated_guess overbooking.
    book_s = max(p90_s, int(math.ceil(est_s * 0.92)))
    if min_window_s is not None and min_window_s > 0:
        book_s = max(book_s, int(min_window_s))
    if max_window_s is not None and max_window_s > 0:
        book_s = min(book_s, int(max_window_s))

    basis = (
        f"calibrated_empirical({', '.join(detail_parts)}): "
        f"p50={p50_s}s, p90={p90_s}s, headroom={prior['headroom']:.2f}x -> est={est_s}s, book={book_s}s"
    )
    out: dict[str, Any] = {
        "schema": SCHEMA_VERSION,
        "workload_class": cls,
        "model_bucket": model_bucket,
        "model_scale": model_scale,
        "region_bucket": region_bucket,
        "region_scale": region_scale,
        "p50_s": p50_s,
        "p90_s": p90_s,
        "est_s": est_s,
        "book_s": book_s,
        "basis": basis,
        "overestimation_guard_applied": guard_applied,
    }
    if legacy_estimate_s is not None:
        leg = float(legacy_estimate_s)
        out["legacy_estimate_s"] = leg
        out["reduction_factor"] = round(leg / max(1, est_s), 3)
    return out


# ---------------------------------------------------------------------------
# Read-only empirical calibration from compute-flags or campaign receipts
# ---------------------------------------------------------------------------


def _parse_kv(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for tok in re.split(r"\s+", text or ""):
        if "=" in tok:
            k, v = tok.split("=", 1)
            out.setdefault(k, v)
    return out


def _parse_ts(value: str | None) -> float | None:
    if not value:
        return None
    v = value.strip().replace("Z", "+00:00")
    if re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d\+00:00", v):
        v = v.replace("+00:00", ":00+00:00")
    try:
        return datetime.fromisoformat(v).timestamp()
    except ValueError:
        return None


def _load_json_safe(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _infer_row_metadata(row_id: str, manifest: Mapping[str, Any]) -> tuple[str, str | None, str | None]:
    launcher_blob = json.dumps(manifest.get("launcher") or "")
    notes = str(manifest.get("notes") or "")
    rp = str(manifest.get("result_path") or "")
    blob = f"{row_id} {launcher_blob} {notes} {rp}".lower()

    if any(k in blob for k in ("gitnexus", "pytest", "ruff", "mypy", "index_state", "validate_intake")):
        wcls = "non_inference"
    elif "build" in row_id.lower() or "hipcc" in blob or "cmake" in blob or "compile" in row_id.lower():
        wcls = "build_hip"
    elif "tbo" in blob or "test-backend-ops" in blob or "backend-ops" in blob or "backend_ops" in blob:
        wcls = "tbo"
    elif "ppl" in row_id.lower() or "perplex" in blob or "kld" in blob:
        wcls = "ppl"
    elif "abba" in blob or "served" in blob or "llama-server" in blob or "llama-completion" in blob or "specdec" in row_id.lower():
        wcls = "abba_served"
    else:
        wcls = "llamabench"

    model_hint: str | None = None
    for pat in ("q38fn", "35b-a3b", "a3b", "27b", "32b", "14b", "8b", "4b", "ink2", "ds41"):
        if pat in blob:
            model_hint = pat
            break

    region_hint = str(manifest.get("regions") or manifest.get("shape") or manifest.get("lane") or "") or None
    return wcls, model_hint, region_hint


def _calibrate_compute_flags(flags_dir: Path) -> dict[str, Any]:
    gdir = flags_dir / "grants"
    ended_files = sorted(gdir.glob("*.ended"))
    records: list[dict[str, Any]] = []

    for ef in ended_files:
        rid = ef.name[: -len(".ended")]
        try:
            ended = _parse_kv(ef.read_text(encoding="utf-8", errors="replace"))
        except OSError:
            continue
        start = _parse_ts(ended.get("started"))
        if start is None:
            gf = gdir / f"{rid}.grant"
            if gf.is_file():
                try:
                    start = _parse_ts(_parse_kv(gf.read_text(encoding="utf-8", errors="replace")).get("start"))
                except OSError:
                    start = None
        end = _parse_ts(ended.get("time"))
        wall = round(end - start, 2) if start is not None and end is not None and end >= start else None

        manifest: dict[str, Any] = {}
        for sub in ("ready", "ready/.withdrawn"):
            mp = flags_dir / sub / f"{rid}.json"
            loaded = _load_json_safe(mp)
            if isinstance(loaded, dict):
                manifest = loaded
                break
        filed = _load_json_safe(flags_dir / "filing-done" / f"{rid}.verdict.json")
        if not isinstance(filed, dict):
            filed = {}

        est_raw = manifest.get("estimate_s") or ended.get("estimated_wall_s")
        try:
            est = float(est_raw) if est_raw is not None else None
        except (TypeError, ValueError):
            est = None

        burned = filed.get("compute_burned", True) is not False and not filed.get("dry_run")
        usable = bool(
            wall is not None
            and wall > 0
            and ended.get("rc") == "0"
            and ended.get("reason") == "complete"
            and burned
        )
        if not usable or est is None or est <= 0:
            continue

        wcls, model_hint, region_hint = _infer_row_metadata(rid, manifest)
        cal = estimate_row_duration_s(
            wcls,
            model=model_hint,
            region=region_hint,
            legacy_estimate_s=est,
        )
        records.append(
            {
                "row": rid,
                "workload_class": wcls,
                "wall_s": wall,
                "legacy_est_s": est,
                "book_s": float(manifest["book_s"]) if manifest.get("book_s") else None,
                "calibrated_est_s": float(cal["est_s"]),
                "calibrated_p90_s": float(cal["p90_s"]),
            }
        )

    return _build_calibration_summary(
        source=str(flags_dir),
        source_kind="compute_flags",
        total_scanned=len(ended_files),
        records=records,
    )


def _extract_campaign_records(receipt_dir: Path) -> tuple[int, list[dict[str, Any]]]:
    json_files = sorted(receipt_dir.glob("*.json"))
    records: list[dict[str, Any]] = []

    for jf in json_files:
        if jf.name in ("CHURN-COMPUTE-LINT-AND-ESTIMATOR.json", "akpl_p0_estimate_table.json", "AKPL-P0.json"):
            continue
        doc = _load_json_safe(jf)
        if not isinstance(doc, dict):
            continue
        stem = jf.stem
        blob = f"{stem} {json.dumps(doc)[:800]}".lower()

        # Infer model & region from receipt context.
        model_hint: str | None = None
        for m in ("q38fn", "35b-a3b", "a3b", "27b", "ink2", "4b"):
            if m in blob:
                model_hint = m
                break
        region_hint = "gpu" if ("mi210" in blob or "gpu" in blob or "rocm" in blob) else (
            "cpu_half" if ("48t" in blob or "nodes23" in blob or "nodes_2_3" in blob) else "cpu_quarter"
        )

        # Extract specific sub-workloads if structured, else top-level elapsed.
        extracted_any = False

        # 1) TBO sub-records
        for tkey in ("tbo_cand", "tbo_mul_mat", "tbo_mul_mat_id"):
            sub = doc.get(tkey)
            if isinstance(sub, dict):
                if isinstance(sub.get("wall_s"), (int, float)) and sub["wall_s"] > 0:
                    cal = estimate_row_duration_s("tbo", ops=1, model=model_hint, region=region_hint, legacy_estimate_s=LEGACY_FLAT_ESTIMATE_S)
                    records.append({
                        "row": f"{stem}:{tkey}",
                        "workload_class": "tbo",
                        "wall_s": float(sub["wall_s"]),
                        "legacy_est_s": float(doc.get("estimate_s") or LEGACY_FLAT_ESTIMATE_S),
                        "book_s": None,
                        "calibrated_est_s": float(cal["est_s"]),
                        "calibrated_p90_s": float(cal["p90_s"]),
                    })
                    extracted_any = True
                else:
                    op_walls = [
                        float(v["wall_s"])
                        for v in sub.values()
                        if isinstance(v, dict) and isinstance(v.get("wall_s"), (int, float)) and v["wall_s"] > 0
                    ]
                    if op_walls:
                        cal = estimate_row_duration_s("tbo", ops=len(op_walls), model=model_hint, region=region_hint, legacy_estimate_s=LEGACY_FLAT_ESTIMATE_S)
                        records.append({
                            "row": f"{stem}:{tkey}",
                            "workload_class": "tbo",
                            "wall_s": round(sum(op_walls), 2),
                            "legacy_est_s": float(doc.get("estimate_s") or LEGACY_FLAT_ESTIMATE_S),
                            "book_s": None,
                            "calibrated_est_s": float(cal["est_s"]),
                            "calibrated_p90_s": float(cal["p90_s"]),
                        })
                        extracted_any = True

        # 2) PPL sub-records
        if isinstance(doc.get("ppl_27b_16c"), dict):
            for arm_name, arm_val in doc["ppl_27b_16c"].items():
                if isinstance(arm_val, dict) and isinstance(arm_val.get("wall_s"), (int, float)) and arm_val["wall_s"] > 0:
                    cal = estimate_row_duration_s("ppl", chunks=16, model="27B", region="gpu", legacy_estimate_s=LEGACY_FLAT_ESTIMATE_S)
                    records.append({
                        "row": f"{stem}:ppl_27b_16c.{arm_name}",
                        "workload_class": "ppl",
                        "wall_s": float(arm_val["wall_s"]),
                        "legacy_est_s": float(doc.get("estimate_s") or LEGACY_FLAT_ESTIMATE_S),
                        "book_s": None,
                        "calibrated_est_s": float(cal["est_s"]),
                        "calibrated_p90_s": float(cal["p90_s"]),
                    })
                    extracted_any = True
        if isinstance(doc.get("ink2_cpu_ppl_16c"), dict) and isinstance(doc["ink2_cpu_ppl_16c"].get("elapsed_s"), (int, float)):
            cal = estimate_row_duration_s("ppl", chunks=16, model="ink2", region="cpu_quarter", legacy_estimate_s=LEGACY_FLAT_ESTIMATE_S)
            records.append({
                "row": f"{stem}:ink2_cpu_ppl_16c",
                "workload_class": "ppl",
                "wall_s": float(doc["ink2_cpu_ppl_16c"]["elapsed_s"]),
                "legacy_est_s": float(doc.get("estimate_s") or LEGACY_FLAT_ESTIMATE_S),
                "book_s": None,
                "calibrated_est_s": float(cal["est_s"]),
                "calibrated_p90_s": float(cal["p90_s"]),
            })
            extracted_any = True
        if isinstance(doc.get("q38fn_16c_kld"), dict):
            ppl_block = doc["q38fn_16c_kld"].get("ppl") or {}
            for arm_name, arm_val in ppl_block.items():
                if isinstance(arm_val, dict) and isinstance(arm_val.get("sec"), (int, float)) and arm_val["sec"] > 0:
                    cal = estimate_row_duration_s("ppl", chunks=16, model="q38fn", region="cpu_half", legacy_estimate_s=LEGACY_FLAT_ESTIMATE_S)
                    records.append({
                        "row": f"{stem}:q38fn_16c.{arm_name}",
                        "workload_class": "ppl",
                        "wall_s": float(arm_val["sec"]),
                        "legacy_est_s": float(doc.get("estimate_s") or LEGACY_FLAT_ESTIMATE_S),
                        "book_s": None,
                        "calibrated_est_s": float(cal["est_s"]),
                        "calibrated_p90_s": float(cal["p90_s"]),
                    })
                    extracted_any = True
        if isinstance(doc.get("summary_by_kv"), dict):
            for kv_name, kv_val in doc["summary_by_kv"].items():
                ppl_kld = kv_val.get("ppl_kld") if isinstance(kv_val, dict) else None
                if isinstance(ppl_kld, dict) and isinstance(ppl_kld.get("wall_s"), (int, float)) and ppl_kld["wall_s"] > 0:
                    cal = estimate_row_duration_s("ppl", chunks=8, model=model_hint or "a3b", region=region_hint, legacy_estimate_s=LEGACY_FLAT_ESTIMATE_S)
                    records.append({
                        "row": f"{stem}:summary_by_kv.{kv_name}",
                        "workload_class": "ppl",
                        "wall_s": float(ppl_kld["wall_s"]),
                        "legacy_est_s": float(doc.get("estimate_s") or LEGACY_FLAT_ESTIMATE_S),
                        "book_s": None,
                        "calibrated_est_s": float(cal["est_s"]),
                        "calibrated_p90_s": float(cal["p90_s"]),
                    })
                    extracted_any = True

        # 2b) ABBA served sub-records
        if isinstance(doc.get("abba_27b_df2"), list) and doc["abba_27b_df2"]:
            abba_total = 0.0
            for rep_obj in doc["abba_27b_df2"]:
                if not isinstance(rep_obj, dict):
                    continue
                for arm_val in rep_obj.values():
                    if isinstance(arm_val, dict):
                        for leg_val in arm_val.values():
                            if isinstance(leg_val, dict) and isinstance(leg_val.get("wall_s"), (int, float)):
                                abba_total += float(leg_val["wall_s"])
            if abba_total > 0:
                cal = estimate_row_duration_s("abba_served", reps=len(doc["abba_27b_df2"]), model="27B", region="gpu", legacy_estimate_s=LEGACY_FLAT_ESTIMATE_S)
                records.append({
                    "row": f"{stem}:abba_27b_df2",
                    "workload_class": "abba_served",
                    "wall_s": round(abba_total, 2),
                    "legacy_est_s": float(doc.get("estimate_s") or LEGACY_FLAT_ESTIMATE_S),
                    "book_s": None,
                    "calibrated_est_s": float(cal["est_s"]),
                    "calibrated_p90_s": float(cal["p90_s"]),
                })
                extracted_any = True

        # 3) Top-level elapsed duration (for synthetic or real whole-receipt runs)
        if not extracted_any:
            wall_val: float | None = None
            for k in ("wall_s", "elapsed_s", "elapsed_sec", "elapsed_seconds"):
                v = doc.get(k)
                if isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0:
                    wall_val = float(v)
                    break
            if wall_val is not None:
                stem_l = stem.lower()
                if "workload_class" in doc:
                    wcls = str(doc["workload_class"])
                elif "gauge" in stem_l:
                    wcls = "llamabench"
                elif "tbo" in stem_l or "splitkv" in stem_l or "test-backend-ops" in blob:
                    wcls = "tbo"
                elif "ppl" in stem_l or "perplex" in stem_l:
                    wcls = "ppl"
                elif "abba" in stem_l or "served" in stem_l or "draft" in stem_l or "trace-corpus" in stem_l or "quant_head" in stem_l:
                    wcls = "abba_served"
                elif "build" in stem_l:
                    wcls = "build_hip"
                else:
                    wcls = "llamabench"

                inferred_reps = doc.get("reps")
                if inferred_reps is None and wcls == "abba_served" and isinstance(doc.get("rows"), list) and len(doc["rows"]) > 6:
                    inferred_reps = max(3, len(doc["rows"]) // 2)
                inferred_units = doc.get("units")
                if inferred_units is None and "gauge" in stem_l:
                    inferred_units = 10

                cal = estimate_row_duration_s(
                    wcls,
                    model=doc.get("model") or model_hint,
                    region=doc.get("region") or region_hint,
                    reps=inferred_reps,
                    units=inferred_units,
                    legacy_estimate_s=doc.get("estimate_s") or LEGACY_FLAT_ESTIMATE_S,
                )
                records.append({
                    "row": stem,
                    "workload_class": wcls,
                    "wall_s": wall_val,
                    "legacy_est_s": float(doc.get("estimate_s") or doc.get("legacy_estimate_s") or LEGACY_FLAT_ESTIMATE_S),
                    "book_s": float(doc["book_s"]) if doc.get("book_s") else None,
                    "calibrated_est_s": float(cal["est_s"]),
                    "calibrated_p90_s": float(cal["p90_s"]),
                })

    return len(json_files), records


def _build_calibration_summary(
    *,
    source: str,
    source_kind: str,
    total_scanned: int,
    records: list[dict[str, Any]],
) -> dict[str, Any]:
    legacy_ratios = [r["legacy_est_s"] / r["wall_s"] for r in records if r["wall_s"] > 0]
    flat3600_ratios = [LEGACY_FLAT_ESTIMATE_S / r["wall_s"] for r in records if r["wall_s"] > 0]
    book_ratios = [r["book_s"] / r["wall_s"] for r in records if r["book_s"] and r["wall_s"] > 0]
    cal_ratios = [r["calibrated_est_s"] / r["wall_s"] for r in records if r["calibrated_est_s"] > 0 and r["wall_s"] > 0]

    mae_legacy = round(statistics.fmean(abs(r["legacy_est_s"] - r["wall_s"]) for r in records), 2) if records else None
    mae_flat3600 = round(statistics.fmean(abs(LEGACY_FLAT_ESTIMATE_S - r["wall_s"]) for r in records), 2) if records else None
    mae_calibrated = round(statistics.fmean(abs(r["calibrated_est_s"] - r["wall_s"]) for r in records), 2) if records else None

    by_workload: dict[str, Any] = {}
    grouped: dict[str, list[dict[str, Any]]] = {}
    for r in records:
        grouped.setdefault(r["workload_class"], []).append(r)

    for wcls, items in sorted(grouped.items()):
        walls = sorted(x["wall_s"] for x in items)
        by_workload[wcls] = {
            "n": len(items),
            "actual_wall_p50_s": round(statistics.median(walls), 2),
            "actual_wall_p90_s": round(percentile_nearest_rank(walls, 0.90) or 0.0, 2),
            "legacy_est_over_actual": summarize_ratios(x["legacy_est_s"] / x["wall_s"] for x in items),
            "calibrated_est_over_actual": summarize_ratios(x["calibrated_est_s"] / x["wall_s"] for x in items if x["calibrated_est_s"] > 0),
        }

    p90_covered = sum(1 for r in records if r["calibrated_est_s"] >= r["wall_s"])
    return {
        "schema": SCHEMA_VERSION,
        "source": source,
        "source_kind": source_kind,
        "total_scanned": total_scanned,
        "usable_records": len(records),
        "legacy_est_over_actual": summarize_ratios(legacy_ratios),
        "legacy_book_over_actual": summarize_ratios(book_ratios),
        "flat_3600s_over_actual": summarize_ratios(flat3600_ratios),
        "calibrated_est_over_actual": summarize_ratios(cal_ratios),
        "mae_s": {
            "legacy_stated": mae_legacy,
            "flat_3600s": mae_flat3600,
            "calibrated": mae_calibrated,
            "improvement_vs_legacy_factor": round(mae_legacy / mae_calibrated, 3)
            if mae_legacy and mae_calibrated and mae_calibrated > 0
            else None,
            "improvement_vs_flat3600_factor": round(mae_flat3600 / mae_calibrated, 3)
            if mae_flat3600 and mae_calibrated and mae_calibrated > 0
            else None,
        },
        "calibrated_coverage_rate": round(p90_covered / len(records), 4) if records else None,
        "by_workload": by_workload,
    }


def calibrate_from_dir(source_dir: Path) -> dict[str, Any]:
    """Read-only empirical calibration summary from ``compute-flags`` or a receipt dir."""
    if not source_dir.is_dir():
        raise FileNotFoundError(f"calibration directory not found: {source_dir}")
    if (source_dir / "grants").is_dir() and (source_dir / "ready").is_dir():
        return _calibrate_compute_flags(source_dir)
    n_files, records = _extract_campaign_records(source_dir)
    return _build_calibration_summary(
        source=str(source_dir),
        source_kind="campaign_receipts",
        total_scanned=n_files,
        records=records,
    )


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Calibrated row duration estimator (RTG-100).")
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--calibrate-from", type=Path, help="Directory of receipts or compute-flags to analyze (read-only)")
    mode.add_argument("--estimate", action="store_true", help="Estimate row duration for workload/model/region")

    ap.add_argument("--workload", help="Workload class: tbo|ppl|llamabench|abba_served|build_hip|non_inference")
    ap.add_argument("--model", default=None, help="Model name or size in B (e.g. Qwen3.8-27B, Q38FN, 35B-A3B)")
    ap.add_argument("--region", default=None, help="Target region (e.g. gpu, gpu-q1, q1, q2+q3, whole-host)")
    ap.add_argument("--units", type=int, default=None, help="Optional unit count")
    ap.add_argument("--reps", type=int, default=None, help="Optional ABBA repetition count")
    ap.add_argument("--chunks", type=int, default=None, help="Optional PPL chunk count")
    ap.add_argument("--ops", type=int, default=None, help="Optional TBO op count")
    ap.add_argument("--legacy-estimate-s", type=float, default=None, help="Optional legacy estimate_s to check guard")
    ap.add_argument("--min-window-s", type=int, default=None, help="Optional min_window_s clamp")
    ap.add_argument("--max-window-s", type=int, default=None, help="Optional max_window_s clamp")
    ap.add_argument("--json", action="store_true", help="Emit JSON output")
    args = ap.parse_args(argv)

    if args.calibrate_from is not None:
        report = calibrate_from_dir(args.calibrate_from)
        if args.json:
            print(json.dumps(report, indent=2))
        else:
            leg = report["legacy_est_over_actual"]
            cal = report["calibrated_est_over_actual"]
            mae = report["mae_s"]
            print(f"CALIBRATION {report['source']} ({report['source_kind']}, n={report['usable_records']})")
            print(f"  legacy est/actual : median={leg['median']}x p90={leg['p90']}x mean={leg['mean']}x MAE={mae['legacy_stated']}s")
            print(f"  calibrated/actual : median={cal['median']}x p90={cal['p90']}x mean={cal['mean']}x MAE={mae['calibrated']}s")
        return 0

    if not args.workload:
        ap.error("--estimate requires --workload")

    est = estimate_row_duration_s(
        args.workload,
        model=args.model,
        region=args.region,
        units=args.units,
        reps=args.reps,
        chunks=args.chunks,
        ops=args.ops,
        legacy_estimate_s=args.legacy_estimate_s,
        min_window_s=args.min_window_s,
        max_window_s=args.max_window_s,
    )
    if args.json:
        print(json.dumps(est, indent=2))
    else:
        print(
            f"ESTIMATE {est['workload_class']} p50={est['p50_s']}s p90={est['p90_s']}s "
            f"est_s={est['est_s']}s book_s={est['book_s']}s guard={est['overestimation_guard_applied']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
