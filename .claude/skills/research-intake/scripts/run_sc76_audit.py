#!/usr/bin/env python3
"""Claim-grouped SC76 second-reader entailment audit (policy ``stage2-quality/v1``).

SC76 asks one bounded question per (entry, claim_index): do the recorded claim_anchors quotes
entail this key_claim?  Verdicts: ``entailed`` | ``partial_ok`` | ``not_entailed``.  It is a
claim-to-quote entailment filter only -- NOT a replacement for reading full sources, and NOT a
substitute for the ``stage2-quality/v1`` completeness checks in audit_stage2_quality.py.

Grouping invariant: every quote of one (entry, claim_index) travels in ONE group, and each group
lands in exactly one shard, so a reader never judges a claim from a partial set of sibling quotes.

Inputs (exactly one, unless --merge-only):
  --run-dir DIR            stage2/*.json worker outputs (sorted by worker name)
  --input FILE             JSON array of {entry, claim_index, claim, quotes: [...]}
  --index YAML --ids IDS   intake_index.yaml rows; IDS = "intake-4279..intake-4299" and/or "a,b,c"

Modes: --prepare-only writes prompt.txt, manifest_groups.json, shard_<i>.json and exits 0;
--merge-only merges existing result_<i>.json against manifest_groups.json (or shard_*.json).
Otherwise shards run in parallel as ``claude -p`` pinned with nice/taskset, then merge.

Exit: 0 all groups judged, none not_entailed, no missing/duplicate keys, valid verdicts, every
worker rc == 0;  1 any of those violated;  2 invalid args, missing/malformed input, zero groups.
There is deliberately no --force / --ignore-sc76 bypass.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

POLICY_VERSION = "stage2-quality/v1"
VERDICTS = ("entailed", "partial_ok", "not_entailed")
MAX_INLINE_CHARS = 100_000  # Linux MAX_ARG_STRLEN is 128 KiB; larger shards are passed by path.

PROMPT = """You are the SC76 second reader for a research-intake Stage-2 audit.
For EACH item below decide whether its quotes (taken together) entail its claim:
- "entailed": the quotes directly state the claim, including every number and qualifier.
- "partial_ok": the quotes support the claim; only a harmless inferred label, unit, or rounding is
  not quoted verbatim, and nothing in the claim contradicts or goes beyond the quotes' facts.
- "not_entailed": a quote contradicts the claim, or the claim adds a number, scope, comparison,
  or causal statement the quotes do not support.
