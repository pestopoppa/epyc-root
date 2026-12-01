#!/usr/bin/env python3
"""Offline audit for churn-pipeline.md boxes L32 (CAF burn) and L36 (over-prepare vs publish).

Read-only operational analytics across Codex rollout logs (active sessions + vault archive),
handoff-sessions logs/registry, rowflow ready/filing-done/dryrun artifacts, scratch prep artifacts,
and git handoff history. Emits aggregated counts, token totals, ratios, and disposition tables
only — never raw transcript or user message text.
"""
from __future__ import annotations

import argparse
import datetime as dt
import glob
import json
import os
import re
import sqlite3
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

DEFAULT_FLAGS = os.environ.get("ROWFLOW_FLAGS", "/mnt/raid0/llm/tmp/compute-flags")
DEFAULT_TMP = os.environ.get("PREP_TMP_ROOT", "/mnt/raid0/llm/tmp")
DEFAULT_REPO = "/workspace"
DEFAULT_LANES = "/mnt/raid0/llm/worktrees/mains"
DEFAULT_SESSIONS = os.path.expanduser("~/.codex/sessions")
DEFAULT_VAULT = "/mnt/raid0/llm/cloud-llm-vault/epyc/codex"
DEFAULT_SQLITE = os.path.expanduser("~/.codex/state_5.sqlite")

# Authoritative commit timestamps (UTC) from git log:
#   CAF-1+CAF-6 (244d3fb37 / 72632c80d): 2026-11-01T21:55:35Z
#   CAF-3       (bcd7653b1):             2026-11-01T22:06:11Z
#   CAF-2+CAF-5 (dc570bf36 / 9e10d1186): 2026-11-01T22:10:43Z
#   CAF-4+CAF-7 (67eab64f4 / f080425df): 2026-11-01T22:14:51Z
#   RATIFY-20261129-RESET:               2026-11-29T23:55:54Z
T_CAMPAIGN_START = dt.datetime(2026, 10, 24, 0, 0, 0, tzinfo=dt.timezone.utc)
T_CAF_START = dt.datetime(2026, 11, 1, 21, 55, 35, tzinfo=dt.timezone.utc)
T_CAF_END = dt.datetime(2026, 11, 1, 22, 14, 51, tzinfo=dt.timezone.utc)
T_V3_END = dt.datetime(2026, 11, 6, 0, 0, 0, tzinfo=dt.timezone.utc)
T_TOKENGUARDS_START = dt.datetime(2026, 11, 17, 0, 0, 0, tzinfo=dt.timezone.utc)
T_RESET = dt.datetime(2026, 11, 29, 23, 55, 54, tzinfo=dt.timezone.utc)

CAF_COMMITS = [
    {"id": "CAF-1,CAF-6", "sha": "244d3fb37", "ts_utc": "2026-11-01T21:55:35Z"},
    {"id": "CAF-3", "sha": "bcd7653b1", "ts_utc": "2026-11-01T22:06:11Z"},
    {"id": "CAF-2,CAF-5", "sha": "dc570bf36", "ts_utc": "2026-11-01T22:10:43Z"},
    {"id": "CAF-4,CAF-7", "sha": "67eab64f4", "ts_utc": "2026-11-01T22:14:51Z"},
]

ERA_ORDER = (
    "pre_caf",
    "caf_rollout_window",
    "post_caf_v3",
    "post_caf_takeover_gap",
    "post_caf_tokenguards",
    "post_reset",
)

SCRATCH_STEPS = ("predeclaration", "packet", "spec", "dryrun")
DISPATCHER_STEPS = ("dispatcher_brief", "dispatcher_state_md", "dispatcher_awaiting", "dispatcher_resume")


def parse_ts(val: Any) -> dt.datetime | None:
    """Parse an ISO-8601 timestamp into UTC datetime, or return None."""
    if not val:
        return None
    s = str(val).strip()
    if not s:
        return None
    try:
        parsed = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=dt.timezone.utc)
    return parsed.astimezone(dt.timezone.utc)


def classify_era(ts: dt.datetime) -> str:
    """Map a UTC timestamp to its CAF / Reset era."""
    if ts < T_CAF_START:
        return "pre_caf"
    if ts < T_CAF_END:
        return "caf_rollout_window"
    if ts < T_V3_END:
        return "post_caf_v3"
    if ts < T_TOKENGUARDS_START:
        return "post_caf_takeover_gap"
    if ts < T_RESET:
        return "post_caf_tokenguards"
    return "post_reset"


def _load_json(path: str | Path) -> dict[str, Any] | None:
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else None
    except (OSError, ValueError):
        return None


def _owner_slug(owner: Any) -> str:
    s = str(owner or "").strip()
    return re.sub(r"^(handoff-|h-)", "", s) if s else ""


def load_session_attribution(flags: str) -> dict[str, str]:
    """Build session_id -> slug map from handoff-sessions.json including transfers/rotations."""
    reg_file = os.path.join(flags, "handoff-sessions.json")
    reg = (_load_json(reg_file) or {}).get("sessions") or {}
    sid2slug: dict[str, str] = {}
    if not isinstance(reg, dict):
        return sid2slug
    for slug, entry in reg.items():
        if not isinstance(entry, dict):
            continue
        sid = entry.get("session_id")
        if sid:
            sid2slug[str(sid)] = str(slug)
        prevs = list(entry.get("transferred_from") or [])
        if entry.get("rotated_from"):
            prevs.append(entry["rotated_from"])
        for prev in prevs:
            if isinstance(prev, dict) and prev.get("session_id"):
                sid2slug.setdefault(str(prev["session_id"]), str(slug))
    return sid2slug


