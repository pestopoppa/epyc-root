#!/usr/bin/env python3
"""AUTONOMY-DIGEST-REVIEW (RTG-100 / REPORT.md R7): read-only Codex activity digest.

Generates a concise per-turn / rolling-window operator digest covering:
  1. Recent git commits (filtered by --since / --author / --repo).
  2. Flagged paths touched in those commits matching:
     - coordination/session-bus/human_only_paths.yaml (paths & branches)
     - production kernel / promotion paths (kernels/production/, artifacts/operator/,
       v11-promotion-checklist.md, MEASUREMENT.md, instrument_eras.yaml)
  3. Recently published compute rows from --flags-dir (ready/*.json and grants/*.json).
  4. Optional summary of recent agent dispatch audit events (logs/agent_dispatch_audit.jsonl).

Outputs Markdown (--format md) or JSON (--format json, schema "autonomy_digest.v1")
with an explicit top-level `flagged_count` and `--fail-on-flagged` exit behavior.

Strictly read-only: performs no writes, no inference, and no GPU access.
"""
from __future__ import annotations

import argparse
import datetime as dt
import fnmatch
import glob
import json
import re
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

try:
    import yaml  # type: ignore[import-untyped]
except ImportError:  # pragma: no cover - fallback parser handles missing PyYAML
    yaml = None

SCHEMA = "autonomy_digest.v1"
DEFAULT_REPO = "/workspace"
DEFAULT_FLAGS_DIR = "/mnt/raid0/llm/tmp/compute-flags"
DEFAULT_HUMAN_ONLY_PATHS = "/workspace/coordination/session-bus/human_only_paths.yaml"
DEFAULT_AUDIT_LOG = "/workspace/logs/agent_dispatch_audit.jsonl"
DEFAULT_SINCE = "24h"

EXIT_OK = 0
EXIT_FLAGGED = 1

_DURATION_RE = re.compile(r"^\s*(\d+(?:\.\d+)?)\s*([smhdwSMHDW])\s*$")
_DURATION_UNITS_S = {
    "s": 1.0,
    "m": 60.0,
    "h": 3600.0,
    "d": 86400.0,
    "w": 604800.0,
}

# Built-in promotion / production path rules (always active alongside human_only_paths.yaml).
PROMOTION_PRODUCTION_RULES: tuple[dict[str, str], ...] = (
    {
        "id": "prod_kernels_dir",
        "kind": "dir_prefix",
        "pattern": "kernels/production/",
        "category": "promotion_production",
        "why": "production kernel directory",
    },
    {
        "id": "operator_artifacts_dir",
        "kind": "dir_prefix",
        "pattern": "artifacts/operator/",
        "category": "promotion_production",
        "why": "operator-facing artifacts directory",
    },
    {
        "id": "v11_promotion_checklist",
        "kind": "basename",
        "pattern": "v11-promotion-checklist.md",
        "category": "promotion_production",
        "why": "v11 promotion checklist",
    },
    {
        "id": "measurement_constitution",
        "kind": "basename",
        "pattern": "MEASUREMENT.md",
        "category": "promotion_production",
        "why": "measurement constitution",
    },
    {
        "id": "instrument_eras_registry",
        "kind": "basename",
        "pattern": "instrument_eras.yaml",
        "category": "promotion_production",
        "why": "instrument era registry",
    },
)

# Trust-boundary self-protection files (human-amendment-only per file header).
TRUST_BOUNDARY_SELF_RULES: tuple[dict[str, str], ...] = (
    {
        "repo": "epyc-root",
        "glob": "coordination/session-bus/human_only_paths.yaml",
        "why": "human-only paths trust boundary definition (human-amendment-only)",
    },
    {
        "repo": "epyc-root",
        "glob": "coordination/session-bus/human_only_paths.sha256",
        "why": "human-only paths sha256 pin (human-amendment-only)",
    },
)


@dataclass(frozen=True)
class PathRule:
    glob: str
    why: str
    repo: str = ""
    category: str = "human_only"


@dataclass(frozen=True)
class BranchRule:
    glob: str
    why: str
    repo: str = ""
    extra_requirement: str = ""


