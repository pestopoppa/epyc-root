#!/usr/bin/env python3
"""NI-IDLE-REFILL-WATCHER: zero-token owner nudge for idle bins with READY rows.

Reads the calendar keeper's log (`SNAPSHOT` + `IDLE-WHY` lines) and active READY
manifests (`<flags>/ready/*.json`), tracks per-bin idle duration in a small JSON
state file (`--state-path`), and resets a bin's timer whenever the bin becomes
busy, READY rows clear, or admission is suppressed (e.g., `HOLD-ADMISSIONS` or
an active `DRAIN`).

When a bin stays idle with matching READY rows past `--grace-s` (default 600 s)
and `--cooldown-s` (default 1800 s) has elapsed since the previous nudge for
that bin, emits a zero-token owner nudge:
  1. Atomic flag file: `<flag-dir>/idle-refill-<bin>.nudge`
  2. Structured `session_bus.msg.v1` message (`kind="nudge"`) appended to
     `--bus-inbox` (or printed as stdout JSON in `--dry-run` mode).

Properties:
  - Pure Python stdlib only, zero LLM calls, zero GPU use.
  - Fail-closed on malformed state files (exit code 2; writes nothing).
  - Idempotent across repeated ticks within `--cooldown-s`.
  - `--dry-run` is strictly read-only (writes no flag files, bus lines, or state).
"""
from __future__ import annotations

import argparse
import datetime as dt
import glob
import hashlib
import json
import math
import os
import re
import sys
import time
from pathlib import Path
from typing import Any

try:  # POSIX file locking for safe concurrent bus inbox appends
    import fcntl
except ImportError:  # pragma: no cover - non-POSIX
    fcntl = None  # type: ignore[assignment]

STATE_SCHEMA = "idle_refill_watcher.state.v1"
NUDGE_SCHEMA = "idle_refill_watcher.nudge.v1"
REPORT_SCHEMA = "idle_refill_watcher.report.v1"
BUS_MSG_SCHEMA = "session_bus.msg.v1"

DEFAULT_FLAGS = "/mnt/raid0/llm/tmp/compute-flags"
DEFAULT_BUS_ROOT = os.environ.get("EPYC_BUS_ROOT", "/workspace/coordination/session-bus")
DEFAULT_KEEPER_LOG_NAME = "ws58-calendar-keeper.log"
DEFAULT_STATE_NAME = "idle-refill-watcher.state.json"
DEFAULT_OWNER = "pipeline-mgmt"
DEFAULT_FROM_AGENT = "rowflow-keeper"
DEFAULT_BINS = ("q0", "q1", "q2", "q3", "gpu-quiet")
DEFAULT_GRACE_S = 600.0
DEFAULT_COOLDOWN_S = 1800.0
DEFAULT_BUSY_UTIL_PCT = 20.0
LOG_TAIL_BYTES = 600_000

EXIT_OK = 0
EXIT_STATE_ERROR = 2

TS_RE = re.compile(r"^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ) ")
UTIL_RE = re.compile(r"\b(q[0-3]|gpu)=(\d+(?:\.\d+)?)%")
IDLE_WHY_BIN_RE = re.compile(r"^IDLE-WHY\s+([A-Za-z0-9_.-]+)(?:\s+free=\S+)?\s*:\s*(.*)$")
DRAIN_RE = re.compile(r"draining for (\S+) (\S+) until (\d\d):(\d\d)Z")
REGION_TOKEN_RE = re.compile(r"\b(q[0-3]|gpu-quiet|mi210)\b")

INACTIVE_STATUSES = frozenset(
    {
        "HELD",
        "HOLD",
        "PARKED",
        "STOPPED",
        "SUPERSEDED",
        "COMPLETE",
        "COMPLETED",
        "ENDED",
        "CANCELLED",
        "CANCELED",
        "WITHDRAWN",
        "DISABLED",
        "SKIPPED",
    }
)


class StateError(RuntimeError):
    """Raised when the persisted watcher state file is malformed or unreadable."""


