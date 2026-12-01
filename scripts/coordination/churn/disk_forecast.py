#!/usr/bin/env python3
"""LOOP-25: read-only disk forecast for the depth alarm.

Projects free space on /mnt/raid0/llm as:
    projected_free_gib = current_free_gib - committed_est_output_gib - overnight_growth_gib
where:
    - Active rows are collected from READY manifests (<flags>/ready/*.json) and ARMED rows in
      <flags>/FILLERS.md, excluding held, parked, stopped, superseded, ended/complete, and
      withdrawn/disabled/cancelled rows.
    - Active rows lacking an explicit est_output_GiB (or budget_gib) are counted explicitly in
      `unknown_est_count` and assigned a bounded conservative per-row default
      (`--unknown-default-gib`, default 1.0 GiB), while also reporting separate lower (conservative)
      and upper (known-only) projected free-space bounds.
    - Overnight growth is computed from the trailing window of <flags>/disk-trend.tsv
      (negative slope clamped to 0).

Exit codes:
    0  ok      — projected free space >= alarm_below_gib (floor_gib + margin_gib)
    1  alarm   — projected free space (or free after active rows) < alarm_below_gib
    3  unknown — cannot compute full forecast (e.g. missing/stale trend history) and active rows
                 alone did not already breach alarm_below_gib

Strictly read-only: writes nothing to disk.

Depth-alarm wiring example (e.g. ws58-ready-depth.sh):
    out=$(python3 scripts/coordination/churn/disk_forecast.py --format line)
    rc=$?
    if [ "$rc" -eq 1 ]; then
        # emit disk-forecast alarm to operator/codex channels with "$out"
    fi
"""
from __future__ import annotations

import argparse
import datetime as dt
import glob
import json
import math
import os
import re
import sys
from collections import Counter
from typing import Any

SCHEMA = "loop25.disk_forecast.v1"
DEFAULT_FLAGS = "/mnt/raid0/llm/tmp/compute-flags"
DEFAULT_DISK_PATH = "/mnt/raid0/llm"
DEFAULT_FLOOR_GIB = 150.0
DEFAULT_MARGIN_GIB = 0.0
DEFAULT_HORIZON_H = 10.0
DEFAULT_TREND_WINDOW_H = 12.0
DEFAULT_TREND_MIN_SPAN_H = 3.0
DEFAULT_UNKNOWN_ROW_GIB = 1.0
GIB = float(1 << 30)

EXIT_OK = 0
EXIT_ALARM = 1
EXIT_UNKNOWN = 3

EST_RE = re.compile(
    r"(?:^|[;\s])(?:est_output_GiB|estimated_output_GiB|budget_gib)\s*=\s*([^;\s]+)",
    re.IGNORECASE,
)
STOP_FILE_RE = re.compile(r"(?:^|[;\s])stop_file\s*=\s*([^;\s]+)", re.IGNORECASE)
NOTE_FLAG_RE = re.compile(
    r"(?:^|[;\s])(hold|held|parked|stopped|superseded|withdrawn|cancelled)\s*=\s*(1|true|yes)\b",
    re.IGNORECASE,
)

INACTIVE_STATUS_MAP = {
    "HELD": "held",
    "HOLD": "held",
    "PARKED": "parked",
    "STOPPED": "stopped",
    "SUPERSEDED": "superseded",
    "COMPLETE": "ended",
    "COMPLETED": "ended",
    "ENDED": "ended",
    "CANCELLED": "withdrawn",
    "CANCELED": "withdrawn",
    "WITHDRAWN": "withdrawn",
    "DISABLED": "withdrawn",
    "SKIPPED": "withdrawn",
}


def _parse_gib(value: Any) -> float | None:
    """Return finite non-negative float GiB, rejecting booleans and non-numeric values."""
    if isinstance(value, bool) or value is None:
        return None
    try:
        num = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(num) or num < 0.0:
        return None
    return num


def _parse_utc(ts: str) -> dt.datetime | None:
    """Parse an ISO-8601 UTC timestamp string (ending in Z or +00:00)."""
    if not isinstance(ts, str) or not ts:
        return None
    s = ts.strip()
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    try:
        parsed = dt.datetime.fromisoformat(s)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return None
    return parsed.astimezone(dt.UTC)


