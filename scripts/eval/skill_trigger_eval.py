#!/usr/bin/env python3
"""Skill-trigger eval: score Claude Code JSONL traces against a frozen trigger CSV.

Trace layout: <traces_dir>/<case_id>.jsonl (one per CSV row). Invoked skills are read from
assistant ``message.content[]`` blocks: ``{"type":"tool_use","name":"Skill","input":{"skill":NAME}}``;
fallback: a ``Read`` tool_use whose ``input.file_path`` ends in ``<NAME>/SKILL.md``.
``--strict-traces`` exits 2 when any expected trace is missing or contains malformed JSON lines.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

CATEGORIES = ("explicit", "implicit", "contextual", "negative")
COLUMNS = ["id", "skill", "category", "prompt", "should_trigger"]
_SKILL_MD = re.compile(r"(?:^|/)([^/]+)/SKILL\.md$")


def invoked_skills(lines) -> set[str]:
    out: set[str] = set()
    for line in lines:
        try:
            obj = json.loads(line)
        except (ValueError, TypeError):
            continue
        msg = obj.get("message") if isinstance(obj, dict) else None
        content = msg.get("content") if isinstance(msg, dict) else None
        if not isinstance(content, list):
            continue
        for b in content:
            if not isinstance(b, dict) or b.get("type") != "tool_use":
                continue
            inp = b.get("input") if isinstance(b.get("input"), dict) else {}
            if b.get("name") == "Skill" and isinstance(inp.get("skill"), str):
                out.add(inp["skill"].split(":")[-1])
            elif b.get("name") == "Read" and isinstance(inp.get("file_path"), str):
                m = _SKILL_MD.search(inp["file_path"])
                if m:
                    out.add(m.group(1))
    return out


def load_cases(path: Path) -> list[dict]:
    with open(path, newline="") as f:
        rd = csv.DictReader(f)
        if rd.fieldnames != COLUMNS:
            raise ValueError(f"bad header {rd.fieldnames}")
        rows = list(rd)
    for r in rows:
        if r["category"] not in CATEGORIES or r["should_trigger"] not in ("0", "1"):
            raise ValueError(f"bad row {r['id']}")
        r["should_trigger"] = r["should_trigger"] == "1"
    return rows


def malformed_lines(lines) -> int:
    n = 0
    for line in lines:
        if not line.strip():
            continue
        try:
            json.loads(line)
        except ValueError:
            n += 1
    return n


def _rates(tp, fp, tn, fn):
    d = lambda a, b: round(a / b, 4) if b else None
    return {"tp": tp, "fp": fp, "tn": tn, "fn": fn, "precision": d(tp, tp + fp),
            "recall": d(tp, tp + fn), "fp_rate": d(fp, fp + tn), "fn_rate": d(fn, fn + tp)}


def score(cases: list[dict], traces: dict[str, set[str]]) -> dict:
    cnt = {c: [0, 0, 0, 0] for c in (*CATEGORIES, "all")}
    missing = []
    for r in cases:
        if r["id"] not in traces:
            missing.append(r["id"])
            continue
        hit = r["skill"] in traces[r["id"]]
        i = (0 if hit else 3) if r["should_trigger"] else (1 if hit else 2)
        cnt[r["category"]][i] += 1
        cnt["all"][i] += 1
    return {"overall": _rates(*cnt["all"]),
            "by_category": {c: _rates(*cnt[c]) for c in CATEGORIES},
            "missing_traces": missing}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--cases", required=True)
    ap.add_argument("--traces", required=True, help="dir of <case_id>.jsonl")
    ap.add_argument("--format", choices=("json", "table"), default="json")
    ap.add_argument("--strict-traces", action="store_true",
                    help="fail closed (exit 2) on any missing or malformed expected trace")
    a = ap.parse_args(argv)
    cases = load_cases(Path(a.cases))
    traces, malformed = {}, []
    for p in Path(a.traces).glob("*.jsonl"):
        lines = p.read_text().splitlines()
        traces[p.stem] = invoked_skills(lines)
        if malformed_lines(lines):
            malformed.append(p.stem)
    res = score(cases, traces)
    expected = {r["id"] for r in cases}
    res["malformed_traces"] = sorted(m for m in malformed if m in expected)
    res["missing_count"] = len(res["missing_traces"])
    res["malformed_count"] = len(res["malformed_traces"])
    if a.format == "json":
        print(json.dumps(res, indent=2))
    else:
        print("category    tp fp tn fn precision recall fp_rate fn_rate")
        for k, v in {**res["by_category"], "overall": res["overall"]}.items():
            print(f"{k:<11} {v['tp']:>2} {v['fp']:>2} {v['tn']:>2} {v['fn']:>2} {v['precision']} {v['recall']} {v['fp_rate']} {v['fn_rate']}")
    if a.strict_traces and (res["missing_count"] or res["malformed_count"]):
        print(f"STRICT_TRACES_FAIL missing={res['missing_count']} malformed={res['malformed_count']}",
              file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