def _utc_iso(epoch_s: float) -> str:
    return dt.datetime.fromtimestamp(epoch_s, tz=dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse_utc(ts: str) -> float | None:
    if not isinstance(ts, str) or not ts.strip():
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
    return parsed.astimezone(dt.UTC).timestamp()


def _parse_now(raw: str | None) -> float:
    if raw is None:
        return time.time()
    parsed = _parse_utc(raw)
    if parsed is not None:
        return parsed
    try:
        val = float(raw)
    except ValueError as exc:
        raise ValueError(f"invalid --now timestamp: {raw!r}") from exc
    if not math.isfinite(val) or val < 0.0:
        raise ValueError(f"invalid --now timestamp: {raw!r}")
    return val


def _util_key(bin_name: str) -> str:
    return "gpu" if bin_name == "gpu-quiet" else bin_name


def _sanitize_bin_filename(bin_name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_.-]", "_", bin_name)
    if not cleaned or cleaned in (".", ".."):
        raise ValueError(f"invalid bin name: {bin_name!r}")
    return cleaned


# --------------------------------------------------------------------------- log parsing


def read_keeper_log(path: str | Path, max_bytes: int = LOG_TAIL_BYTES) -> str:
    """Read the trailing `max_bytes` of the keeper log; empty string if missing."""
    try:
        with open(path, "rb") as fh:
            fh.seek(0, os.SEEK_END)
            size = fh.tell()
            fh.seek(max(0, size - max_bytes))
            return fh.read().decode("utf-8", errors="replace")
    except OSError:
        return ""


def parse_keeper_log(text: str) -> tuple[list[dict[str, Any]], dict[str, tuple[float, str]]]:
    """Parse keeper log lines into (snapshots_oldest_first, latest_idle_why_by_bin).

    Each snapshot dict has:
      - t: float epoch seconds
      - free: set[str]
      - busy: list[str]
      - cands: int
      - util: dict[str, float]
    """
    snapshots: list[dict[str, Any]] = []
    idle_why: dict[str, tuple[float, str]] = {}

    for line in (text or "").splitlines():
        m_ts = TS_RE.match(line)
        if not m_ts:
            continue
        ts_val = _parse_utc(m_ts.group(1))
        if ts_val is None:
            continue
        body = line[m_ts.end() :]
        if body.startswith("SNAPSHOT "):
            kv: dict[str, str] = {}
            for tok in body.split():
                if "=" in tok:
                    k, v = tok.split("=", 1)
                    kv.setdefault(k, v)
            free_raw = kv.get("free", "")
            free_set = {x for x in free_raw.split(",") if x and x != "-"}
            busy_raw = kv.get("busy", "")
            busy_list = [x for x in busy_raw.split(",") if x and x != "-"]
            try:
                cands = int(kv.get("cands", "0") or 0)
            except ValueError:
                cands = 0
            util = {k: float(v) for k, v in UTIL_RE.findall(body)}
            snapshots.append(
                {
                    "t": ts_val,
                    "free": free_set,
                    "busy": busy_list,
                    "cands": cands,
                    "util": util,
                }
            )
        elif body.startswith("IDLE-WHY "):
            m_why = IDLE_WHY_BIN_RE.match(body)
            if m_why:
                bin_name = m_why.group(1).strip()
                idle_why[bin_name] = (ts_val, line)

    return snapshots, idle_why


def active_drain(line: str, line_t: float, now: float) -> dict[str, str] | None:
    """Return drain metadata when an IDLE-WHY line indicates an active future drain."""
    m = DRAIN_RE.search(line or "")
    if not m or not line_t:
        return None
    base = dt.datetime.fromtimestamp(line_t, tz=dt.UTC)
    until = base.replace(
        hour=int(m.group(3)), minute=int(m.group(4)), second=0, microsecond=0
    ).timestamp()
    if until < line_t - 43200:
        until += 86400
    if until < now:
        return None
    return {
        "shape": m.group(1),
        "row": m.group(2),
        "until": dt.datetime.fromtimestamp(until, tz=dt.UTC).strftime("%H:%MZ"),
    }


def is_bin_idle(
    snapshot: dict[str, Any],
    bin_name: str,
    busy_util_pct: float = DEFAULT_BUSY_UTIL_PCT,
) -> bool:
    """Return True iff `bin_name` is free and below `busy_util_pct` in `snapshot`."""
    if bin_name not in snapshot.get("free", ()):
        return False
    for entry in snapshot.get("busy", ()):
        if entry.startswith(bin_name + ":"):
            return False
    util_val = float((snapshot.get("util") or {}).get(_util_key(bin_name), 0.0))
    return util_val < busy_util_pct


# --------------------------------------------------------------------------- READY manifests


def _collect_superseded_ids(manifests: list[dict[str, Any]]) -> set[str]:
    superseded: set[str] = set()
    for manifest in manifests:
        raw = manifest.get("supersedes")
        if isinstance(raw, str) and raw.strip():
            superseded.add(raw.strip())
        elif isinstance(raw, list):
            for item in raw:
                if isinstance(item, str) and item.strip():
                    superseded.add(item.strip())
    return superseded


def _manifest_inactive(
    rid: str,
    manifest: dict[str, Any],
    ready_dir: str,
    grants_dir: str,
    superseded_ids: set[str],
) -> bool:
    if rid in superseded_ids:
        return True
    if manifest.get("hold") or manifest.get("held") or manifest.get("parked") or manifest.get("stopped"):
        return True
    status = str(manifest.get("status") or "").strip().upper()
    if status in INACTIVE_STATUSES:
        return True

    grant_markers = (".json", ".complete", ".ended", ".stopped", ".superseded")
    for suffix in grant_markers:
        if os.path.exists(os.path.join(grants_dir, rid + suffix)):
            return True

    ready_markers = (".stopped", ".hold", ".parked", ".superseded", ".disabled", ".withdrawn")
    for suffix in ready_markers:
        if os.path.exists(os.path.join(ready_dir, rid + suffix)):
            return True

    return False


def load_ready_manifests(ready_dir: str | Path, grants_dir: str | Path) -> list[dict[str, Any]]:
    """Load active, ungranted READY row manifests from `ready_dir`."""
    ready_str = str(ready_dir)
    grants_str = str(grants_dir)
    if not os.path.isdir(ready_str):
        return []

    raw_rows: list[tuple[str, dict[str, Any]]] = []
    for path in sorted(glob.glob(os.path.join(ready_str, "*.json"))):
        base = os.path.basename(path)
        if base.startswith("."):
            continue
        try:
            with open(path, encoding="utf-8") as fh:
                doc = json.load(fh)
        except (OSError, ValueError):
            continue
        if not isinstance(doc, dict):
            continue
        rid = str(doc.get("id") or base.removesuffix(".json")).strip()
        if not rid:
            continue
        raw_rows.append((rid, doc))

    superseded_ids = _collect_superseded_ids([doc for _, doc in raw_rows])
    active: list[dict[str, Any]] = []
    for rid, doc in raw_rows:
        if _manifest_inactive(rid, doc, ready_str, grants_str, superseded_ids):
            continue
        row = dict(doc)
        row["id"] = rid
        active.append(row)
    return active


def ready_rows_for_bin(bin_name: str, manifests: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return READY manifests compatible with `bin_name`."""
    matched: list[dict[str, Any]] = []
    for row in manifests:
        shape = str(row.get("shape") or "").strip().lower()
        lane = str(row.get("lane") or "").strip().lower()
        regions_raw = row.get("regions")
        if isinstance(regions_raw, list):
            regions_str = ",".join(str(x) for x in regions_raw).lower()
        else:
            regions_str = str(regions_raw or "").strip().lower()

        explicit = set(REGION_TOKEN_RE.findall(regions_str))
        if "mi210" in explicit:
            explicit.add("gpu-quiet")
            explicit.discard("mi210")

        if explicit and "any-cpu-quarter" not in regions_str:
            if bin_name in explicit:
                matched.append(row)
            continue

        if bin_name == "gpu-quiet":
            if "gpu" in shape or shape == "quiet-host" or lane == "gpu" or "gpu" in regions_str:
                matched.append(row)
        elif shape == "half-gpu":
            if bin_name in ("q0", "q1"):
                matched.append(row)
        elif shape == "half-cpu" or shape.startswith("multi-quarter"):
            # q1 hosts PCIe-local MI210 threads; half-cpu and multi-quarter use clean quarters q0,q2,q3.
            if bin_name in ("q0", "q2", "q3"):
                matched.append(row)
        elif "gpu" not in shape and lane != "gpu" and bin_name in ("q0", "q1", "q2", "q3"):
            matched.append(row)
    return matched


def admission_suppression(flags_dir: str | Path) -> str | None:
    """Return suppression reason when global admission is intentionally held."""
    if os.path.exists(os.path.join(str(flags_dir), "HOLD-ADMISSIONS")):
        return "HOLD-ADMISSIONS present"
    if os.path.exists(os.path.join(str(flags_dir), "DISK-PAUSE")):
        return "DISK-PAUSE present"
    return None


# --------------------------------------------------------------------------- state persistence


def _empty_state() -> dict[str, Any]:
    return {"schema": STATE_SCHEMA, "updated_at": None, "bins": {}}


def _validate_optional_number(val: Any, field: str) -> float | None:
    if val is None:
        return None
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise StateError(f"state field {field!r} must be number or null, got {type(val).__name__}")
    fval = float(val)
    if not math.isfinite(fval) or fval < 0.0:
        raise StateError(f"state field {field!r} must be finite non-negative, got {val!r}")
    return fval


def load_state(state_path: str | Path) -> dict[str, Any]:
    """Load and strictly validate watcher state; fail-closed on malformed files."""
    p = Path(state_path)
    if not p.exists():
        return _empty_state()
    try:
        raw = p.read_text(encoding="utf-8")
    except OSError as exc:
        raise StateError(f"cannot read state file {p}: {exc}") from exc
    try:
        data = json.loads(raw)
    except ValueError as exc:
        raise StateError(f"malformed JSON in state file {p}: {exc}") from exc

    if not isinstance(data, dict):
        raise StateError(f"state file {p}: top-level value must be a JSON object")
    if data.get("schema") != STATE_SCHEMA:
        raise StateError(
            f"state file {p}: unexpected schema {data.get('schema')!r} (expected {STATE_SCHEMA!r})"
        )
    bins = data.get("bins")
    if not isinstance(bins, dict):
        raise StateError(f"state file {p}: 'bins' must be a JSON object")

    validated_bins: dict[str, dict[str, Any]] = {}
    for bin_name, entry in bins.items():
        if not isinstance(bin_name, str) or not bin_name:
            raise StateError(f"state file {p}: invalid bin key {bin_name!r}")
        if not isinstance(entry, dict):
            raise StateError(f"state file {p}: bin {bin_name!r} entry must be an object")
        idle_since = _validate_optional_number(entry.get("idle_since"), f"bins.{bin_name}.idle_since")
        last_seen = _validate_optional_number(entry.get("last_seen"), f"bins.{bin_name}.last_seen")
        last_nudge_at = _validate_optional_number(
            entry.get("last_nudge_at"), f"bins.{bin_name}.last_nudge_at"
        )
        nudge_count = entry.get("nudge_count", 0)
        if isinstance(nudge_count, bool) or not isinstance(nudge_count, int) or nudge_count < 0:
            raise StateError(
                f"state file {p}: bins.{bin_name}.nudge_count must be non-negative int"
            )
        last_ready_ids = entry.get("last_ready_ids", [])
        if not isinstance(last_ready_ids, list) or not all(
            isinstance(x, str) for x in last_ready_ids
        ):
            raise StateError(f"state file {p}: bins.{bin_name}.last_ready_ids must be list[str]")
        last_idle_why = entry.get("last_idle_why", "")
        if not isinstance(last_idle_why, str):
            raise StateError(f"state file {p}: bins.{bin_name}.last_idle_why must be str")
        validated_bins[bin_name] = {
            "idle_since": idle_since,
            "last_seen": last_seen,
            "last_nudge_at": last_nudge_at,
            "nudge_count": nudge_count,
            "last_ready_ids": list(last_ready_ids),
            "last_idle_why": last_idle_why,
        }

    return {
        "schema": STATE_SCHEMA,
        "updated_at": data.get("updated_at"),
        "bins": validated_bins,
    }


def write_json_atomic(path: str | Path, payload: dict[str, Any]) -> None:
    """Atomically write JSON via per-pid temp file + os.replace (preserving symlinks)."""
    target = Path(path)
    if target.is_symlink():
        target = target.resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_name(f".{target.name}.{os.getpid()}.tmp")
    encoded = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(encoded)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, target)


def append_bus_jsonl(path: str | Path, msg: dict[str, Any]) -> None:
    """Append one compact JSONL `session_bus.msg.v1` record with exclusive flock."""
    target = Path(path)
    if target.is_symlink():
        target = target.resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(msg, sort_keys=True) + "\n"
    with open(target, "a", encoding="utf-8") as fh:
        if fcntl is not None:
            fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
        try:
            fh.write(line)
            fh.flush()
        finally:
            if fcntl is not None:
                fcntl.flock(fh.fileno(), fcntl.LOCK_UN)


# --------------------------------------------------------------------------- message & flag builders


def build_bus_message(
    *,
    bin_name: str,
    owner: str,
    from_agent: str,
    now: float,
    idle_s: float,
    grace_s: float,
    cooldown_s: float,
    ready_ids: list[str],
    ready_count: int,
    idle_why_line: str,
    flag_path: str,
) -> dict[str, Any]:
    """Construct a schema-valid `session_bus.msg.v1` nudge message."""
    ts_iso = _utc_iso(now)
    compact_utc = ts_iso.replace("-", "").replace(":", "")
    digest = hashlib.sha256(
        f"idle-refill|{bin_name}|{ts_iso}|{','.join(ready_ids[:5])}".encode()
    ).hexdigest()
    seq = int(digest[:8], 16)
    msg_id = f"msg-{compact_utc}-{seq}-{from_agent}"
    summary = (
        f"bin {bin_name} idle {round(idle_s)}s (>= {round(grace_s)}s) "
        f"with {ready_count} READY row(s): {', '.join(ready_ids[:5])}"
    )
    return {
        "schema_version": BUS_MSG_SCHEMA,
        "id": msg_id,
        "ts": ts_iso,
        "from": from_agent,
        "to": owner,
        "assignee": owner,
        "action_required": True,
        "priority": "P2",
        "kind": "nudge",
        "task_id": f"idle-refill-{bin_name}",
        "payload": {
            "schema": NUDGE_SCHEMA,
            "bin": bin_name,
            "idle_s": round(idle_s, 1),
            "grace_s": round(grace_s, 1),
            "cooldown_s": round(cooldown_s, 1),
            "ready_count": ready_count,
            "ready_ids": ready_ids[:10],
            "idle_why": idle_why_line,
            "flag_file": flag_path,
            "summary": summary,
        },
    }


def build_flag_payload(
    *,
    bin_name: str,
    owner: str,
    now: float,
    idle_s: float,
    grace_s: float,
    cooldown_s: float,
    ready_ids: list[str],
    ready_count: int,
    idle_why_line: str,
    bus_msg_id: str,
) -> dict[str, Any]:
    """Construct the JSON payload for `<flag-dir>/idle-refill-<bin>.nudge`."""
    return {
        "schema": NUDGE_SCHEMA,
        "ts": _utc_iso(now),
        "bin": bin_name,
        "owner": owner,
        "idle_s": round(idle_s, 1),
        "grace_s": round(grace_s, 1),
        "cooldown_s": round(cooldown_s, 1),
        "ready_count": ready_count,
        "ready_ids": ready_ids[:10],
        "idle_why": idle_why_line,
        "bus_msg_id": bus_msg_id,
        "summary": (
            f"bin {bin_name} idle {round(idle_s)}s (>= {round(grace_s)}s) "
            f"with {ready_count} READY row(s): {', '.join(ready_ids[:5])}"
        ),
    }


# --------------------------------------------------------------------------- core evaluator


def evaluate_tick(
    *,
    snapshots: list[dict[str, Any]],
    idle_why: dict[str, tuple[float, str]],
    ready_manifests: list[dict[str, Any]],
    state: dict[str, Any],
    bins: tuple[str, ...] = DEFAULT_BINS,
    now: float,
    grace_s: float = DEFAULT_GRACE_S,
    cooldown_s: float = DEFAULT_COOLDOWN_S,
    busy_util_pct: float = DEFAULT_BUSY_UTIL_PCT,
    owner: str = DEFAULT_OWNER,
    from_agent: str = DEFAULT_FROM_AGENT,
    flag_dir: str | Path = DEFAULT_FLAGS,
    global_suppression: str | None = None,
) -> tuple[dict[str, Any], list[dict[str, Any]], dict[str, Any]]:
    """Pure evaluation of one watcher tick.

    Returns `(next_state, nudges_to_emit, bin_statuses)`.
    Does not perform any filesystem I/O.
    """
    next_bins: dict[str, dict[str, Any]] = {
        k: dict(v) for k, v in (state.get("bins") or {}).items()
    }
    nudges: list[dict[str, Any]] = []
    bin_statuses: dict[str, Any] = {}

    if not snapshots:
        next_state = {
            "schema": STATE_SCHEMA,
            "updated_at": _utc_iso(now),
            "bins": next_bins,
        }
        return next_state, nudges, bin_statuses

    latest = snapshots[-1]

    for bin_name in bins:
        prev = next_bins.get(bin_name) or {
            "idle_since": None,
            "last_seen": None,
            "last_nudge_at": None,
            "nudge_count": 0,
            "last_ready_ids": [],
            "last_idle_why": "",
        }
        entry = dict(prev)
        entry["last_seen"] = now

        idle_now = is_bin_idle(latest, bin_name, busy_util_pct=busy_util_pct)
        matching = ready_rows_for_bin(bin_name, ready_manifests)
        ready_ids = [str(r["id"]) for r in matching]
        why_t, why_line = idle_why.get(bin_name, (0.0, ""))

        suppression = global_suppression
        if suppression is None and idle_now and why_line:
            dr = active_drain(why_line, why_t, now)
            if dr is not None:
                suppression = f"active drain for {dr['shape']} {dr['row']} until {dr['until']}"

        if not idle_now:
            entry["idle_since"] = None
            entry["last_ready_ids"] = []
            entry["last_idle_why"] = ""
            next_bins[bin_name] = entry
            bin_statuses[bin_name] = {
                "state": "busy",
                "idle_s": 0.0,
                "ready_count": len(ready_ids),
                "nudge": False,
            }
            continue

        if not ready_ids:
            entry["idle_since"] = None
            entry["last_ready_ids"] = []
            entry["last_idle_why"] = why_line
            next_bins[bin_name] = entry
            bin_statuses[bin_name] = {
                "state": "idle_no_ready",
                "idle_s": 0.0,
                "ready_count": 0,
                "nudge": False,
            }
            continue

        if suppression is not None:
            entry["idle_since"] = None
            entry["last_ready_ids"] = ready_ids[:10]
            entry["last_idle_why"] = why_line
            next_bins[bin_name] = entry
            bin_statuses[bin_name] = {
                "state": "suppressed",
                "suppression": suppression,
                "idle_s": 0.0,
                "ready_count": len(ready_ids),
                "nudge": False,
            }
            continue

        if entry["idle_since"] is None:
            entry["idle_since"] = now
        idle_s = max(0.0, now - float(entry["idle_since"]))
        entry["last_ready_ids"] = ready_ids[:10]
        entry["last_idle_why"] = why_line

        last_nudge_at = entry.get("last_nudge_at")
        cooldown_elapsed = last_nudge_at is None or (now - float(last_nudge_at)) >= cooldown_s
        should_nudge = idle_s >= grace_s and cooldown_elapsed

        if should_nudge:
            safe_bin = _sanitize_bin_filename(bin_name)
            flag_path = os.path.join(str(flag_dir), f"idle-refill-{safe_bin}.nudge")
            bus_msg = build_bus_message(
                bin_name=bin_name,
                owner=owner,
                from_agent=from_agent,
                now=now,
                idle_s=idle_s,
                grace_s=grace_s,
                cooldown_s=cooldown_s,
                ready_ids=ready_ids,
                ready_count=len(ready_ids),
                idle_why_line=why_line,
                flag_path=flag_path,
            )
            flag_payload = build_flag_payload(
                bin_name=bin_name,
                owner=owner,
                now=now,
                idle_s=idle_s,
                grace_s=grace_s,
                cooldown_s=cooldown_s,
                ready_ids=ready_ids,
                ready_count=len(ready_ids),
                idle_why_line=why_line,
                bus_msg_id=bus_msg["id"],
            )
            entry["last_nudge_at"] = now
            entry["nudge_count"] = int(entry.get("nudge_count", 0)) + 1
            nudges.append(
                {
                    "bin": bin_name,
                    "flag_path": flag_path,
                    "flag_payload": flag_payload,
                    "bus_message": bus_msg,
                }
            )
            bin_statuses[bin_name] = {
                "state": "nudge",
                "idle_s": round(idle_s, 1),
                "ready_count": len(ready_ids),
                "nudge": True,
                "flag_path": flag_path,
                "bus_msg_id": bus_msg["id"],
            }
        else:
            reason = "cooldown" if idle_s >= grace_s else "grace_pending"
            bin_statuses[bin_name] = {
                "state": reason,
                "idle_s": round(idle_s, 1),
                "ready_count": len(ready_ids),
                "nudge": False,
            }

        next_bins[bin_name] = entry

    next_state = {
        "schema": STATE_SCHEMA,
        "updated_at": _utc_iso(now),
        "bins": next_bins,
    }
    return next_state, nudges, bin_statuses


def run_once(
    *,
    flags_dir: str | Path = DEFAULT_FLAGS,
    keeper_log: str | Path | None = None,
    ready_dir: str | Path | None = None,
    grants_dir: str | Path | None = None,
    flag_dir: str | Path | None = None,
    state_path: str | Path | None = None,
    bus_inbox: str | Path | None = None,
    owner: str = DEFAULT_OWNER,
    from_agent: str = DEFAULT_FROM_AGENT,
    bins: tuple[str, ...] = DEFAULT_BINS,
    grace_s: float = DEFAULT_GRACE_S,
    cooldown_s: float = DEFAULT_COOLDOWN_S,
    busy_util_pct: float = DEFAULT_BUSY_UTIL_PCT,
    now: float | None = None,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Execute one watcher pass; fail-closed on malformed state."""
    flags_str = str(flags_dir)
    keeper_log_path = str(keeper_log or os.path.join(flags_str, DEFAULT_KEEPER_LOG_NAME))
    ready_dir_path = str(ready_dir or os.path.join(flags_str, "ready"))
    grants_dir_path = str(grants_dir or os.path.join(flags_str, "grants"))
    flag_dir_path = str(flag_dir or flags_str)
    state_file_path = str(state_path or os.path.join(flags_str, DEFAULT_STATE_NAME))
    resolved_now = time.time() if now is None else float(now)

    # Fail closed on malformed persisted state before doing anything else.
    state = load_state(state_file_path)

    log_text = read_keeper_log(keeper_log_path)
    snapshots, idle_why = parse_keeper_log(log_text)
    ready_manifests = load_ready_manifests(ready_dir_path, grants_dir_path)
    suppression = admission_suppression(flags_str)

    next_state, nudges, bin_statuses = evaluate_tick(
        snapshots=snapshots,
        idle_why=idle_why,
        ready_manifests=ready_manifests,
        state=state,
        bins=bins,
        now=resolved_now,
        grace_s=grace_s,
        cooldown_s=cooldown_s,
        busy_util_pct=busy_util_pct,
        owner=owner,
        from_agent=from_agent,
        flag_dir=flag_dir_path,
        global_suppression=suppression,
    )

    bus_inbox_str = str(bus_inbox) if bus_inbox else None
    if not dry_run:
        for nudge in nudges:
            write_json_atomic(nudge["flag_path"], nudge["flag_payload"])
            if bus_inbox_str:
                append_bus_jsonl(bus_inbox_str, nudge["bus_message"])
        write_json_atomic(state_file_path, next_state)

    return {
        "schema": REPORT_SCHEMA,
        "ts": _utc_iso(resolved_now),
        "dry_run": dry_run,
        "status": "no_snapshot" if not snapshots else "ok",
        "flags_dir": flags_str,
        "keeper_log": keeper_log_path,
        "state_path": state_file_path,
        "flag_dir": flag_dir_path,
        "bus_inbox": bus_inbox_str,
        "owner": owner,
        "from_agent": from_agent,
        "grace_s": grace_s,
        "cooldown_s": cooldown_s,
        "ready_total": len(ready_manifests),
        "snapshot_ts": _utc_iso(snapshots[-1]["t"]) if snapshots else None,
        "global_suppression": suppression,
        "bins": bin_statuses,
        "nudges": nudges,
        "nudge_count": len(nudges),
    }


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="NI-IDLE-REFILL-WATCHER: zero-token owner nudge for idle bins with READY rows."
    )
    p.add_argument("--flags", default=DEFAULT_FLAGS, help="Compute-flags directory")
    p.add_argument("--keeper-log", default=None, help="Path to ws58-calendar-keeper.log")
    p.add_argument("--ready-dir", default=None, help="Path to READY manifests directory")
    p.add_argument("--grants-dir", default=None, help="Path to grants directory")
    p.add_argument("--flag-dir", default=None, help="Output directory for idle-refill-<bin>.nudge")
    p.add_argument("--state-path", default=None, help="JSON state file for per-bin idle tracking")
    p.add_argument(
        "--bus-inbox",
        default=None,
        help="JSONL bus inbox path to append session_bus.msg.v1 nudge messages",
    )
    p.add_argument("--owner", default=DEFAULT_OWNER, help="Target owner roster id")
    p.add_argument("--from-agent", default=DEFAULT_FROM_AGENT, help="Sender roster id")
    p.add_argument(
        "--bins",
        default=",".join(DEFAULT_BINS),
        help="Comma-separated list of bins to monitor",
    )
    p.add_argument(
        "--grace-s",
        type=float,
        default=DEFAULT_GRACE_S,
        help="Grace period in seconds before nudging an idle bin with READY rows",
    )
    p.add_argument(
        "--cooldown-s",
        type=float,
        default=DEFAULT_COOLDOWN_S,
        help="Cooldown in seconds between nudges for the same bin",
    )
    p.add_argument(
        "--busy-util-pct",
        type=float,
        default=DEFAULT_BUSY_UTIL_PCT,
        help="Snapshot utilization %% at or above which a bin counts as busy",
    )
    p.add_argument(
        "--now",
        default=None,
        help="Optional UTC ISO-8601 timestamp or epoch seconds override",
    )
    p.add_argument(
        "--dry-run",
        action="store_true",
        help="Read-only mode: write no flags, bus messages, or state; emit stdout JSON",
    )
    p.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON report to stdout",
    )
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv)
    if args.grace_s < 0 or args.cooldown_s < 0:
        print("error: --grace-s and --cooldown-s must be non-negative", file=sys.stderr)
        return EXIT_STATE_ERROR
    bins = tuple(b.strip() for b in args.bins.split(",") if b.strip())
    if not bins:
        print("error: --bins must specify at least one bin", file=sys.stderr)
        return EXIT_STATE_ERROR
    try:
        now_val = _parse_now(args.now)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return EXIT_STATE_ERROR

    try:
        report = run_once(
            flags_dir=args.flags,
            keeper_log=args.keeper_log,
            ready_dir=args.ready_dir,
            grants_dir=args.grants_dir,
            flag_dir=args.flag_dir,
            state_path=args.state_path,
            bus_inbox=args.bus_inbox,
            owner=args.owner,
            from_agent=args.from_agent,
            bins=bins,
            grace_s=args.grace_s,
            cooldown_s=args.cooldown_s,
            busy_util_pct=args.busy_util_pct,
            now=now_val,
            dry_run=args.dry_run,
        )
    except StateError as exc:
        err_payload = {"schema": REPORT_SCHEMA, "status": "state_error", "error": str(exc)}
        if args.json or args.dry_run:
            print(json.dumps(err_payload, indent=2, sort_keys=True))
        else:
            print(f"error: {exc}", file=sys.stderr)
        return EXIT_STATE_ERROR

    if args.json or args.dry_run:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(
            f"{report['ts']} idle-refill-watcher status={report['status']} "
            f"ready={report['ready_total']} nudges={report['nudge_count']}"
        )
    return EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