@dataclass
class TrustBoundaryConfig:
    path_rules: list[PathRule] = field(default_factory=list)
    branch_rules: list[BranchRule] = field(default_factory=list)
    source_path: str | None = None
    loaded: bool = False


def parse_iso_utc(raw: str | None) -> dt.datetime | None:
    """Parse an ISO-8601 timestamp string into a timezone-aware UTC datetime."""
    if not raw or not isinstance(raw, str):
        return None
    text = raw.strip()
    if not text:
        return None
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        parsed = dt.datetime.fromisoformat(text)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=dt.UTC)
    return parsed.astimezone(dt.UTC)


def parse_since(spec: str, now: dt.datetime | None = None) -> dt.datetime:
    """Parse a relative duration (e.g. 24h, 7d, 30m) or ISO-8601 timestamp."""
    ref_now = now or dt.datetime.now(dt.UTC)
    if ref_now.tzinfo is None:
        ref_now = ref_now.replace(tzinfo=dt.UTC)
    else:
        ref_now = ref_now.astimezone(dt.UTC)

    match = _DURATION_RE.match(spec)
    if match:
        amount = float(match.group(1))
        unit = match.group(2).lower()
        seconds = amount * _DURATION_UNITS_S[unit]
        return ref_now - dt.timedelta(seconds=seconds)

    parsed = parse_iso_utc(spec)
    if parsed is not None:
        return parsed

    raise ValueError(
        f"Invalid --since value {spec!r}: expected duration like '24h'/'7d' or ISO-8601 timestamp"
    )


def _normalize_path(path: str) -> str:
    norm = path.replace("\\", "/").strip()
    while norm.startswith("./"):
        norm = norm[2:]
    return norm.lstrip("/")


def _parse_human_only_yaml_fallback(text: str) -> dict[str, Any]:
    """Minimal fallback parser for human_only_paths.yaml if PyYAML is absent."""
    data: dict[str, Any] = {"paths": [], "branches": []}
    section: str | None = None
    current: dict[str, str] | None = None
    for raw_line in text.splitlines():
        line = raw_line.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        if not line.startswith(" ") and line.endswith(":"):
            if current and section in ("paths", "branches"):
                data[section].append(current)
                current = None
            key = line[:-1].strip()
            section = key if key in ("paths", "branches") else None
            continue
        if section not in ("paths", "branches"):
            continue
        stripped = line.strip()
        if stripped.startswith("- "):
            if current:
                data[section].append(current)
            current = {}
            stripped = stripped[2:].strip()
        if ":" in stripped and current is not None:
            k, v = stripped.split(":", 1)
            current[k.strip()] = v.strip().strip('"').strip("'")
    if current and section in ("paths", "branches"):
        data[section].append(current)
    return data


def load_trust_boundary(
    yaml_path: str | Path | None,
    warnings: list[str] | None = None,
) -> TrustBoundaryConfig:
    """Load path and branch rules from human_only_paths.yaml."""
    cfg = TrustBoundaryConfig(
        path_rules=[
            PathRule(glob=r["glob"], why=r["why"], repo=r["repo"], category="human_only")
            for r in TRUST_BOUNDARY_SELF_RULES
        ],
        branch_rules=[],
        source_path=str(yaml_path) if yaml_path else None,
        loaded=False,
    )
    if not yaml_path:
        return cfg

    path_obj = Path(yaml_path)
    if not path_obj.is_file():
        if warnings is not None:
            warnings.append(f"human_only_paths.yaml not found at {path_obj}")
        return cfg

    yaml_errors: tuple[type[BaseException], ...] = (OSError, ValueError)
    if yaml is not None:
        yaml_errors = (*yaml_errors, yaml.YAMLError)
    try:
        text = path_obj.read_text(encoding="utf-8")
        raw = yaml.safe_load(text) if yaml is not None else _parse_human_only_yaml_fallback(text)
    except yaml_errors as exc:
        if warnings is not None:
            warnings.append(f"failed to parse {path_obj}: {exc}")
        return cfg

    if not isinstance(raw, dict):
        if warnings is not None:
            warnings.append(f"unexpected YAML root in {path_obj}: expected mapping")
        return cfg

    for entry in raw.get("paths") or []:
        if not isinstance(entry, dict) or not entry.get("glob"):
            continue
        cfg.path_rules.append(
            PathRule(
                glob=str(entry["glob"]),
                why=str(entry.get("why") or "human-only path"),
                repo=str(entry.get("repo") or ""),
                category="human_only",
            )
        )

    for entry in raw.get("branches") or []:
        if not isinstance(entry, dict) or not entry.get("glob"):
            continue
        cfg.branch_rules.append(
            BranchRule(
                glob=str(entry["glob"]),
                why=str(entry.get("why") or "human-only branch"),
                repo=str(entry.get("repo") or ""),
                extra_requirement=str(entry.get("extra_requirement") or ""),
            )
        )

    cfg.loaded = True
    return cfg