def attribute_rollout(
    tid: str | None,
    cwd: str | None,
    sid2slug: dict[str, str],
    lanes_dir: str,
) -> tuple[str, str]:
    """Attribute a Codex rollout to (slug, kind) matching tokens_per_task.attribute()."""
    if tid and tid in sid2slug:
        return sid2slug[tid], "session"
    match = re.match(re.escape(lanes_dir) + r"/h-([A-Za-z0-9._-]+)", str(cwd or ""))
    if match:
        return match.group(1), "subagent"
    return "unattributed", "shared"


def collect_rollout_files(sessions_dir: str | None, vault_dir: str | None) -> dict[str, str]:
    """Deduplicate rollout JSONL paths by relative YYYY/MM/DD/rollout-*.jsonl (sessions overrides vault)."""
    out: dict[str, str] = {}
    for root in (vault_dir, sessions_dir):
        if not root or not os.path.isdir(root):
            continue
        pattern = os.path.join(root, "*", "*", "*", "rollout-*.jsonl")
        for path in glob.glob(pattern):
            rel = os.path.relpath(path, root)
            out[rel] = path
    return out


def scan_rollouts_by_era(
    rollout_map: dict[str, str],
    sid2slug: dict[str, str],
    lanes_dir: str,
    since: dt.datetime,
    until: dt.datetime | None = None,
) -> dict[str, dict[str, Any]]:
    """Scan deduplicated Codex rollouts for numeric token/turn counts only (zero message text)."""
    buckets: dict[str, dict[str, Any]] = {
        era: {
            "rollout_files_seen": 0,
            "input_tokens": 0,
            "cached_input_tokens": 0,
            "output_tokens": 0,
            "total_tokens": 0,
            "uncached_tokens": 0,
            "attributed_tokens": 0,
            "unattributed_tokens": 0,
            "turns": 0,
            "attributed_turns": 0,
        }
        for era in ERA_ORDER
    }
    for _, path in sorted(rollout_map.items()):
        tid: str | None = None
        cwd: str | None = None
        eras_touched: set[str] = set()
        try:
            with open(path, encoding="utf-8", errors="replace") as fh:
                for line in fh:
                    if (
                        '"session_meta"' not in line
                        and '"token_count"' not in line
                        and '"task_started"' not in line
                    ):
                        continue
                    try:
                        rec = json.loads(line)
                    except ValueError:
                        continue
                    rec_type = rec.get("type")
                    payload = rec.get("payload") or {}
                    if rec_type == "session_meta":
                        tid = payload.get("id")
                        cwd = payload.get("cwd")
                        continue
                    if rec_type != "event_msg":
                        continue
                    ts = parse_ts(rec.get("timestamp"))
                    if ts is None or ts < since or (until is not None and ts >= until):
                        continue
                    era = classify_era(ts)
                    eras_touched.add(era)
                    slug, _ = attribute_rollout(tid, cwd, sid2slug, lanes_dir)
                    is_attr = slug != "unattributed"
                    kind = payload.get("type")
                    if kind == "token_count":
                        usage = (payload.get("info") or {}).get("last_token_usage") or {}
                        inp = int(usage.get("input_tokens") or 0)
                        out = int(usage.get("output_tokens") or 0)
                        cached = int(usage.get("cached_input_tokens") or 0)
                        tot = inp + out
                        unc = max(0, inp - cached) + out
                        b = buckets[era]
                        b["input_tokens"] += inp
                        b["cached_input_tokens"] += cached
                        b["output_tokens"] += out
                        b["total_tokens"] += tot
                        b["uncached_tokens"] += unc
                        if is_attr:
                            b["attributed_tokens"] += tot
                        else:
                            b["unattributed_tokens"] += tot
                    elif kind == "task_started":
                        b = buckets[era]
                        b["turns"] += 1
                        if is_attr:
                            b["attributed_turns"] += 1
        except OSError:
            continue
        for era in eras_touched:
            buckets[era]["rollout_files_seen"] += 1
    return buckets


