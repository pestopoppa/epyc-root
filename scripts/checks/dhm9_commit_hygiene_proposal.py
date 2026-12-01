#!/usr/bin/env python3
"""Proposed tightened Rule A (`wholesale_git_add`) for check_commit_hygiene.py (DHM-9).

STATUS: D9 PROPOSAL ONLY — does NOT modify live `scripts/hooks/check_commit_hygiene.py`
or `.claude/settings.json`. Requires explicit operator ack per D9.

Fixes the five mechanical gaps attributed in DHM-9:
  1. `subcommand_of()` skipped only `-C <dir>`, so `git -c k=v ...` (and `--git-dir`,
     `--work-tree`, `--namespace`, `--config-env`, `--exec-path`) returned the option's
     value as the git subcommand, silently bypassing Rule A (13 epyc post-hook slips).
  2. `resolve_repo()` ran raw `shlex.split(cmd)` without `_mark_separators()`, so a glued
     separator like `cd /mnt/raid0/llm/worktrees/x; git add -u` handed `.../x;` to
     `is_shared()`, returning None and silently passing (11 epyc post-hook slips).
  3. `resolve_repo()` stopped on the FIRST `cd` in the whole command instead of tracking
     `cwd` segment-by-segment (`cd <sandbox> && ... && cd <shared> && git add -A`, 3 slips).
  4. Unexpanded variables (`cd $W`, `git -C $R`) and subshells/wrappers (`(cd ...)`,
     `bash -c "..."`) failed open without checking earlier `VAR=...` assignments or session
     project dir (3 epyc slips).
  5. Wholesale aliases/spellings (`git stage`, `git add ./`, `git add :/`, `git add *`,
     exact shared-repo root pathspec) were not treated as wholesale staging.
"""
from __future__ import annotations

import json
import os
import re
import shlex
import sys
from collections.abc import Callable
from pathlib import Path

_HOOKS_DIR = Path(__file__).resolve().parents[2] / "scripts" / "hooks"
if str(_HOOKS_DIR) not in sys.path:
    sys.path.insert(0, str(_HOOKS_DIR))

import check_commit_hygiene as _base  # noqa: E402

WHOLESALE_ADD_FLAGS = _base.WHOLESALE_ADD_FLAGS
WHOLESALE_DOT_PATHSPECS = frozenset({".", "./", ".//", ":/", "*"})
_GIT_VALUE_GLOBAL_OPTS = frozenset({
    "-C", "-c", "--git-dir", "--work-tree", "--namespace",
    "--super-prefix", "--exec-path", "--config-env", "--list-cmds",
})
_SHELL_NAMES = frozenset({"bash", "sh", "zsh", "dash", "ksh"})
_ENV_ASSIGN_RE = re.compile(r"^([A-Za-z_]\w*)=(.*)$")
_VAR_REF_RE = re.compile(r"\$\{([A-Za-z_]\w*)\}|\$([A-Za-z_]\w*)")


def _expand_vars(token: str, env: dict[str, str]) -> str:
    def repl(m: re.Match[str]) -> str:
        name = m.group(1) or m.group(2)
        return env.get(name, m.group(0))
    return _VAR_REF_RE.sub(repl, token)


def _norm_dir(path: str, base_cwd: str) -> str:
    if not os.path.isabs(path):
        path = os.path.join(base_cwd, path)
    return _base.canon(path)


def subcommand_of(tokens: list[str]) -> tuple[str | None, list[str], list[str]]:
    """Return (subcommand, args_after_it, list_of_-C_paths).

    Properly skips all value-taking git global options (`-c`, `-C`, `--git-dir`,
    `--work-tree`, `--namespace`, `--super-prefix`, `--exec-path`, `--config-env`).
    """
    i = 1
    dash_c_paths: list[str] = []
    while i < len(tokens):
        tok = tokens[i]
        if tok == "--":
            i += 1
            break
        if tok in _GIT_VALUE_GLOBAL_OPTS:
            if tok == "-C" and i + 1 < len(tokens):
                dash_c_paths.append(tokens[i + 1])
            i += 2
            continue
        if tok.startswith("-C") and len(tok) > 2:
            dash_c_paths.append(tok[2:])
            i += 1
            continue
        if tok.startswith("-c") and len(tok) > 2:
            i += 1
            continue
        if "=" in tok and tok.split("=", 1)[0] in _GIT_VALUE_GLOBAL_OPTS:
            i += 1
            continue
        if tok.startswith("-"):
            i += 1
            continue
        return tok, tokens[i + 1:], dash_c_paths
    return None, [], dash_c_paths


def split_into_segments_clean(cmd: str) -> list[str]:
    """Segment command cleanly using `_mark_separators`, stripping balanced subshell parens."""
    raw_segs = _base.split_into_segments(cmd)
    out: list[str] = []
    for seg in raw_segs:
        if not seg:
            continue
        try:
            toks = shlex.split(seg)
        except ValueError:
            continue
        # Strip leading/trailing subshell grouping tokens `(` / `)`
        cleaned: list[str] = []
        for t in toks:
            t_strip = t
            while t_strip.startswith("(") and len(t_strip) > 1:
                t_strip = t_strip[1:]
            while t_strip.endswith(")") and len(t_strip) > 1 and "(" not in t_strip:
                t_strip = t_strip[:-1]
            if t_strip in ("(", ")", "{", "}"):
                continue
            if t_strip:
                cleaned.append(t_strip)
        if cleaned:
            out.append(shlex.join(cleaned))
    return out