def match_path_flags(path: str, boundary: TrustBoundaryConfig) -> list[dict[str, str]]:
    """Return all trust-boundary / promotion-production matches for a single repo-relative path."""
    norm = _normalize_path(path)
    if not norm:
        return []

    matches: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()

    for rule in boundary.path_rules:
        candidates = [norm]
        if rule.repo:
            repo_prefix = f"repos/{rule.repo}/"
            if norm.startswith(repo_prefix):
                candidates.append(norm[len(repo_prefix) :])
        if any(fnmatch.fnmatchcase(cand, rule.glob) for cand in candidates):
            key = (rule.category, rule.glob)
            if key not in seen:
                seen.add(key)
                matches.append(
                    {
                        "category": rule.category,
                        "pattern": rule.glob,
                        "repo": rule.repo,
                        "why": rule.why,
                    }
                )

    for rule in PROMOTION_PRODUCTION_RULES:
        kind = rule["kind"]
        pat = rule["pattern"]
        hit = False
        if kind == "dir_prefix":
            bare = pat.rstrip("/")
            hit = norm == bare or norm.startswith(pat) or f"/{pat}" in f"/{norm}"
        elif kind == "basename":
            hit = norm == pat or norm.endswith(f"/{pat}")
        if hit:
            key = (rule["category"], pat)
            if key not in seen:
                seen.add(key)
                matches.append(
                    {
                        "category": rule["category"],
                        "pattern": pat,
                        "repo": "",
                        "why": rule["why"],
                    }
                )

    return matches


def match_branch_flags(branch: str, boundary: TrustBoundaryConfig) -> list[dict[str, str]]:
    """Return any branch-level trust-boundary matches for a git branch/ref name."""
    cleaned = branch.strip()
    if not cleaned:
        return []
    for prefix in ("refs/heads/", "refs/remotes/origin/", "origin/", "HEAD -> "):
        cleaned = cleaned.removeprefix(prefix)
    matches: list[dict[str, str]] = []
    for rule in boundary.branch_rules:
        if fnmatch.fnmatchcase(cleaned, rule.glob):
            matches.append(
                {
                    "category": "human_only_branch",
                    "pattern": rule.glob,
                    "repo": rule.repo,
                    "why": rule.why,
                    "extra_requirement": rule.extra_requirement,
                }
            )
    return matches


def _run_git(repo: Path, args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        check=False,
        capture_output=True,
        text=True,
    )


