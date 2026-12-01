#!/usr/bin/env python3
"""Deterministic fail-closed admission rule and pool validator for GAP-POOL-1.

Implements the 2026-10-25 operator directive:
  - Standing pool of 6-10 armed short gap-filler rows (CPU + MI210 GPU).
  - Under a HOLD with `quiet_not_before`, a pool row may start ONLY if:
      now_utc + row.max_duration_s <= quiet_not_before - 300 s
    AND its region does not collide with `busy_regions`
    AND its id/box is not held in `holds.yaml`
    AND it targets an approved experimental champion (refuses frozen `v10`).
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections.abc import Iterable, Mapping
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_POOL_PATH = REPO_ROOT / "docs" / "guides" / "agent-workflows" / "gap-filler-pool.yaml"
DEFAULT_HOLDS_PATH = REPO_ROOT / "handoffs" / "active" / "holds.yaml"
DEFAULT_HANDOFFS_DIR = REPO_ROOT / "handoffs" / "active"

POLICY_HOLD_SCOPES = frozenset({"loop-launch", "all-rows", "boxes"})
STANDALONE_TMP_RX = re.compile(r"(?<![A-Za-z0-9_./-])(/tmp(?:/[^\s'\"]*)?)")
FROZEN_V10_PATTERNS = (
    re.compile(r"\bv10\b", re.IGNORECASE),
    re.compile(r"\bv9\b", re.IGNORECASE),
    re.compile(r"production-consolidated-v10", re.IGNORECASE),
    re.compile(r"production-speech-v1", re.IGNORECASE),
    re.compile(r"\bffc1bac82", re.IGNORECASE),
    re.compile(r"\b0db32c06e", re.IGNORECASE),
    re.compile(r"\b10303\b"),
    re.compile(r"/kernels/production/"),
    re.compile(r"/llama\.cpp/build(?:-hip)?/bin"),
)
APPROVED_CHAMPION_PATTERNS = (
    re.compile(r"\bc27-?r3\b", re.IGNORECASE),
    re.compile(r"\bdc7f6eb49\b", re.IGNORECASE),
    re.compile(r"\bc2[4-9]\b", re.IGNORECASE),
    re.compile(r"/kernels/builds/(?:cpu|gpu)-2026\d{4}-"),
    re.compile(r"\bexperimental\b", re.IGNORECASE),
)
QUARTER_CORES: dict[str, frozenset[int]] = {
    "q0": frozenset(range(0, 24)),
    "q1": frozenset(range(24, 48)),
    "q2": frozenset(range(48, 72)),
    "q3": frozenset(range(72, 96)),
    "half-cpu": frozenset(range(48, 96)),
    "whole-host": frozenset(range(0, 96)),
}
GPU_REGION_ALIASES: dict[str, tuple[frozenset[int], bool]] = {
    "gpu": (frozenset(range(40, 48)), True),
    "gpu-q1": (frozenset(range(40, 48)), True),
    "gpu-q3": (frozenset(range(40, 48)), True),
    "half-gpu": (frozenset(range(0, 48)), True),
    "mi210": (frozenset(), True),
    "mi210_0": (frozenset(), True),
    "rocm0": (frozenset(), True),
    "gpu-quiet": (frozenset(), True),
}
CORE_RANGE_RX = re.compile(r"^(\d+)(?:-(\d+))?$")


@dataclass(frozen=True)
class GapFillerRow:
    """Single armed gap-filler row from the standing pool manifest."""

    id: str
    priority: int
    status: str
    handoff_box: str
    handoff_file: str
    box_id: str
    substrate: str
    shape: str
    region: str
    est_duration_s: int
    max_duration_s: int
    ram_gib: float
    model: str
    model_path: str
    build: str
    build_dir: str
    metric: str
    stop_rule: str
    command: str
    drafter_path: str | None = None
    dataset_path: str | None = None
    owner: str | None = None
    cpu_cores: str | None = None

    @classmethod
    def from_mapping(cls, raw: Mapping[str, Any]) -> GapFillerRow:
        handoff_box = str(raw.get("handoff_box") or "")
        handoff_file = str(raw.get("handoff_file") or "")
        box_id = str(raw.get("box_id") or "")
        if not handoff_file and handoff_box:
            handoff_file = Path(handoff_box.split("#", 1)[0]).name
        if not box_id and "#" in handoff_box:
            box_id = handoff_box.split("#", 1)[1]
        return cls(
            id=str(raw.get("id") or ""),
            priority=int(raw.get("priority", 999))
            if isinstance(raw.get("priority"), (int, float)) and not isinstance(raw.get("priority"), bool)
            else 999,
            status=str(raw.get("status") or ""),
            handoff_box=handoff_box,
            handoff_file=handoff_file,
            box_id=box_id,
            substrate=str(raw.get("substrate") or ""),
            shape=str(raw.get("shape") or ""),
            region=str(raw.get("region") or ""),
            est_duration_s=_coerce_int(raw.get("est_duration_s"), default=0),
            max_duration_s=_coerce_int(raw.get("max_duration_s"), default=0),
            ram_gib=float(raw.get("ram_gib") or 0.0)
            if isinstance(raw.get("ram_gib"), (int, float)) and not isinstance(raw.get("ram_gib"), bool)
            else 0.0,
            model=str(raw.get("model") or ""),
            model_path=str(raw.get("model_path") or ""),
            build=str(raw.get("build") or ""),
            build_dir=str(raw.get("build_dir") or ""),
            metric=str(raw.get("metric") or ""),
            stop_rule=str(raw.get("stop_rule") or ""),
            command=str(raw.get("command") or ""),
            drafter_path=str(raw["drafter_path"]) if raw.get("drafter_path") else None,
            dataset_path=str(raw["dataset_path"]) if raw.get("dataset_path") else None,
            owner=str(raw["owner"]) if raw.get("owner") else None,
            cpu_cores=str(raw["cpu_cores"]) if raw.get("cpu_cores") else None,
        )


@dataclass(frozen=True)
class AdmissionDecision:
    """Fail-closed admission decision for one gap-filler row."""

    admitted: bool
    reason: str
    row_id: str
    region: str
    ends_at_utc: str | None = None
    min_margin_s: float | None = None
    hold_ids: tuple[str, ...] = ()


def _coerce_int(value: Any, *, default: int) -> int:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return default
    if not math.isfinite(float(value)):
        return default
    return int(value)


def _row_field(row: GapFillerRow | Mapping[str, Any], name: str, default: Any = None) -> Any:
    if isinstance(row, Mapping):
        return row.get(name, default)
    return getattr(row, name, default)


def parse_utc(value: Any) -> datetime:
    """Parse a strict timezone-aware UTC datetime or ISO-8601 timestamp."""
    if isinstance(value, datetime):
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("naive datetime is not permitted")
        return value.astimezone(timezone.utc)
    if not isinstance(value, str):
        raise ValueError(f"expected UTC timestamp string or datetime, got {type(value).__name__}")
    raw = value.strip()
    if not raw or ("T" not in raw and "t" not in raw):
        raise ValueError(f"ISO-8601 datetime with 'T' required, got {value!r}")
    normalized = raw[:-1] + "+00:00" if raw.endswith(("Z", "z")) else raw
    dt = datetime.fromisoformat(normalized)
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise ValueError(f"timezone offset or 'Z' required, got {value!r}")
    return dt.astimezone(timezone.utc)


def parse_region_resources(region: str) -> tuple[frozenset[int], bool]:
    """Expand a region string into (physical_cpu_cores_0_95, uses_mi210_gpu)."""
    if not isinstance(region, str) or not region.strip():
        raise ValueError("empty region")
    cores: set[int] = set()
    has_gpu = False
    tokens = [t.strip().lower() for t in re.split(r"[,+\s]+", region) if t.strip()]
    if not tokens:
        raise ValueError(f"no tokens in region {region!r}")
    for tok in tokens:
        if tok in QUARTER_CORES:
            cores.update(QUARTER_CORES[tok])
            continue
        if tok in GPU_REGION_ALIASES:
            alias_cores, alias_gpu = GPU_REGION_ALIASES[tok]
            cores.update(alias_cores)
            has_gpu = has_gpu or alias_gpu
            continue
        m = CORE_RANGE_RX.match(tok)
        if m:
            lo = int(m.group(1))
            hi = int(m.group(2) if m.group(2) is not None else m.group(1))
            if lo > hi or lo < 0 or hi >= 192:
                raise ValueError(f"core range out of bounds: {tok!r}")
            for core in range(lo, hi + 1):
                cores.add(core % 96)
            continue
        raise ValueError(f"unknown region token {tok!r}")
    if not cores and not has_gpu:
        raise ValueError(f"region {region!r} resolved to no resources")
    return frozenset(cores), has_gpu


def regions_collide(region_a: str, region_b: str) -> bool:
    """Return True if two region specs share physical CPU cores or the MI210 GPU."""
    cores_a, gpu_a = parse_region_resources(region_a)
    cores_b, gpu_b = parse_region_resources(region_b)
    if gpu_a and gpu_b:
        return True
    return bool(cores_a & cores_b)


def is_frozen_v10_row(row: GapFillerRow | Mapping[str, Any]) -> bool:
    """Return True if the row references frozen v10/v9 or production serving paths."""
    fields = (
        str(_row_field(row, "id", "") or ""),
        str(_row_field(row, "build", "") or ""),
        str(_row_field(row, "build_dir", "") or ""),
        str(_row_field(row, "command", "") or ""),
        str(_row_field(row, "kernel_lineage", "") or ""),
    )
    blob = "\n".join(fields)
    return any(pat.search(blob) for pat in FROZEN_V10_PATTERNS)


def is_approved_experimental_champion(row: GapFillerRow | Mapping[str, Any]) -> bool:
    """Return True iff the row targets an approved experimental champion (never v10)."""
    if is_frozen_v10_row(row):
        return False
    build_blob = "\n".join(
        (
            str(_row_field(row, "build", "") or ""),
            str(_row_field(row, "build_dir", "") or ""),
            str(_row_field(row, "kernel_lineage", "") or ""),
        )
    )
    if not build_blob.strip():
        return False
    return any(pat.search(build_blob) for pat in APPROVED_CHAMPION_PATTERNS)


def load_pool(pool_path: str | Path = DEFAULT_POOL_PATH) -> list[GapFillerRow]:
    """Load the standing gap-filler pool manifest from YAML."""
    p = Path(pool_path)
    doc = yaml.safe_load(p.read_text(encoding="utf-8"))
    if not isinstance(doc, dict) or not isinstance(doc.get("rows"), list):
        raise ValueError(f"pool manifest {p} must have a top-level 'rows' list")
    return [GapFillerRow.from_mapping(item) for item in doc["rows"] if isinstance(item, Mapping)]


def load_holds(holds_path: str | Path = DEFAULT_HOLDS_PATH) -> list[dict[str, Any]] | None:
    """Load holds.yaml; return None (fail-closed) when missing or unreadable."""
    p = Path(holds_path)
    if not p.exists():
        return None
    try:
        doc = yaml.safe_load(p.read_text(encoding="utf-8"))
        if not isinstance(doc, dict) or not isinstance(doc.get("holds"), list):
            return None
        return [dict(h) for h in doc["holds"] if isinstance(h, Mapping) and h.get("id")]
    except Exception:  # noqa: BLE001
        return None


def _normalize_holds_input(
    active_holds: Iterable[Any] | Mapping[str, Any] | None,
) -> list[dict[str, Any]] | None:
    """Normalize active_holds input; return None on missing/unreadable/malformed container."""
    if active_holds is None:
        return None
    if isinstance(active_holds, Mapping):
        if "holds" in active_holds and isinstance(active_holds["holds"], list):
            return [dict(h) for h in active_holds["holds"]]
        out: list[dict[str, Any]] = []
        for k, v in active_holds.items():
            if isinstance(v, Mapping):
                out.append({"id": str(k), **v})
            elif isinstance(v, str):
                fields = [
                    line[len("quiet_not_before=") :].strip()
                    for line in v.splitlines()
                    if line.startswith("quiet_not_before=")
                ]
                out.append(
                    {
                        "id": str(k),
                        "quiet_not_before": fields[0] if len(fields) == 1 else None,
                    }
                )
            else:
                return None
        return out
    items: list[dict[str, Any]] = []
    for entry in active_holds:
        if not isinstance(entry, Mapping):
            return None
        items.append(dict(entry))
    return items


def _is_policy_exclusion_hold(hold: Mapping[str, Any]) -> bool:
    """Return True if hold is a static holds.yaml target-exclusion rule, not a timed HOLD."""
    hid = str(hold.get("id") or "")
    if hid.startswith("HOLD_"):
        return False
    if "quiet_not_before" in hold:
        return False
    scope = str(hold.get("scope") or "")
    if scope not in POLICY_HOLD_SCOPES:
        return False
    target_keys = ("sessions", "handoffs", "rows", "boxes", "files", "row_prefixes")
    return any(bool(hold.get(k)) for k in target_keys)


def _policy_hold_matches_row(
    hold: Mapping[str, Any],
    row_id: str,
    box_id: str,
    handoff_file: str,
    owner: str | None,
) -> bool:
    """Check if a static holds.yaml entry excludes the candidate pool row."""
    rows = {str(x) for x in (hold.get("rows") or [])}
    if row_id in rows:
        return True
    prefixes = [str(p) for p in (hold.get("row_prefixes") or []) if p]
    if any(row_id.startswith(pref) for pref in prefixes):
        return True
    boxes = {str(x) for x in (hold.get("boxes") or [])}
    if box_id and box_id in boxes:
        return True
    if not hold.get("launch_only", False):
        handoffs = {Path(str(x)).name for x in (hold.get("handoffs") or [])}
        if handoff_file and Path(handoff_file).name in handoffs:
            return True
    if owner:
        sessions = {re.sub(r"^(?:handoff-|h-)", "", str(x)) for x in (hold.get("sessions") or [])}
        norm_owner = re.sub(r"^(?:handoff-|h-)", "", owner)
        if norm_owner in sessions:
            return True
    return False


def admit_gap_filler(
    row: GapFillerRow | Mapping[str, Any],
    now_utc: datetime | str,
    active_holds: Iterable[Any] | Mapping[str, Any] | None,
    busy_regions: Iterable[str] | None,
    guard_margin_s: int | float = 300,
) -> AdmissionDecision:
    """Fail-closed admission check for a standing gap-filler row.

    Under an active HOLD with `quiet_not_before`, ADMIT iff:
      1. `now_utc + row.max_duration_s <= quiet_not_before - guard_margin_s`
      2. `row.region` does not collide with any region in `busy_regions`
      3. `row.id` / `row.box_id` / `row.handoff_file` is not held in `holds.yaml`
      4. `row` is armed and targets an approved experimental champion (refuses frozen `v10`)
    """
    row_id = str(_row_field(row, "id", "") or "")
    region = str(_row_field(row, "region", "") or "")

    def _refuse(reason: str, hold_ids: tuple[str, ...] = (), min_margin: float | None = None) -> AdmissionDecision:
        return AdmissionDecision(
            admitted=False,
            reason=reason,
            row_id=row_id,
            region=region,
            ends_at_utc=None,
            min_margin_s=min_margin,
            hold_ids=hold_ids,
        )

    if not row_id:
        return _refuse("missing_row_id")

    status = str(_row_field(row, "status", "armed") or "")
    if status != "armed":
        return _refuse(f"row_not_armed:{status}")

    raw_max_dur = _row_field(row, "max_duration_s")
    if isinstance(raw_max_dur, bool) or not isinstance(raw_max_dur, (int, float)) or not math.isfinite(float(raw_max_dur)):
        return _refuse("invalid_max_duration")
    max_duration_s = float(raw_max_dur)
    if max_duration_s <= 0:
        return _refuse("non_positive_max_duration")

    if isinstance(guard_margin_s, bool) or not isinstance(guard_margin_s, (int, float)) or not math.isfinite(float(guard_margin_s)):
        return _refuse("invalid_guard_margin")
    margin_req = float(guard_margin_s)
    if margin_req < 0:
        return _refuse("invalid_guard_margin")

    try:
        now_dt = parse_utc(now_utc)
    except ValueError as exc:
        return _refuse(f"invalid_now_utc:{exc}")

    try:
        parse_region_resources(region)
    except ValueError as exc:
        return _refuse(f"invalid_row_region:{exc}")

    if is_frozen_v10_row(row):
        return _refuse("frozen_v10_refused")
    if not is_approved_experimental_champion(row):
        return _refuse("unapproved_champion_build")

    if busy_regions is None:
        return _refuse("busy_regions_missing")
    for busy in busy_regions:
        try:
            if regions_collide(region, str(busy)):
                return _refuse(f"region_busy:{busy}")
        except ValueError as exc:
            return _refuse(f"invalid_busy_region:{exc}")

    holds_list = _normalize_holds_input(active_holds)
    if holds_list is None:
        return _refuse("holds_source_missing_or_malformed")

    handoff_box = str(_row_field(row, "handoff_box", "") or "")
    handoff_file = str(_row_field(row, "handoff_file", "") or "")
    if not handoff_file and handoff_box:
        handoff_file = Path(handoff_box.split("#", 1)[0]).name
    box_id = str(_row_field(row, "box_id", "") or "")
    if not box_id and "#" in handoff_box:
        box_id = handoff_box.split("#", 1)[1]
    owner = _row_field(row, "owner")

    end_dt = now_dt + timedelta(seconds=max_duration_s)
    min_margin_seen: float | None = None
    timed_hold_ids: list[str] = []

    for idx, hold in enumerate(holds_list):
        hid = str(hold.get("id") or f"hold#{idx}")
        if _is_policy_exclusion_hold(hold):
            if _policy_hold_matches_row(hold, row_id, box_id, handoff_file, owner):
                return _refuse(f"held_by_policy:{hid}", hold_ids=(hid,))
            continue

        # Active timed HOLD: fail closed unless quiet_not_before is present, valid, and leaves >= guard_margin_s.
        raw_quiet = hold.get("quiet_not_before")
        if raw_quiet is None or (isinstance(raw_quiet, str) and not raw_quiet.strip()):
            return _refuse(f"missing_quiet_not_before:{hid}", hold_ids=(hid,))
        try:
            quiet_dt = parse_utc(raw_quiet)
        except ValueError as exc:
            return _refuse(f"malformed_quiet_not_before:{hid}:{exc}", hold_ids=(hid,))

        margin_s = (quiet_dt - end_dt).total_seconds()
        min_margin_seen = margin_s if min_margin_seen is None else min(min_margin_seen, margin_s)
        timed_hold_ids.append(hid)
        if end_dt > quiet_dt - timedelta(seconds=margin_req):
            return _refuse(
                f"insufficient_quiet_margin:{hid}:{margin_s:.1f}s<{margin_req:.1f}s",
                hold_ids=(hid,),
                min_margin=margin_s,
            )

    return AdmissionDecision(
        admitted=True,
        reason="admitted" if not timed_hold_ids else "admitted_within_hold_margin",
        row_id=row_id,
        region=region,
        ends_at_utc=end_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
        min_margin_s=min_margin_seen,
        hold_ids=tuple(timed_hold_ids),
    )


def select_best_gap_filler(
    pool: Iterable[GapFillerRow | Mapping[str, Any]],
    now_utc: datetime | str,
    active_holds: Iterable[Any] | Mapping[str, Any] | None,
    busy_regions: Iterable[str] | None,
    guard_margin_s: int | float = 300,
) -> GapFillerRow | Mapping[str, Any] | None:
    """Select the highest-priority (lowest priority number) admissible gap-filler row."""
    candidates: list[tuple[tuple[int, int, int, str], GapFillerRow | Mapping[str, Any]]] = []
    for row in pool:
        decision = admit_gap_filler(
            row,
            now_utc=now_utc,
            active_holds=active_holds,
            busy_regions=busy_regions,
            guard_margin_s=guard_margin_s,
        )
        if decision.admitted:
            prio = _coerce_int(_row_field(row, "priority"), default=999)
            est = _coerce_int(_row_field(row, "est_duration_s"), default=999999)
            max_d = _coerce_int(_row_field(row, "max_duration_s"), default=999999)
            rid = str(_row_field(row, "id", "") or "")
            candidates.append(((prio, est, max_d, rid), row))
    if not candidates:
        return None
    candidates.sort(key=lambda item: item[0])
    return candidates[0][1]


def _handoff_box_is_open(handoffs_dir: Path, handoff_file: str, box_id: str) -> bool:
    """Verify the referenced handoff file exists and contains an open `- [ ] **BOX_ID` box."""
    p = handoffs_dir / handoff_file
    if not p.is_file():
        return False
    text = p.read_text(encoding="utf-8", errors="replace")
    rx = re.compile(rf"^\s*-\s*\[\s\]\s+\*\*{re.escape(box_id)}\b", re.MULTILINE)
    return bool(rx.search(text))


def validate_pool(
    pool: Iterable[GapFillerRow],
    holds: list[dict[str, Any]] | None = None,
    *,
    check_paths: bool = True,
    check_handoffs: bool = True,
    handoffs_dir: Path = DEFAULT_HANDOFFS_DIR,
) -> list[str]:
    """Validate structural, safety, model/build, and handoff invariants of the pool."""
    rows = list(pool)
    errors: list[str] = []
    if not (6 <= len(rows) <= 10):
        errors.append(f"pool size {len(rows)} outside required [6, 10] bounds")

    seen_ids: set[str] = set()
    substrates: set[str] = set()
    for row in rows:
        if not row.id:
            errors.append("row missing id")
            continue
        if row.id in seen_ids:
            errors.append(f"duplicate row id: {row.id}")
        seen_ids.add(row.id)

        if row.status != "armed":
            errors.append(f"{row.id}: status must be 'armed', got {row.status!r}")
        if row.substrate not in ("cpu", "gpu"):
            errors.append(f"{row.id}: substrate must be 'cpu' or 'gpu', got {row.substrate!r}")
        else:
            substrates.add(row.substrate)

        if row.est_duration_s <= 0 or row.max_duration_s <= 0:
            errors.append(f"{row.id}: est_duration_s and max_duration_s must be > 0")
        if row.est_duration_s > row.max_duration_s:
            errors.append(f"{row.id}: est_duration_s ({row.est_duration_s}) > max_duration_s ({row.max_duration_s})")
        if row.max_duration_s > 900:
            errors.append(f"{row.id}: max_duration_s ({row.max_duration_s}) exceeds 900 s short-filler cap")

        try:
            parse_region_resources(row.region)
        except ValueError as exc:
            errors.append(f"{row.id}: invalid region {row.region!r}: {exc}")

        for req_field in ("model", "model_path", "build", "build_dir", "metric", "stop_rule", "command", "handoff_box"):
            if not getattr(row, req_field):
                errors.append(f"{row.id}: missing required field {req_field!r}")

        if is_frozen_v10_row(row):
            errors.append(f"{row.id}: targets frozen v10/v9/production stack (forbidden)")
        elif not is_approved_experimental_champion(row):
            errors.append(f"{row.id}: build does not reference an approved experimental champion")

        for text_field in ("command", "model_path", "build_dir", "drafter_path", "dataset_path", "stop_rule"):
            val = getattr(row, text_field)
            if val and STANDALONE_TMP_RX.search(str(val)):
                errors.append(f"{row.id}: standalone /tmp/ path disallowed in {text_field}")

        if check_paths:
            for path_field in ("model_path", "build_dir", "drafter_path", "dataset_path"):
                val = getattr(row, path_field)
                if val and not Path(val).exists():
                    errors.append(f"{row.id}: {path_field} does not exist on disk: {val}")

        if check_handoffs:
            if not row.handoff_file or not row.box_id:
                errors.append(f"{row.id}: handoff_box must specify file#BOX_ID")
            elif not _handoff_box_is_open(handoffs_dir, row.handoff_file, row.box_id):
                errors.append(f"{row.id}: handoff box {row.handoff_file}#{row.box_id} is not open '[ ]'")

        if holds is not None:
            for hold in holds:
                if _is_policy_exclusion_hold(hold) and _policy_hold_matches_row(
                    hold, row.id, row.box_id, row.handoff_file, row.owner
                ):
                    errors.append(f"{row.id}: excluded by hold {hold.get('id')}")

    if "cpu" not in substrates or "gpu" not in substrates:
        errors.append(f"pool must cover both cpu and gpu substrates; got {sorted(substrates)}")
    return errors


def _build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="Validate and evaluate GAP-POOL-1 standing gap-filler pool.")
    ap.add_argument("--pool", default=str(DEFAULT_POOL_PATH), help="Path to gap-filler-pool.yaml")
    ap.add_argument("--holds", default=str(DEFAULT_HOLDS_PATH), help="Path to holds.yaml")
    ap.add_argument("--validate-pool", action="store_true", help="Validate pool manifest and invariants")
    ap.add_argument("--check-region", help="Check pool rows matching/covering this region")
    ap.add_argument("--busy-regions", default="", help="Comma-separated busy regions (default: none)")
    ap.add_argument("--now", help="UTC timestamp override (ISO-8601 Z); default current UTC time")
    ap.add_argument("--json", action="store_true", help="Emit JSON output")
    return ap


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    now_dt = parse_utc(args.now) if args.now else datetime.now(timezone.utc)
    holds = load_holds(args.holds)
    if holds is None:
        msg = f"fail-closed: holds file missing or unreadable at {args.holds}"
        if args.json:
            print(json.dumps({"ok": False, "errors": [msg]}, indent=2))
        else:
            print(msg, file=sys.stderr)
        return 2

    try:
        pool = load_pool(args.pool)
    except Exception as exc:  # noqa: BLE001
        msg = f"fail-closed: pool manifest unreadable ({type(exc).__name__}: {exc})"
        if args.json:
            print(json.dumps({"ok": False, "errors": [msg]}, indent=2))
        else:
            print(msg, file=sys.stderr)
        return 2

    errors = validate_pool(pool, holds=holds, check_paths=True, check_handoffs=True)
    busy = [b.strip() for b in args.busy_regions.split(",") if b.strip()]

    region_evals: list[dict[str, Any]] = []
    if args.check_region:
        try:
            parse_region_resources(args.check_region)
        except ValueError as exc:
            errors.append(f"invalid --check-region {args.check_region!r}: {exc}")
        else:
            matching = [r for r in pool if regions_collide(r.region, args.check_region)]
            for r in matching:
                dec = admit_gap_filler(r, now_dt, holds, busy)
                region_evals.append({"row_id": r.id, "region": r.region, "decision": asdict(dec)})
            if not matching:
                errors.append(f"no pool rows cover region {args.check_region!r}")

    selected = select_best_gap_filler(
        [r for r in pool if not args.check_region or regions_collide(r.region, args.check_region)],
        now_dt,
        holds,
        busy,
    )
    ok = len(errors) == 0

    if args.json:
        payload = {
            "ok": ok,
            "pool_path": str(args.pool),
            "holds_path": str(args.holds),
            "row_count": len(pool),
            "cpu_rows": sum(1 for r in pool if r.substrate == "cpu"),
            "gpu_rows": sum(1 for r in pool if r.substrate == "gpu"),
            "errors": errors,
            "check_region": args.check_region,
            "region_evaluations": region_evals,
            "selected_row_id": selected.id if isinstance(selected, GapFillerRow) else None,
        }
        print(json.dumps(payload, indent=2))
    else:
        if ok:
            print(f"POOL VALID: {len(pool)} rows ({sum(1 for r in pool if r.substrate == 'cpu')} CPU, {sum(1 for r in pool if r.substrate == 'gpu')} GPU)")
            if args.check_region:
                print(f"CHECK REGION {args.check_region}: {len(region_evals)} matching row(s), best={selected.id if isinstance(selected, GapFillerRow) else None}")
        else:
            for err in errors:
                print(f"ERROR: {err}", file=sys.stderr)

    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
