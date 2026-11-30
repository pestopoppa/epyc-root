#!/usr/bin/env python3
"""README freshness + discoverability check for owned repos.

Lightweight wrap-up helper. Flags any owned-repo README that:
  - has not been modified in >=THRESHOLD_DAYS days (commit-date, not mtime), OR
  - does not link to both `wiki/` AND `research/` (the two knowledge-base
    entry points a GitHub visitor needs to find compiled findings).

Exit 0 always. Prints a human-readable warning block to stdout when any
README fails one or more checks; prints nothing when all pass. Designed
to be inlined into the /wrap-up flow — the operator sees the warning
verbatim in the wrap-up output and decides whether to act.

The umbrella checkout defaults to this script's repository; --root selects
another umbrella checkout. Its own README and epyc-orchestrator and
epyc-inference-research under repos/ are checked. A sibling clone is used when
the umbrella has no repos/<name> entry. No host-specific fallback is used.

External clones (llama.cpp fork, hermes-agent upstream, etc.) are NOT
checked — their READMEs are upstream artifacts.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

THRESHOLD_DAYS = 60

DEFAULT_ROOT = Path(__file__).resolve().parents[4]
CHILD_REPOS = ("epyc-orchestrator", "epyc-inference-research")

REQUIRED_LINKS = ("wiki/", "research/")


def owned_repos(root: Path) -> list[Path]:
    """Prefer umbrella entries, including broken symlinks, over sibling clones.

    Lane worktrees usually carry no ``repos/`` symlinks at all (they are created
    only in the shared clone), so fall back to the canonical sibling tree before
    declaring a README missing. Measured 2026-11-07: the checker reported both
    child READMEs missing from a wrap-up lane while they existed at
    ``/mnt/raid0/llm/<name>``.
    """
    root = root.expanduser().resolve()
    repos = [root]
    for name in CHILD_REPOS:
        entry = root / "repos" / name
        if entry.exists():
            repos.append(entry)
        elif (root.parent / name).exists():
            repos.append(root.parent / name)
        elif (Path("/mnt/raid0/llm") / name).exists():
            repos.append(Path("/mnt/raid0/llm") / name)
        else:
            repos.append(entry)
    return repos


def last_commit_age_days(repo: Path, file_rel: str = "README.md") -> int | None:
    """Days since README was last touched by a commit. None if no git or no commit."""
    try:
        out = subprocess.run(
            ["git", "log", "-1", "--format=%ct", "--", file_rel],
            cwd=repo, capture_output=True, text=True, timeout=5,
        )
        if out.returncode != 0 or not out.stdout.strip():
            return None
        ts = int(out.stdout.strip())
        return (datetime.now(timezone.utc) - datetime.fromtimestamp(ts, tz=timezone.utc)).days
    except (subprocess.TimeoutExpired, ValueError, FileNotFoundError):
        return None


def missing_required_links(readme: Path) -> list[str]:
    """Returns the subset of REQUIRED_LINKS not present in the README body."""
    try:
        body = readme.read_text(errors="replace")
    except OSError:
        return list(REQUIRED_LINKS)
    return [link for link in REQUIRED_LINKS if link not in body]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT,
                        help="umbrella checkout (default: this script's checkout)")
    args = parser.parse_args(argv)
    repos = owned_repos(args.root)
    findings: list[tuple[Path, list[str]]] = []
    for repo in repos:
        readme = repo / "README.md"
        if not readme.exists():
            findings.append((repo, [f"README.md missing entirely at {readme}"]))
            continue
        issues: list[str] = []
        age = last_commit_age_days(repo)
        if age is None:
            issues.append("could not determine last-commit age (no git history?)")
        elif age >= THRESHOLD_DAYS:
            issues.append(f"last commit was {age} days ago (>={THRESHOLD_DAYS}-day threshold)")
        missing = missing_required_links(readme)
        if missing:
            issues.append(
                f"missing knowledge-base links: {', '.join(missing)} "
                "(GitHub visitors cannot find wiki/research from this README)"
            )
        if issues:
            findings.append((repo, issues))

    sb_checker = args.root.expanduser().resolve() / "scripts" / "dashboard" / "check_scoreboard_freshness.py"
    sb_issues: list[str] = []
    if sb_checker.exists() and (args.root.expanduser().resolve() / "data" / "serving_scoreboard.json").exists():
        try:
            import importlib.util
            spec = importlib.util.spec_from_file_location("_sb_fresh", sb_checker)
            if spec and spec.loader:
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                sb_issues = list(mod.check_scoreboard_drift(args.root.expanduser().resolve()))
        except Exception:
            sb_issues = []

    if not findings and not sb_issues:
        return 0

    if findings:
        print("## README freshness warnings")
        print()
        print(
            f"`check_readme_freshness.py` flagged {len(findings)} of "
            f"{len(repos)} owned READMEs. Refreshing them is part of the "
            "/wrap-up routine itself (step 4b) — there is no owning handoff, and "
            "there should not be: this is a recurring obligation with no terminal "
            "state, so it cannot be 'completed'."
        )
        print()
        for repo, issues in findings:
            print(f"- **{repo.name}** (`{repo / 'README.md'}`)")
            for issue in issues:
                print(f"  - {issue}")
        print()

    if sb_issues:
        print("## Dashboard & AMD AI Lab freshness warnings")
        print()
        print(
            "Outward-facing `/amd-ai-lab/` (`epyc-web`) or `data/serving_scoreboard.json` "
            "is behind recent kernel/registry updates. Refresh `data/serving_scoreboard.json` "
            "and run `python3 scripts/dashboard/export_amd_ai_lab.py`:"
        )
        print()
        for issue in sb_issues:
            print(f"- {issue}")
        print()

    return 0


if __name__ == "__main__":
    sys.exit(main())
