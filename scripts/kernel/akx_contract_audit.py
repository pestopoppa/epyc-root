#!/usr/bin/env python3
"""AKX precision / tolerance / coverage contract: offline, deterministic, fail-closed.

A contract is frozen (hashed) BEFORE candidate selection and the hash is pinned
outside the receipt. A receipt passes only against that exact contract.
BOUND-AUDIT and AKX-SOLSCORE may be attached under ``descriptive`` and never
affect the verdict. The canary fixtures are backend-agnostic: a CPU or HIP
kernel plugs in as ``op(buffer) -> buffer``. Nothing here launches anything.

  hash CONTRACT                          print the hash to pin
  verify CONTRACT RECEIPT --sha256 HEX   exit 0 only on a valid receipt
  audit [DIR]                            disclosure gaps in retained champion receipts
"""
from __future__ import annotations

import argparse
import array
import hashlib
import json
import math
import random
import re
import struct
import sys
from pathlib import Path

CONTRACT_SCHEMA = "epyc.akx.contract.v1"
RECEIPT_SCHEMA = "epyc.akx.receipt.v1"
NUMERIC_CLASSES = ("INT-EXACT", "FMA-CHAIN", "FTZ-MULADD", "TRANSCENDENTAL")
DEVICES = ("gfx90a", "zen5")
MIN_SEEDS = 5
EDGE_CATEGORIES = ("near_zero", "cancellation", "extremes", "tails", "nan", "inf",
                   "subnormal", "unaligned_shape", "zero_length")
MUTANTS = ("precision", "output", "zeros", "constant", "input_mutation",
           "stream_mutation", "buffer_alias")
PRECISION_KEYS = ("compute", "accumulator", "storage")
DESCRIPTIVE_KEY = re.compile(r"sol_?score|sol_gap|bound.?audit", re.I)


class Rejected(ValueError):
    pass


def _need(ok, why: str) -> None:
    if not ok:
        raise Rejected(why)


def _number(value, low=0.0) -> bool:
    return type(value) in (int, float) and math.isfinite(value) and value >= low


def _count(value) -> bool:
    return type(value) is int and value >= 0


def digest(obj) -> str:
    try:
        text = json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise Rejected(f"not canonical JSON: {exc}") from None
    return hashlib.sha256(text.encode()).hexdigest()


# ---------------------------------------------------------------- fixtures

def _values(category: str, seed: int) -> list[float]:
    rng = random.Random(f"{category}:{seed}")
    gauss = [rng.gauss(0.0, 1.0) for _ in range(65)]
    return {
        "seeded": gauss,
        "near_zero": [g * 1e-30 for g in gauss],
        "cancellation": [v for g in gauss[:32] for v in (g * 1e7, -g * 1e7)] + [1.0],
        "extremes": [3.0e38, -3.0e38, 65504.0, -65504.0, 1.0],
        "tails": gauss[:63] + [40.0, -40.0],
        "nan": gauss[:8] + [math.nan] + gauss[8:16],
        "inf": gauss[:8] + [math.inf, -math.inf],
        "subnormal": [1e-45, -1e-45, 1e-40, 2.0 ** -20, 0.0, -0.0, 1.0],
        "unaligned_shape": gauss[:17],
        "zero_length": [],
    }[category]


def fixture(spec: dict) -> array.array:
    """The fp32 input named by a contract input entry."""
    return array.array("f", _values(spec["category"], spec["seed"]))


def standard_inputs(seeds=range(MIN_SEEDS)) -> list[dict]:
    specs = [{"id": f"seeded-{s}", "kind": "seeded", "category": "seeded", "seed": s} for s in seeds]
    specs += [{"id": f"edge-{c}", "kind": "edge", "category": c, "seed": 0} for c in EDGE_CATEGORIES]
    for spec in specs:
        spec["sha256"] = hashlib.sha256(fixture(spec).tobytes()).hexdigest()
    return specs


