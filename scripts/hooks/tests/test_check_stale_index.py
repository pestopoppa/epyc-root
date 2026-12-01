"""check_stale_index.py — exercised as a real pre-commit hook in a throwaway repo.

Reproduces 152953c06: another session's file sits in the shared index at an older
version than the working tree, and a commit that names different files records it.
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

CHECKER = Path(__file__).resolve().parents[1] / "check_stale_index.py"


def run(repo: Path, *args: str, env: dict | None = None, check: bool = True) -> subprocess.CompletedProcess:
    full_env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    full_env.update(
        GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid",
        GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.invalid",
        GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull,
    )
    full_env.update(env or {})
    return subprocess.run(["git", *args], cwd=repo, env=full_env, check=check, capture_output=True, text=True)


@pytest.fixture()
def repo(tmp_path: Path) -> Path:
    r = tmp_path / "repo"
    r.mkdir()
    run(r, "init", "-q", "-b", "main")
    (r / "shared.md").write_text("v1\n")
    (r / "mine.md").write_text("mine v1\n")
    run(r, "add", "shared.md", "mine.md")
    run(r, "commit", "-q", "-m", "base")
    hook = r / ".git" / "hooks" / "pre-commit"
    hook.write_text(f"#!/bin/bash\nexec {sys.executable} {CHECKER}\n")
    hook.chmod(0o755)
    return r


def make_index_stale(r: Path) -> None:
    """Leave shared.md in the index at v2 while HEAD and the working tree hold v3."""
    (r / "shared.md").write_text("v2\n")
    run(r, "add", "shared.md")                      # the other session staged v2 ...
    (r / "shared.md").write_text("v3 checkpoint\n")
    run(r, "commit", "-q", "-m", "other session", "--", "shared.md")  # ... then committed v3
    # A pathspec commit refreshes the real index too, so put the old blob back by hand.
    blob = subprocess.run(["git", "hash-object", "-w", "--stdin"], cwd=r, input="v2\n",
                          capture_output=True, text=True, check=True).stdout.strip()
    run(r, "update-index", "--cacheinfo", f"100644,{blob},shared.md")


def head_content(r: Path, path: str) -> str:
    return run(r, "show", f"HEAD:{path}").stdout


def test_bare_commit_with_stale_entry_is_refused(repo: Path) -> None:
    make_index_stale(repo)
    (repo / "mine.md").write_text("mine v2\n")
    run(repo, "add", "mine.md")
    res = run(repo, "commit", "-q", "-m", "my change", check=False)
    assert res.returncode != 0
    assert "stale index" in res.stderr and "shared.md" in res.stderr
    assert "mine.md" not in res.stderr.split("revert newer work in:")[1].split("Fix:")[0]
    assert head_content(repo, "shared.md") == "v3 checkpoint\n"


def test_pathspec_commit_lands_and_leaves_other_file_alone(repo: Path) -> None:
    make_index_stale(repo)
    (repo / "mine.md").write_text("mine v2\n")
    run(repo, "commit", "-q", "-m", "my change", "--", "mine.md")
    assert head_content(repo, "mine.md") == "mine v2\n"
    assert head_content(repo, "shared.md") == "v3 checkpoint\n"


def test_ordinary_add_then_commit_passes(repo: Path) -> None:
    (repo / "mine.md").write_text("mine v2\n")
    (repo / "new.md").write_text("new\n")
    run(repo, "add", "mine.md", "new.md")
    run(repo, "commit", "-q", "-m", "ordinary")
    assert head_content(repo, "new.md") == "new\n"


def test_staged_deletion_passes(repo: Path) -> None:
    run(repo, "rm", "-q", "mine.md")
    run(repo, "commit", "-q", "-m", "delete")
    assert run(repo, "ls-files", "mine.md").stdout == ""


def test_override_allows_partial_staging(repo: Path) -> None:
    make_index_stale(repo)
    res = run(repo, "commit", "-q", "-m", "deliberate", env={"EPYC_ALLOW_STALE_INDEX": "1"})
    assert res.returncode == 0
    assert "bypassed" in res.stderr


def test_merge_in_progress_is_skipped(repo: Path) -> None:
    make_index_stale(repo)
    (repo / ".git" / "MERGE_HEAD").write_text(run(repo, "rev-parse", "HEAD").stdout)
    res = subprocess.run([sys.executable, str(CHECKER)], cwd=repo, capture_output=True, text=True)
    assert res.returncode == 0
