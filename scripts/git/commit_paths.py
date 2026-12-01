#!/usr/bin/env python3
"""Commit exactly the named files, in any repo, without sweeping in other index content.

    scripts/git/commit_paths.py [-C REPO] (-m MSG | -F FILE) [--trailer "Key: value"]...
                                [--dry-run] -- <file> [<file> ...]

Mechanism (private index + real `git commit`, then per-path sync of the real index):
  1. Seed a private index (GIT_INDEX_FILE in a temp dir) from HEAD with `git read-tree`.
  2. `git update-index --add --remove -- <files>` in that index: the named paths take their
     WORKING-TREE content (new file -> added, missing file -> deleted); nothing else changes.
  3. Run a real `git commit` with GIT_INDEX_FILE pointing at it, so pre-commit / commit-msg /
     post-commit hooks DO run (PII scan, instruction-surface gate, D9 ack) and see exactly
     the named files as the staged set. A plumbing commit-tree/update-ref would skip them.
     `git commit` itself does the old-value ref update, so a HEAD that moves under us is
     refused by git, not clobbered. We also re-check HEAD just before and the parent after.
  4. `git reset -q -- <files>` makes the real index agree with the new HEAD for the named
     paths only; every other entry (a peer's staged work, stale or current) is untouched.
  5. Verify by content: `git show --name-only` of the new commit must equal the named set.

Why not `git commit -- <paths>`: it also builds a temp index, but it takes the SHARED
index.lock for the whole hook run, needs `git add -N` on new files (a shared-index write
made before we know the commit will succeed), and is the very form the Claude hook
scripts/hooks/check_commit_hygiene.py refuses on shared repos when typed in Bash. The
private index never takes the shared lock until the final one-shot reset, and behaves the
same in plain clones, linked worktrees and sandboxes. Also, the stale-index pre-commit
guard cannot fire: recorded content == disk content by construction.

Never pushes, never touches the working tree, never fetches. Python stdlib only.
Exit codes: 0 ok, 2 refused before committing, 3 git/hook refused the commit,
4 commit made but verification failed or the index sync failed (sha is printed).
The last stdout line is JSON: {repo, sha, files, verified, method, error}.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

METHOD = "private-index"
GLOB_CHARS = set("*?[")
TRAILER_RE = re.compile(r"^[A-Za-z][A-Za-z0-9-]*\s*:\s*\S")
IN_PROGRESS = ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "rebase-merge", "rebase-apply")


class Refuse(Exception):
    pass


def _env(extra: dict | None = None) -> dict:
    env = {k: v for k, v in os.environ.items()
           if k not in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR")}
    env["LC_ALL"] = "C"
    if extra:
        env.update(extra)
    return env


def git(top: str, *args: str, env: dict | None = None, input: bytes | None = None,
        check: bool = True) -> subprocess.CompletedProcess:
    r = subprocess.run(["git", "-C", top, *args], input=input, capture_output=True, env=_env(env))
    if check and r.returncode != 0:
        raise RuntimeError("git %s failed (rc %d): %s" % (" ".join(args[:3]), r.returncode,
                                                         r.stderr.decode(errors="replace").strip()))
    return r


def out(top: str, *args: str, **kw) -> str:
    return git(top, *args, **kw).stdout.decode(errors="replace").strip()


def resolve_repo(repo: str) -> str:
    r = subprocess.run(["git", "-C", repo, "rev-parse", "--show-toplevel"], capture_output=True,
                       env=_env())
    if r.returncode != 0:
        raise Refuse("%s is not inside a git work tree (bare repos are not supported)" % repo)
    return os.path.realpath(r.stdout.decode().strip())


def head_entry(top: str, head: str | None, rel: str) -> tuple[str, str, str] | None:
    """(mode, type, sha) of the exact tree entry `rel` at HEAD, or None."""
    if head is None:
        return None
    raw = git(top, "ls-tree", "-z", head, "--", rel).stdout.decode(errors="replace")
    for rec in filter(None, raw.split("\0")):
        meta, _, name = rec.partition("\t")
        if name == rel:
            mode, typ, sha = meta.split()
            return mode, typ, sha
    return None


def worktree_state(top: str, rel: str) -> tuple[str, str] | None:
    """(mode, blob sha) the working tree would record for `rel`, or None if absent. No writes."""
    full = os.path.join(top, rel)
    if os.path.islink(full):
        sha = out(top, "hash-object", "--stdin", input=os.readlink(full).encode())
        return "120000", sha
    if not os.path.exists(full):
        return None
    sha = out(top, "hash-object", "--path=" + rel, "--", full)
    return ("100755" if os.access(full, os.X_OK) else "100644"), sha


def plan_files(top: str, head: str | None, raw_paths: list[str], base: str) -> list[tuple[str, str]]:
    """Validate the named paths. Returns [(repo-relative path, action)] or raises Refuse."""
    if not raw_paths:
        raise Refuse("no paths given: name at least one explicit file after `--`")
    seen: dict[str, str] = {}
    for p in raw_paths:
        if not p:
            raise Refuse("empty path")
        full = os.path.abspath(os.path.join(base, p))
        if os.path.islink(full):
            full = os.path.join(os.path.realpath(os.path.dirname(full)), os.path.basename(full))
        else:
            full = os.path.realpath(full)
        try:
            rel = os.path.relpath(full, top)
        except ValueError:
            raise Refuse("%s is outside the repo" % p)
        if rel == "." or rel.startswith(".." + os.sep) or rel == "..":
            raise Refuse("%s is outside the repo (or is the repo root)" % p)
        rel = rel.replace(os.sep, "/")
        if rel == ".git" or rel.startswith(".git/"):
            raise Refuse("%s is inside .git" % p)
        if os.path.isdir(full) and not os.path.islink(full):
            raise Refuse("%s is a directory: name explicit files, not directories" % p)
        ent = head_entry(top, head, rel)
        if ent and ent[1] != "blob":
            raise Refuse("%s is a %s at HEAD (directory/submodule): name explicit files" % (p, ent[1]))
        exists = os.path.lexists(full)
        if not exists and ent is None:
            if GLOB_CHARS & set(p):
                raise Refuse("%s looks like a glob that matched nothing" % p)
            raise Refuse("%s does not exist and is not tracked at HEAD" % p)
        wt = worktree_state(top, rel)
        if wt is None:
            action = "delete"
        elif ent is None:
            action = "add"
        elif (ent[0], ent[2]) == wt:
            raise Refuse("%s is unchanged versus HEAD: nothing to commit for it" % p)
        else:
            action = "modify"
        seen[rel] = action
    return sorted(seen.items())


def build_message(top: str, message: str, trailers: list[str]) -> str:
    message = message.rstrip() + "\n"
    if not message.strip():
        raise Refuse("empty commit message")
    for t in trailers:
        if not TRAILER_RE.match(t):
            raise Refuse("bad trailer %r: expected 'Key: value'" % t)
    if not trailers:
        return message
    args = ["interpret-trailers", "--if-exists", "addIfDifferent"]
    for t in trailers:
        args += ["--trailer", t]
    return git(top, *args, input=message.encode()).stdout.decode()


def repo_state_check(top: str) -> None:
    for marker in IN_PROGRESS:
        p = out(top, "rev-parse", "--git-path", marker)
        p = p if os.path.isabs(p) else os.path.join(top, p)
        if os.path.exists(p):
            raise Refuse("a merge/cherry-pick/revert/rebase is in progress (%s): git owns the index" % marker)


def generated_surface_check(top: str, rels: list[str]) -> None:
    """Honour the hook's Rule G for the NAMED files only (its own check also reads the shared index)."""
    hook = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "hooks",
                        "check_commit_hygiene.py")
    if not os.path.isfile(hook) or os.environ.get("EPYC_INDEX_WRITER") == "hub":
        return
    import importlib.util
    try:
        spec = importlib.util.spec_from_file_location("_cp_hygiene", hook)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        hits = sorted(set(mod.generated_hits(top, extra_paths=rels)) & set(rels))
    except Exception as ex:  # fail open, loudly
        print("commit_paths: generated-surface check unavailable (%s)" % ex, file=sys.stderr)
        return
    if not hits:
        return
    mode = os.environ.get("EPYC_GENERATED_COMMIT_MODE", getattr(mod, "GENERATED_COMMIT_MODE_DEFAULT", "warn"))
    msg = "generated index surface(s) named: %s (the hub regenerates these)" % ", ".join(hits)
    if mode == "refuse":
        raise Refuse(msg)
    print("commit_paths: WARNING: " + msg, file=sys.stderr)


