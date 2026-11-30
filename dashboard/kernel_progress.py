"""Recent kernel R&D progress reader for `/api/kernel_progress` (stdlib-only).

Surfaces actual recent kernel engineering progress (recent commits in
`epyc-llama` / `llama.cpp-experimental` and `epyc-inference-research`, active
branches, and production freeze anchor) so `/loop` shows real progress even
while `autokernel/loop/` is held under `op-ak-hold`.
"""
from __future__ import annotations

import os
import subprocess
import time
from pathlib import Path
from typing import Any

_CACHE: dict[str, Any] | None = None
_CACHE_TS: float = 0.0
_CACHE_TTL_S = 30.0


def _git(repo: Path, args: list[str], timeout: float = 4.0) -> str | None:
    if not repo.exists():
        return None
    try:
        out = subprocess.check_output(
            ["git", "-C", str(repo), *args],
            stderr=subprocess.DEVNULL,
            timeout=timeout,
        )
        return out.decode("utf-8", errors="replace").strip()
    except (OSError, subprocess.SubprocessError):
        return None


def _repo_summary(label: str, path: Path, limit: int = 12) -> dict[str, Any]:
    if not path.exists():
        return {"repo": label, "path": str(path), "present": False, "branch": None, "commits": []}
    branch = _git(path, ["rev-parse", "--abbrev-ref", "HEAD"])
    head = _git(path, ["rev-parse", "--short=10", "HEAD"])
    log_raw = _git(path, [
        "log", f"-n{limit}", "--date=short",
        "--pretty=format:%h\t%ad\t%s",
    ]) or ""
    commits = []
    for line in log_raw.splitlines():
        parts = line.split("\t", 2)
        if len(parts) == 3:
            commits.append({"sha": parts[0], "date": parts[1], "subject": parts[2]})
    branches_raw = _git(path, ["branch", "--sort=-committerdate", "--format=%(refname:short)\t%(committerdate:short)"]) or ""
    branches = []
    for line in branches_raw.splitlines()[:8]:
        parts = line.split("\t", 1)
        if len(parts) == 2:
            branches.append({"name": parts[0], "date": parts[1]})
    return {
        "repo": label,
        "path": str(path),
        "present": True,
        "branch": branch,
        "head": head,
        "branches": branches,
        "commits": commits,
    }


def read_kernel_progress() -> dict[str, Any]:
    global _CACHE, _CACHE_TS
    now = time.monotonic()
    if _CACHE is not None and (now - _CACHE_TS) < _CACHE_TTL_S:
        return _CACHE

    llama_exp = Path("/mnt/raid0/llm/llama.cpp-experimental")
    llama_prod = Path("/mnt/raid0/llm/llama.cpp")
    research = Path("/mnt/raid0/llm/epyc-inference-research")

    repos = []
    if llama_exp.exists():
        repos.append(_repo_summary("llama.cpp-experimental", llama_exp, limit=14))
    repos.append(_repo_summary("epyc-inference-research", research, limit=14))
    repos.append(_repo_summary("llama.cpp (production)", llama_prod, limit=5))

    payload = {
        "schema": "epyc.dashboard.kernel_progress.v1",
        "sampled_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "era": "E22-cpu-membw-ddr5-5600-20261129",
        "autokernel_loop_hold": "op-ak-hold (autonomous loop held per 2026-11-29 Reset Directive)",
        "repos": repos,
    }
    _CACHE = payload
    _CACHE_TS = now
    return payload