def matches(reference, output, atol: float, rtol: float) -> bool:
    """Same length; NaN only where NaN; Inf exact; |out-ref| <= atol + rtol*|ref|."""
    if len(reference) != len(output):
        return False
    for ref, out in zip(reference, output):
        if math.isnan(ref) or math.isnan(out):
            if not (math.isnan(ref) and math.isnan(out)):
                return False
        elif math.isinf(ref) or math.isinf(out):
            if ref != out:
                return False
        elif abs(out - ref) > atol + rtol * abs(ref):
            return False
    return True


def _half(value: float) -> float:
    try:
        return struct.unpack("e", struct.pack("e", value))[0]
    except OverflowError:
        return math.copysign(math.inf, value)


def planted_mutants(op) -> dict:
    """One broken variant of ``op`` per fault family; the canaries must kill each."""
    calls = [0]

    def stream(x):
        calls[0] += 1
        out = array.array("f", op(x))
        if len(out):
            out[0] += calls[0]
        return out

    def writes_input(x):
        out = array.array("f", op(x))
        if len(x):
            x[0] += 1.0
        return out

    return {
        "precision": lambda x: array.array("f", [_half(v) for v in op(x)]),
        "output": lambda x: array.array("f", [v * 1.01 + 0.01 for v in op(x)]),
        "zeros": lambda x: array.array("f", [0.0] * len(op(x))),
        "constant": lambda x: array.array("f", [1.0] * len(op(x))),
        "input_mutation": writes_input,
        "stream_mutation": stream,
        "buffer_alias": lambda x: x,
    }


def run_canaries(op, reference, contract: dict) -> list[dict]:
    """Run ``op`` on every frozen input, forward then reversed (stream state)."""
    atol, rtol = contract["atol"], contract["rtol"]
    results, first = [], {}
    for order in (contract["inputs"], contract["inputs"][::-1]):
        for spec in order:
            buf = fixture(spec)
            before = buf.tobytes()
            _need(hashlib.sha256(before).hexdigest() == spec["sha256"],
                  f"fixture {spec['id']} drifted from its frozen hash")
            expected = list(reference(fixture(spec)))
            out = op(buf)
            ok = buf.tobytes() == before and matches(expected, out, atol, rtol)
            bits = array.array("f", out).tobytes()
            if out is buf:
                ok = False
            elif len(buf):  # a view of the input changes when the input does
                buf[:] = array.array("f", [123.0] * len(buf))
                ok = ok and array.array("f", out).tobytes() == bits
            if spec["id"] in first:
                prior = first[spec["id"]]
                same = bits == prior.pop("_bits")
                prior["passed"] = prior["passed"] and ok and same
            else:
                first[spec["id"]] = row = {"id": spec["id"], "input_sha256": spec["sha256"],
                                           "passed": ok, "_bits": bits}
                results.append(row)
    return results


def kill_table(reference, contract: dict) -> list[dict]:
    return [{"id": name, "killed": not all(r["passed"] for r in run_canaries(bad, reference, contract))}
            for name, bad in planted_mutants(reference).items()]


# ---------------------------------------------------------------- contract and receipt

def validate_contract(c: dict) -> str:
    """Structural completeness; returns the contract hash."""
    _need(isinstance(c, dict) and c.get("schema") == CONTRACT_SCHEMA, "not an AKX contract")
    _need(isinstance(c.get("reference"), str) and c["reference"], "reference not named")
    _need(c.get("numeric_class") in NUMERIC_CLASSES, "unknown numeric class")
    _need(_number(c.get("atol")) and _number(c.get("rtol")), "atol/rtol must be finite and >= 0")
    _need(c["numeric_class"] != "INT-EXACT" or c["atol"] == c["rtol"] == 0, "INT-EXACT needs zero tolerance")
    precision = c.get("precision")
    _need(isinstance(precision, dict) and all(precision.get(k) for k in PRECISION_KEYS),
          f"precision must name {', '.join(PRECISION_KEYS)}")
    shapes = c.get("shapes")
    _need(isinstance(shapes, list) and shapes and all(
        isinstance(s, dict) and s.get("device") in DEVICES and s.get("workload") and s.get("shape")
        for s in shapes), "shape coverage needs device, workload and shape per entry")
    tasks = c.get("tasks")
    _need(isinstance(tasks, list) and tasks and len(set(tasks)) == len(tasks), "tasks must be unique and non-empty")
    _need(_number(c.get("p")), "fast_p threshold p not frozen")
    inputs = c.get("inputs") or []
    _need(len({i.get("id") for i in inputs}) == len(inputs), "duplicate input ids")
    seeded = [i for i in inputs if i.get("kind") == "seeded"]
    _need(len({i.get("seed") for i in seeded}) >= MIN_SEEDS
          and len({i.get("sha256") for i in seeded}) >= MIN_SEEDS,
          f"need >= {MIN_SEEDS} distinct seeded inputs")
    missing = set(EDGE_CATEGORIES) - {i.get("category") for i in inputs if i.get("kind") == "edge"}
    _need(not missing, f"missing edge cases: {sorted(missing)}")
    for spec in inputs:
        _need(spec.get("category") in EDGE_CATEGORIES + ("seeded",) and _count(spec.get("seed"))
              and spec.get("sha256") == hashlib.sha256(fixture(spec).tobytes()).hexdigest(),
              f"input {spec.get('id')} does not match its fixture hash")
    return digest(c)


