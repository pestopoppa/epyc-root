#!/usr/bin/env python3
"""Fail-closed cleanup helper for wrap-up lease operation token directories.

Why this exists (WRAPUP-LEASE-FSGUARD):
The INC-20260823 filesystem-containment PreToolUse hook refuses shell
`rm -f -- "$WRAPUP_TOKEN_FILE"` and `rmdir -- "$WRAPUP_TOKEN_DIR"` in
`agents/commands/wrap-up.md` because variable-expanded delete targets cannot be
statically resolved by the command scanner.

This helper enforces the same containment boundary at runtime, fail-closed:
  1. Rejects symlinked token directories and any directory whose basename does
     not match `epyc-wrapup-token.<suffix>`.
  2. Verifies the resolved directory sits strictly inside the canonical
     containment roots from `scripts/hooks/filesystem_containment_scan.py`.
  3. Verifies ownership by the current effective UID.
  4. Unlinks ONLY a regular file named `lease.token` inside the directory
     (never follows symlinks, never deletes sibling files, never recurses),
     then removes the directory only if empty.
"""

from __future__ import annotations

import argparse
import errno
import importlib.util
import os
import re
import stat
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SCANNER_PATH = REPO_ROOT / "scripts" / "hooks" / "filesystem_containment_scan.py"
TOKEN_DIR_RE = re.compile(r"^epyc-wrapup-token\.[A-Za-z0-9._-]{6,}$")
TOKEN_BASENAME = "lease.token"


def _load_containment_roots() -> tuple[str, ...]:
    spec = importlib.util.spec_from_file_location("_epyc_fs_scan", SCANNER_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load containment scanner at {SCANNER_PATH}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return tuple(mod.containment_roots())


def _inside(path: str, roots: tuple[str, ...]) -> bool:
    return any(path == root or path.startswith(root + os.sep) for root in roots)


def cleanup_token_dir(token_dir: str, *, roots: tuple[str, ...] | None = None) -> tuple[bool, str]:
    """Remove `<token_dir>/lease.token` and empty `<token_dir>` if safe.

    Returns `(ok, message)`. Refuses with `ok=False` on any invariant violation.
    """
    raw = (token_dir or "").rstrip(os.sep)
    if not raw:
        return False, "refused: empty --token-dir"
    if os.path.islink(raw):
        return False, f"refused: token dir '{raw}' is a symlink"

    basename = os.path.basename(raw)
    if not TOKEN_DIR_RE.fullmatch(basename):
        return (
            False,
            f"refused: token dir basename '{basename}' does not match 'epyc-wrapup-token.<suffix>'",
        )

    abs_raw = os.path.abspath(raw)
    parent_real = os.path.realpath(os.path.dirname(abs_raw))
    resolved = os.path.join(parent_real, basename)

    allowed_roots = _load_containment_roots() if roots is None else roots
    if not _inside(resolved, allowed_roots):
        return (
            False,
            f"refused: resolved token dir '{resolved}' is outside containment roots",
        )

    if not os.path.lexists(abs_raw):
        return True, "already absent"

    st_dir = os.lstat(abs_raw)
    if not stat.S_ISDIR(st_dir.st_mode):
        return False, f"refused: '{abs_raw}' is not a directory"
    if st_dir.st_uid != os.geteuid():
        return (
            False,
            f"refused: '{abs_raw}' is owned by uid {st_dir.st_uid}, expected {os.geteuid()}",
        )

    token_file = os.path.join(abs_raw, TOKEN_BASENAME)
    if os.path.lexists(token_file):
        st_file = os.lstat(token_file)
        if not stat.S_ISREG(st_file.st_mode):
            return False, f"refused: '{token_file}' is not a regular file"
        if st_file.st_uid != os.geteuid():
            return (
                False,
                f"refused: '{token_file}' is owned by uid {st_file.st_uid}, expected {os.geteuid()}",
            )
        try:
            os.unlink(token_file)
        except FileNotFoundError:
            pass

    try:
        os.rmdir(abs_raw)
    except FileNotFoundError:
        return True, "removed"
    except OSError as exc:
        if exc.errno in (errno.ENOTEMPTY, errno.EEXIST):
            return True, "token removed; non-empty dir retained"
        return False, f"refused: could not remove '{abs_raw}': {exc}"
    return True, "removed"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Safely remove a wrap-up lease operation token file and its empty mktemp dir."
    )
    parser.add_argument(
        "--token-dir",
        required=True,
        help="Path to the epyc-wrapup-token.* directory created by wrap-up.md bootstrap.",
    )
    args = parser.parse_args(argv)
    ok, msg = cleanup_token_dir(args.token_dir)
    if not ok:
        print(f"wrapup_token_cleanup: {msg}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
