#!/usr/bin/env python3
"""Pre-commit guard: refuse a commit that would record STALE staged content.

Several sessions share one checkout of this repo and therefore one index. A plain
`git add <mine> && git commit` records the whole index, so an older copy of a file
that some other session staged earlier lands in the commit and silently reverts
whatever was committed to that file since.

Origin: 152953c06 (2026-12-01). The operator named four files; the commit recorded
seven and deleted two checkpoints' lines from three files another session had just
committed. The working tree still held the right content — only the index was old.

Rule: for every regular file this commit adds or modifies, the content being
recorded must be the content on disk. If it is not, the commit is refused.

Why this has no effect on the safe idiom: `git commit -- <files>` builds a temporary
index from the working tree for exactly the named files, so recorded == on-disk by
construction and this check never fires. It fires only when the index is recording
something that is no longer in the working tree.

Skipped during a merge, cherry-pick, revert or rebase (git owns the index then).
Deliberate partial staging (`git add -p`) is the one legitimate case this refuses;
set EPYC_ALLOW_STALE_INDEX=1 for that single commit.
"""
from __future__ import annotations

import os
import subprocess
import sys

MAX_LISTED = 15
REGULAR_MODES = {"100644", "100755"}
IN_PROGRESS = ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "rebase-merge", "rebase-apply")


def git(*args: str, stdin: str | None = None) -> str:
    return subprocess.run(
        ["git", *args], input=stdin, check=True, capture_output=True, text=True
    ).stdout


def staged_regular_files() -> list[tuple[str, str]]:
    """(path, blob sha being recorded) for each added/modified regular file."""
    raw = git("diff", "--cached", "--raw", "-z", "--no-renames", "--no-abbrev", "--diff-filter=AM")
    fields = raw.split("\0")
    out = []
    for meta, path in zip(fields[0::2], fields[1::2]):
        parts = meta.lstrip(":").split()
        if len(parts) < 5:
            continue
        dst_mode, dst_sha = parts[1], parts[3]
        if dst_mode in REGULAR_MODES:
            out.append((path, dst_sha))
    return out


def main() -> int:
    if os.environ.get("EPYC_ALLOW_STALE_INDEX") == "1":
        print("stale-index guard: bypassed by EPYC_ALLOW_STALE_INDEX=1", file=sys.stderr)
        return 0
    top = git("rev-parse", "--show-toplevel").strip()
    for marker in IN_PROGRESS:
        if os.path.exists(git("rev-parse", "--git-path", marker).strip()):
            return 0
    os.chdir(top)
    staged = [(p, sha) for p, sha in staged_regular_files() if os.path.isfile(p) and not os.path.islink(p)]
    if not staged:
        return 0
    disk = git("hash-object", "--stdin-paths", stdin="".join(p + "\n" for p, _ in staged)).split()
    stale = [p for (p, sha), on_disk in zip(staged, disk) if sha != on_disk]
    if not stale:
        return 0
    print(
        "BLOCKED (stale index): this commit would record content that is NOT what is on disk for\n"
        f"{len(stale)} file(s). The shared index holds an older copy, so committing it would silently\n"
        "revert newer work in:",
        file=sys.stderr,
    )
    for p in stale[:MAX_LISTED]:
        print(f"    {p}", file=sys.stderr)
    if len(stale) > MAX_LISTED:
        print(f"    ... and {len(stale) - MAX_LISTED} more", file=sys.stderr)
    print(
        "\nFix: name your files on the commit itself, which ignores the rest of the index:\n"
        "    git commit -m \"...\" -- <your files>\n"
        "Do not `git add` the files above to make this pass unless their on-disk content is yours.\n"
        "Deliberate partial staging: EPYC_ALLOW_STALE_INDEX=1 git commit ...",
        file=sys.stderr,
    )
    return 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except subprocess.CalledProcessError as exc:
        # Fail open on a git plumbing error: this guard must never be the reason an
        # unrelated commit cannot land. Say so, loudly, instead of passing silently.
        print(f"stale-index guard: COULD-NOT-CHECK ({exc.stderr.strip() or exc})", file=sys.stderr)
        sys.exit(0)