def _arm(arm, name: str, precision: dict) -> None:
    _need(isinstance(arm, dict) and arm.get("id"), f"{name}: identity missing")
    _need(arm.get("precision") == precision, f"{name}: precision missing or differs from contract")
    _need(_number(arm.get("byte_width"), 0.125), f"{name}: byte_width missing")
    res = arm.get("residency")
    _need(isinstance(res, dict) and _count(res.get("vram_bytes")) and _count(res.get("ram_bytes"))
          and res["vram_bytes"] + res["ram_bytes"] > 0, f"{name}: VRAM/RAM residency not disclosed")


def _stray_descriptive(obj) -> bool:
    if isinstance(obj, dict):
        return any(DESCRIPTIVE_KEY.search(str(k)) or _stray_descriptive(v) for k, v in obj.items())
    return isinstance(obj, list) and any(map(_stray_descriptive, obj))


def fast_p(tasks: list[dict], p: float, total: int) -> tuple[int, float]:
    """(pass_count, pass_count / total). A failed task has no speedup, so no 1.0 floor."""
    passed = 0
    for task in tasks:
        status, speedup = task.get("status"), task.get("speedup")
        _need(status in ("pass", "fail"), f"task {task.get('id')}: status must be pass or fail")
        if status == "fail":
            _need(speedup is None, f"task {task.get('id')}: failed task carries a speedup (floor inflation)")
            continue
        base, cand = task.get("baseline_ms"), task.get("candidate_ms")
        _need(_number(base) and _number(cand) and base > 0 and cand > 0 and _number(speedup)
              and math.isclose(speedup, base / cand, rel_tol=1e-6),
              f"task {task.get('id')}: speedup is not baseline_ms / candidate_ms")
        passed += speedup > p
    return passed, passed / total


def verify_receipt(contract: dict, receipt: dict, pinned_sha256: str) -> dict:
    """Raise Rejected unless ``receipt`` satisfies the pinned contract."""
    try:
        return _verify(contract, receipt, pinned_sha256)
    except (KeyError, TypeError, AttributeError) as exc:
        raise Rejected(f"malformed contract or receipt: {exc!r}") from None


