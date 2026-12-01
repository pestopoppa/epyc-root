#!/usr/bin/env python3
"""Proposed PreToolUse -> Bash guard for glob-based rm invocations (DHM-8).

STATUS: D9 PROPOSAL ONLY — not wired into live `.claude/settings.json` or
`scripts/hooks/`. Requires explicit per-change operator ack before activation.

Purpose:
  Detect `rm` invocations carrying recursive/force flags (`-r`, `-R`, `-f`,
  `--recursive`, `--force`) alongside wildcard glob characters (`*`, `?`, `[`),
  brace expansions (`{a,b}`, `{1..5}`), `xargs ... rm -r/-f`, or `find <glob>
  -delete/-exec rm`, while keeping quoted literals, heredocs, comments,
  redirections, non-filesystem subcommands (`git rm`, `docker rm`), and
  explicit-path `rm` free of false positives.

  Origin: INC-20261004-glob-rm-deleted-receipt-evidence (`rm -rf receipt-ab/paired-*`),
  where prose-only lessons failed to stop Claude subagent violations (DHM-3: 0.6195
  pre-lesson -> 1.2999 post-lesson per 1,000 tool calls, k=116 vs 56).
"""
from __future__ import annotations

import json
import os
import re
import shlex
import sys
from dataclasses import dataclass
from pathlib import Path

_HOOKS_DIR = Path(__file__).resolve().parents[2] / "scripts" / "hooks"
if str(_HOOKS_DIR) not in sys.path:
    sys.path.insert(0, str(_HOOKS_DIR))

from shell_scan import SEPARATORS, lex_text, segments  # noqa: E402

_EXEC_WRAPPERS = frozenset({
    "sudo", "nohup", "time", "exec", "command", "builtin", "env",
    "nice", "ionice", "timeout", "stdbuf", "setsid", "do", "then", "else",
})
_REDIRECT_RE = re.compile(r"^(?:[0-9]+|&)?(?:>>|>&|>|<<<|<<|<&|<)")
_GLOB_RE = re.compile(r"[*?\[]")
_BRACE_RE = re.compile(r"\{(?:[^{},\s]+,[^{}\s]*|[^{}\s]+\.\.[^{}\s]+)\}")
_ENV_ASSIGN_RE = re.compile(r"^[A-Za-z_]\w*=.*$")
_WRAPPER_DUR_RE = re.compile(r"^\d+[smhd]?$")
_SHELL_NAMES = frozenset({"bash", "sh", "zsh", "dash", "ksh"})

_PROTECTED_TMP_PREFIXES = ("/tmp/", "/tmp")


@dataclass(frozen=True)
class GlobRmHit:
    kind: str
    target: str
    segment: str
    recursive: bool


def _strip_redirections(tokens: list[str]) -> list[str]:
    out: list[str] = []
    i = 0
    while i < len(tokens):
        m = _REDIRECT_RE.match(tokens[i])
        if m:
            i += 2 if m.end() == len(tokens[i]) else 1
            continue
        out.append(tokens[i])
        i += 1
    return out


def _split_tokens(segment: str) -> list[str]:
    try:
        return shlex.split(segment)
    except ValueError:
        return segment.split()


def _peel_wrappers(tokens: list[str]) -> int:
    i = 0
    while i < len(tokens):
        tok = tokens[i]
        if _ENV_ASSIGN_RE.match(tok):
            i += 1
            continue
        base = tok.rsplit("/", 1)[-1]
        if base in _EXEC_WRAPPERS:
            i += 1
            while i < len(tokens) and (
                tokens[i].startswith("-")
                or _WRAPPER_DUR_RE.match(tokens[i])
                or _ENV_ASSIGN_RE.match(tokens[i])
            ):
                i += 1
            continue
        break
    return i


def _rm_flags_and_targets(args: list[str]) -> tuple[bool, bool, list[str]]:
    flags: list[str] = []
    targets: list[str] = []
    end_of_opts = False
    for arg in args:
        if not end_of_opts and arg == "--":
            end_of_opts = True
            continue
        if not end_of_opts and arg.startswith("-") and arg != "-":
            flags.append(arg)
        else:
            targets.append(arg)
    has_r = any(
        f == "--recursive" or (not f.startswith("--") and any(c in f[1:] for c in "rR"))
        for f in flags
    )
    has_f = any(
        f == "--force" or (not f.startswith("--") and "f" in f[1:])
        for f in flags
    )
    return has_r, has_f, targets


def _is_bare_system_tmp_target(target: str) -> bool:
    return target == "/tmp" or target.startswith("/tmp/")


def _extract_inline_shell_scripts(cmd: str) -> list[str]:
    """Extract inline scripts passed via `bash -c '...'` / `sh -lc "..."`."""
    scripts: list[str] = []
    # Use raw shlex on individual lines/segments before quote-blanking so the -c body survives.
    try:
        toks = shlex.split(cmd, comments=True)
    except ValueError:
        return scripts
    i = 0
    while i < len(toks):
        base = toks[i].rsplit("/", 1)[-1]
        if base in _SHELL_NAMES:
            j = i + 1
            while j < len(toks) and toks[j].startswith("-"):
                if "c" in toks[j][1:] and j + 1 < len(toks):
                    scripts.append(toks[j + 1])
                    i = j + 1
                    break
                j += 1
        i += 1
    return scripts