def moved(top: str, head: str | None) -> bool:
    r = git(top, "rev-parse", "--verify", "-q", "HEAD", check=False)
    cur = r.stdout.decode().strip() if r.returncode == 0 else None
    return cur != head


def commit_files(top: str, head: str | None, rels: list[str], message: str) -> None:
    tmp = tempfile.mkdtemp(prefix="commit_paths-")
    idx = os.path.join(tmp, "index")
    env = {"GIT_INDEX_FILE": idx}
    try:
        if head:
            git(top, "read-tree", head, env=env)
        else:
            git(top, "read-tree", "--empty", env=env)
        git(top, "update-index", "--add", "--remove", "-z", "--stdin", env=env,
            input=("\0".join(rels) + "\0").encode())
        if moved(top, head):
            raise Refuse("HEAD moved while preparing the commit; nothing was committed, retry")
        r = git(top, "commit", "-q", "-F", "-", env=env, input=message.encode(), check=False)
        if r.returncode != 0:
            raise RuntimeError("git commit refused (a hook or git itself):\n"
                               + (r.stdout + r.stderr).decode(errors="replace").strip())
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def sync_index(top: str, rels: list[str]) -> str | None:
    """Point the REAL index at HEAD for the named paths only. Returns an error string or None."""
    last = ""
    for _ in range(20):
        r = git(top, "reset", "-q", "--pathspec-from-file=-", "--pathspec-file-nul", input=("\0".join(rels) + "\0").encode(),
                check=False)
        if r.returncode == 0:
            return None
        last = r.stderr.decode(errors="replace").strip()
        time.sleep(0.25)  # most likely a peer holding index.lock
    return "index sync failed (%s); run: git reset -q -- <files>" % last