Judge only from the quotes; do not use outside knowledge. Judge every item exactly once.
Reply with ONLY a JSON array, one object per item, no prose and no code fence:
[{"entry": "<entry>", "claim_index": <int>, "verdict": "entailed|partial_ok|not_entailed", "reason": "<one sentence>"}]
"""


class InputError(ValueError):
    pass


def _canon(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _key(row: dict) -> tuple[str, int]:
    ci = row.get("claim_index")
    if isinstance(ci, bool) or not isinstance(ci, (int, str)) or not str(ci).lstrip("-").isdigit():
        raise InputError(f"claim_index must be an integer: {row!r:.200}")
    if row.get("entry") in (None, ""):
        raise InputError(f"row without entry: {row!r:.200}")
    return str(row["entry"]), int(ci)


def build_groups(rows: list[dict]) -> list[dict]:
    """Collapse quote rows into one group per (entry, claim_index), preserving first-seen order."""
    groups: dict[tuple[str, int], dict] = {}
    for row in rows:
        if not isinstance(row, dict):
            raise InputError(f"input row is not an object: {row!r:.200}")
        k = _key(row)
        quotes = row.get("quotes")
        quotes = [row["quote"]] if quotes is None and row.get("quote") is not None else quotes
        if not isinstance(quotes, list) or not all(isinstance(q, str) for q in quotes):
            raise InputError(f"{k}: quotes must be a list of strings")
        g = groups.setdefault(k, {"entry": k[0], "claim_index": k[1], "claim": "", "quotes": []})
        claim = str(row.get("claim") or "")
        if claim and g["claim"] and claim != g["claim"]:
            raise InputError(f"{k}: conflicting claim text across rows")
        g["claim"] = g["claim"] or claim
        g["quotes"] += [q for q in quotes if q.strip() and q not in g["quotes"]]
    out = [g for g in groups.values() if g["quotes"]]
    for g in out:
        if not g["claim"]:
            raise InputError(f"({g['entry']}, {g['claim_index']}): claim text missing")
    return out


def rows_from_entries(entries: list) -> list[dict]:
    rows = []
    for e in entries:
        if not isinstance(e, dict) or not e.get("id"):
            raise InputError("entry rows need an id")
        claims = e.get("key_claims") or []
        for a in e.get("claim_anchors") or []:
            if not isinstance(a, dict) or not a.get("quote"):
                continue  # hash-only anchors carry no quote to judge
            row = {"entry": str(e["id"]), "claim_index": a.get("claim_index"), "quotes": [str(a["quote"])]}
            _, ci = _key(row)
            if not (0 <= ci < len(claims)):
                raise InputError(f"{e['id']}: claim_index {ci} outside key_claims")
            c = claims[ci]
            row["claim"] = str(c.get("claim") or c.get("text") or "") if isinstance(c, dict) else str(c)
            rows.append(row)
    return rows


def load_run_dir(run_dir: Path) -> list[dict]:
    files = sorted((run_dir / "stage2").glob("*.json"), key=lambda p: p.stem)
    if not files:
        raise InputError(f"no stage2/*.json under {run_dir}")
    entries: list = []
    for f in files:
        data = json.loads(f.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or not isinstance(data.get("entries"), list):
            raise InputError(f"{f}: stage2 output must be {{entries: [...]}}")
        entries += data["entries"]
    return rows_from_entries(entries)


def parse_ids(spec: str) -> list[str]:
    ids: list[str] = []
    for part in (p.strip() for p in spec.split(",")):
        if not part:
            continue
        if ".." in part:
            lo, hi = part.split("..", 1)
            m1, m2 = re.fullmatch(r"(.*?)(\d+)", lo), re.fullmatch(r"(.*?)(\d+)", hi)
            if not (m1 and m2) or (m2.group(1) and m2.group(1) != m1.group(1)) or int(m2.group(2)) < int(m1.group(2)):
                raise InputError(f"bad id range {part!r}")
            ids += [f"{m1.group(1)}{n}" for n in range(int(m1.group(2)), int(m2.group(2)) + 1)]
        else:
            ids.append(part)
    if not ids:
        raise InputError("--ids is empty")
    return ids


def load_index(index: Path, ids: list[str]) -> list[dict]:
    sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "scripts" / "research"))
    import intake_index_io as iio

    data = iio.load_intake_index(index)  # monolithic file or research/intake_index/ shards
    rows = data if isinstance(data, list) else (data or {}).get("entries", [])
    by_id = {str(r.get("id")): r for r in rows if isinstance(r, dict)}
    missing = [i for i in ids if i not in by_id]
    if missing:
        raise InputError(f"ids not in index: {missing[:10]}")
    return rows_from_entries([by_id[i] for i in ids])


def shard_groups(groups: list[dict], shards: int) -> list[list[dict]]:
    k = min(shards, len(groups))
    out: list[list[dict]] = [[] for _ in range(k)]
    for i, g in enumerate(groups):
        out[i % k].append(g)
    owner: dict[tuple[str, int], int] = {}
    for si, sh in enumerate(out):
        for g in sh:
            key = (g["entry"], g["claim_index"])
            assert key not in owner, f"grouping invariant violated: {key} in shards {owner[key]} and {si}"
            owner[key] = si
    return out


def prepare(groups: list[dict], out_dir: Path, shards: int) -> list[list[dict]]:
    out_dir.mkdir(parents=True, exist_ok=True)
    parts = shard_groups(groups, shards)
    (out_dir / "prompt.txt").write_text(PROMPT, encoding="utf-8")
    (out_dir / "manifest_groups.json").write_text(json.dumps(groups, indent=1, ensure_ascii=False) + "\n",
                                                  encoding="utf-8")
    for stale in out_dir.glob("shard_*.json"):
        stale.unlink()
    for i, sh in enumerate(parts):
        (out_dir / f"shard_{i}.json").write_text(json.dumps(sh, indent=1, ensure_ascii=False) + "\n",
                                                 encoding="utf-8")
    return parts


def extract_json_array(text: str) -> list | None:
    """Last JSON array of objects in the text (tolerates fences/preamble)."""
    dec = json.JSONDecoder()
    found = None
    for m in re.finditer(r"\[", text):
        try:
            val, _ = dec.raw_decode(text, m.start())
        except ValueError:
            continue
        if isinstance(val, list) and val and all(isinstance(v, dict) for v in val):
            found = val
    return found


def execute(parts: list[list[dict]], out_dir: Path, args) -> list[dict]:
    cores = [c.strip() for c in args.cores.split(",") if c.strip()] or ["24-27"]
    env = {**os.environ, "HIP_VISIBLE_DEVICES": "-1"}
    procs = []
    for i, sh in enumerate(parts):
        body = json.dumps(sh, ensure_ascii=False)
        if len(body) > MAX_INLINE_CHARS:
            body = f"(items are in the JSON file {(out_dir / f'shard_{i}.json').resolve()}; read it fully)"
        msg = f"{PROMPT}\nITEMS:\n{body}\n"
        core = cores[i % len(cores)]
        cmd = ["nice", "-n", "19", "taskset", "-c", core, args.claude_bin, "-p", "--model", args.model,
               "--effort", args.effort, "--max-turns", str(args.max_turns), "--no-session-persistence",
               "--permission-mode", "bypassPermissions", "--setting-sources", "user", "--", msg]
        log = open(out_dir / f"haiku_{i}.log", "w", encoding="utf-8")  # noqa: SIM115 - closed below
        procs.append((i, core, log, subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, env=env)))
    workers = []
    for i, core, log, proc in procs:
        rc = proc.wait()
        log.close()
        arr = extract_json_array((out_dir / f"haiku_{i}.log").read_text(encoding="utf-8", errors="replace"))
        if arr is not None:
            (out_dir / f"result_{i}.json").write_text(json.dumps(arr, indent=1, ensure_ascii=False) + "\n",
                                                     encoding="utf-8")
        workers.append({"shard": i, "core": core, "rc": rc, "parsed": arr is not None})
    (out_dir / "workers.json").write_text(json.dumps(workers, indent=1) + "\n", encoding="utf-8")
    return workers


def _load_expected(out_dir: Path) -> list[dict]:
    mg = out_dir / "manifest_groups.json"
    if mg.is_file():
        groups = json.loads(mg.read_text(encoding="utf-8"))
    else:
        files = sorted(out_dir.glob("shard_*.json"), key=lambda p: int(re.sub(r"\D", "", p.stem) or 0))
        if not files:
            raise InputError(f"no manifest_groups.json or shard_*.json in {out_dir}")
        groups = [g for f in files for g in json.loads(f.read_text(encoding="utf-8"))]
    if not isinstance(groups, list):
        raise InputError("manifest groups must be a JSON array")
    return build_groups(groups)


def merge(out_dir: Path, args, workers: list[dict] | None = None) -> tuple[int, dict]:
    expected = _load_expected(out_dir)
    if not expected:
        raise InputError("zero claim groups")
    if workers is None and (out_dir / "workers.json").is_file():
        workers = json.loads((out_dir / "workers.json").read_text(encoding="utf-8"))
    want = {(g["entry"], g["claim_index"]): g for g in expected}
    seen: dict[tuple[str, int], dict] = {}
    dup, unexpected, invalid = [], [], []
    for f in sorted(out_dir.glob("result_*.json"), key=lambda p: int(re.sub(r"\D", "", p.stem) or 0)):
        rows = json.loads(f.read_text(encoding="utf-8"))
        if not isinstance(rows, list):
            raise InputError(f"{f.name}: results must be a JSON array")
        for r in rows:
            if not isinstance(r, dict):
                raise InputError(f"{f.name}: result row is not an object")
            k = _key(r)
            if k not in want:
                unexpected.append(list(k))
                continue
            if k in seen:
                dup.append(list(k))
                continue
            if r.get("verdict") not in VERDICTS:
                invalid.append({"entry": k[0], "claim_index": k[1], "verdict": r.get("verdict")})
            seen[k] = {"entry": k[0], "claim_index": k[1], "verdict": r.get("verdict"),
                       "reason": str(r.get("reason") or ""), "source": f.name}
    counts = {v: sum(1 for r in seen.values() if r["verdict"] == v) for v in VERDICTS}
    missing = [list(k) for k in want if k not in seen]
    results = sorted(seen.values(), key=lambda r: (r["entry"], r["claim_index"]))
    bad_rc = [w for w in (workers or []) if w.get("rc") != 0]
    summary = {
        "schema_version": 1, "policy_version": POLICY_VERSION, "grouped_by": ["entry", "claim_index"],
        "model": args.model, "effort": args.effort, "shards": len(list(out_dir.glob("shard_*.json"))) or None,
        "total": len(expected), "counts": counts, "missing_keys": missing, "duplicate_keys": dup,
        "unexpected_keys": unexpected, "invalid_verdicts": invalid,
        "not_entailed_items": [r for r in results if r["verdict"] == "not_entailed"],
        "workers": workers or [],
        "inputs_sha256": _sha(_canon(sorted(expected, key=lambda g: (g["entry"], g["claim_index"])))),
        "results": results,
    }
    ok = (summary["total"] > 0 and not missing and not dup and not unexpected and not invalid
          and counts["not_entailed"] == 0 and not bad_rc)
    summary["exit_code"] = 0 if ok else 1
    (out_dir / "sc76_audit_summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n",
                                                     encoding="utf-8")
    return summary["exit_code"], summary


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run-dir", type=Path)
    ap.add_argument("--input", type=Path)
    ap.add_argument("--index", type=Path)
    ap.add_argument("--ids")
    ap.add_argument("--out-dir", type=Path, required=True)
    ap.add_argument("--shards", type=int, default=4)
    ap.add_argument("--cores", default="24-27")
    ap.add_argument("--model", default="haiku")
    ap.add_argument("--effort", default="low")
    ap.add_argument("--max-turns", type=int, default=10)
    ap.add_argument("--claude-bin", default="claude")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--prepare-only", action="store_true")
    mode.add_argument("--merge-only", action="store_true")
    try:
        args = ap.parse_args(argv)
    except SystemExit as exc:
        return 2 if exc.code else 0
    sources = [x for x in (args.run_dir, args.input, args.index) if x is not None]
    try:
        if args.shards < 1 or args.max_turns < 1:
            raise InputError("--shards and --max-turns must be >= 1")
        if args.merge_only:
            if sources:
                raise InputError("--merge-only takes no --run-dir/--input/--index")
            code, s = merge(args.out_dir, args)
        else:
            if len(sources) != 1 or (args.index is not None) != (args.ids is not None):
                raise InputError("give exactly one of --run-dir | --input | --index (+ --ids)")
            if args.run_dir is not None:
                rows = load_run_dir(args.run_dir)
            elif args.input is not None:
                rows = json.loads(args.input.read_text(encoding="utf-8"))
                if not isinstance(rows, list):
                    raise InputError("--input must be a JSON array")
            else:
                rows = load_index(args.index, parse_ids(args.ids))
            groups = build_groups(rows)
            if not groups:
                raise InputError("zero claim groups")
            parts = prepare(groups, args.out_dir, args.shards)
            if args.prepare_only:
                print(f"PREPARED groups={len(groups)} shards={len(parts)} out={args.out_dir}")
                return 0
            code, s = merge(args.out_dir, args, execute(parts, args.out_dir, args))
    except (InputError, OSError, ValueError) as exc:
        print(f"INPUT ERROR: {exc}", file=sys.stderr)
        return 2
    print(f"SC76 exit={code} total={s['total']} counts={s['counts']} missing={len(s['missing_keys'])} "
          f"duplicates={len(s['duplicate_keys'])} rc_fail={sum(w.get('rc') != 0 for w in s['workers'])}")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
