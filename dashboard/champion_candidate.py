"""Champion-candidate reader for ``/api/candidate`` (stdlib-only).

``/loop`` follows the unified champion candidate the way ``/amd-ai-lab/`` follows
production. Two sources, kept apart on purpose:

* a checked-in POINTER, ``dashboard/data/champion_candidate.json``: which branch
  is the candidate, the promotion gates (each with the commit it was recorded
  at) and the measured candidate-vs-baseline cells. Maintained by whoever
  advances the candidate; it is a statement made at ``as_of``, not a live read.
* a LIVE git scan of ``llama.cpp-experimental``: the branch head, the commits it
  carries past the frozen production tag, and the device lanes that are ahead
  of it and not yet folded in.

The scan is what keeps the pointer honest: a gate recorded at a commit that is
not the branch head gets ``covers_head: false`` (and ``gates_cover_head`` goes
false), so the page says so instead of showing yesterday's PASS over today's tree.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import time
from pathlib import Path
from typing import Any

SCHEMA = "epyc.dashboard.champion_candidate.v1"
POINTER_SCHEMA = "epyc.dashboard.champion_candidate_pointer.v1"
POINTER_PATH = Path(os.environ.get(
    "EPYC_CHAMPION_CANDIDATE_POINTER",
    str(Path(__file__).resolve().parent / "data" / "champion_candidate.json")))
REPO_PATH = Path(os.environ.get(
    "EPYC_CHAMPION_CANDIDATE_REPO", "/mnt/raid0/llm/llama.cpp-experimental"))

_CACHE: dict[str, Any] | None = None
_CACHE_TS = 0.0
_CACHE_TTL_S = 30.0
_MAX_COMMITS = 400
_MAX_LANES = 8

# Surface of a commit, from its subject prefix ("hip,fa: ..."). A heuristic over
# the fork's own commit-subject convention; the payload labels it as such.
_GPU = re.compile(r"\b(hip|cuda|rocm|gpu|mi210|gfx90a|mfma)\b")
_CPU = re.compile(r"\b(cpu|iqk|avx\d*|vnni|numa|k27|zen\d?)\b")
_SERVING = re.compile(r"\b(server|llama|kv|kv-cache|kpf|dflash|df2|common|sampling|grammar)\b")
_TESTS = re.compile(r"\b(tests?|ci|build)\b")


def classify_surface(subject: str) -> str:
    prefix = subject.split(":", 1)[0].lower() if ":" in subject else ""
    if not prefix or len(prefix) > 60:
        return "other"
    if _GPU.search(prefix):
        return "gpu"
    if _CPU.search(prefix):
        return "cpu"
    if prefix.startswith("test"):
        return "tests"
    if _SERVING.search(prefix):
        return "serving"
    if _TESTS.search(prefix):
        return "tests"
    return "other"


def _git(repo: Path, args: list[str], timeout: float = 6.0) -> str | None:
    try:
        out = subprocess.check_output(
            ["git", "-C", str(repo), *args], stderr=subprocess.DEVNULL, timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        return None
    return out.decode("utf-8", errors="replace").strip()


def _read_pointer(path: Path) -> tuple[dict | None, str | None]:
    try:
        raw = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return None, f"candidate pointer missing: {path}"
    except OSError as exc:
        return None, f"candidate pointer unreadable: {exc}"
    try:
        data = json.loads(raw)
    except ValueError as exc:
        return None, f"candidate pointer is not JSON: {exc}"
    if not isinstance(data, dict) or data.get("schema") != POINTER_SCHEMA:
        return None, f"candidate pointer has no schema {POINTER_SCHEMA}"
    cand = data.get("candidate")
    if not isinstance(cand, dict) or not cand.get("branch"):
        return None, "candidate pointer names no candidate.branch"
    return data, None


def _resolve(repo: Path, names: list[str]) -> tuple[str | None, str | None]:
    for name in names:
        if not name:
            continue
        sha = _git(repo, ["rev-parse", "--verify", "--quiet", f"{name}^{{commit}}"])
        if sha:
            return sha, name
    return None, None


def _commits(repo: Path, base: str, head: str) -> list[dict[str, Any]]:
    raw = _git(repo, ["log", "--no-merges", f"-n{_MAX_COMMITS}", "--date=short",
                      "--pretty=format:%h\t%ad\t%s", f"{base}..{head}"]) or ""
    out = []
    for line in raw.splitlines():
        parts = line.split("\t", 2)
        if len(parts) == 3:
            out.append({"sha": parts[0], "date": parts[1], "subject": parts[2],
                        "surface": classify_surface(parts[2])})
    return out


def _count(repo: Path, rng: str, *extra: str) -> int | None:
    raw = _git(repo, ["rev-list", "--count", *extra, rng])
    return int(raw) if raw and raw.isdigit() else None


def _lanes(repo: Path, head: str, own_branch: str) -> list[dict[str, Any]]:
    """Local branches that contain the candidate head and are ahead of it."""
    raw = _git(repo, ["for-each-ref", "refs/heads", "--sort=-committerdate",
                      f"--contains={head}",
                      "--format=%(refname:short)\t%(objectname:short)\t%(committerdate:short)"],
               timeout=10.0) or ""
    lanes = []
    for line in raw.splitlines():
        parts = line.split("\t")
        if len(parts) != 3 or parts[0] == own_branch:
            continue
        ahead = _count(repo, f"{head}..{parts[0]}", "--no-merges")
        if not ahead:
            continue
        lanes.append({"branch": parts[0], "head": parts[1], "date": parts[2], "ahead": ahead})
        if len(lanes) >= _MAX_LANES:
            break
    return lanes


def read_candidate(*, pointer_path: Path | None = None, repo: Path | None = None,
                   use_cache: bool = True) -> dict[str, Any]:
    global _CACHE, _CACHE_TS
    default_call = pointer_path is None and repo is None
    now = time.monotonic()
    if use_cache and default_call and _CACHE is not None and (now - _CACHE_TS) < _CACHE_TTL_S:
        return _CACHE
    pointer_path = pointer_path or POINTER_PATH
    repo = repo or REPO_PATH

    payload: dict[str, Any] = {
        "schema": SCHEMA,
        "sampled_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "pointer_path": str(pointer_path),
        "repo_path": str(repo),
        "present": False,
        "error": None,
        "surface_rule": "commit surface is inferred from the subject prefix (heuristic)",
    }
    pointer, error = _read_pointer(pointer_path)
    if pointer is None:
        payload["error"] = error
        return payload

    cand = dict(pointer["candidate"])
    prod = dict(pointer.get("production") or {})
    payload.update({
        "present": True,
        "as_of": pointer.get("as_of"),
        "source_doc": pointer.get("source_doc"),
        "candidate": cand,
        "production": prod,
        "gates": [dict(g) for g in (pointer.get("gates") or []) if isinstance(g, dict)],
        "measurements": pointer.get("measurements") or [],
        "git": {"scanned": False, "error": None},
    })

    git: dict[str, Any] = payload["git"]
    if not repo.exists():
        git["error"] = f"repository not readable: {repo}"
    else:
        branch = cand["branch"]
        head, head_ref = _resolve(repo, [branch, cand.get("remote_ref") or ""])
        base, base_ref = _resolve(repo, [prod.get("tag") or "", prod.get("commit") or ""])
        if not head:
            git["error"] = f"candidate branch {branch} does not resolve in {repo}"
        elif not base:
            git["error"] = "production anchor does not resolve in the experimental repository"
        else:
            commits = _commits(repo, base, head)
            by_surface: dict[str, int] = {}
            for c in commits:
                by_surface[c["surface"]] = by_surface.get(c["surface"], 0) + 1
            # Per gate: was it recorded at the tree the branch points at now?
            for gate in payload["gates"]:
                recorded, _ = _resolve(repo, [str(gate.get("recorded_at_commit") or "")])
                gate["covers_head"] = None if not gate.get("recorded_at_commit") else recorded == head
                gate["commits_since"] = (
                    None if not recorded else 0 if recorded == head
                    else _count(repo, f"{recorded}..{head}", "--no-merges"))
            passed = [g for g in payload["gates"] if g.get("status") == "pass"]
            git.update({
                "scanned": True,
                "head": head, "head_short": head[:9], "head_ref": head_ref,
                "head_date": _git(repo, ["log", "-1", "--date=short", "--format=%ad", head]),
                "production_commit": base, "production_ref": base_ref,
                "commits_past_production": _count(repo, f"{base}..{head}", "--no-merges"),
                "merges_past_production": _count(repo, f"{base}..{head}", "--merges"),
                "production_ahead_of_candidate": _count(repo, f"{head}..{base}"),
                "by_surface": by_surface,
                "commits": commits,
                "commits_truncated": len(commits) >= _MAX_COMMITS,
                "gates_cover_head": all(g["covers_head"] is True for g in passed),
                "passes_not_covering_head": [g.get("id") for g in passed
                                             if g["covers_head"] is not True],
                "lanes": _lanes(repo, head, branch),
            })

    if default_call:
        _CACHE, _CACHE_TS = payload, now
    return payload
