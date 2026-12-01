"""Tests for scripts/git/commit_paths.py. Everything runs in throwaway repos under tmp_path."""
from __future__ import annotations

import json
import os
import stat
import subprocess
import sys
from pathlib import Path

import pytest

HELPER = Path(__file__).resolve().parents[1] / "commit_paths.py"
ENV = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
ENV.update(GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@e", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@e")


def g(repo, *args, input=None):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, env=ENV, input=input)
    assert r.returncode == 0, r.stderr
    return r.stdout.strip()


def run(repo, *args, msg="subject", extra=()):
    cmd = [sys.executable, str(HELPER), "-C", str(repo), "-m", msg, *extra, "--", *args]
    r = subprocess.run(cmd, capture_output=True, text=True, env=ENV)
    last = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else "{}"
    return r.returncode, json.loads(last), r


def write(repo, name, text):
    p = Path(repo) / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)


def hook(repo, name, body):
    p = Path(repo) / ".git" / "hooks" / name
    p.write_text("#!/bin/sh\n" + body + "\n")
    p.chmod(p.stat().st_mode | stat.S_IXUSR)


@pytest.fixture
def repo(tmp_path):
    r = tmp_path / "r"
    r.mkdir()
    g(r, "init", "-q", "-b", "main")
    for n in ("a.txt", "b.txt", "c.txt"):
        write(r, n, n + " v1\n")
    g(r, "add", "-A")
    g(r, "commit", "-q", "-m", "init")
    return r


def files_of(repo, rev="HEAD"):
    return sorted(g(repo, "show", "--name-only", "--no-renames", "--format=", rev).splitlines())


def test_stale_staged_peer_file_not_swept(repo):
    write(repo, "b.txt", "b peer v2\n")
    g(repo, "add", "b.txt")                      # peer stages v2 ...
    write(repo, "b.txt", "b peer v3\n")          # ... then edits on: index is STALE
    staged_before = g(repo, "ls-files", "-s", "b.txt")
    write(repo, "a.txt", "a mine\n")
    rc, res, _ = run(repo, "a.txt")
    assert rc == 0 and res["verified"] and files_of(repo) == ["a.txt"]
    assert g(repo, "ls-files", "-s", "b.txt") == staged_before
    assert (repo / "b.txt").read_text() == "b peer v3\n"
    assert g(repo, "diff", "--cached", "--name-only") == "b.txt"
    assert g(repo, "status", "--porcelain", "--", "a.txt") == ""


def test_current_staged_peer_file_not_swept(repo):
    write(repo, "b.txt", "b peer v2\n")
    g(repo, "add", "b.txt")
    write(repo, "a.txt", "a mine\n")
    rc, res, _ = run(repo, "a.txt")
    assert rc == 0 and files_of(repo) == ["a.txt"]
    assert g(repo, "diff", "--cached", "--name-only") == "b.txt"


def test_new_untracked_file_and_peer_untracked_untouched(repo):
    write(repo, "sub/new.txt", "new\n")
    write(repo, "peer-new.txt", "peer\n")
    rc, res, _ = run(repo, "sub/new.txt")
    assert rc == 0 and res["verified"] and files_of(repo) == ["sub/new.txt"]
    assert g(repo, "status", "--porcelain", "--", "peer-new.txt").startswith("??")
    assert g(repo, "status", "--porcelain", "--", "sub/new.txt") == ""


def test_deleted_file(repo):
    (repo / "c.txt").unlink()
    write(repo, "a.txt", "a peer dirty\n")
    rc, res, _ = run(repo, "c.txt")
    assert rc == 0 and res["verified"] and files_of(repo) == ["c.txt"]
    assert "c.txt" not in g(repo, "ls-files")
    assert g(repo, "status", "--porcelain", "--", "c.txt") == ""
    assert g(repo, "status", "--porcelain", "--", "a.txt") == "M a.txt"


def test_deleted_file_staged_by_peer_still_ok(repo):
    g(repo, "rm", "-q", "c.txt")
    rc, res, _ = run(repo, "c.txt")
    assert rc == 0 and files_of(repo) == ["c.txt"]


def test_refusals(repo, tmp_path):
    write(repo, "d/x.txt", "x\n")
    for args, frag in [((), "no paths"), (("d",), "directory"), (("*.nomatch",), "glob"),
                       (("nope.txt",), "does not exist"), (("a.txt",), "unchanged"),
                       ((str(tmp_path / "outside.txt"),), "outside")]:
        before = g(repo, "rev-parse", "HEAD")
        rc, res, _ = run(repo, *args)
        assert rc == 2 and res["error"] and frag in res["error"], (args, res)
        assert g(repo, "rev-parse", "HEAD") == before


def test_refuses_tracked_directory_deleted(repo):
    write(repo, "dd/y.txt", "y\n")
    g(repo, "add", "dd/y.txt"); g(repo, "commit", "-q", "-m", "dd")
    (repo / "dd" / "y.txt").unlink(); (repo / "dd").rmdir()
    rc, res, _ = run(repo, "dd")
    assert rc == 2 and "tree" in res["error"]


