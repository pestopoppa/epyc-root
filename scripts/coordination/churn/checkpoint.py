#!/usr/bin/env python3
"""checkpoint.py -- one-line front end to wrapup.py: tick a box, append a progress line, commit, push. No JSON file.

    python3 scripts/coordination/churn/checkpoint.py --slug <session-slug> --tick "<box text or ID>" \
        --verdict "<one line>" [--evidence <sha-or-path>]... [--progress "<one line>"] [--path <file>]... \
        [--state progress|ready|blocked|failed|idle|dropped] [--lane <dir>] [--flags <dir>] [--dry-run]

Use this after EVERY finished task (any harness, one shell command). Use the full `/wrap-up` routine only for the
heavy end-of-session work (index pruning, wiki sweep, multi-box turns with questions/rows_published/trailers).
It builds the turn record and delegates to wrapup.py (all validation, merge, done-when, commit, push live there);
its last stdout line is wrapup's `WRAPPED <sha>` (or `DRY-RUN OK`), or `CHECKPOINT-FAILED: <reason>` with rc 1.

Record defaults: task_text = the tick; progress_md = --progress or the verdict; commit message =
`checkpoint(<slug>): <verdict>`; evidence = every --evidence (commit SHAs are cited on the line, paths also go to the
done-when check). Belief: while holds.yaml carries `vidya-belief-quarantine` none is sent or written; otherwise a
`no-belief: checkpoint` default is used unless --belief is given. Stdlib only.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(_HERE))
from flip_checkbox import belief_quarantined  # noqa: E402

WRAPUP = os.path.join(_HERE, "wrapup.py")
SHA_RX = re.compile(r"^[0-9a-f]{7,40}$")
VERDICT_BUDGET = 160  # wrapup truncates the tick verdict to this; evidence must survive the cut


def build_record(a: argparse.Namespace) -> dict:
    verdict = " ".join((a.verdict or "").split())
    ev = [e.strip() for e in a.evidence if e.strip()]
    tail = (" [" + ", ".join(ev) + "]") if ev else ""
    room = max(0, VERDICT_BUDGET - len(tail))
    tick_verdict = (verdict if len(verdict) <= room else verdict[: max(0, room - 1)] + "…") + tail
    rec = {
        "slug": a.slug, "state": a.state, "task_text": a.tick, "box": a.tick, "ticks": [a.tick],
        "progress_md": (a.progress or verdict) + ("\n\nEvidence: " + ", ".join(ev) if ev else "") + "\n",
        "paths": list(a.path), "message": f"checkpoint({a.slug}): {verdict}", "question": None,
        "rows_published": [], "verdict": tick_verdict.strip(),
    }
    if ev:
        rec["evidence"] = {"verdict": verdict, "paths": [e for e in ev if not SHA_RX.match(e)]}
    if a.belief:
        rec["belief"] = a.belief
    elif not belief_quarantined():
        rec["belief"] = "no-belief: checkpoint"
    return rec


def run_wrapup(json_path: str, a: argparse.Namespace) -> tuple[int, str]:
    cmd = [sys.executable, WRAPUP, "--json", json_path]
    for flag, val in (("--lane", a.lane), ("--flags", a.flags)):
        if val:
            cmd += [flag, val]
    if a.dry_run:
        cmd.append("--dry-run")
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode, r.stdout + (r.stderr if r.returncode else "")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--slug", required=True)
    ap.add_argument("--tick", required=True, help="open-box text or ID; must match exactly one open box")
    ap.add_argument("--verdict", required=True)
    ap.add_argument("--evidence", action="append", default=[])
    ap.add_argument("--progress")
    ap.add_argument("--path", action="append", default=[], help="lane-relative file to commit (repeatable)")
    ap.add_argument("--state", default="progress")
    ap.add_argument("--belief", help="only used when the belief quarantine hold is absent")
    ap.add_argument("--lane")
    ap.add_argument("--flags")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    rec = build_record(a)
    fd, jp = tempfile.mkstemp(prefix=f"checkpoint-{a.slug}-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(rec, fh, ensure_ascii=False)
        rc, out = run_wrapup(jp, a)
    finally:
        try:
            os.unlink(jp)
        except OSError:
            pass
    lines = [l for l in out.splitlines() if l.strip()]
    sys.stdout.write("\n".join(lines[:-1]) + ("\n" if len(lines) > 1 else ""))
    if rc == 0 and lines:
        print(lines[-1])
        return 0
    reason = next((l for l in reversed(lines) if "FAIL" in l), lines[-1] if lines else f"wrapup rc={rc}")
    print(f"CHECKPOINT-FAILED: {reason.replace('[wrapup] FAIL: ', '')}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
