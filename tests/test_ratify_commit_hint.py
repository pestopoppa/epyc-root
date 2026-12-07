"""Commit hints include only paths with changes relative to HEAD."""

import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SHELL_FILES = [
    "scripts/operator/lib/ratify_receipt.sh",
    "scripts/operator/ratify_20261204_champion_branch_rule.sh",
    "scripts/operator/ratify_20261204_champion_tracks_and_rebase.sh",
    "scripts/operator/ratify_20261204_ceremony_cut.sh",
    "scripts/operator/ratify_20261201_containment_static_vars.sh",
    "scripts/operator/ratify_20261201_agent_files_consistency.sh",
]


def test_changed_paths(tmp_path):
    def git(*args):
        return subprocess.run(
            ["git", "-C", str(tmp_path), *args],
            check=True,
            capture_output=True,
            text=True,
            env={**os.environ, "GIT_AUTHOR_NAME": "Test", "GIT_AUTHOR_EMAIL": "test@example.com",
                 "GIT_COMMITTER_NAME": "Test", "GIT_COMMITTER_EMAIL": "test@example.com"},
        ).stdout.strip()

    git("init", "-q")
    for name in ("script.sh", "modified.json", "staged.json"):
        (tmp_path / name).write_text("original\n")
    git("add", "script.sh", "modified.json", "staged.json")
    tree = git("write-tree")
    commit = git("commit-tree", tree, "-m", "initial")
    git("update-ref", "HEAD", commit)
    (tmp_path / "modified.json").write_text("changed\n")
    (tmp_path / "staged.json").write_text("staged\n")
    git("add", "staged.json")
    (tmp_path / "staged.json").write_text("original\n")
    (tmp_path / "receipt.json").write_text("new\n")
    result = subprocess.run(
        ["bash", "-c", 'source "$1"; shift; ratify_changed_paths "$@"', "bash",
         str(ROOT / SHELL_FILES[0]), "script.sh", "modified.json", "staged.json", "receipt.json"],
        check=True, capture_output=True, text=True, env={**os.environ, "ROOT": str(tmp_path)},
    )
    assert result.stdout.splitlines() == ["modified.json", "staged.json", "receipt.json"]


def test_shell_syntax():
    subprocess.run(["bash", "-n", *(str(ROOT / path) for path in SHELL_FILES)], check=True)