def _format_utc(moment: dt.datetime) -> str:
    return moment.astimezone(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _extract_est_from_notes(notes: str | None) -> float | None:
    if not isinstance(notes, str) or not notes:
        return None
    m = EST_RE.search(notes)
    return _parse_gib(m.group(1)) if m else None


def _extract_ready_est(manifest: dict[str, Any]) -> tuple[float | None, str | None]:
    """Extract output estimate from a READY manifest dict."""
    for key in ("est_output_GiB", "estimated_output_GiB", "est_output_gib", "budget_gib"):
        if key in manifest:
            val = _parse_gib(manifest.get(key))
            if val is not None:
                return val, key
    val = _extract_est_from_notes(manifest.get("notes"))
    if val is not None:
        return val, "notes"
    return None, None


def _filesystem_exclusion_reason(rid: str, flags: str) -> str | None:
    """Check marker files in <flags>/grants and <flags>/ready for an inactive row."""
    grants_dir = os.path.join(flags, "grants")
    ready_dir = os.path.join(flags, "ready")

    if os.path.exists(os.path.join(grants_dir, rid + ".complete")):
        return "ended"
    if os.path.exists(os.path.join(grants_dir, rid + ".ended")):
        return "ended"
    if os.path.exists(os.path.join(grants_dir, rid + ".stopped")):
        return "stopped"
    if os.path.exists(os.path.join(ready_dir, rid + ".stopped")):
        return "stopped"
    if os.path.exists(os.path.join(ready_dir, rid + ".hold")):
        return "held"
    if os.path.exists(os.path.join(ready_dir, rid + ".parked")):
        return "parked"
    if os.path.exists(os.path.join(ready_dir, rid + ".superseded")) or os.path.exists(
        os.path.join(grants_dir, rid + ".superseded")
    ):
        return "superseded"
    if os.path.exists(os.path.join(ready_dir, rid + ".disabled")) or os.path.exists(
        os.path.join(ready_dir, rid + ".withdrawn")
    ):
        return "withdrawn"
    return None


def _ready_exclusion_reason(
    rid: str,
    manifest: dict[str, Any],
    flags: str,
    superseded_ids: set[str],
) -> str | None:
    """Return exclusion reason if a READY manifest is inactive, else None."""
    if manifest.get("hold") or manifest.get("held"):
        return "held"
    if manifest.get("parked"):
        return "parked"
    if manifest.get("stopped"):
        return "stopped"
    if manifest.get("superseded") or rid in superseded_ids:
        return "superseded"
    if manifest.get("withdrawn") or manifest.get("disabled") or manifest.get("cancelled"):
        return "withdrawn"

    status_raw = manifest.get("status")
    if isinstance(status_raw, str):
        tok = status_raw.strip().upper().split()[0] if status_raw.strip() else ""
        if tok in INACTIVE_STATUS_MAP:
            return INACTIVE_STATUS_MAP[tok]

    fs_reason = _filesystem_exclusion_reason(rid, flags)
    if fs_reason is not None:
        return fs_reason

    stop_file = manifest.get("stop_file")
    if isinstance(stop_file, str) and stop_file and os.path.exists(stop_file):
        return "stopped"

    return None


def collect_ready_rows(
    flags: str,
) -> tuple[list[dict[str, Any]], Counter[str], set[str], set[str]]:
    """Collect active READY rows from <flags>/ready/*.json.

    Returns (active_rows, excluded_counts, superseded_ids, excluded_ids).
    """
    ready_dir = os.path.join(flags, "ready")
    paths = sorted(glob.glob(os.path.join(ready_dir, "*.json")))
    loaded: list[tuple[str, dict[str, Any]]] = []
    excluded_counts: Counter[str] = Counter()
    excluded_ids: set[str] = set()
    superseded_ids: set[str] = set()

    for path in paths:
        rid = os.path.basename(path)[:-5]
        try:
            with open(path, encoding="utf-8") as fh:
                manifest = json.load(fh)
        except (OSError, ValueError):
            excluded_counts["malformed"] += 1
            excluded_ids.add(rid)
            continue
        if not isinstance(manifest, dict):
            excluded_counts["malformed"] += 1
            excluded_ids.add(rid)
            continue
        loaded.append((rid, manifest))
        sup = manifest.get("supersedes")
        if isinstance(sup, str) and sup.strip():
            superseded_ids.add(sup.strip())
        elif isinstance(sup, list):
            for item in sup:
                if isinstance(item, str) and item.strip():
                    superseded_ids.add(item.strip())

    active: list[dict[str, Any]] = []
    for rid, manifest in loaded:
        reason = _ready_exclusion_reason(rid, manifest, flags, superseded_ids)
        if reason is not None:
            excluded_counts[reason] += 1
            excluded_ids.add(rid)
            continue
        est, est_source = _extract_ready_est(manifest)
        active.append(
            {
                "id": rid,
                "source": "ready",
                "est_gib": est,
                "est_source": est_source,
            }
        )
    return active, excluded_counts, superseded_ids, excluded_ids


def _armed_status_exclusion(status_cell: str) -> str | None:
    """Return exclusion reason if an ARMED status cell carries an inactive qualifier."""
    upper = status_cell.upper()
    tokens = re.findall(r"[A-Z]+", upper)
    if not tokens or tokens[0] != "ARMED":
        return "not_armed"
    for tok in tokens[1:]:
        if tok in INACTIVE_STATUS_MAP:
            return INACTIVE_STATUS_MAP[tok]
    return None


def _armed_notes_exclusion(notes: str) -> str | None:
    """Return exclusion reason if ARMED notes indicate a stop file or inactive flag."""
    flag_match = NOTE_FLAG_RE.search(notes)
    if flag_match:
        key = flag_match.group(1).upper()
        return INACTIVE_STATUS_MAP.get(key, key.lower())
    stop_match = STOP_FILE_RE.search(notes)
    if stop_match and os.path.exists(stop_match.group(1)):
        return "stopped"
    return None


def parse_armed_rows(
    text: str,
    flags: str,
    superseded_ids: set[str] | None = None,
    ready_excluded_ids: set[str] | None = None,
) -> tuple[list[dict[str, Any]], Counter[str]]:
    """Parse active ARMED rows from the 18-cell FILLERS.md table."""
    sup_ids = superseded_ids or set()
    excl_ids = ready_excluded_ids or set()
    active: list[dict[str, Any]] = []
    excluded_counts: Counter[str] = Counter()

    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 18:
            continue
        rid = cells[0]
        if not rid or rid == "filler-id" or rid.startswith("---"):
            continue

        status_excl = _armed_status_exclusion(cells[7])
        if status_excl == "not_armed":
            continue
        if status_excl is not None:
            excluded_counts[status_excl] += 1
            continue

        if rid in sup_ids:
            excluded_counts["superseded"] += 1
            continue
        if rid in excl_ids:
            excluded_counts["excluded_in_ready"] += 1
            continue

        fs_reason = _filesystem_exclusion_reason(rid, flags)
        if fs_reason is not None:
            excluded_counts[fs_reason] += 1
            continue

        notes_reason = _armed_notes_exclusion(cells[17])
        if notes_reason is not None:
            excluded_counts[notes_reason] += 1
            continue

        est = _extract_est_from_notes(cells[17])
        active.append(
            {
                "id": rid,
                "source": "FILLERS",
                "est_gib": est,
                "est_source": "notes" if est is not None else None,
            }
        )
    return active, excluded_counts


def collect_active_rows(
    flags: str,
    fillers_path: str | None = None,
) -> tuple[list[dict[str, Any]], dict[str, int], bool]:
    """Collect deduplicated active rows from READY manifests and FILLERS.md.

    Returns (rows, excluded_counts_dict, fillers_readable).
    """
    ready_rows, ready_excl, superseded_ids, ready_excl_ids = collect_ready_rows(flags)
    fp = fillers_path or os.path.join(flags, "FILLERS.md")
    armed_rows: list[dict[str, Any]] = []
    armed_excl: Counter[str] = Counter()
    fillers_readable = False
    try:
        with open(fp, encoding="utf-8") as fh:
            text = fh.read()
        fillers_readable = True
        armed_rows, armed_excl = parse_armed_rows(
            text,
            flags,
            superseded_ids=superseded_ids,
            ready_excluded_ids=ready_excl_ids,
        )
    except OSError:
        fillers_readable = False

    merged: dict[str, dict[str, Any]] = {}
    for row in armed_rows + ready_rows:
        rid = row["id"]
        if rid not in merged:
            merged[rid] = dict(row)
        else:
            prev = merged[rid]
            prev_est = prev["est_gib"]
            new_est = row["est_gib"]
            if new_est is not None and (prev_est is None or new_est > prev_est):
                prev["est_gib"] = new_est
                prev["est_source"] = row["est_source"]
            if prev["source"] != row["source"]:
                prev["source"] = "FILLERS+ready"

    total_excl = ready_excl + armed_excl
    return sorted(merged.values(), key=lambda r: r["id"]), dict(sorted(total_excl.items())), fillers_readable


def compute_drain_rate(
    trend_path: str,
    now: dt.datetime,
    window_h: float = DEFAULT_TREND_WINDOW_H,
    min_span_h: float = DEFAULT_TREND_MIN_SPAN_H,
) -> dict[str, Any]:
    """Compute GiB/h disk consumption rate over the trailing window from disk-trend.tsv.

    Positive rate = free space falling (disk usage growing).
    """
    all_pts: list[tuple[dt.datetime, float]] = []
    try:
        with open(trend_path, encoding="utf-8") as fh:
            for line in fh:
                parts = line.rstrip("\n").split("\t")
                if len(parts) < 2:
                    continue
                t = _parse_utc(parts[0])
                free = _parse_gib(parts[1])
                if t is None or free is None:
                    continue
                if t <= now:
                    all_pts.append((t, free))
    except OSError:
        return {
            "rate_gib_per_h": None,
            "status": "missing",
            "sample_count": 0,
            "span_h": None,
            "latest_sample_utc": None,
        }

    if not all_pts:
        return {
            "rate_gib_per_h": None,
            "status": "insufficient_samples",
            "sample_count": 0,
            "span_h": None,
            "latest_sample_utc": None,
        }

    all_pts.sort(key=lambda x: x[0])
    latest_utc = _format_utc(all_pts[-1][0])
    window_pts = [p for p in all_pts if 0.0 <= (now - p[0]).total_seconds() <= window_h * 3600.0]

    if not window_pts:
        return {
            "rate_gib_per_h": None,
            "status": "stale",
            "sample_count": 0,
            "span_h": None,
            "latest_sample_utc": latest_utc,
        }
    if len(window_pts) < 2:
        return {
            "rate_gib_per_h": None,
            "status": "insufficient_samples",
            "sample_count": len(window_pts),
            "span_h": 0.0,
            "latest_sample_utc": latest_utc,
        }

    span_h = (window_pts[-1][0] - window_pts[0][0]).total_seconds() / 3600.0
    if span_h < min_span_h:
        return {
            "rate_gib_per_h": None,
            "status": "short_span",
            "sample_count": len(window_pts),
            "span_h": round(span_h, 3),
            "latest_sample_utc": latest_utc,
        }

    rate = (window_pts[0][1] - window_pts[-1][1]) / span_h
    return {
        "rate_gib_per_h": rate,
        "status": "ok",
        "sample_count": len(window_pts),
        "span_h": round(span_h, 3),
        "latest_sample_utc": latest_utc,
    }


def compute_forecast(
    free_gib: float,
    rows: list[dict[str, Any]],
    trend: dict[str, Any],
    *,
    horizon_h: float = DEFAULT_HORIZON_H,
    floor_gib: float = DEFAULT_FLOOR_GIB,
    margin_gib: float = DEFAULT_MARGIN_GIB,
    unknown_default_gib: float = DEFAULT_UNKNOWN_ROW_GIB,
    excluded_counts: dict[str, int] | None = None,
    fillers_readable: bool = True,
    now: dt.datetime | None = None,
) -> dict[str, Any]:
    """Compute the disk forecast result dictionary from free space, active rows, and trend."""
    known = [r for r in rows if r.get("est_gib") is not None]
    unknown = [r["id"] for r in rows if r.get("est_gib") is None]

    known_sum = sum(float(r["est_gib"]) for r in known)
    unknown_assumed = len(unknown) * max(0.0, float(unknown_default_gib))
    committed = known_sum + unknown_assumed

    rate = trend.get("rate_gib_per_h")
    overnight_growth = None if rate is None else max(0.0, float(rate)) * max(0.0, float(horizon_h))

    free_after_lower = free_gib - committed
    free_after_upper = free_gib - known_sum

    if overnight_growth is not None:
        proj_lower = free_after_lower - overnight_growth
        proj_upper = free_after_upper - overnight_growth
        projected = proj_lower
    else:
        proj_lower = None
        proj_upper = None
        projected = None

    alarm_below = floor_gib + margin_gib
    if free_after_lower < alarm_below or (projected is not None and projected < alarm_below):
        status = "alarm"
        exit_code = EXIT_ALARM
        if projected is not None and projected < alarm_below:
            reason = (
                f"projected_free_gib ({projected:.1f}) < alarm_below_gib ({alarm_below:.1f})"
            )
        else:
            reason = (
                f"free_after_rows_lower_gib ({free_after_lower:.1f}) < alarm_below_gib ({alarm_below:.1f})"
            )
    elif projected is None:
        status = "unknown"
        exit_code = EXIT_UNKNOWN
        t_status = trend.get("status", "missing")
        latest = trend.get("latest_sample_utc")
        reason = f"disk-trend unavailable ({t_status}" + (f", latest={latest})" if latest else ")")
    else:
        status = "ok"
        exit_code = EXIT_OK
        reason = f"projected_free_gib ({projected:.1f}) >= alarm_below_gib ({alarm_below:.1f})"

    ts = _format_utc(now or dt.datetime.now(dt.UTC))
    return {
        "schema": SCHEMA,
        "timestamp_utc": ts,
        "status": status,
        "exit_code": exit_code,
        "reason": reason,
        "free_gib": round(free_gib, 2),
        "floor_gib": round(floor_gib, 2),
        "margin_gib": round(margin_gib, 2),
        "alarm_below_gib": round(alarm_below, 2),
        "active_row_count": len(rows),
        "known_est_count": len(known),
        "known_est_output_gib": round(known_sum, 2),
        "unknown_est_count": len(unknown),
        "unknown_est_ids": unknown[:50],
        "unknown_default_gib": round(unknown_default_gib, 2),
        "unknown_assumed_gib": round(unknown_assumed, 2),
        "committed_est_output_gib": round(committed, 2),
        "excluded_counts": excluded_counts or {},
        "fillers_readable": fillers_readable,
        "drain_rate_gib_per_h": None if rate is None else round(float(rate), 3),
        "trend_status": trend.get("status"),
        "trend_sample_count": trend.get("sample_count"),
        "trend_span_h": trend.get("span_h"),
        "trend_latest_utc": trend.get("latest_sample_utc"),
        "horizon_h": round(horizon_h, 2),
        "overnight_growth_gib": None if overnight_growth is None else round(overnight_growth, 2),
        "free_after_rows_lower_gib": round(free_after_lower, 2),
        "free_after_rows_upper_gib": round(free_after_upper, 2),
        "projected_free_lower_gib": None if proj_lower is None else round(proj_lower, 2),
        "projected_free_upper_gib": None if proj_upper is None else round(proj_upper, 2),
        "projected_free_gib": None if projected is None else round(projected, 2),
    }


def format_line(res: dict[str, Any]) -> str:
    """Format a compact single-line summary suitable for ready-depth.log or channel nudges."""
    proj = (
        f"{res['projected_free_gib']:.1f}GiB"
        if res["projected_free_gib"] is not None
        else "UNKNOWN"
    )
    proj_range = (
        f"[{res['projected_free_lower_gib']:.1f},{res['projected_free_upper_gib']:.1f}]GiB"
        if res["projected_free_lower_gib"] is not None
        else "UNKNOWN"
    )
    growth = (
        f"{res['overnight_growth_gib']:.1f}GiB"
        if res["overnight_growth_gib"] is not None
        else "UNKNOWN"
    )
    return (
        f"{res['timestamp_utc']} disk_forecast status={res['status'].upper()} "
        f"free={res['free_gib']:.1f}GiB active_rows={res['active_row_count']} "
        f"(known={res['known_est_count']}:{res['known_est_output_gib']:.1f}GiB, "
        f"unknown={res['unknown_est_count']}@{res['unknown_default_gib']:.1f}GiB) "
        f"overnight_growth={growth} horizon={res['horizon_h']:.0f}h "
        f"projected={proj} range={proj_range} alarm_below={res['alarm_below_gib']:.1f}GiB "
        f"reason=\"{res['reason']}\""
    )


def _statvfs_free_gib(path: str) -> float:
    st = os.statvfs(path)
    return (st.f_bavail * st.f_frsize) / GIB


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument(
        "--flags",
        default=os.environ.get("ROWFLOW_FLAGS", DEFAULT_FLAGS),
        help="Compute flags directory containing ready/, grants/, FILLERS.md, disk-trend.tsv",
    )
    ap.add_argument(
        "--path",
        default=os.environ.get("FILLER_DISK_PATH", DEFAULT_DISK_PATH),
        help="Filesystem path to check free space with statvfs",
    )
    ap.add_argument("--trend-file", help="Override path to disk-trend.tsv")
    ap.add_argument("--fillers-file", help="Override path to FILLERS.md")
    ap.add_argument("--free-gib", type=float, help="Override statvfs free GiB (tests / dry-runs)")
    ap.add_argument("--floor-gib", type=float, default=DEFAULT_FLOOR_GIB)
    ap.add_argument("--margin-gib", type=float, default=DEFAULT_MARGIN_GIB)
    ap.add_argument("--horizon-h", type=float, default=DEFAULT_HORIZON_H)
    ap.add_argument("--trend-window-h", type=float, default=DEFAULT_TREND_WINDOW_H)
    ap.add_argument("--trend-min-span-h", type=float, default=DEFAULT_TREND_MIN_SPAN_H)
    ap.add_argument("--unknown-default-gib", type=float, default=DEFAULT_UNKNOWN_ROW_GIB)
    ap.add_argument(
        "--rate-gib-per-h",
        type=float,
        help="Override drain rate in GiB/h instead of reading disk-trend.tsv",
    )
    ap.add_argument("--now", help="Override UTC ISO-8601 clock (e.g. 2026-12-01T20:00:00Z)")
    ap.add_argument(
        "--format",
        choices=("json", "line"),
        default="json",
        help="Output format (default: json)",
    )
    return ap


def main(argv: list[str] | None = None) -> int:
    ap = build_parser()
    args = ap.parse_args(argv)

    if args.now:
        now = _parse_utc(args.now)
        if now is None:
            print(
                json.dumps({"schema": SCHEMA, "status": "unknown", "reason": "invalid --now UTC timestamp"}),
            )
            return EXIT_UNKNOWN
    else:
        now = dt.datetime.now(dt.UTC)

    if args.free_gib is not None:
        free_gib = args.free_gib
    else:
        try:
            free_gib = _statvfs_free_gib(args.path)
        except OSError as exc:
            print(
                json.dumps(
                    {
                        "schema": SCHEMA,
                        "timestamp_utc": _format_utc(now),
                        "status": "unknown",
                        "exit_code": EXIT_UNKNOWN,
                        "reason": f"statvfs failed for {args.path}: {exc}",
                    }
                )
            )
            return EXIT_UNKNOWN

    ready_dir = os.path.join(args.flags, "ready")
    fillers_path = args.fillers_file or os.path.join(args.flags, "FILLERS.md")
    if not os.path.isdir(ready_dir) and not os.path.exists(fillers_path):
        print(
            json.dumps(
                {
                    "schema": SCHEMA,
                    "timestamp_utc": _format_utc(now),
                    "status": "unknown",
                    "exit_code": EXIT_UNKNOWN,
                    "reason": f"neither ready/ nor FILLERS.md found under {args.flags}",
                }
            )
        )
        return EXIT_UNKNOWN

    rows, excluded_counts, fillers_readable = collect_active_rows(args.flags, fillers_path)

    if args.rate_gib_per_h is not None:
        trend = {
            "rate_gib_per_h": args.rate_gib_per_h,
            "status": "override",
            "sample_count": None,
            "span_h": None,
            "latest_sample_utc": None,
        }
    else:
        trend_path = args.trend_file or os.path.join(args.flags, "disk-trend.tsv")
        trend = compute_drain_rate(
            trend_path,
            now,
            window_h=args.trend_window_h,
            min_span_h=args.trend_min_span_h,
        )

    res = compute_forecast(
        free_gib,
        rows,
        trend,
        horizon_h=args.horizon_h,
        floor_gib=args.floor_gib,
        margin_gib=args.margin_gib,
        unknown_default_gib=args.unknown_default_gib,
        excluded_counts=excluded_counts,
        fillers_readable=fillers_readable,
        now=now,
    )

    if args.format == "line":
        print(format_line(res))
    else:
        print(json.dumps(res, indent=2, sort_keys=True))
    return int(res["exit_code"])


if __name__ == "__main__":
    sys.exit(main())