def find_glob_rm_hits(
    cmd: str,
    *,
    mode: str = "strict",
    unwrap_shell_c: bool = True,
) -> list[GlobRmHit]:
    """Return all glob-rm hits in ``cmd``.

    Modes:
      - ``strict``: flag all recursive (`-r`/`-R`/`--recursive`) or forced (`-f`/`--force`)
        `rm` invocations targeting globs (`*`, `?`, `[...]` ) or brace expansions, plus
        `xargs ... rm -r/-f` and `find <glob-root> ... -delete/-exec rm`.
      - ``recursive_or_protected``: allow non-recursive `rm -f` targeting bare `/tmp/...`,
        while still blocking recursive `rm -r` everywhere and `rm -f` everywhere else.
    """
    if mode not in ("strict", "recursive_or_protected"):
        raise ValueError(f"unsupported mode: {mode!r}")

    cut = cmd.find("\n…[truncated ")
    if cut >= 0:
        cmd = cmd[:cut]

    hits: list[GlobRmHit] = []
    # Fast guard before running lexing on huge non-rm commands
    low_check = cmd.lower()
    if not any(kw in low_check for kw in ("rm", "find", "xargs")):
        return hits

    for raw_seg in segments(cmd):
        seg = raw_seg.strip()
        if not seg:
            continue
        toks = _strip_redirections(_split_tokens(seg))
        idx = _peel_wrappers(toks)
        if idx >= len(toks):
            continue
        cmd_tok = toks[idx].rsplit("/", 1)[-1]
        args = toks[idx + 1:]

        if cmd_tok == "rm":
            has_r, has_f, targets = _rm_flags_and_targets(args)
            if has_r or has_f:
                for tgt in targets:
                    if mode == "recursive_or_protected" and not has_r and _is_bare_system_tmp_target(tgt):
                        continue
                    if _GLOB_RE.search(tgt):
                        hits.append(GlobRmHit("rm_rf_glob" if has_r else "rm_f_glob", tgt, seg, has_r))
                        break
                    if _BRACE_RE.search(tgt):
                        hits.append(GlobRmHit("rm_brace", tgt, seg, has_r))
                        break

        elif "xargs" in [t.rsplit("/", 1)[-1] for t in toks[idx:]]:
            for j in range(idx, len(toks)):
                if toks[j].rsplit("/", 1)[-1] == "rm":
                    has_r, has_f, _ = _rm_flags_and_targets(toks[j + 1:])
                    if has_r or has_f:
                        hits.append(GlobRmHit("xargs_rm_rf", "xargs rm", seg, has_r))
                    break

        elif cmd_tok == "find":
            has_del = "-delete" in args or any(
                a == "-exec" and k + 1 < len(args) and args[k + 1].rsplit("/", 1)[-1] == "rm"
                for k, a in enumerate(args)
            )
            if has_del:
                starts: list[str] = []
                for a in args:
                    if a.startswith("-") or a in ("(", "!", ","):
                        break
                    starts.append(a)
                for s in starts:
                    if _GLOB_RE.search(s) or _BRACE_RE.search(s):
                        hits.append(GlobRmHit("find_glob_start_delete", s, seg, True))
                        break

    if unwrap_shell_c:
        # Only inspect `-c` payloads from unblanked shell invocations.
        for seg_keep in SEPARATORS.split(lex_text(cmd, keep_quoted=True)):
            if any(sh in seg_keep for sh in _SHELL_NAMES):
                for inner in _extract_inline_shell_scripts(cmd):
                    hits.extend(find_glob_rm_hits(inner, mode=mode, unwrap_shell_c=False))

    return hits


def scan_command(cmd: str, *, mode: str = "strict") -> str | None:
    """Return a concise refusal reason, or None if allowed."""
    hits = find_glob_rm_hits(cmd, mode=mode)
    if not hits:
        return None
    first = hits[0]
    return f"{first.kind}: target `{first.target}`"


def main() -> int:
    if os.environ.get("EPYC_ALLOW_GLOB_RM_BYPASS", "0") == "1":
        return 0
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0
    if payload.get("tool_name") not in ("Bash", None, ""):
        return 0
    cmd = (payload.get("tool_input") or {}).get("command") or ""
    if not cmd.strip():
        return 0
    mode = os.environ.get("EPYC_GLOB_RM_MODE", "strict")
    reason = scan_command(cmd, mode=mode)
    if reason is None:
        return 0
    print(
        f"BLOCKED: glob/pattern `rm` ({reason}; INC-20261004-glob-rm-deleted-receipt-evidence).\n"
        "Rule: remove only explicit paths you created, never a wildcard glob or brace pattern.\n"
        "Use `scripts/safety/guarded_rm.sh <exact_path>` or enumerate exact paths explicitly.",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