def collect_git_activity(
    repo: Path,
    since_dt: dt.datetime,
    until_dt: dt.datetime | None,
    author: str | None,
    boundary: TrustBoundaryConfig,
    warnings: list[str],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Collect recent commits and flagged paths/branches from a git repository."""
    if not repo.exists():
        warnings.append(f"git repo path does not exist: {repo}")
        return [], []

    branch_proc = _run_git(repo, ["rev-parse", "--abbrev-ref", "HEAD"])
    if branch_proc.returncode != 0:
        warnings.append(f"not a git repository ({repo}): {branch_proc.stderr.strip()}")
        return [], []
    current_branch = branch_proc.stdout.strip()

    since_iso = since_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    cmd = [
        "log",
        f"--since={since_iso}",
        "--first-parent",
        "-m",
        "--no-renames",
        "--name-only",
        "--format=%x1e%H%x1f%aI%x1f%an%x1f%ae%x1f%D%x1f%s",
    ]
    if until_dt is not None:
        cmd.append(f"--until={until_dt.strftime('%Y-%m-%dT%H:%M:%SZ')}")
    if author:
        cmd.append(f"--author={author}")

    proc = _run_git(repo, cmd)
    if proc.returncode != 0:
        warnings.append(f"git log failed for {repo}: {proc.stderr.strip()}")
        return [], []

    commits: list[dict[str, Any]] = []
    flagged: list[dict[str, Any]] = []

    branch_hits = match_branch_flags(current_branch, boundary)
    if branch_hits:
        flagged.append(
            {
                "kind": "branch",
                "repo": str(repo),
                "branch": current_branch,
                "path": None,
                "commit": None,
                "short_sha": None,
                "author": None,
                "timestamp": None,
                "subject": None,
                "categories": sorted({m["category"] for m in branch_hits}),
                "matches": branch_hits,
            }
        )

    for chunk in proc.stdout.split("\x1e"):
        chunk = chunk.strip("\n")
        if not chunk:
            continue
        lines = chunk.splitlines()
        header_parts = lines[0].split("\x1f")
        if len(header_parts) < 6:
            continue
        sha, ts_raw, author_name, author_email, refs_raw, subject = header_parts[:6]
        files = sorted({_normalize_path(ln) for ln in lines[1:] if ln.strip()})

        commit_flags: list[dict[str, Any]] = []
        for fpath in files:
            hits = match_path_flags(fpath, boundary)
            if hits:
                record = {
                    "kind": "path",
                    "repo": str(repo),
                    "branch": current_branch,
                    "path": fpath,
                    "commit": sha,
                    "short_sha": sha[:9],
                    "author": author_name,
                    "author_email": author_email,
                    "timestamp": ts_raw,
                    "subject": subject,
                    "categories": sorted({m["category"] for m in hits}),
                    "matches": hits,
                }
                flagged.append(record)
                commit_flags.append(record)

        # Also check commit decorations (refs) for frozen production branch matches.
        for ref_token in (r.strip() for r in refs_raw.split(",") if r.strip()):
            ref_hits = match_branch_flags(ref_token, boundary)
            if ref_hits and ref_token != f"HEAD -> {current_branch}":
                flagged.append(
                    {
                        "kind": "branch",
                        "repo": str(repo),
                        "branch": ref_token,
                        "path": None,
                        "commit": sha,
                        "short_sha": sha[:9],
                        "author": author_name,
                        "timestamp": ts_raw,
                        "subject": subject,
                        "categories": sorted({m["category"] for m in ref_hits}),
                        "matches": ref_hits,
                    }
                )

        commits.append(
            {
                "repo": str(repo),
                "branch": current_branch,
                "sha": sha,
                "short_sha": sha[:9],
                "timestamp": ts_raw,
                "author": author_name,
                "author_email": author_email,
                "subject": subject,
                "files_count": len(files),
                "files": files,
                "flagged_paths": [f["path"] for f in commit_flags],
            }
        )

    return commits, flagged


def _file_mtime_utc(path: Path) -> dt.datetime:
    return dt.datetime.fromtimestamp(path.stat().st_mtime, tz=dt.UTC)


def collect_compute_rows(
    flags_dir: Path | None,
    since_dt: dt.datetime,
    until_dt: dt.datetime | None,
    owner_filter: str | None,
    warnings: list[str],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Collect recently published ready/*.json rows and grants/*.json records."""
    ready_rows: list[dict[str, Any]] = []
    grant_rows: list[dict[str, Any]] = []

    if flags_dir is None or not flags_dir.exists():
        if flags_dir is not None:
            warnings.append(f"flags directory not found: {flags_dir}")
        return ready_rows, grant_rows

    owner_needle = owner_filter.lower() if owner_filter else None

    ready_dir = flags_dir / "ready"
    if ready_dir.is_dir():
        for raw_path in sorted(glob.glob(str(ready_dir / "*.json"))):
            p = Path(raw_path)
            try:
                mtime = _file_mtime_utc(p)
                data = json.loads(p.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError, ValueError) as exc:
                warnings.append(f"unreadable ready manifest {p.name}: {exc}")
                continue
            if not isinstance(data, dict):
                continue

            pub = data.get("publisher") if isinstance(data.get("publisher"), dict) else {}
            ts = parse_iso_utc(data.get("published_at")) or parse_iso_utc(pub.get("at")) or mtime
            if ts < since_dt or (until_dt is not None and ts > until_dt):
                continue

            owner = str(data.get("owner") or "")
            if owner_needle and owner_needle not in owner.lower():
                continue

            pub_warnings = data.get("publish_warnings")
            warn_count = len(pub_warnings) if isinstance(pub_warnings, list) else 0
            ready_rows.append(
                {
                    "source": "ready",
                    "id": str(data.get("id") or p.stem),
                    "owner": owner,
                    "published_at": ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "handoff_task": data.get("handoff_task"),
                    "kind": data.get("kind"),
                    "lane": data.get("lane"),
                    "regions": data.get("regions"),
                    "declared_shape": data.get("declared_shape") or data.get("shape"),
                    "estimate_s": data.get("estimate_s"),
                    "priority_rank": data.get("priority_rank"),
                    "publish_warnings_count": warn_count,
                    "path": str(p),
                }
            )

    grants_dir = flags_dir / "grants"
    if grants_dir.is_dir():
        for raw_path in sorted(glob.glob(str(grants_dir / "*.json"))):
            p = Path(raw_path)
            try:
                mtime = _file_mtime_utc(p)
                data = json.loads(p.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError, ValueError) as exc:
                warnings.append(f"unreadable grant manifest {p.name}: {exc}")
                continue
            if not isinstance(data, dict):
                continue

            ts = parse_iso_utc(data.get("at")) or parse_iso_utc(data.get("granted_at")) or mtime
            if ts < since_dt or (until_dt is not None and ts > until_dt):
                continue

            owner = str(data.get("owner") or "")
            if owner_needle and owner_needle not in owner.lower():
                continue

            grant_rows.append(
                {
                    "source": "grant",
                    "id": str(data.get("id") or p.stem),
                    "owner": owner,
                    "published_at": ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "kind": data.get("kind"),
                    "pocket": data.get("pocket"),
                    "quarters": data.get("quarters"),
                    "minutes": data.get("minutes"),
                    "cpus": data.get("cpus"),
                    "bandwidth_class": data.get("bandwidth_class"),
                    "path": str(p),
                }
            )

    ready_rows.sort(key=lambda r: (r["published_at"], r["id"]), reverse=True)
    grant_rows.sort(key=lambda r: (r["published_at"], r["id"]), reverse=True)
    return ready_rows, grant_rows


def collect_dispatch_audit(
    audit_log: Path | None,
    since_dt: dt.datetime,
    until_dt: dt.datetime | None,
    warnings: list[str],
) -> dict[str, Any]:
    """Summarize recent events in logs/agent_dispatch_audit.jsonl within the window."""
    summary: dict[str, Any] = {
        "path": str(audit_log) if audit_log else None,
        "present": False,
        "event_count": 0,
        "verdict_counts": {},
        "finding_counts": {},
        "distinct_sessions": 0,
    }
    if audit_log is None or not audit_log.is_file():
        return summary

    summary["present"] = True
    verdicts: Counter[str] = Counter()
    findings: Counter[str] = Counter()
    sessions: set[str] = set()
    event_count = 0

    try:
        with audit_log.open("r", encoding="utf-8", errors="replace") as fh:
            for line_no, raw_line in enumerate(fh, start=1):
                line = raw_line.strip()
                if not line:
                    continue
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    warnings.append(f"malformed JSONL in {audit_log.name}:{line_no}")
                    continue
                if not isinstance(rec, dict):
                    continue
                ts = parse_iso_utc(rec.get("ts"))
                if ts is None or ts < since_dt or (until_dt is not None and ts > until_dt):
                    continue
                event_count += 1
                verdict = str(rec.get("verdict") or "unknown")
                verdicts[verdict] += 1
                for finding in rec.get("findings") or []:
                    findings[str(finding)] += 1
                sid = rec.get("session_id")
                if isinstance(sid, str) and sid:
                    sessions.add(sid)
    except OSError as exc:
        warnings.append(f"failed to read audit log {audit_log}: {exc}")

    summary["event_count"] = event_count
    summary["verdict_counts"] = dict(sorted(verdicts.items()))
    summary["finding_counts"] = dict(sorted(findings.items()))
    summary["distinct_sessions"] = len(sessions)
    return summary


def build_digest(
    repos: list[Path],
    since_spec: str = DEFAULT_SINCE,
    now: dt.datetime | None = None,
    author: str | None = None,
    owner: str | None = None,
    flags_dir: Path | None = Path(DEFAULT_FLAGS_DIR),
    human_only_paths: Path | None = Path(DEFAULT_HUMAN_ONLY_PATHS),
    audit_log: Path | None = Path(DEFAULT_AUDIT_LOG),
) -> dict[str, Any]:
    """Build the complete autonomy_digest.v1 payload."""
    until_dt = now or dt.datetime.now(dt.UTC)
    if until_dt.tzinfo is None:
        until_dt = until_dt.replace(tzinfo=dt.UTC)
    else:
        until_dt = until_dt.astimezone(dt.UTC)
    since_dt = parse_since(since_spec, now=until_dt)

    warnings: list[str] = []
    boundary = load_trust_boundary(human_only_paths, warnings=warnings)

    all_commits: list[dict[str, Any]] = []
    all_flagged: list[dict[str, Any]] = []
    for repo in repos:
        commits, flagged = collect_git_activity(
            repo=repo,
            since_dt=since_dt,
            until_dt=until_dt,
            author=author,
            boundary=boundary,
            warnings=warnings,
        )
        all_commits.extend(commits)
        all_flagged.extend(flagged)

    ready_rows, grant_rows = collect_compute_rows(
        flags_dir=flags_dir,
        since_dt=since_dt,
        until_dt=until_dt,
        owner_filter=owner,
        warnings=warnings,
    )
    audit_summary = collect_dispatch_audit(
        audit_log=audit_log,
        since_dt=since_dt,
        until_dt=until_dt,
        warnings=warnings,
    )

    human_only_count = sum(1 for item in all_flagged if "human_only" in item["categories"])
    promo_prod_count = sum(
        1 for item in all_flagged if "promotion_production" in item["categories"]
    )
    branch_count = sum(1 for item in all_flagged if item["kind"] == "branch")
    flagged_count = len(all_flagged)

    return {
        "schema": SCHEMA,
        "generated_at": until_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "window": {
            "since_spec": since_spec,
            "since_utc": since_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "until_utc": until_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
        },
        "filters": {
            "repos": [str(r) for r in repos],
            "author": author,
            "owner": owner,
            "flags_dir": str(flags_dir) if flags_dir else None,
            "human_only_paths": str(human_only_paths) if human_only_paths else None,
            "human_only_loaded": boundary.loaded,
            "audit_log": str(audit_log) if audit_log else None,
        },
        "flagged_count": flagged_count,
        "summary": {
            "commit_count": len(all_commits),
            "ready_row_count": len(ready_rows),
            "grant_count": len(grant_rows),
            "rows_published_count": len(ready_rows) + len(grant_rows),
            "flagged_count": flagged_count,
            "human_only_flagged_count": human_only_count,
            "promotion_production_flagged_count": promo_prod_count,
            "branch_flagged_count": branch_count,
            "audit_event_count": audit_summary["event_count"],
            "audit_warn_count": audit_summary["verdict_counts"].get("warn", 0),
        },
        "flagged": all_flagged,
        "commits": all_commits,
        "rows_published": {
            "ready": ready_rows,
            "grants": grant_rows,
        },
        "dispatch_audit": audit_summary,
        "warnings": warnings,
    }


def render_markdown(digest: dict[str, Any], max_commits: int = 30, max_rows: int = 30) -> str:
    """Render an autonomy_digest.v1 payload as clean operator Markdown."""
    win = digest["window"]
    summ = digest["summary"]
    filt = digest["filters"]
    lines: list[str] = [
        "# Autonomy Digest",
        "",
        f"- **Window**: `{win['since_utc']}` -> `{win['until_utc']}` (`--since {win['since_spec']}`)",
        f"- **Repos**: {', '.join(f'`{r}`' for r in filt['repos'])}",
    ]
    if filt.get("author"):
        lines.append(f"- **Author filter**: `{filt['author']}`")
    if filt.get("owner"):
        lines.append(f"- **Row owner filter**: `{filt['owner']}`")
    lines.extend(
        [
            (
                f"- **Summary**: **{summ['commit_count']}** commit(s), "
                f"**{summ['rows_published_count']}** row(s) published "
                f"(`{summ['ready_row_count']}` ready, `{summ['grant_count']}` grants), "
                f"**{summ['flagged_count']}** flagged "
                f"(`{summ['human_only_flagged_count']}` human-only, "
                f"`{summ['promotion_production_flagged_count']}` promotion/production, "
                f"`{summ['branch_flagged_count']}` branch)"
            ),
            "",
        ]
    )

    # 1. Flagged paths / branches (always first for operator visibility)
    lines.append("## Flagged Paths & Branches")
    flagged = digest["flagged"]
    if not flagged:
        lines.append("")
        lines.append("_None (0 flagged paths or branches in window)._")
    else:
        lines.append("")
        lines.append("| Kind | Target | Categories | Commit | Author | Matched Rule(s) |")
        lines.append("| --- | --- | --- | --- | --- | --- |")
        for item in flagged:
            target = item["path"] if item["kind"] == "path" else item["branch"]
            cats = ", ".join(item["categories"])
            sha = f"`{item['short_sha']}`" if item.get("short_sha") else "-"
            auth = item.get("author") or "-"
            pats = ", ".join(f"`{m['pattern']}`" for m in item["matches"])
            lines.append(f"| {item['kind']} | `{target}` | {cats} | {sha} | {auth} | {pats} |")
    lines.append("")

    # 2. Recent git commits
    lines.append("## Recent Commits")
    commits = digest["commits"]
    if not commits:
        lines.append("")
        lines.append("_No commits in window._")
    else:
        lines.append("")
        lines.append("| Commit | Timestamp (UTC) | Author | Files | Flagged | Subject |")
        lines.append("| --- | --- | --- | ---: | ---: | --- |")
        for c in commits[:max_commits]:
            subj = str(c["subject"]).replace("|", "\\|")
            flag_n = len(c["flagged_paths"])
            flag_cell = f"**{flag_n}**" if flag_n else "0"
            lines.append(
                f"| `{c['short_sha']}` | `{c['timestamp']}` | {c['author']} | "
                f"{c['files_count']} | {flag_cell} | {subj} |"
            )
        if len(commits) > max_commits:
            lines.append("")
            lines.append(f"_Showing {max_commits} of {len(commits)} commits._")
    lines.append("")

    # 3. Published compute rows & grants
    lines.append("## Published Compute Rows & Grants")
    ready = digest["rows_published"]["ready"]
    grants = digest["rows_published"]["grants"]
    if not ready and not grants:
        lines.append("")
        lines.append("_No ready rows or grants published in window._")
    else:
        if ready:
            lines.append("")
            lines.append(f"### Ready Rows ({len(ready)})")
            lines.append("")
            lines.append("| Row ID | Owner | Published (UTC) | Lane / Regions | Est (s) | Warnings |")
            lines.append("| --- | --- | --- | --- | ---: | ---: |")
            for r in ready[:max_rows]:
                lane_reg = f"{r.get('lane') or '-'} / {r.get('regions') or '-'}"
                est = r["estimate_s"] if r.get("estimate_s") is not None else "-"
                lines.append(
                    f"| `{r['id']}` | `{r['owner'] or '-'}` | `{r['published_at']}` | "
                    f"{lane_reg} | {est} | {r['publish_warnings_count']} |"
                )
            if len(ready) > max_rows:
                lines.append("")
                lines.append(f"_Showing {max_rows} of {len(ready)} ready rows._")
        if grants:
            lines.append("")
            lines.append(f"### Grants ({len(grants)})")
            lines.append("")
            lines.append("| Grant ID | Owner | At (UTC) | Kind | Pocket / CPUs | Minutes |")
            lines.append("| --- | --- | --- | --- | --- | ---: |")
            for g in grants[:max_rows]:
                pock_cpu = f"{g.get('pocket') or '-'} / {g.get('cpus') or '-'}"
                mins = g["minutes"] if g.get("minutes") is not None else "-"
                lines.append(
                    f"| `{g['id']}` | `{g['owner'] or '-'}` | `{g['published_at']}` | "
                    f"{g.get('kind') or '-'} | {pock_cpu} | {mins} |"
                )
            if len(grants) > max_rows:
                lines.append("")
                lines.append(f"_Showing {max_rows} of {len(grants)} grants._")
    lines.append("")

    # 4. Agent dispatch audit
    audit = digest["dispatch_audit"]
    lines.append("## Agent Dispatch Audit")
    lines.append("")
    if not audit.get("present"):
        lines.append("_Audit log not present._")
    elif audit["event_count"] == 0:
        lines.append("_0 dispatch audit events in window._")
    else:
        verdicts = ", ".join(f"`{k}`={v}" for k, v in audit["verdict_counts"].items())
        lines.append(
            f"- **Events**: {audit['event_count']} across {audit['distinct_sessions']} session(s) "
            f"({verdicts})"
        )
        if audit["finding_counts"]:
            fstr = ", ".join(f"`{k}`={v}" for k, v in audit["finding_counts"].items())
            lines.append(f"- **Findings**: {fstr}")

    if digest["warnings"]:
        lines.append("")
        lines.append("## Warnings")
        lines.append("")
        for w in digest["warnings"]:
            lines.append(f"- {w}")

    return "\n".join(lines) + "\n"


def build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description=(
            "Read-only Codex/agent activity digest (commits, published compute rows, "
            "and flagged human-only / promotion / production paths)."
        )
    )
    p.add_argument(
        "--since",
        default=DEFAULT_SINCE,
        help="Lookback window: relative duration (e.g. 24h, 7d, 30m) or ISO-8601 UTC timestamp (default: 24h)",
    )
    p.add_argument(
        "--author",
        default=None,
        help="Optional git --author filter (substring or regex)",
    )
    p.add_argument(
        "--owner",
        default=None,
        help="Optional compute-row owner substring filter (case-insensitive)",
    )
    p.add_argument(
        "--repo",
        action="append",
        dest="repos",
        default=None,
        help=f"Git repository to inspect (repeatable; default: {DEFAULT_REPO})",
    )
    p.add_argument(
        "--flags-dir",
        default=DEFAULT_FLAGS_DIR,
        help=f"Compute-flags directory containing ready/*.json and grants/*.json (default: {DEFAULT_FLAGS_DIR})",
    )
    p.add_argument(
        "--human-only-paths",
        default=DEFAULT_HUMAN_ONLY_PATHS,
        help=f"Path to human_only_paths.yaml (default: {DEFAULT_HUMAN_ONLY_PATHS})",
    )
    p.add_argument(
        "--audit-log",
        default=DEFAULT_AUDIT_LOG,
        help=f"Path to agent_dispatch_audit.jsonl (default: {DEFAULT_AUDIT_LOG})",
    )
    p.add_argument(
        "--format",
        choices=("md", "json"),
        default="md",
        help="Output format: md or json (default: md)",
    )
    p.add_argument(
        "--fail-on-flagged",
        action="store_true",
        help="Exit non-zero (1) if flagged_count > 0",
    )
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    repos = [Path(r) for r in (args.repos or [DEFAULT_REPO])]
    flags_dir = Path(args.flags_dir) if args.flags_dir else None
    human_only = Path(args.human_only_paths) if args.human_only_paths else None
    audit_log = Path(args.audit_log) if args.audit_log else None

    try:
        digest = build_digest(
            repos=repos,
            since_spec=args.since,
            author=args.author,
            owner=args.owner,
            flags_dir=flags_dir,
            human_only_paths=human_only,
            audit_log=audit_log,
        )
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.format == "json":
        print(json.dumps(digest, indent=2, sort_keys=False))
    else:
        sys.stdout.write(render_markdown(digest))

    if args.fail_on_flagged and digest["flagged_count"] > 0:
        return EXIT_FLAGGED
    return EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