def test_old_value_check_when_head_moves_during_commit(repo):
    # A peer commit lands while our hooks run: git must refuse rather than clobber it.
    hook(repo, "pre-commit",
         'if [ ! -e .git/peer-done ]; then : > .git/peer-done; '
         'T=$(git commit-tree -p HEAD -m peer "HEAD^{tree}") && git update-ref refs/heads/main "$T"; fi')
    write(repo, "a.txt", "a mine\n")
    rc, res, r = run(repo, "a.txt")
    peer = g(repo, "log", "-1", "--format=%s")
    assert rc != 0 and res["sha"] is None, (res, r.stderr)
    assert peer == "peer"                       # peer's commit is still HEAD, not overwritten
    assert g(repo, "rev-list", "--count", "HEAD") == "2"
    assert g(repo, "status", "--porcelain", "--", "a.txt") == "M a.txt"   # real index untouched


def test_hooks_run_and_failing_hook_refuses(repo):
    hook(repo, "pre-commit", 'echo "nope from hook" >&2; exit 1')
    write(repo, "a.txt", "a mine\n")
    before = g(repo, "rev-parse", "HEAD")
    idx_before = g(repo, "ls-files", "-s")
    rc, res, r = run(repo, "a.txt")
    assert rc == 3 and "nope from hook" in res["error"] and res["sha"] is None
    assert g(repo, "rev-parse", "HEAD") == before and g(repo, "ls-files", "-s") == idx_before


def test_hook_sees_only_named_files_staged(repo):
    hook(repo, "pre-commit", 'git diff --cached --name-only > .git/seen')
    write(repo, "b.txt", "b peer\n"); g(repo, "add", "b.txt")
    write(repo, "a.txt", "a mine\n")
    rc, res, _ = run(repo, "a.txt")
    assert rc == 0 and (repo / ".git" / "seen").read_text().split() == ["a.txt"]


def test_verification_mismatch_reported_loudly(repo):
    # A hook that stages an extra file into the commit index: commit succeeds but is not exactly the named set.
    hook(repo, "pre-commit", "git add c.txt")
    write(repo, "c.txt", "c extra\n")
    write(repo, "a.txt", "a mine\n")
    rc, res, r = run(repo, "a.txt")
    assert rc == 4 and res["verified"] is False and res["sha"]
    assert "VERIFICATION MISMATCH" in res["error"] and "c.txt" in res["error"]
    assert res["sha"] in r.stderr
    assert res["sha"] == g(repo, "rev-parse", "HEAD")          # no history rewriting


def test_dry_run_changes_nothing(repo):
    write(repo, "a.txt", "a mine\n"); write(repo, "n.txt", "n\n")
    head, idx = g(repo, "rev-parse", "HEAD"), g(repo, "ls-files", "-s")
    objs = g(repo, "count-objects", "-v")
    rc, res, r = run(repo, "a.txt", "n.txt", extra=("--dry-run",))
    assert rc == 0 and res["sha"] is None and res["files"] == ["a.txt", "n.txt"]
    assert "add" in r.stdout and "modify" in r.stdout and "dry-run" in r.stdout
    assert g(repo, "rev-parse", "HEAD") == head and g(repo, "ls-files", "-s") == idx
    assert g(repo, "count-objects", "-v") == objs


def test_trailers_and_message_file(repo, tmp_path):
    write(repo, "a.txt", "a mine\n")
    mf = tmp_path / "msg.txt"
    mf.write_text("subject line\n\nbody here\n")
    cmd = [sys.executable, str(HELPER), "-C", str(repo), "-F", str(mf), "--trailer", "Co-Authored-By: X <x@y>",
           "--trailer", "Reviewed-by: Z", "--", "a.txt"]
    r = subprocess.run(cmd, capture_output=True, text=True, env=ENV)
    assert r.returncode == 0, r.stderr
    body = g(repo, "log", "-1", "--format=%B")
    assert body.startswith("subject line\n\nbody here") and "Co-Authored-By: X <x@y>" in body
    assert body.rstrip().endswith("Reviewed-by: Z")
    rc, res, _ = run(repo, "a.txt", extra=("--trailer", "bad trailer"))
    assert rc == 2


def test_unborn_repo_and_subdir_C(tmp_path):
    r = tmp_path / "u"
    r.mkdir()
    g(r, "init", "-q", "-b", "main")
    write(r, "s/f.txt", "f\n")
    rc, res, _ = run(r / "s", "f.txt")          # -C a subdirectory, path relative to it
    assert rc == 0 and res["verified"] and files_of(r) == ["s/f.txt"]
    assert g(r, "status", "--porcelain") == ""


def test_linked_worktree(repo, tmp_path):
    wt = tmp_path / "wt"
    g(repo, "worktree", "add", "-q", "--detach", str(wt))
    write(wt, "a.txt", "a in wt\n")
    rc, res, _ = run(wt, "a.txt")
    assert rc == 0 and res["verified"] and files_of(wt) == ["a.txt"]
    assert g(wt, "status", "--porcelain") == ""


def test_refuses_during_merge(repo):
    (repo / ".git" / "MERGE_HEAD").write_text(g(repo, "rev-parse", "HEAD") + "\n")
    write(repo, "a.txt", "a mine\n")
    rc, res, _ = run(repo, "a.txt")
    assert rc == 2 and "in progress" in res["error"]
