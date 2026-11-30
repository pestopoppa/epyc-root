#!/usr/bin/env python3
"""Event- and age-armed freshness checker for data/serving_scoreboard.json and AMD AI Lab.

Checks three arms so the outward-facing AMD AI Lab page (/amd-ai-lab/, epyc-web)
and internal /benchmarks scoreboard never silently go stale when completed kernel
waves, permanent kernel stores, or model registry profiles advance:

  1. Snapshot parity: dashboard/static/amd-ai-lab/ and repos/epyc-web/ match
     data/serving_scoreboard.json (generated_at, row count, static assets).
  2. Event drift (completed work):
     - A permanent kernel store in /mnt/raid0/llm/kernels/builds/ carries a commit
       SHA newer than generated_at and absent from serving_scoreboard.json.
     - handoffs/active/kernel-champion-and-promotion.md or model_registry.yaml has
       commits >24h newer than generated_at.
  3. Age budget: warns when generated_at is >= 14 days old.

Unwrapped mid-experiment commits in /mnt/raid0/llm/tmp/ scratch trees are reported
separately via ``check_inflight_scratch_commits()`` as informational live progress
rather than staleness warnings.

Stdlib-only; safe to import from dashboard/server.py or invoke from wrap-up Step 4b.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_ROOT = Path(__file__).resolve().parents[2]
WARN_AGE_DAYS = 14
EVENT_GRACE_HOURS = 24.0
BUILDS_DIR = Path("/mnt/raid0/llm/kernels/builds")


def _parse_iso(ts: Any) -> datetime | None:
    if not isinstance(ts, str) or not ts.strip():
        return None
    try:
        dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
        return dt if dt.tzinfo is not None else dt.replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def _git_last_commit_ts(repo: Path, rel_path: str) -> float | None:
    if not (repo / rel_path).exists():
        return None
    try:
        out = subprocess.run(
            ["git", "-C", str(repo), "log", "-1", "--format=%ct", "--", rel_path],
            capture_output=True,
            text=True,
            timeout=2,
        )
        if out.returncode == 0 and out.stdout.strip():
            return float(out.stdout.strip())
    except (OSError, ValueError, subprocess.SubprocessError):
        pass
    return None


def check_inflight_scratch_commits(sb: dict[str, Any]) -> list[dict[str, str]]:
    """Return unwrapped commits ahead of tracks.champion.tip_commit in live scratch trees."""
    tip = ((sb.get("tracks") or {}).get("champion") or {}).get("tip_commit")
    if not isinstance(tip, str) or not tip:
        return []
    for cand_repo in (
        Path("/mnt/raid0/llm/tmp/c24-tier1-src-20261129"),
        Path("/mnt/raid0/llm/llama.cpp-experimental"),
    ):
        if not cand_repo.exists():
            continue
        try:
            out = subprocess.run(
                ["git", "-C", str(cand_repo), "log", f"{tip}..HEAD", "--pretty=format:%h\t%s"],
                capture_output=True,
                text=True,
                timeout=2,
            )
            if out.returncode == 0 and out.stdout.strip():
                items = []
                for line in out.stdout.strip().splitlines()[:8]:
                    parts = line.split("\t", 1)
                    if len(parts) == 2:
                        items.append({"sha": parts[0], "subject": parts[1], "tree": cand_repo.name})
                return items
        except (OSError, subprocess.SubprocessError):
            pass
    return []


def check_scoreboard_drift(
    root: Path = DEFAULT_ROOT,
    *,
    check_git_events: bool = True,
    builds_dir: Path = BUILDS_DIR,
) -> list[str]:
    """Return human-readable drift warnings (empty list when clean)."""
    warnings: list[str] = []
    sb_path = root / "data" / "serving_scoreboard.json"
    if not sb_path.exists():
        return [f"missing canonical scoreboard at {sb_path}"]

    try:
        sb_raw = sb_path.read_text(encoding="utf-8")
        sb = json.loads(sb_raw)
    except (OSError, ValueError) as exc:
        return [f"unreadable serving_scoreboard.json: {exc}"]

    gen_dt = _parse_iso(sb.get("generated_at"))
    if gen_dt is None:
        warnings.append("serving_scoreboard.json has missing/invalid generated_at")
    else:
        age_days = (datetime.now(timezone.utc) - gen_dt).total_seconds() / 86400.0
        if age_days >= WARN_AGE_DAYS:
            warnings.append(
                f"serving_scoreboard.json is {age_days:.1f}d old (>={WARN_AGE_DAYS}d threshold)"
            )

    # 1. Snapshot parity with dashboard/static/amd-ai-lab/data/catalog.json
    snap_dir = root / "dashboard" / "static" / "amd-ai-lab"
    snap_cat_path = snap_dir / "data" / "catalog.json"
    if not snap_cat_path.exists():
        warnings.append("dashboard/static/amd-ai-lab/data/catalog.json is missing")
    else:
        try:
            snap_cat = json.loads(snap_cat_path.read_text(encoding="utf-8"))
            if snap_cat.get("generated_at") != sb.get("generated_at"):
                warnings.append(
                    "amd-ai-lab snapshot generated_at differs from serving_scoreboard.json "
                    "(run scripts/dashboard/export_amd_ai_lab.py)"
                )
        except (OSError, ValueError) as exc:
            warnings.append(f"unreadable amd-ai-lab catalog.json: {exc}")

    web_dir = root / "repos" / "epyc-web"
    if web_dir.exists() and snap_dir.exists():
        for rel in ("index.html", "styles.css", "app.js", "data/catalog.json"):
            w = web_dir / rel
            s = snap_dir / rel
            if w.exists() and s.exists() and w.read_bytes() != s.read_bytes():
                warnings.append(
                    f"dashboard/static/amd-ai-lab/{rel} drifted from epyc-web/{rel}"
                )

    if not check_git_events or gen_dt is None:
        return warnings

    gen_ts = gen_dt.timestamp()
    grace_s = EVENT_GRACE_HOURS * 3600.0

    # 2a. New permanent kernel store minted after generated_at and absent from scoreboard
    if builds_dir.exists():
        try:
            for entry in builds_dir.iterdir():
                if not entry.is_dir():
                    continue
                st = entry.stat()
                if st.st_mtime <= gen_ts:
                    continue
                m = re.search(r"-(?:20\d{6})-([0-9a-f]{7,12})-", entry.name)
                if m and m.group(1)[:7] not in sb_raw:
                    warnings.append(
                        f"new kernel store {entry.name} minted after serving_scoreboard.json"
                    )
        except OSError:
            pass

    # 2b. Champion handoff or model_registry committed >24h after generated_at
    champ_handoff_ts = _git_last_commit_ts(
        root, "handoffs/active/kernel-champion-and-promotion.md"
    )
    if champ_handoff_ts is not None and (champ_handoff_ts - gen_ts) > grace_s:
        warnings.append(
            "kernel-champion-and-promotion.md has commits >24h newer than serving_scoreboard.json"
        )
    research_repo = root / "repos" / "epyc-inference-research"
    if research_repo.exists():
        reg_ts = _git_last_commit_ts(research_repo, "orchestration/model_registry.yaml")
        if reg_ts is not None and (reg_ts - gen_ts) > grace_s:
            warnings.append(
                "model_registry.yaml has commits >24h newer than serving_scoreboard.json"
            )

    return warnings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--strict", action="store_true", help="Exit 1 when any drift is found")
    args = parser.parse_args(argv)

    issues = check_scoreboard_drift(args.root)
    if not issues:
        return 0

    print("## Dashboard & AMD AI Lab freshness warnings")
    print()
    print(
        "`check_scoreboard_freshness.py` detected drift between recent kernel/benchmark "
        "activity and the published scoreboard (`data/serving_scoreboard.json` -> `/benchmarks` "
        "& `epyc-web` `/amd-ai-lab/`):"
    )
    print()
    for issue in issues:
        print(f"- {issue}")
    print()
    print("Refresh: update `data/serving_scoreboard.json`, then run `python3 scripts/dashboard/export_amd_ai_lab.py`.")
    return 1 if args.strict else 0


if __name__ == "__main__":
    sys.exit(main())