def verify(top: str, head: str | None, rels: list[str]) -> tuple[str | None, bool, str | None]:
    new = out(top, "rev-parse", "HEAD")
    if new == head:
        return new, False, "HEAD did not advance"
    raw = git(top, "show", "--name-only", "--no-renames", "--format=", "-z", new).stdout.decode(errors="replace")
    got = sorted(filter(None, raw.split("\0")))
    problems = []
    if got != sorted(rels):
        problems.append("VERIFICATION MISMATCH: commit %s changed %s but %s were named; extra=%s missing=%s"
                        % (new, got, sorted(rels), sorted(set(got) - set(rels)), sorted(set(rels) - set(got))))
    parents = out(top, "rev-list", "--parents", "-n1", new).split()[1:]
    if (parents or None) != ([head] if head else None):
        problems.append("VERIFICATION MISMATCH: parent(s) %s != expected %s (HEAD moved underneath)" % (parents, head))
    return new, not problems, "; ".join(problems) or None


def emit(result: dict, rc: int) -> int:
    print(json.dumps(result, sort_keys=False))
    return rc


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="commit_paths.py", description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-C", dest="repo", default=".")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("-m", dest="message")
    g.add_argument("-F", dest="message_file")
    ap.add_argument("--trailer", action="append", default=[])
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("files", nargs="*")
    a = ap.parse_args(argv)

    res = {"repo": os.path.abspath(a.repo), "sha": None, "files": [], "verified": False,
           "method": METHOD, "error": None}
    try:
        top = resolve_repo(a.repo)
        res["repo"] = top
        base = os.path.abspath(a.repo)
        if a.message_file is not None:
            try:
                text = sys.stdin.read() if a.message_file == "-" else open(a.message_file).read()
            except OSError as ex:
                raise Refuse("cannot read message file: %s" % ex)
        else:
            text = a.message
        message = build_message(top, text, a.trailer)
        repo_state_check(top)
        r = git(top, "rev-parse", "--verify", "-q", "HEAD", check=False)
        head = r.stdout.decode().strip() if r.returncode == 0 else None
        plan = plan_files(top, head, a.files, base)
        rels = [p for p, _ in plan]
        res["files"] = rels
        generated_surface_check(top, rels)
    except Refuse as ex:
        res["error"] = "refused: %s" % ex
        print("commit_paths: " + res["error"], file=sys.stderr)
        return emit(res, 2)
    except RuntimeError as ex:
        res["error"] = str(ex)
        print("commit_paths: " + res["error"], file=sys.stderr)
        return emit(res, 2)

    gitdir = out(top, "rev-parse", "--absolute-git-dir")
    common = os.path.realpath(os.path.join(top, out(top, "rev-parse", "--git-common-dir")))
    print("plan: repo=%s head=%s worktree=%s method=%s" % (
        top, head or "(unborn)", "linked" if os.path.realpath(gitdir) != common else "primary", METHOD))
    for rel, action in plan:
        print("  %-7s %s" % (action, rel))
    print("  steps: read-tree HEAD into private index -> update-index named files -> "
          "git commit (hooks run) -> reset real index for named paths -> verify by name-only")
    if a.dry_run:
        print("  dry-run: nothing changed")
        return emit(res, 0)

    try:
        commit_files(top, head, rels, message)
    except Refuse as ex:
        res["error"] = "refused: %s" % ex
        print("commit_paths: " + res["error"], file=sys.stderr)
        return emit(res, 2)
    except RuntimeError as ex:
        res["error"] = str(ex)
        print("commit_paths: " + res["error"], file=sys.stderr)
        return emit(res, 3)

    sha, ok, err = verify(top, head, rels)
    res["sha"], res["verified"] = sha, ok
    sync_err = sync_index(top, rels)
    errs = [e for e in (err, sync_err) if e]
    if errs:
        res["error"] = "; ".join(errs)
        print("commit_paths: !!! %s (commit %s)" % (res["error"], sha), file=sys.stderr)
        return emit(res, 4)
    print("committed %s (%d file(s)), verified" % (sha, len(rels)))
    return emit(res, 0)


if __name__ == "__main__":
    sys.exit(main())
