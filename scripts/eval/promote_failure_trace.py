#!/usr/bin/env python3
"""Promote failed skill/REPL JSONL traces into a frozen, deduplicated regression CSV.

Row id = SHA-256 of canonical trace content (each line re-serialized with sorted keys,
blank/invalid lines dropped). Re-running is idempotent; rows are kept sorted by sha256.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

COLUMNS = ["sha256", "skill", "category", "expected", "observed", "check", "source_name", "n_events"]


def canonical(text: str) -> str:
    out = []
    for line in text.splitlines():
        try:
            out.append(json.dumps(json.loads(line), sort_keys=True, separators=(",", ":"), ensure_ascii=False))
        except ValueError:
            continue
    return "\n".join(out)


def trace_sha(text: str) -> str:
    return hashlib.sha256(canonical(text).encode()).hexdigest()


def extract_row(path: Path, skill: str, category: str, expected: str, check: str) -> dict:
    text = path.read_text()
    # observed skills: reuse the scorer's parser
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from skill_trigger_eval import invoked_skills

    obs = ",".join(sorted(invoked_skills(text.splitlines())))
    return {"sha256": trace_sha(text), "skill": skill, "category": category, "expected": expected,
            "observed": obs or "none", "check": check, "source_name": path.name,
            "n_events": len(canonical(text).splitlines())}


def merge(csv_path: Path, rows: list[dict]) -> int:
    cur: dict[str, dict] = {}
    if csv_path.exists():
        with open(csv_path, newline="") as f:
            cur = {r["sha256"]: r for r in csv.DictReader(f)}
    added = 0
    for r in rows:
        if r["sha256"] not in cur:
            cur[r["sha256"]] = {k: str(r[k]) for k in COLUMNS}
            added += 1
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with open(csv_path, "w", newline="") as f:
        w = csv.DictWriter(f, COLUMNS, lineterminator="\n")
        w.writeheader()
        for k in sorted(cur):
            w.writerow(cur[k])
    return added


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("traces", nargs="+")
    ap.add_argument("--out", default="data/eval/skill_regression_cases.csv")
    ap.add_argument("--skill", required=True)
    ap.add_argument("--category", default="implicit")
    ap.add_argument("--expected", choices=("trigger", "no_trigger"), required=True)
    ap.add_argument("--check", default="skill_invoked")
    a = ap.parse_args(argv)
    rows = [extract_row(Path(p), a.skill, a.category, a.expected, a.check) for p in a.traces]
    print(json.dumps({"added": merge(Path(a.out), rows), "seen": len(rows)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