def _verify(contract: dict, receipt: dict, pinned_sha256: str) -> dict:
    sha = validate_contract(contract)
    _need(sha == pinned_sha256, f"contract altered: {sha[:12]} != pinned {str(pinned_sha256)[:12]}")
    _need(isinstance(receipt, dict) and receipt.get("schema") == RECEIPT_SCHEMA, "not an AKX receipt")
    _need(receipt.get("contract_sha256") == sha, "receipt is bound to a different contract")
    for key in ("reference", "numeric_class", "atol", "rtol", "precision", "shapes"):
        _need(key in receipt and digest(receipt[key]) == digest(contract[key]), f"{key} drifted or missing")
    _need(not _stray_descriptive({k: v for k, v in receipt.items() if k != "descriptive"}),
          "BOUND-AUDIT/AKX-SOLSCORE outside the descriptive block")
    extra = receipt.get("descriptive")
    _need(extra is None or (isinstance(extra, dict) and extra.get("authority") == "descriptive_only"
                            and extra.get("promotion_input") is False),
          "descriptive block must be descriptive_only with promotion_input false")

    results = receipt.get("results") or []
    want = {i["id"]: i["sha256"] for i in contract["inputs"]}
    _need(len(results) == len(want) and {r.get("id"): r.get("input_sha256") for r in results} == want,
          "results do not cover exactly the frozen inputs")
    failed = [r["id"] for r in results if r.get("passed") is not True]
    _need(not failed, f"canary failures: {failed}")
    mutants = receipt.get("mutants") or []
    killed = {m.get("id") for m in mutants if m.get("killed") is True}
    _need(set(MUTANTS) <= killed and len(killed) == len(mutants),
          f"mutants not planted or surviving: {sorted(set(MUTANTS) - killed)}")

    for name in ("baseline", "candidate"):
        _arm(receipt.get(name), name, contract["precision"])
    base, cand = receipt["baseline"], receipt["candidate"]
    _need(base["byte_width"] == cand["byte_width"], "baseline and candidate byte_width differ")

    variants = receipt.get("variants") or {}
    _need(_count(variants.get("attempted")) and _count(variants.get("failed"))
          and variants["attempted"] >= max(1, variants["failed"]), "attempted/failed variant counts missing")
    tasks = receipt.get("tasks") or []
    _need(sorted(str(t.get("id")) for t in tasks) == sorted(map(str, contract["tasks"])),
          "tasks differ from the frozen task list")
    total = len(contract["tasks"])
    passed, value = fast_p(tasks, contract["p"], total)
    claim = receipt.get("fast_p") or {}
    _need(claim.get("pass_count") == passed and claim.get("total_tasks") == total
          and _number(claim.get("value")) and math.isclose(claim["value"], value, abs_tol=1e-9),
          f"fast_p must be {passed}/{total}")
    flags = [f"residency shift: {k}" for k in ("vram_bytes", "ram_bytes")
             if base["residency"][k] != cand["residency"][k]]
    flags += [f"no {d} shape covered" for d in DEVICES if d not in {s["device"] for s in contract["shapes"]}]
    return {"valid": True, "contract_sha256": sha, "fast_p": f"{passed}/{total}", "flags": flags}


# ---------------------------------------------------------------- retained receipts

def audit_champion_receipts(directory: Path) -> dict:
    """Count disclosure gaps in epyc.champion.receipt.v1 files (read-only)."""
    rows = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(Path(directory).glob("*.json"))]
    cells = [r for r in rows if r.get("kind") == "cell"]
    volatile = [r["evidence"] for r in rows if r.get("evidence", "").startswith(("/dev/shm/", "/mnt/raid0/llm/tmp/"))]
    return {"receipts": len(rows), "cells": len(cells), "gates": len(rows) - len(cells),
            "no_contract_hash": sum("akx_contract_sha256" not in r for r in rows),
            "cells_no_precision_field": sum("precision" not in r for r in cells),
            "cells_no_residency_field": sum("residency" not in r for r in cells),
            "cells_shape_without_kv_text": sum("KV" not in r.get("shape", "") for r in cells),
            "no_evidence_sha256": sum("evidence_sha256" not in r for r in rows),
            "volatile_evidence_path": len(volatile),
            "volatile_evidence_missing": sum(not Path(e).exists() for e in volatile)}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("hash").add_argument("contract")
    p = sub.add_parser("verify")
    p.add_argument("contract")
    p.add_argument("receipt")
    p.add_argument("--sha256", required=True)
    p = sub.add_parser("audit")
    p.add_argument("directory", nargs="?", default=str(Path(__file__).resolve().parents[2] / "data/champion/receipts"))
    args = parser.parse_args(argv)
    try:
        if args.command == "audit":
            out = audit_champion_receipts(Path(args.directory))
        else:
            contract = json.loads(Path(args.contract).read_text())
            out = ({"contract_sha256": validate_contract(contract)} if args.command == "hash"
                   else verify_receipt(contract, json.loads(Path(args.receipt).read_text()), args.sha256))
    except (Rejected, OSError, json.JSONDecodeError) as exc:
        print(f"REJECTED: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