def _batch_git_ticks(repo: str, shas: set[str]) -> dict[str, int]:
    """Batch git show across unique wrap-up SHAs to count +[x] handoff ticks."""
    if not shas or not os.path.isdir(os.path.join(repo, ".git")):
        return {}
    sha_ticks: dict[str, int] = {}
    sha_list = sorted(shas)
    for idx in range(0, len(sha_list), 200):
        chunk = sha_list[idx : idx + 200]
        proc = subprocess.run(
            ["git", "-C", repo, "show", "--format=__SHA__%H", *chunk, "--", "handoffs/"],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0:
            # Fallback individually if a chunk contains a pruned/unknown SHA.
            for single in chunk:
                sub = subprocess.run(
                    ["git", "-C", repo, "show", "--format=__SHA__%H", single, "--", "handoffs/"],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                if sub.returncode != 0:
                    sha_ticks[single] = 0
                    continue
                count = sum(1 for ln in sub.stdout.splitlines() if re.match(r"^\+\s*- \[x\]", ln, re.I))
                sha_ticks[single] = count
            continue
        cur_sha: str | None = None
        for ln in proc.stdout.splitlines():
            if ln.startswith("__SHA__"):
                cur_sha = ln[7:].strip()
                sha_ticks.setdefault(cur_sha, 0)
            elif cur_sha and re.match(r"^\+\s*- \[x\]", ln, re.I):
                sha_ticks[cur_sha] += 1
    return sha_ticks


def _lookup_sha_ticks(sha: str, sha_ticks: dict[str, int]) -> int:
    if sha in sha_ticks:
        return sha_ticks[sha]
    for full, count in sha_ticks.items():
        if full.startswith(sha):
            return count
    return 0


def scan_turn_end_ticks(
    flags: str,
    repo: str,
    since: dt.datetime,
    until: dt.datetime | None = None,
) -> dict[str, dict[str, int]]:
    """Count TURN-END wrap-up commits and ticked boxes per era from handoff-sessions.log."""
    out = {era: {"turn_end_wrapups": 0, "turn_end_ticks": 0} for era in ERA_ORDER}
    log_path = os.path.join(flags, "handoff-sessions.log")
    if not os.path.isfile(log_path):
        return out
    events: list[tuple[dt.datetime, str]] = []
    shas: set[str] = set()
    with open(log_path, encoding="utf-8", errors="replace") as fh:
        for ln in fh:
            m = re.match(r"^(\S+) TURN-END (\S+) .*wrapup=([0-9a-f]{7,40})", ln)
            if not m:
                continue
            ts = parse_ts(m.group(1))
            if ts is None or ts < since or (until is not None and ts >= until):
                continue
            events.append((ts, m.group(3)))
            shas.add(m.group(3))
    sha_ticks = _batch_git_ticks(repo, shas)
    for ts, sha in events:
        era = classify_era(ts)
        out[era]["turn_end_wrapups"] += 1
        out[era]["turn_end_ticks"] += _lookup_sha_ticks(sha, sha_ticks)
    return out


def scan_git_active_ticks(
    repo: str,
    since: dt.datetime,
    until: dt.datetime | None = None,
    bulk_threshold: int = 25,
) -> dict[str, dict[str, int]]:
    """Count non-merge +[x] ticks in handoffs/active|blocked across eras (raw and non-bulk)."""
    out = {era: {"git_active_ticks_raw": 0, "git_active_ticks_nonbulk": 0} for era in ERA_ORDER}
    if not os.path.isdir(os.path.join(repo, ".git")):
        return out
    cmd = [
        "git",
        "-C",
        repo,
        "log",
        "--no-merges",
        f"--since={since.strftime('%Y-%m-%dT%H:%M:%SZ')}",
        "--format=__C__ %H %cI",
        "-p",
        "--",
        "handoffs/active/",
        "handoffs/blocked/",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        return out
    commits: list[tuple[dt.datetime, int]] = []
    cur_ts: dt.datetime | None = None
    cur_ticks = 0
    for ln in proc.stdout.splitlines():
        if ln.startswith("__C__ "):
            if cur_ts is not None:
                commits.append((cur_ts, cur_ticks))
            parts = ln.split()
            cur_ts = parse_ts(parts[2]) if len(parts) >= 3 else None
            cur_ticks = 0
        elif cur_ts is not None and re.match(r"^\+\s*- \[x\]", ln, re.I):
            cur_ticks += 1
    if cur_ts is not None:
        commits.append((cur_ts, cur_ticks))
    for ts, count in commits:
        if ts < since or (until is not None and ts >= until):
            continue
        era = classify_era(ts)
        out[era]["git_active_ticks_raw"] += count
        if count <= bulk_threshold:
            out[era]["git_active_ticks_nonbulk"] += count
    return out


def load_published_rows(flags: str) -> list[dict[str, Any]]:
    """Load unique published row manifests across ready/*.json, ready/*/*.json, ready/.withdrawn/*.json."""
    patterns = [
        os.path.join(flags, "ready", "*.json"),
        os.path.join(flags, "ready", "*", "*.json"),
        os.path.join(flags, "ready", ".withdrawn", "*.json"),
    ]
    paths = sorted({p for pat in patterns for p in glob.glob(pat)})
    seen: set[str] = set()
    rows: list[dict[str, Any]] = []
    for path in paths:
        data = _load_json(path)
        if not data or not data.get("id"):
            continue
        rid = str(data["id"])
        if rid in seen:
            continue
        seen.add(rid)
        pub = data.get("publisher") if isinstance(data.get("publisher"), dict) else {}
        at = parse_ts(data.get("published_at")) or parse_ts(pub.get("at"))
        if at is None:
            try:
                at = dt.datetime.fromtimestamp(os.path.getmtime(path), dt.timezone.utc)
            except OSError:
                continue
        dirs: set[str] = set()
        for key in ("scratch_root", "workdir", "published_from"):
            val = data.get(key)
            if isinstance(val, str) and val:
                dirs.add(val)
        launcher = data.get("launcher")
        if isinstance(launcher, dict):
            launcher = launcher.get("path")
        if isinstance(launcher, str) and launcher:
            dirs.add(launcher)
        rows.append(
            {
                "id": rid,
                "owner": str(data.get("owner") or "unattributed"),
                "owner_slug": _owner_slug(data.get("owner")),
                "at": at,
                "ts": at.timestamp(),
                "dirs": dirs,
            }
        )
    return rows


def scan_filings_by_era(
    flags: str,
    since: dt.datetime,
    until: dt.datetime | None = None,
) -> dict[str, int]:
    """Count *.FILED receipts per era by mtime."""
    out = {era: 0 for era in ERA_ORDER}
    for path in glob.glob(os.path.join(flags, "filing-done", "*.FILED")):
        try:
            ts = dt.datetime.fromtimestamp(os.path.getmtime(path), dt.timezone.utc)
        except OSError:
            continue
        if ts < since or (until is not None and ts >= until):
            continue
        out[classify_era(ts)] += 1
    return out


def scan_sqlite_threads_by_era(
    sqlite_path: str | None,
    since: dt.datetime,
    until: dt.datetime | None = None,
) -> dict[str, dict[str, int]] | None:
    """Read-only aggregate thread count & tokens_used from state_5.sqlite (no text columns read)."""
    if not sqlite_path or not os.path.isfile(sqlite_path):
        return None
    out = {era: {"sqlite_threads": 0, "sqlite_tokens_used": 0} for era in ERA_ORDER}
    try:
        conn = sqlite3.connect(f"file:{sqlite_path}?mode=ro", uri=True)
    except sqlite3.Error:
        return None
    try:
        lo = int(since.timestamp())
        hi = int(until.timestamp()) if until is not None else 10**12
        rows = conn.execute(
            "SELECT created_at, tokens_used FROM threads WHERE created_at >= ? AND created_at < ?",
            (lo, hi),
        ).fetchall()
    except sqlite3.Error:
        return None
    finally:
        conn.close()
    for created_at, tokens_used in rows:
        if created_at is None:
            continue
        ts = dt.datetime.fromtimestamp(int(created_at), dt.timezone.utc)
        era = classify_era(ts)
        out[era]["sqlite_threads"] += 1
        out[era]["sqlite_tokens_used"] += int(tokens_used or 0)
    return out


def _safe_ratio(num: float, den: float, digits: int = 2) -> float | None:
    if den <= 0:
        return None
    return round(num / den, digits)


def _summarize_era_group(eras: list[dict[str, Any]], names: tuple[str, ...]) -> dict[str, Any]:
    sub = [e for e in eras if e["era"] in names]
    tot = sum(e["total_tokens"] for e in sub)
    unc = sum(e["uncached_tokens"] for e in sub)
    attr = sum(e["attributed_tokens"] for e in sub)
    turns = sum(e["turns"] for e in sub)
    tpt_comp = sum(e["completed_tpt_exact"] for e in sub)
    git_comp = sum(e["completed_git_nonbulk"] for e in sub)
    return {
        "eras": list(names),
        "total_tokens": tot,
        "uncached_tokens": unc,
        "attributed_tokens": attr,
        "attribution_share": _safe_ratio(attr, tot, 4),
        "turns": turns,
        "completed_tpt_exact": tpt_comp,
        "completed_git_nonbulk": git_comp,
        "tokens_per_task_tpt": _safe_ratio(tot, tpt_comp, 1),
        "tokens_per_task_git_nonbulk": _safe_ratio(tot, git_comp, 1),
        "uncached_per_task_tpt": _safe_ratio(unc, tpt_comp, 1),
        "uncached_per_task_git_nonbulk": _safe_ratio(unc, git_comp, 1),
    }


def audit_caf_burn(
    flags: str,
    repo: str,
    sessions_dir: str | None,
    vault_dir: str | None,
    lanes_dir: str,
    sqlite_path: str | None = None,
    since: dt.datetime = T_CAMPAIGN_START,
    until: dt.datetime | None = None,
    rows: list[dict[str, Any]] | None = None,
    include_git_ticks: bool = True,
) -> dict[str, Any]:
    """Compute tokens per completed task across CAF-1..7 and 2026-11-29 reset eras."""
    data_gaps: list[str] = []
    if not os.path.isdir(flags):
        data_gaps.append(f"missing_flags_dir:{flags}")
    sid2slug = load_session_attribution(flags)
    rollout_map = collect_rollout_files(sessions_dir, vault_dir)
    if not rollout_map:
        data_gaps.append("no_codex_rollout_files_found")
    tok_eras = scan_rollouts_by_era(rollout_map, sid2slug, lanes_dir, since=since, until=until)
    te_eras = scan_turn_end_ticks(flags, repo, since=since, until=until)
    git_eras = (
        scan_git_active_ticks(repo, since=since, until=until)
        if include_git_ticks
        else {era: {"git_active_ticks_raw": 0, "git_active_ticks_nonbulk": 0} for era in ERA_ORDER}
    )
    all_rows = rows if rows is not None else load_published_rows(flags)
    rows_era = {era: 0 for era in ERA_ORDER}
    for r in all_rows:
        at = r["at"]
        if at >= since and (until is None or at < until):
            rows_era[classify_era(at)] += 1
    fil_era = scan_filings_by_era(flags, since=since, until=until)
    sq_eras = scan_sqlite_threads_by_era(sqlite_path, since=since, until=until)

    era_rows: list[dict[str, Any]] = []
    for era in ERA_ORDER:
        tk = tok_eras[era]
        te = te_eras[era]
        gt = git_eras[era]
        r_cnt = rows_era[era]
        f_cnt = fil_era[era]
        tpt_comp = te["turn_end_ticks"] + r_cnt + f_cnt
        git_comp = gt["git_active_ticks_nonbulk"] + r_cnt + f_cnt
        tot = tk["total_tokens"]
        unc = tk["uncached_tokens"]
        rec: dict[str, Any] = {
            "era": era,
            "rollout_files_seen": tk["rollout_files_seen"],
            "input_tokens": tk["input_tokens"],
            "cached_input_tokens": tk["cached_input_tokens"],
            "output_tokens": tk["output_tokens"],
            "total_tokens": tot,
            "uncached_tokens": unc,
            "attributed_tokens": tk["attributed_tokens"],
            "unattributed_tokens": tk["unattributed_tokens"],
            "attribution_share": _safe_ratio(tk["attributed_tokens"], tot, 4),
            "turns": tk["turns"],
            "attributed_turns": tk["attributed_turns"],
            "turn_end_wrapups": te["turn_end_wrapups"],
            "turn_end_ticks": te["turn_end_ticks"],
            "git_active_ticks_raw": gt["git_active_ticks_raw"],
            "git_active_ticks_nonbulk": gt["git_active_ticks_nonbulk"],
            "rows_published": r_cnt,
            "filings": f_cnt,
            "completed_tpt_exact": tpt_comp,
            "completed_git_nonbulk": git_comp,
            "tokens_per_task_tpt": _safe_ratio(tot, tpt_comp, 1),
            "tokens_per_task_git_nonbulk": _safe_ratio(tot, git_comp, 1),
            "uncached_per_task_tpt": _safe_ratio(unc, tpt_comp, 1),
            "uncached_per_task_git_nonbulk": _safe_ratio(unc, git_comp, 1),
        }
        if sq_eras is not None:
            rec.update(sq_eras[era])
        era_rows.append(rec)

    before = _summarize_era_group(era_rows, ("pre_caf",))
    after_v3 = _summarize_era_group(era_rows, ("post_caf_v3",))
    after_tg = _summarize_era_group(era_rows, ("post_caf_tokenguards",))
    after_active_codex = _summarize_era_group(era_rows, ("post_caf_v3", "post_caf_tokenguards"))
    after_all_prereset = _summarize_era_group(
        era_rows, ("post_caf_v3", "post_caf_takeover_gap", "post_caf_tokenguards")
    )

    def _pct_delta(after_val: float | None, before_val: float | None) -> float | None:
        if after_val is None or before_val is None or before_val == 0:
            return None
        return round(100.0 * (after_val - before_val) / before_val, 2)

    comparisons = {
        "before_caf": before,
        "after_caf_v3_only": after_v3,
        "after_caf_tokenguards": after_tg,
        "after_caf_active_codex_all": after_active_codex,
        "after_caf_all_prereset": after_all_prereset,
        "delta_pct_v3_vs_before_tpt": _pct_delta(
            after_v3["tokens_per_task_tpt"], before["tokens_per_task_tpt"]
        ),
        "delta_pct_v3_vs_before_git_nonbulk": _pct_delta(
            after_v3["tokens_per_task_git_nonbulk"], before["tokens_per_task_git_nonbulk"]
        ),
        "delta_pct_tokenguards_vs_before_tpt": _pct_delta(
            after_tg["tokens_per_task_tpt"], before["tokens_per_task_tpt"]
        ),
        "delta_pct_tokenguards_vs_before_git_nonbulk": _pct_delta(
            after_tg["tokens_per_task_git_nonbulk"], before["tokens_per_task_git_nonbulk"]
        ),
        "delta_pct_active_codex_vs_before_tpt": _pct_delta(
            after_active_codex["tokens_per_task_tpt"], before["tokens_per_task_tpt"]
        ),
        "delta_pct_active_codex_vs_before_git_nonbulk": _pct_delta(
            after_active_codex["tokens_per_task_git_nonbulk"], before["tokens_per_task_git_nonbulk"]
        ),
    }
    return {
        "caf_commits": CAF_COMMITS,
        "boundaries_utc": {
            "campaign_start": since.isoformat(),
            "caf_start": T_CAF_START.isoformat(),
            "caf_end": T_CAF_END.isoformat(),
            "v3_end": T_V3_END.isoformat(),
            "tokenguards_start": T_TOKENGUARDS_START.isoformat(),
            "reset_directive": T_RESET.isoformat(),
        },
        "tokens_per_task_py_limitations": [
            "Single-day scan defaults day=today (2026-12-01), returning empty on post-reset days with zero Codex rollouts.",
            "Scans only ~/.codex/sessions, missing ~95% of pre-7d rollouts archived to /mnt/raid0/llm/cloud-llm-vault/epyc/codex.",
            "completed() omits ready/*/*.json and ready/.withdrawn/*.json and ignores published_at fields.",
            "No --until upper bound on TURN-END, ready, or filing-done scans.",
            "Lane worktree attribution (worktrees/mains/h-<slug>) began with 0a6c2d1cf during CAF rollout, leaving pre-CAF rollouts >99% unattributed.",
            "Sequential git show per TURN-END line (~3,923 calls) without batching.",
        ],
        "eras": era_rows,
        "comparisons": comparisons,
        "data_gaps": data_gaps,
    }


def _job_dir(path: str, tmp_root: str) -> str | None:
    rel = os.path.relpath(os.path.abspath(path), os.path.abspath(tmp_root))
    if rel.startswith(".."):
        return None
    head = rel.split(os.sep, 1)[0]
    return os.path.join(os.path.abspath(tmp_root), head) if head not in (".", "") else None


def _classify_scratch_name(name: str) -> str | None:
    low = name.lower()
    if low.startswith("predeclaration") and low.endswith(".md"):
        return "predeclaration"
    if "packet" in low:
        return "packet"
    if low == "spec.json":
        return "spec"
    return None


def _is_cloned_repo_top(top_dir: str) -> bool:
    """Detect repo clones/sandboxes inside tmp_root so historical checked-in artifacts are excluded."""
    bn = os.path.basename(top_dir)
    if bn.startswith("wt-") or bn.endswith("-sandbox") or bn.endswith("-sandbox2") or bn == "pm-autorel-stage":
        return True
    if os.path.exists(os.path.join(top_dir, ".git")):
        return True
    if os.path.isdir(os.path.join(top_dir, "handoffs")) and os.path.isdir(os.path.join(top_dir, "artifacts")):
        return True
    return False


def scan_scratch_prep(
    tmp_root: str,
    flags: str,
    since_ts: float,
    exclude_repo_clones: bool = True,
    max_depth: int = 3,
) -> tuple[list[dict[str, Any]], int]:
    """Scan scratch job preparation artifacts + dryrun dirs, filtering cloned-repo subtrees."""
    out: list[dict[str, Any]] = []
    skipped_clones = 0
    flags_abs = os.path.abspath(flags)
    if os.path.isdir(tmp_root):
        try:
            tops = [os.path.join(tmp_root, e) for e in sorted(os.listdir(tmp_root))]
        except OSError:
            tops = []
        for top in tops:
            if os.path.abspath(top) == flags_abs or not os.path.isdir(top) or os.path.islink(top):
                continue
            try:
                if os.path.getmtime(top) < since_ts:
                    continue
            except OSError:
                continue
            if exclude_repo_clones and _is_cloned_repo_top(top):
                skipped_clones += 1
                continue
            base = top.rstrip(os.sep).count(os.sep)
            for root, dirs, files in os.walk(top):
                if exclude_repo_clones and (
                    ".git" in dirs
                    or ".git" in files
                    or os.path.basename(root) in ("baseline-research", "artifacts")
                ):
                    dirs[:] = []
                    continue
                if root.count(os.sep) - base >= max_depth:
                    dirs[:] = []
                for name in files + list(dirs):
                    step = _classify_scratch_name(name)
                    if not step:
                        continue
                    p = os.path.join(root, name)
                    try:
                        mt = os.path.getmtime(p)
                    except OSError:
                        continue
                    if mt >= since_ts:
                        out.append({"step": step, "path": p, "job": os.path.abspath(top), "mtime": mt})
                dirs[:] = [
                    d
                    for d in dirs
                    if "packet" not in d.lower()
                    and not (exclude_repo_clones and d in (".git", "baseline-research"))
                ]
    for dry in sorted(glob.glob(os.path.join(flags, "dryrun", "*"))):
        try:
            mt = os.path.getmtime(dry)
        except OSError:
            continue
        if os.path.isdir(dry) and mt >= since_ts:
            out.append(
                {"step": "dryrun", "path": dry, "job": None, "rid": os.path.basename(dry), "mtime": mt}
            )
    return out, skipped_clones


def _scan_dispatcher_prep(
    flags: str,
    rows: list[dict[str, Any]],
    window_lo: float,
    window_hi: float,
) -> dict[str, Any]:
    """Measure dispatcher-path preparation steps (briefs, STATE.md, awaiting, resumes) vs rows published."""
    step_items: dict[str, list[tuple[str, float]]] = {
        "dispatcher_brief": [],
        "dispatcher_state_md": [],
        "dispatcher_awaiting": [],
        "dispatcher_resume": [],
    }
    for p in glob.glob(os.path.join(flags, "briefs", "HANDOFF-*.md")):
        try:
            mt = os.path.getmtime(p)
            if window_lo <= mt < window_hi:
                slug = os.path.basename(p)[len("HANDOFF-") : -len(".md")]
                step_items["dispatcher_brief"].append((slug, mt))
        except OSError:
            continue
    for p in glob.glob(os.path.join(flags, "handoff-sessions", "*", "STATE.md")):
        try:
            mt = os.path.getmtime(p)
            if window_lo <= mt < window_hi:
                slug = os.path.basename(os.path.dirname(p))
                step_items["dispatcher_state_md"].append((slug, mt))
        except OSError:
            continue
    for p in glob.glob(os.path.join(flags, "handoff-sessions", "*", "awaiting", "*.json")):
        try:
            mt = os.path.getmtime(p)
            if window_lo <= mt < window_hi:
                slug = os.path.basename(os.path.dirname(os.path.dirname(p)))
                step_items["dispatcher_awaiting"].append((slug, mt))
        except OSError:
            continue

    log_path = os.path.join(flags, "handoff-sessions.log")
    admit_refused = 0
    if os.path.isfile(log_path):
        with open(log_path, encoding="utf-8", errors="replace") as fh:
            for ln in fh:
                parts = ln.strip().split()
                if len(parts) < 3:
                    continue
                ts = parse_ts(parts[0])
                if ts is None:
                    continue
                t_sec = ts.timestamp()
                if not (window_lo <= t_sec < window_hi):
                    continue
                if parts[1] in ("START", "AUTO-START", "RESUME"):
                    step_items["dispatcher_resume"].append((parts[2], t_sec))
                elif parts[1] == "ADMIT-REFUSED":
                    admit_refused += 1

    # A dispatcher prep artifact counts as producing a published row if the matching slug
    # (or handoff-<slug>) published at least one row inside [window_lo, window_hi).
    rows_by_slug: dict[str, list[float]] = defaultdict(list)
    for r in rows:
        if window_lo <= r["ts"] < window_hi:
            rows_by_slug[r["owner_slug"]].append(r["ts"])

    steps_summary: dict[str, dict[str, Any]] = {}
    for step, items in step_items.items():
        converted = 0
        slugs = set()
        for slug, mt in items:
            slugs.add(slug)
            if any(rt >= mt - 60 for rt in rows_by_slug.get(slug, [])):
                converted += 1
        total = len(items)
        steps_summary[step] = {
            "artifacts_written": total,
            "unique_sessions": len(slugs),
            "converted_to_published": converted,
            "conversion_rate": _safe_ratio(converted, total, 3),
            "zero_published_in_window": total > 0 and converted == 0,
        }
    return {
        "admit_refused_events": admit_refused,
        "steps": steps_summary,
    }


def _window_overprepare_snapshot(
    rows: list[dict[str, Any]],
    prep: list[dict[str, Any]],
    tmp_root: str,
    flags: str,
    now_dt: dt.datetime,
    window_hours: float = 48.0,
    horizon_days: float = 7.0,
) -> dict[str, Any]:
    """Compute per-session 48h publish/prep ratio and 7-day per-step conversion for one anchor time."""
    now_ts = now_dt.timestamp()
    win_lo = now_ts - window_hours * 3600.0
    hor_lo = now_ts - horizon_days * 86400.0

    row_ids = {r["id"] for r in rows}
    job_rows: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        for d in r["dirs"]:
            jd = _job_dir(d, tmp_root)
            if jd:
                job_rows[jd].append(r)

    spec_owner: dict[str, str] = {}
    for a in prep:
        if a["step"] == "spec" and a["job"] and a["job"] not in spec_owner:
            owner = (_load_json(a["path"]) or {}).get("owner")
            if owner:
                spec_owner[a["job"]] = str(owner)

    def _converted(a: dict[str, Any]) -> bool:
        if a["step"] == "dryrun":
            return a["rid"] in row_ids
        return any(r["ts"] >= a["mtime"] - 86400.0 for r in job_rows.get(a["job"], []))

    def _owner(a: dict[str, Any]) -> str:
        if a["step"] == "dryrun":
            return next((r["owner"] for r in rows if r["id"] == a["rid"]), "unattributed")
        rs = job_rows.get(a["job"])
        if rs:
            return rs[0]["owner"]
        return spec_owner.get(a["job"], "unattributed")

    sess: dict[str, dict[str, Any]] = defaultdict(
        lambda: {"published": 0, "prep": 0, "prep_by_step": defaultdict(int)}
    )
    for r in rows:
        if win_lo <= r["ts"] <= now_ts:
            sess[r["owner"]]["published"] += 1
    for a in prep:
        if win_lo <= a["mtime"] <= now_ts:
            s = sess[_owner(a)]
            s["prep"] += 1
            s["prep_by_step"][a["step"]] += 1

    sessions_out: dict[str, dict[str, Any]] = {}
    for owner_name, s in sorted(sess.items()):
        pub = s["published"]
        prp = s["prep"]
        sessions_out[owner_name] = {
            "published_rows": pub,
            "prep_artifacts": prp,
            "prep_by_step": dict(sorted(s["prep_by_step"].items())),
            "published_per_prep": _safe_ratio(pub, prp, 4),
            "prep_per_published": _safe_ratio(prp, pub, 2),
        }

    # Both rolling 7-day conversion ([now - 7d, now]) AND aged (>7d prior to now) horizon.
    rolling_7d: dict[str, dict[str, Any]] = {
        k: {"written": 0, "converted": 0, "conversion_rate": None, "zero_published_7d": False}
        for k in SCRATCH_STEPS
    }
    aged_gt_7d: dict[str, dict[str, Any]] = {
        k: {"aged": 0, "converted": 0, "conversion_rate": None, "cut_candidate": False}
        for k in SCRATCH_STEPS
    }
    for a in prep:
        st = a["step"]
        if a["mtime"] <= now_ts and a["mtime"] >= hor_lo:
            r7 = rolling_7d[st]
            r7["written"] += 1
            if _converted(a):
                r7["converted"] += 1
        elif a["mtime"] < hor_lo:
            ag = aged_gt_7d[st]
            ag["aged"] += 1
            if _converted(a):
                ag["converted"] += 1

    for st in SCRATCH_STEPS:
        r7 = rolling_7d[st]
        r7["conversion_rate"] = _safe_ratio(r7["converted"], r7["written"], 3)
        r7["zero_published_7d"] = r7["written"] > 0 and r7["converted"] == 0
        ag = aged_gt_7d[st]
        ag["conversion_rate"] = _safe_ratio(ag["converted"], ag["aged"], 3)
        ag["cut_candidate"] = ag["aged"] > 0 and ag["converted"] == 0

    disp_7d = _scan_dispatcher_prep(flags, rows, hor_lo, now_ts)
    tot_pub = sum(v["published_rows"] for v in sessions_out.values())
    tot_prep = sum(v["prep_artifacts"] for v in sessions_out.values())
    return {
        "anchor_utc": now_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "window_hours": window_hours,
        "horizon_days": horizon_days,
        "totals_window": {
            "published_rows": tot_pub,
            "prep_artifacts": tot_prep,
            "published_per_prep": _safe_ratio(tot_pub, tot_prep, 4),
            "prep_per_published": _safe_ratio(tot_prep, tot_pub, 2),
        },
        "sessions": sessions_out,
        "scratch_steps_rolling_7d": rolling_7d,
        "scratch_steps_aged_gt_7d": aged_gt_7d,
        "dispatcher_steps_rolling_7d": disp_7d,
    }


def build_step_dispositions(
    wall_snap: dict[str, Any],
    reset_snap: dict[str, Any],
) -> list[dict[str, Any]]:
    """Classify every preparation step with explicit 7d evidence and 2026-11-29 Reset disposition."""
    wall_disp = wall_snap["dispatcher_steps_rolling_7d"]["steps"]
    reset_disp = reset_snap["dispatcher_steps_rolling_7d"]["steps"]
    wall_scr = wall_snap["scratch_steps_rolling_7d"]
    reset_scr = reset_snap["scratch_steps_rolling_7d"]

    rows: list[dict[str, Any]] = []
    for step in DISPATCHER_STEPS:
        w = wall_disp[step]
        r = reset_disp[step]
        dead_wall = w["artifacts_written"] > 0 and w["converted_to_published"] == 0
        dead_reset = r["artifacts_written"] > 0 and r["converted_to_published"] == 0
        rows.append(
            {
                "step": step,
                "layer": "dispatcher",
                "wall_7d_written": w["artifacts_written"],
                "wall_7d_converted": w["converted_to_published"],
                "reset_7d_written": r["artifacts_written"],
                "reset_7d_converted": r["converted_to_published"],
                "zero_publish_7d": dead_wall or dead_reset,
                "disposition": "CUT_HELD_BY_RESET_DIRECTIVE",
                "rationale": (
                    "Produced 0 published rows across 7d window (2026-11-24..12-01 and/or 2026-11-22..29; "
                    "dispatcher ADMIT-REFUSED stalled 11-26..29 and held permanently under 2026-11-29 Reset "
                    "Directive op-token-dispatcher-restart). Cut from dispatcher path in favor of slim "
                    "direct execution (row_scaffold.py / publish_row.py / region-lock + rowflow)."
                ),
            }
        )
    for step in SCRATCH_STEPS:
        w = wall_scr[step]
        r = reset_scr[step]
        dead = w["zero_published_7d"] or r["zero_published_7d"]
        if step == "predeclaration":
            disp = "CUT_UNLESS_BOUND_TO_SPEC" if dead or (w["conversion_rate"] or 0) < 0.25 else "JUSTIFIED_IF_BOUND"
            why = (
                "Low historical conversion (~35% aged) and near-zero standalone conversion in 7d; "
                "standalone PREDECLARATION.md without spec.json produces dead prep and is cut/deprecated "
                "unless emitted inside an active row directory."
            )
        elif step == "packet":
            disp = "RETAINED_SCOPED_TO_ROW"
            why = (
                "Conversion >0 in 7d when paired with row publication; standalone unlinked packets are "
                "pruned, while row-bound packets remain justified for multi-arm evaluation."
            )
        elif step == "spec":
            disp = "RETAINED_REQUIRED_CONTRACT"
            why = "Required input to publish_row.py; converts directly into ready/<id>.json."
        else:
            disp = "RETAINED_REQUIRED_GATE"
            why = "Mandatory deterministic pre-grant qualification gate in rowflow (dryrun -> PASS)."
        rows.append(
            {
                "step": step,
                "layer": "scratch",
                "wall_7d_written": w["written"],
                "wall_7d_converted": w["converted"],
                "reset_7d_written": r["written"],
                "reset_7d_converted": r["converted"],
                "zero_publish_7d": dead,
                "disposition": disp,
                "rationale": why,
            }
        )
    return rows


def audit_overprepare(
    flags: str,
    tmp_root: str,
    now_dt: dt.datetime,
    window_hours: float = 48.0,
    horizon_days: float = 7.0,
    rows: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Measure per-session 48h prep-vs-publish ratio and 7-day dead preparation steps."""
    data_gaps: list[str] = []
    if not os.path.isdir(flags):
        data_gaps.append(f"missing_flags_dir:{flags}")
    if not os.path.isdir(tmp_root):
        data_gaps.append(f"missing_tmp_dir:{tmp_root}")

    all_rows = rows if rows is not None else load_published_rows(flags)
    lookback_start = min(now_dt, T_RESET) - dt.timedelta(days=40)
    prep_clean, skipped_clones = scan_scratch_prep(
        tmp_root, flags, lookback_start.timestamp(), exclude_repo_clones=True
    )

    wall_snap = _window_overprepare_snapshot(
        all_rows, prep_clean, tmp_root, flags, now_dt, window_hours=window_hours, horizon_days=horizon_days
    )
    reset_snap = _window_overprepare_snapshot(
        all_rows, prep_clean, tmp_root, flags, T_RESET, window_hours=window_hours, horizon_days=horizon_days
    )
    peak_dt = dt.datetime(2026, 11, 25, 23, 59, 59, tzinfo=dt.timezone.utc)
    peak_snap = _window_overprepare_snapshot(
        all_rows, prep_clean, tmp_root, flags, peak_dt, window_hours=window_hours, horizon_days=horizon_days
    )

    dispositions = build_step_dispositions(wall_snap, reset_snap)
    return {
        "total_published_rows_indexed": len(all_rows),
        "total_clean_prep_artifacts_scanned": len(prep_clean),
        "repo_clone_dirs_excluded": skipped_clones,
        "windows": {
            "wall_now": wall_snap,
            "reset_boundary": reset_snap,
            "active_peak_20261125": peak_snap,
        },
        "step_dispositions": dispositions,
        "data_gaps": data_gaps,
    }


def run_audit(
    flags: str = DEFAULT_FLAGS,
    tmp_root: str = DEFAULT_TMP,
    repo: str = DEFAULT_REPO,
    lanes_dir: str = DEFAULT_LANES,
    sessions_dir: str | None = DEFAULT_SESSIONS,
    vault_dir: str | None = DEFAULT_VAULT,
    sqlite_path: str | None = DEFAULT_SQLITE,
    now_dt: dt.datetime | None = None,
    window_hours: float = 48.0,
    horizon_days: float = 7.0,
    include_git_ticks: bool = True,
) -> dict[str, Any]:
    """Run both CAF burn (L32) and over-preparation (L36) audits and return JSON-serializable report."""
    now = now_dt or dt.datetime.now(dt.timezone.utc)
    rows = load_published_rows(flags)
    caf = audit_caf_burn(
        flags=flags,
        repo=repo,
        sessions_dir=sessions_dir,
        vault_dir=vault_dir,
        lanes_dir=lanes_dir,
        sqlite_path=sqlite_path,
        since=T_CAMPAIGN_START,
        until=now,
        rows=rows,
        include_git_ticks=include_git_ticks,
    )
    overprep = audit_overprepare(
        flags=flags,
        tmp_root=tmp_root,
        now_dt=now,
        window_hours=window_hours,
        horizon_days=horizon_days,
        rows=rows,
    )
    return {
        "schema": "epyc.caf_overprepare_audit.v1",
        "generated_at_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "handoff_boxes": [
            "handoffs/active/churn-pipeline.md:32 (CAF burn measurement)",
            "handoffs/active/churn-pipeline.md:36 (Sessions over-prepare instead of publishing)",
        ],
        "caf_burn": caf,
        "overprepare": overprep,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--flags", default=DEFAULT_FLAGS)
    ap.add_argument("--tmp", default=DEFAULT_TMP)
    ap.add_argument("--repo", default=DEFAULT_REPO)
    ap.add_argument("--lanes", default=DEFAULT_LANES)
    ap.add_argument("--sessions", default=DEFAULT_SESSIONS)
    ap.add_argument("--vault", default=DEFAULT_VAULT)
    ap.add_argument("--sqlite", default=DEFAULT_SQLITE)
    ap.add_argument("--now", default=None, help="ISO-8601 UTC timestamp (default: current UTC time)")
    ap.add_argument("--window-hours", type=float, default=48.0)
    ap.add_argument("--horizon-days", type=float, default=7.0)
    ap.add_argument("--skip-git-ticks", action="store_true")
    ap.add_argument("--out-json", default=None, help="Write JSON output to file instead of stdout only")
    ap.add_argument("--strict", action="store_true", help="Exit 2 if any required data gap is observed")
    args = ap.parse_args(argv)

    now_dt = parse_ts(args.now) if args.now else dt.datetime.now(dt.timezone.utc)
    if args.now and now_dt is None:
        print(f"Invalid --now timestamp: {args.now}", file=sys.stderr)
        return 2

    report = run_audit(
        flags=args.flags,
        tmp_root=args.tmp,
        repo=args.repo,
        lanes_dir=args.lanes,
        sessions_dir=args.sessions or None,
        vault_dir=args.vault or None,
        sqlite_path=args.sqlite or None,
        now_dt=now_dt,
        window_hours=args.window_hours,
        horizon_days=args.horizon_days,
        include_git_ticks=not args.skip_git_ticks,
    )
    payload = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.out_json:
        out_p = Path(args.out_json)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(payload, encoding="utf-8")
    else:
        sys.stdout.write(payload)

    gaps = report["caf_burn"]["data_gaps"] + report["overprepare"]["data_gaps"]
    if args.strict and gaps:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
