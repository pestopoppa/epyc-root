"""Champion-candidate reader for ``/api/candidate`` (stdlib-only).

``/loop`` follows the unified champion candidate the way ``/amd-ai-lab/`` follows
production. Nothing here is hand-maintained status. Three sources, all read at
request time:

* **git** — the candidate IS the tip of one stable branch (``champion_ref`` in
  the policy file). Anything merged into that branch is on the page at the next
  scan, with no file to edit. Production is resolved live from the frozen tree's
  HEAD, never from a pinned commit.
* **receipts** — ``data/champion/receipts/*.json``, each bound to the commit it
  was recorded at (written by ``scripts/kernel/champion.py``). A gate is PASS
  only while a pass receipt exists for the commit the branch points at now, so
  every advance resets the gates by construction; a receipt at an ancestor
  renders as "pass, older commit" and is not counted.
* **policy** — ``dashboard/data/champion_policy.json``: the branch name and the
  gate definitions. It changes when the policy changes, not when the candidate
  advances.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import time
from pathlib import Path
from typing import Any

SCHEMA = "epyc.dashboard.champion_candidate.v2"
POLICY_SCHEMA = "epyc.champion.policy.v1"
RECEIPT_SCHEMA = "epyc.champion.receipt.v1"
REPO_ROOT = Path(__file__).resolve().parent.parent
POLICY_PATH = Path(os.environ.get(
    "EPYC_CHAMPION_POLICY", str(REPO_ROOT / "dashboard" / "data" / "champion_policy.json")))
RECEIPTS_DIR = Path(os.environ.get(
    "EPYC_CHAMPION_RECEIPTS", str(REPO_ROOT / "data" / "champion" / "receipts")))

_CACHE: dict[str, Any] | None = None
_CACHE_TS = 0.0
_CACHE_TTL_S = 30.0
_MAX_COMMITS = 400
_MAX_LANES = 8
_MAX_RECEIPTS = 2000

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


def git(repo: Path, args: list[str], timeout: float = 6.0) -> str | None:
    try:
        out = subprocess.check_output(
            ["git", "-C", str(repo), *args], stderr=subprocess.DEVNULL, timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        return None
    return out.decode("utf-8", errors="replace").strip()


def resolve(repo: Path, name: str) -> str | None:
    if not name:
        return None
    return git(repo, ["rev-parse", "--verify", "--quiet", f"{name}^{{commit}}"]) or None


def is_ancestor(repo: Path, older: str, newer: str) -> bool:
    try:
        return subprocess.call(
            ["git", "-C", str(repo), "merge-base", "--is-ancestor", older, newer],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=6.0) == 0
    except (OSError, subprocess.SubprocessError):
        return False


def count(repo: Path, rng: str, *extra: str) -> int | None:
    raw = git(repo, ["rev-list", "--count", *extra, rng])
    return int(raw) if raw and raw.isdigit() else None


def read_policy(path: Path | None = None) -> tuple[dict | None, str | None]:
    path = path or POLICY_PATH
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None, f"champion policy missing: {path}"
    except (OSError, ValueError) as exc:
        return None, f"champion policy unreadable: {exc}"
    if not isinstance(data, dict) or data.get("schema") != POLICY_SCHEMA:
        return None, f"champion policy has no schema {POLICY_SCHEMA}"
    for key in ("champion_ref", "repo", "production_tree"):
        if not data.get(key):
            return None, f"champion policy names no {key}"
    gates = data.get("gates")
    if not isinstance(gates, list) or not all(isinstance(g, dict) and g.get("id") for g in gates):
        return None, "champion policy lists no gates"
    return data, None


def read_receipts(directory: Path | None = None) -> tuple[list[dict], list[str]]:
    """Every well-formed receipt, plus the names of the files that were refused."""
    directory = directory or RECEIPTS_DIR
    good: list[dict] = []
    refused: list[str] = []
    try:
        paths = sorted(directory.glob("*.json"))[:_MAX_RECEIPTS]
    except OSError:
        return good, refused
    for path in paths:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            refused.append(path.name)
            continue
        if (not isinstance(data, dict) or data.get("schema") != RECEIPT_SCHEMA
                or data.get("kind") not in ("gate", "cell")
                or not re.fullmatch(r"[0-9a-f]{40}", str(data.get("commit") or ""))):
            refused.append(path.name)
            continue
        data["_file"] = path.name
        good.append(data)
    return good, refused


def production_identity(tree: Path) -> dict[str, Any]:
    """The frozen production kernel, resolved live from its own tree."""
    head = resolve(tree, "HEAD")
    if not head:
        return {"resolved": False, "error": f"production tree not readable: {tree}"}
    # The production name is whatever ref (tag or branch) the frozen tree's HEAD
    # carries; ``production-consolidated-vN`` is a branch on this fork.
    refs = [t for t in (git(tree, ["for-each-ref", "--points-at", head,
                                   "--format=%(refname:short)"]) or "").splitlines() if t]
    names = sorted({r.split("/")[-1] for r in refs if r.split("/")[-1].startswith("production-")})
    tag = names[-1] if names else None
    version = re.search(r"-v(\d+)$", tag or "")
    return {
        "resolved": True, "commit": head, "tag": tag,
        "label": f"v{version.group(1)}" if version else (tag or head[:9]),
        "next_label": f"v{int(version.group(1)) + 1}" if version else "next",
        "binary_id": count(tree, head),
    }


def _commits(repo: Path, base: str, head: str) -> list[dict[str, Any]]:
    raw = git(repo, ["log", "--no-merges", f"-n{_MAX_COMMITS}", "--date=short",
                     "--pretty=format:%h\t%ad\t%s", f"{base}..{head}"]) or ""
    out = []
    for line in raw.splitlines():
        parts = line.split("\t", 2)
        if len(parts) == 3:
            out.append({"sha": parts[0], "date": parts[1], "subject": parts[2],
                        "surface": classify_surface(parts[2])})
    return out


def unfolded_branches(repo: Path, head: str, own_branch: str) -> list[dict[str, Any]]:
    """Local branches that contain the champion tip and carry more."""
    raw = git(repo, ["for-each-ref", "refs/heads", "--sort=-committerdate",
                     f"--contains={head}",
                     "--format=%(refname:short)\t%(objectname:short)\t%(committerdate:short)"],
              timeout=10.0) or ""
    lanes = []
    for line in raw.splitlines():
        parts = line.split("\t")
        if len(parts) != 3 or parts[0] == own_branch:
            continue
        ahead = count(repo, f"{head}..{parts[0]}", "--no-merges")
        if not ahead:
            continue
        lanes.append({"branch": parts[0], "head": parts[1], "date": parts[2], "ahead": ahead})
        if len(lanes) >= _MAX_LANES:
            break
    return lanes


def _relate(repo: Path, receipts: list[dict], head: str) -> list[dict]:
    """Keep the receipts whose commit is the head or an ancestor of it."""
    kept: list[dict] = []
    seen: dict[str, int | None] = {}
    for rec in receipts:
        commit = rec["commit"]
        if commit not in seen:
            if commit == head:
                seen[commit] = 0
            elif is_ancestor(repo, commit, head):
                seen[commit] = count(repo, f"{commit}..{head}", "--no-merges")
            else:
                seen[commit] = -1
        since = seen[commit]
        if since is not None and since >= 0:
            kept.append({**rec, "commits_since": since, "covers_head": commit == head})
    return kept


def gate_states(policy: dict, receipts: list[dict]) -> list[dict[str, Any]]:
    """One row per policy gate; ``receipts`` are already related to the head."""
    rows = []
    for gate in policy["gates"]:
        row = {k: gate.get(k) for k in ("id", "step", "surface", "title", "what", "kind")}
        mine = sorted((r for r in receipts if r["kind"] == "gate" and r.get("gate") == gate["id"]),
                      key=lambda r: str(r.get("recorded_at") or ""))
        at_head = [r for r in mine if r["covers_head"]]
        older = [r for r in mine if not r["covers_head"]]
        chosen = at_head[-1] if at_head else None
        row.update({"status": "pending", "covers_head": None, "commits_since": None,
                    "recorded_at_commit": None, "recorded_at": None, "evidence": None,
                    "detail": gate.get("what")})
        if chosen is None and older:
            # Nearest ancestor first; the newest receipt at that commit wins.
            nearest = min(r["commits_since"] for r in older)
            chosen = [r for r in older if r["commits_since"] == nearest][-1]
        if chosen is not None:
            row.update({
                "status": chosen.get("status") if chosen.get("status") in ("pass", "fail") else "pending",
                "covers_head": chosen["covers_head"], "commits_since": chosen["commits_since"],
                "recorded_at_commit": chosen["commit"][:9], "recorded_at": chosen.get("recorded_at"),
                "evidence": chosen.get("evidence"), "detail": chosen.get("detail") or gate.get("what"),
                "receipt": chosen.get("_file"),
            })
        rows.append(row)
    return rows


def read_candidate(*, policy_path: Path | None = None, receipts_dir: Path | None = None,
                   repo: Path | None = None, production_tree: Path | None = None,
                   use_cache: bool = True) -> dict[str, Any]:
    global _CACHE, _CACHE_TS
    default_call = not any((policy_path, receipts_dir, repo, production_tree))
    now = time.monotonic()
    if use_cache and default_call and _CACHE is not None and (now - _CACHE_TS) < _CACHE_TTL_S:
        return _CACHE

    payload: dict[str, Any] = {
        "schema": SCHEMA,
        "sampled_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "present": False, "error": None,
        "surface_rule": "commit surface is inferred from the subject prefix (heuristic)",
    }
    policy, error = read_policy(policy_path)
    if policy is None:
        payload["error"] = error
        return payload
    repo = repo or Path(policy["repo"])
    production_tree = production_tree or Path(policy["production_tree"])
    ref = policy["champion_ref"]
    payload.update({"policy_path": str(policy_path or POLICY_PATH), "repo_path": str(repo),
                    "champion_ref": ref, "advance_command": policy.get("advance_command")})

    prod = production_identity(production_tree)
    prod["page"] = policy.get("production_page")
    if not prod.get("resolved"):
        payload["error"] = prod.get("error")
        return payload
    head = resolve(repo, f"refs/heads/{ref}")
    if not head:
        payload["error"] = (f"the champion branch {ref} does not exist in {repo}; "
                            f"create it with: {policy.get('advance_command') or 'champion.py adopt <branch>'}")
        return payload
    base = prod["commit"]
    if not is_ancestor(repo, base, head):
        payload["error"] = (f"the champion branch {ref} ({head[:9]}) does not descend from live "
                            f"production {prod.get('label')} ({base[:9]}); after a promotion the "
                            "champion restarts from the new production state")
        payload["production"] = prod
        return payload

    receipts, refused = read_receipts(receipts_dir)
    related = _relate(repo, receipts, head)
    gates = gate_states(policy, related)
    commits = _commits(repo, base, head)
    by_surface: dict[str, int] = {}
    for c in commits:
        by_surface[c["surface"]] = by_surface.get(c["surface"], 0) + 1
    stale_passes = [g["id"] for g in gates if g["status"] == "pass" and not g["covers_head"]]
    payload.update({
        "present": True,
        "candidate": {
            "label": prod["next_label"], "title": f"{prod['next_label']} unified candidate",
            "branch": ref, "repo_url": policy.get("repo_url"),
        },
        "production": prod,
        "gates": gates,
        "gates_passed_on_head": sum(1 for g in gates if g["status"] == "pass" and g["covers_head"]),
        "measurements": sorted(
            ({k: v for k, v in r.items() if not k.startswith("_")}
             for r in related if r["kind"] == "cell"),
            key=lambda r: (r["commits_since"], str(r.get("model")), str(r.get("shape")))),
        "receipts": {"dir": str(receipts_dir or RECEIPTS_DIR), "read": len(receipts),
                     "in_candidate": len(related), "refused": refused},
        "git": {
            "scanned": True, "error": None,
            "head": head, "head_short": head[:9],
            "head_date": git(repo, ["log", "-1", "--date=short", "--format=%ad", head]),
            "head_subject": git(repo, ["log", "-1", "--format=%s", head]),
            "commits_past_production": count(repo, f"{base}..{head}", "--no-merges"),
            "merges_past_production": count(repo, f"{base}..{head}", "--merges"),
            "by_surface": by_surface,
            "commits": commits,
            "commits_truncated": len(commits) >= _MAX_COMMITS,
            "gates_cover_head": not stale_passes,
            "passes_not_covering_head": stale_passes,
            "lanes": unfolded_branches(repo, head, ref),
        },
    })
    if default_call:
        _CACHE, _CACHE_TS = payload, now
    return payload
