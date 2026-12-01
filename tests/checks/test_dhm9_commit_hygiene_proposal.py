"""Unit tests for scripts/checks/dhm9_commit_hygiene_proposal.py (DHM-9)."""
from __future__ import annotations

import io
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "checks"))

import dhm9_commit_hygiene_proposal as prop  # noqa: E402

SHARED_ROOTS = {
    "/workspace",
    "/mnt/raid0/llm/epyc-root",
    "/mnt/raid0/llm/epyc-orchestrator",
    "/mnt/raid0/llm/epyc-inference-research",
    "/mnt/raid0/llm/llama.cpp",
    "/mnt/raid0/llm/worktrees/lane0",
}


def fake_shared(path: str) -> bool:
    norm = str(Path(path).resolve()) if path.startswith("/") else path
    return any(norm == s or norm.startswith(s + "/") for s in SHARED_ROOTS)


@pytest.mark.parametrize(
    "cmd,expected_reason",
    [
        # Existing Rule A shapes
        ("git add -A", "wholesale_add"),
        ("git add --all", "wholesale_add"),
        ("git add -u", "wholesale_add"),
        ("git add .", "wholesale_add"),
        ('git commit -am "msg"', "wholesale_commit_a"),
        ('git commit -q -am "msg"', "wholesale_commit_a"),
        # Bypass 1: git -c / value-taking global options
        ('git -c user.name=Bot -c user.email=b@e.com commit -q -am "msg"', "wholesale_commit_a"),
        ("git -c advice.addIgnoredFile=false add -A", "wholesale_add"),
        ("git -C /mnt/raid0/llm/worktrees/lane0 -c user.name=Bot add -A", "wholesale_add"),
        ("git --git-dir=/workspace/.git --work-tree=/workspace add -A", "wholesale_add"),
        # Bypass 2: glued separator on `cd` before git
        ("cd /mnt/raid0/llm/worktrees/lane0; git add -u; git commit -m 'x'", "wholesale_add"),
        ("cd /mnt/raid0/llm/worktrees/lane0&&git add -A", "wholesale_add"),
        # Bypass 3: multi-cd command where an earlier cd targeted a non-shared dir
        ("cd /var/tmp/scratch && ls && cd /workspace && git add -A", "wholesale_add"),
        # Bypass 4: variable assignment + expansion, subshell, inline bash -c
        ("W=/mnt/raid0/llm/worktrees/lane0; cd $W && git add -A", "wholesale_add"),
        ("cd $UNKNOWN_WT && git add -A", "wholesale_add"),
        ("(cd /workspace && git add -A)", "wholesale_add"),
        ('bash -lc "cd /workspace && git add ."', "wholesale_add"),
        # Bypass 5: wholesale aliases and root pathspecs
        ("git stage -A", "wholesale_stage"),
        ("git stage .", "wholesale_stage"),
        ("git add ./", "wholesale_add"),
        ("git add :/", "wholesale_add"),
        ("git add *", "wholesale_add"),
        ("git add /workspace", "wholesale_add"),
        ("git add /workspace/", "wholesale_add"),
        ("git add -N .", "wholesale_add"),
    ],
)
def test_tightened_wga_closes_all_bypasses(cmd: str, expected_reason: str) -> None:
    blocked, reason, _ = prop.check_wholesale_command(
        cmd, payload_cwd="/workspace", shared_fn=fake_shared
    )
    assert blocked, f"expected block for {cmd!r}"
    assert reason == expected_reason


@pytest.mark.parametrize(
    "cmd",
    [
        # Legitimate pathspec staging & commits (0 false positives)
        "git add -- file1.py file2.py",
        "git add file1.py file2.py",
        "git add ./scripts/foo.py",
        "git add /workspace/scripts/foo.py",
        "git add -p scripts/foo.py",
        "git add -N -- scripts/new_file.py",
        "git stage -- file1.py",
        'git commit -m "add -A to the docs"',
        'git commit -m "git add . is banned"',
        'git commit --amend --no-edit',
        "git commit -F msg.txt 2>&1",
        "cat > /workspace/doc.md <<'EOF'\ngit add -A && git commit -am 'example'\nEOF",
        # Non-shared sandbox repos remain allowed
        "cd /var/tmp/sandbox && git add -A && git commit -am 'fixture'",
        "git -C /var/tmp/sandbox add -A",
        "git -C /var/tmp/sandbox -c user.name=Test commit -am 'fixture'",
        "cd /workspace && ls && cd /var/tmp/sandbox && git add -A",
    ],
)
def test_tightened_wga_zero_false_positives(cmd: str) -> None:
    blocked, reason, repo = prop.check_wholesale_command(
        cmd, payload_cwd="/workspace", shared_fn=fake_shared
    )
    assert not blocked, f"unexpected block ({reason}, {repo}) for {cmd!r}"


def test_cli_main_exit_codes(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.delenv("EPYC_ALLOW_COMMIT_HYGIENE_BYPASS", raising=False)
    monkeypatch.setenv("CLAUDE_PROJECT_DIR", "/workspace")

    bad = json.dumps({
        "tool_name": "Bash",
        "cwd": "/workspace",
        "tool_input": {"command": "git -c user.name=Bot add -A"},
    })
    monkeypatch.setattr(sys, "stdin", io.StringIO(bad))
    assert prop.main() == 2
    assert "BLOCKED: wholesale `git add`" in capsys.readouterr().err

    ok = json.dumps({
        "tool_name": "Bash",
        "cwd": "/workspace",
        "tool_input": {"command": "git add -- scripts/checks/dhm9_commit_hygiene_proposal.py"},
    })
    monkeypatch.setattr(sys, "stdin", io.StringIO(ok))
    assert prop.main() == 0
