#!/usr/bin/env python3
"""Session context budget: say when a session has grown too large to keep working in.

Why: cost is context size times turn count. Measured October-November 2026, main sessions
averaged about 423k tokens of context per turn over 9,000-11,000 turns, so 97% of all
tokens were re-reads of earlier context (docs/reports/coordination/session-efficiency-review-20261201.md).

Three ways to call it:

  1. Claude Code hook (UserPromptSubmit): reads the hook JSON on stdin, finds the session
     transcript, and prints ONE line only when the session is over budget. That line is
     added to the model's context. Silent, exit 0, otherwise. Never blocks.
  2. Any harness that can state its own size:   context_budget.py --tokens 412000
  3. Any Claude transcript:                     context_budget.py --transcript <file.jsonl>

Budget: EPYC_CONTEXT_BUDGET tokens (default 250000). Exit code in CLI modes: 0 under
budget, 3 over budget, so a script can branch on it.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

DEFAULT_BUDGET = 250_000
TAIL_BYTES = 2_000_000


def budget() -> int:
    try:
        return int(os.environ.get("EPYC_CONTEXT_BUDGET", DEFAULT_BUDGET))
    except ValueError:
        return DEFAULT_BUDGET


def context_tokens(transcript: str) -> int | None:
    """Context size at the most recent main-thread assistant turn, or None if unknown."""
    try:
        size = os.path.getsize(transcript)
        with open(transcript, "rb") as fh:
            fh.seek(max(0, size - TAIL_BYTES))
            tail = fh.read().decode("utf-8", errors="replace")
    except OSError:
        return None
    for line in reversed(tail.splitlines()):
        if '"usage"' not in line:
            continue
        try:
            rec = json.loads(line)
        except ValueError:
            continue  # first line of the tail may be cut mid-record
        if rec.get("type") != "assistant" or rec.get("isSidechain"):
            continue
        usage = (rec.get("message") or {}).get("usage") or {}
        total = sum(int(usage.get(k) or 0) for k in
                    ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
        if total:
            return total
    return None


def notice(tokens: int, limit: int) -> str:
    return (
        f"[context budget] This session holds about {tokens // 1000}k tokens; the project budget is "
        f"{limit // 1000}k. Every further step re-reads all of it. Finish the current step, checkpoint "
        "(scripts/coordination/churn/checkpoint.py), tell the operator a fresh session is due, and move "
        "reading-heavy or polling work to a cheap subagent or a background watcher."
    )


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tokens", type=int, help="current context size in tokens")
    ap.add_argument("--transcript", help="Claude Code transcript (.jsonl) to measure")
    args = ap.parse_args()
    limit = budget()

    if args.tokens is not None or args.transcript:
        tokens = args.tokens if args.tokens is not None else context_tokens(args.transcript)
        if tokens is None:
            print("context budget: could not measure", file=sys.stderr)
            return 0
        over = tokens > limit
        print(json.dumps({"context_tokens": tokens, "budget": limit, "over_budget": over}))
        if over:
            print(notice(tokens, limit), file=sys.stderr)
        return 3 if over else 0

    # Hook mode. Any failure is silent: this must never stop a prompt.
    try:
        hook = json.load(sys.stdin)
        tokens = context_tokens(hook.get("transcript_path") or "")
    except Exception:
        return 0
    if tokens is not None and tokens > limit:
        print(notice(tokens, limit))
    return 0


if __name__ == "__main__":
    sys.exit(main())