def _unwrap_inline_shells(cmd: str) -> list[str]:
    """Return commands plus any inline `bash -c '...'` / `sh -lc "..."` bodies."""
    out = [cmd]
    try:
        toks = shlex.split(_base._mark_separators(cmd))
    except ValueError:
        return out
    i = 0
    while i < len(toks):
        base = toks[i].rsplit("/", 1)[-1]
        if base in _SHELL_NAMES:
            j = i + 1
            while j < len(toks) and toks[j].startswith("-"):
                if "c" in toks[j][1:] and j + 1 < len(toks):
                    out.append(toks[j + 1])
                    i = j + 1
                    break
                j += 1
        i += 1
    return out


def _is_wholesale_pathspec(pos: list[str], repo: str, cwd: str) -> bool:
    for p in pos:
        if p in WHOLESALE_DOT_PATHSPECS:
            return True
        if p.rstrip("/") in ("", ".", "./"):
            return True
        # Check if positional resolves to the repo root itself (e.g. `git add /workspace`).
        if p.startswith("/") or p in ("..", "../"):
            resolved = _norm_dir(p, cwd)
            if resolved == repo:
                return True
    return False


def check_wholesale_command(
    cmd: str,
    *,
    payload_cwd: str | None = None,
    shared_fn: Callable[[str], bool] | None = None,
) -> tuple[bool, str | None, str | None]:
    """Evaluate tightened Rule A (`wholesale_git_add`).

    Returns ``(blocked, reason_code, resolved_repo)``.
    """
    is_shared_fn = shared_fn or _base.is_shared
    default_cwd = payload_cwd or os.environ.get("CLAUDE_PROJECT_DIR", "/workspace")
    stripped = _base.strip_heredoc_bodies(cmd)
    if "git" not in stripped:
        return False, None, None

    for candidate in _unwrap_inline_shells(stripped):
        cur_cwd = default_cwd
        env: dict[str, str] = {}
        for seg in split_into_segments_clean(candidate):
            try:
                seg_toks = shlex.split(seg)
            except ValueError:
                continue

            # Record leading / standalone VAR=val assignments (not inside git args)
            idx = 0
            while idx < len(seg_toks):
                m_env = _ENV_ASSIGN_RE.match(seg_toks[idx])
                if m_env:
                    k, v = m_env.group(1), m_env.group(2)
                    if "$" not in v and "`" not in v:
                        env[k] = v
                    else:
                        env.pop(k, None)
                    idx += 1
                    continue
                break

            # Track `cd <dir>` sequentially across segments
            if idx < len(seg_toks) and seg_toks[idx] == "cd" and idx + 1 < len(seg_toks):
                raw_dest = _expand_vars(seg_toks[idx + 1], env)
                if raw_dest.startswith("$") or "`" in raw_dest:
                    # Unresolvable variable in `cd $VAR`: keep cur_cwd if already shared
                    # (fail toward checking shared repos rather than silently disabling).
                    if not is_shared_fn(cur_cwd):
                        cur_cwd = raw_dest
                elif raw_dest != "-":
                    cur_cwd = _norm_dir(raw_dest, cur_cwd)
                continue

            for toks in _base.git_invocations(seg):
                sub, args, dash_c_paths = subcommand_of(toks)
                if sub not in {"add", "stage", "commit"}:
                    continue

                # Determine target repo from sequential -C chain or current segment cwd
                target_dir = cur_cwd
                opaque_var = False
                for dc in dash_c_paths:
                    exp = _expand_vars(dc, env)
                    if exp.startswith("$") or "`" in exp:
                        opaque_var = True
                        break
                    target_dir = _norm_dir(exp, target_dir)

                if opaque_var:
                    # Unresolvable `-C $VAR`: only skip if default cwd isn't shared.
                    repo = _base.canon(cur_cwd) if is_shared_fn(cur_cwd) else None
                else:
                    repo = _base.canon(target_dir) if is_shared_fn(target_dir) else None

                if repo is None:
                    continue

                flags, positionals = _base.positional_and_flags(args)
                if sub in {"add", "stage"}:
                    if set(flags) & WHOLESALE_ADD_FLAGS or _is_wholesale_pathspec(positionals, repo, target_dir):
                        return True, f"wholesale_{sub}", repo
                elif sub == "commit" and ("--all" in flags or _base.short_cluster_has(flags, "a")):
                    return True, "wholesale_commit_a", repo

    return False, None, None


def main() -> int:
    if os.environ.get("EPYC_ALLOW_COMMIT_HYGIENE_BYPASS", "0") == "1":
        return 0
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0
    if payload.get("tool_name") not in ("Bash", None, ""):
        return 0
    cmd = (payload.get("tool_input") or {}).get("command") or ""
    blocked, reason, repo = check_wholesale_command(cmd, payload_cwd=payload.get("cwd"))
    if not blocked:
        return 0
    print(
        f"BLOCKED: wholesale `git add` / `commit -a` ({reason}) on shared repo ({repo}).\n"
        "Stage explicit paths, then verify: `git add -- path/one path/two && git diff --cached --name-only`.",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
