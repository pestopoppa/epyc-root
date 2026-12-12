#!/usr/bin/env python3
"""AKX primitive-catalogue contract validator (AKX-PRIMITIVE-CATALOG-CONTRACTS-1).

Offline only: no GPU, no loop launch. Provides
  * a fail-closed validator for the Kernel Contracts 8-part record (intake-3971),
  * an event-tagged JSONL trace parser/validator (the *format idea* of
    ashiba-verify, intake-3976, Apache-2.0; this module is a clean original
    implementation and contains no code from that project),
  * a stub/bad/good three-state calibration runner,
  * an optional batched Freivalds product check. It runs ALONGSIDE the strict
    gate and can never rescue a strict failure.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np

CONTRACT_FIELDS = (
    "id", "scope", "pre", "post", "tolerance", "oracle",
    "measurement_protocol", "violation_signature",
)
CONTRACT_ID_RE = re.compile(r"^C-(PRC|ORD|CMP|EXC)-\d{2}$")
TOLERANCE_KINDS = {"absolute", "relative", "ulp", "elementwise", "bit_exact"}
ORACLE_KINDS = {"higher_precision", "alternate_stack", "algebraic_property"}
SILICON = {"gfx90a", "zen5-avx512"}
ENTRY_FIELDS = (
    "primitive_id", "silicon", "provenance", "inputs", "legal_shapes",
    "isa", "ftz_rounding", "sync_contract", "contract",
)
PROVENANCE_FIELDS = ("repo", "path", "commit", "symbols", "verified_by")
COMMIT_RE = re.compile(r"^[0-9a-f]{7,40}$")
FORBIDDEN_SOURCES = {"intake-3936[1]"}


def _nonempty_str(v) -> bool:
    return isinstance(v, str) and bool(v.strip())


def _nonempty_list(v) -> bool:
    return isinstance(v, list) and bool(v) and all(_nonempty_str(x) for x in v)


def validate_contract(c) -> list[str]:
    """Return a list of errors for one 8-part contract; empty means valid."""
    if not isinstance(c, dict):
        return ["contract is not a mapping"]
    errs = [f"contract missing field: {f}" for f in CONTRACT_FIELDS if f not in c]
    extra = set(c) - set(CONTRACT_FIELDS)
    errs += [f"contract unknown field: {f}" for f in sorted(extra)]
    if errs:
        return errs
    if not isinstance(c["id"], str) or not CONTRACT_ID_RE.match(c["id"]):
        errs.append("contract id must match C-(PRC|ORD|CMP|EXC)-NN")
    for f in ("scope", "pre", "post", "measurement_protocol", "violation_signature"):
        if not _nonempty_str(c[f]):
            errs.append(f"contract {f} must be a non-empty string")
    t = c["tolerance"]
    if not isinstance(t, dict) or t.get("kind") not in TOLERANCE_KINDS:
        errs.append(f"tolerance.kind must be one of {sorted(TOLERANCE_KINDS)}")
    else:
        v = t.get("value")
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not np.isfinite(v) or v < 0:
            errs.append("tolerance.value must be a finite number >= 0")
        elif t["kind"] == "bit_exact" and v != 0:
            errs.append("bit_exact tolerance must have value 0")
        if not _nonempty_str(t.get("epsilon_basis")):
            errs.append("tolerance.epsilon_basis required (tolerance must be derived, not copied)")
    o = c["oracle"]
    if not isinstance(o, dict) or o.get("kind") not in ORACLE_KINDS or not _nonempty_str(o.get("ref")):
        errs.append(f"oracle needs kind in {sorted(ORACLE_KINDS)} and non-empty ref")
    return errs


def validate_entry(e) -> list[str]:
    if not isinstance(e, dict):
        return ["entry is not a mapping"]
    errs = [f"missing field: {f}" for f in ENTRY_FIELDS if f not in e]
    if errs:
        return errs
    if not _nonempty_str(e["primitive_id"]):
        errs.append("primitive_id must be a non-empty string")
    if e["silicon"] not in SILICON:
        errs.append(f"silicon must be one of {sorted(SILICON)}")
    for f in ("inputs", "legal_shapes", "ftz_rounding", "sync_contract"):
        if not _nonempty_str(e[f]):
            errs.append(f"{f} must be a non-empty string")
    if not _nonempty_list(e["isa"]):
        errs.append("isa must be a non-empty list of strings")
    p = e["provenance"]
    if not isinstance(p, dict):
        errs.append("provenance must be a mapping")
    else:
        for f in PROVENANCE_FIELDS:
            if f not in p:
                errs.append(f"provenance missing: {f}")
        if not errs:
            if not _nonempty_str(p["repo"]) or not _nonempty_str(p["path"]):
                errs.append("provenance repo/path must be non-empty")
            if not isinstance(p["commit"], str) or not COMMIT_RE.match(p["commit"]):
                errs.append("provenance commit must be 7-40 lowercase hex chars")
            if not _nonempty_list(p["symbols"]) or not _nonempty_list(p["verified_by"]):
                errs.append("provenance symbols/verified_by must be non-empty lists")
    errs += validate_contract(e["contract"])
    return errs


def validate_catalog(cat, check_paths: bool = False) -> list[str]:
    """Fail closed: any structural problem, duplicate id, or forbidden source is an error."""
    if not isinstance(cat, dict):
        return ["catalog is not a mapping"]
    errs = []
    if cat.get("schema_version") != 1:
        errs.append("schema_version must be 1")
    srcs = cat.get("sources")
    if not isinstance(srcs, list) or not srcs:
        errs.append("sources must be a non-empty list")
    elif FORBIDDEN_SOURCES & {str(s) for s in srcs}:
        errs.append("sources cites a forbidden (no-audited) anchor")
    prims = cat.get("primitives")
    if not isinstance(prims, list) or not prims:
        return errs + ["primitives must be a non-empty list"]
    seen_p, seen_c = set(), set()
    for i, e in enumerate(prims):
        tag = e.get("primitive_id", f"#{i}") if isinstance(e, dict) else f"#{i}"
        errs += [f"{tag}: {m}" for m in validate_entry(e)]
        if isinstance(e, dict):
            pid = e.get("primitive_id")
            if pid in seen_p:
                errs.append(f"{tag}: duplicate primitive_id")
            seen_p.add(pid)
            cid = e.get("contract", {}).get("id") if isinstance(e.get("contract"), dict) else None
            if cid in seen_c:
                errs.append(f"{tag}: duplicate contract id {cid}")
            seen_c.add(cid)
            if check_paths and isinstance(e.get("provenance"), dict):
                p = e["provenance"]
                if _nonempty_str(p.get("repo")) and _nonempty_str(p.get("path")):
                    root = Path(p["repo"])
                    if root.is_dir() and not (root / p["path"]).is_file():
                        errs.append(f"{tag}: provenance path not found: {p['path']}")
    return errs


def load_catalog(path) -> dict:
    import yaml
    with open(path, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


# --------------------------------------------------------------------------- JSONL traces
TRACE_EVENTS = {"run_start", "measurement", "calibration", "sweep_start", "run_end"}
_REQ = {
    "run_start": {"run_id": str, "silicon": str},
    "sweep_start": {"sweep": str},
    "measurement": {"contract_id": str, "check": str, "passed": bool},
    "calibration": {"contract_id": str, "state": str, "detected": bool},
    "run_end": {"status": str},
}
FREIVALDS_FIELDS = {"seed": int, "k": int, "atol": float, "rtol": float, "max_residual": float}


def parse_trace(lines) -> tuple[list[dict], list[str]]:
    """Parse event-tagged JSONL. Lines without an `event` tag are errors (no legacy fallback)."""
    events, errs = [], []
    for n, line in enumerate(lines, 1):
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError as exc:
            errs.append(f"line {n}: invalid JSON ({exc.msg})")
            continue
        if not isinstance(obj, dict):
            errs.append(f"line {n}: not an object")
        elif "event" not in obj:
            errs.append(f"line {n}: missing event tag")
        elif obj["event"] not in TRACE_EVENTS:
            errs.append(f"line {n}: unknown event {obj['event']!r}")
        else:
            events.append(obj)
    return events, errs


def validate_trace(events, known_contract_ids=None) -> list[str]:
    errs = []
    if not events:
        return ["empty trace"]
    if events[0]["event"] != "run_start":
        errs.append("first event must be run_start")
    if events[-1]["event"] != "run_end":
        errs.append("last event must be run_end (truncated trace)")
    for kind in ("run_start", "run_end"):
        if sum(e["event"] == kind for e in events) != 1:
            errs.append(f"exactly one {kind} required")
    for i, e in enumerate(events):
        ev = e["event"]
        for f, typ in _REQ.get(ev, {}).items():
            v = e.get(f)
            if not isinstance(v, typ) or (typ is str and not v.strip()):
                errs.append(f"event {i} ({ev}): field {f} missing or not {typ.__name__}")
        cid = e.get("contract_id")
        if known_contract_ids is not None and ev in ("measurement", "calibration") and cid not in known_contract_ids:
            errs.append(f"event {i} ({ev}): unknown contract_id {cid!r}")
        if ev == "calibration" and e.get("state") not in ("stub", "bad", "good"):
            errs.append(f"event {i} (calibration): state must be stub|bad|good")
        if ev == "measurement" and e.get("check") == "freivalds":
            for f, typ in FREIVALDS_FIELDS.items():
                v = e.get(f)
                ok = isinstance(v, (int, float)) and not isinstance(v, bool) if typ is float else isinstance(v, typ) and not isinstance(v, bool)
                if not ok:
                    errs.append(f"event {i} (freivalds): field {f} missing or wrong type")
    return errs


# --------------------------------------------------------------------------- numerics
def freivalds_check(a, b, c, k: int = 10, seed: int = 0, atol: float = 1e-4, rtol: float = 1e-4) -> dict:
    """Batched randomized check of C ~= A @ B using k random probe columns R in U(-1,1).

    Compares A@(B@R) with C@R; pass iff per probe column
    max|A(BR) - CR| <= atol + rtol * max|CR|. Cost O(k(mn+nk)) rather than a full
    matmul. Tolerance based: ADVISORY ONLY, never a substitute for the strict gate.
    """
    a, b, c = (np.asarray(x, dtype=np.float64) for x in (a, b, c))
    if a.ndim != 2 or b.ndim != 2 or c.ndim != 2 or a.shape[1] != b.shape[0] or c.shape != (a.shape[0], b.shape[1]):
        raise ValueError("shape mismatch for A@B vs C")
    if k < 1:
        raise ValueError("k must be >= 1")
    r = np.random.default_rng(seed).uniform(-1.0, 1.0, size=(b.shape[1], k))
    abr = a @ (b @ r)
    cr = c @ r
    diff = np.abs(abr - cr).max(axis=0)
    bound = atol + rtol * np.abs(cr).max(axis=0)
    finite = bool(np.isfinite(c).all() and np.isfinite(diff).all())
    return {
        "check": "freivalds", "seed": int(seed), "k": int(k), "atol": float(atol), "rtol": float(rtol),
        "max_residual": float(diff.max()) if finite else float("inf"),
        "passed": bool(finite and (diff <= bound).all()),
    }


def strict_gate(out, ref, tolerance: dict) -> dict:
    """Authoritative gate: bit-exact or declared absolute/relative tolerance."""
    out, ref = np.asarray(out), np.asarray(ref)
    if out.shape != ref.shape or not np.isfinite(out.astype(np.float64)).all():
        return {"check": "strict", "passed": False, "max_error": float("inf")}
    kind, tol = tolerance["kind"], float(tolerance["value"])
    if kind == "bit_exact":
        ok = out.dtype == ref.dtype and out.tobytes() == ref.tobytes()
        return {"check": "strict", "passed": bool(ok), "max_error": 0.0 if ok else float("inf")}
    o, r = out.astype(np.float64), ref.astype(np.float64)
    err = np.abs(o - r)
    if kind == "relative":
        err = err / np.maximum(np.abs(r), np.finfo(np.float64).tiny)
    return {"check": "strict", "passed": bool((err <= tol).all()), "max_error": float(err.max()) if err.size else 0.0}


def verify_matmul(a, b, out, tolerance: dict, k: int = 10, seed: int = 0, freivalds: bool = True) -> dict:
    """Strict gate against a float64 oracle PLUS optional Freivalds. Verdict = strict AND freivalds."""
    ref = np.asarray(a, dtype=np.float64) @ np.asarray(b, dtype=np.float64)
    strict = strict_gate(out, ref, tolerance)
    res = {"strict": strict, "freivalds": None, "strict_authoritative": True}
    ok = strict["passed"]
    if freivalds:
        fv = freivalds_check(a, b, out, k=k, seed=seed)
        res["freivalds"] = fv
        ok = ok and fv["passed"]  # can only tighten, never loosen
    res["passed"] = bool(ok)
    return res


# --------------------------------------------------------------------------- calibration
def classify_impl(a, b, out, tolerance: dict, k: int = 10, seed: int = 0, freivalds: bool = True) -> str:
    """Return 'stub' (unimplemented/trivial), 'bad' (violates contract), or 'good'."""
    out = np.asarray(out)
    ref = np.asarray(a, dtype=np.float64) @ np.asarray(b, dtype=np.float64)
    if out.shape != ref.shape or not np.isfinite(out.astype(np.float64)).all() or not np.any(out):
        return "stub"
    return "good" if verify_matmul(a, b, out, tolerance, k=k, seed=seed, freivalds=freivalds)["passed"] else "bad"


def calibration_fixtures(seed: int = 7, m: int = 24, n: int = 32, p: int = 16):
    rng = np.random.default_rng(seed)
    a = rng.standard_normal((m, n)).astype(np.float32)
    b = rng.standard_normal((n, p)).astype(np.float32)
    good = (a @ b).astype(np.float32)
    stub = np.zeros_like(good)
    bad = good.copy()  # passes shape/finite/mean smoke checks but corrupts one element
    bad[m // 2, p // 2] += np.float32(0.5)
    return a, b, {"stub": stub, "bad": bad, "good": good}


def run_calibration(tolerance: dict | None = None, contract_id: str = "C-PRC-01", freivalds: bool = True) -> dict:
    """Prove the protocol separates stub, bad and good; a mis-specified contract fails here."""
    tol = tolerance or {"kind": "absolute", "value": 1e-3}
    a, b, impls = calibration_fixtures()
    events = [{"event": "run_start", "run_id": "calibration", "silicon": "offline"}]
    verdicts, ok = {}, True
    for state, out in impls.items():
        got = classify_impl(a, b, out, tol, freivalds=freivalds)
        verdicts[state] = got
        detected = got == state
        ok &= detected
        events.append({"event": "calibration", "contract_id": contract_id, "state": state, "detected": detected})
    events.append({"event": "run_end", "status": "pass" if ok else "fail"})
    return {"separated": ok, "verdicts": verdicts, "events": events}


# --------------------------------------------------------------------------- CLI
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validate")
    v.add_argument("catalog")
    v.add_argument("--check-paths", action="store_true")
    t = sub.add_parser("trace")
    t.add_argument("jsonl")
    sub.add_parser("calibrate")
    args = ap.parse_args(argv)
    if args.cmd == "validate":
        errs = validate_catalog(load_catalog(args.catalog), check_paths=args.check_paths)
    elif args.cmd == "trace":
        events, perr = parse_trace(Path(args.jsonl).read_text(encoding="utf-8").splitlines())
        errs = perr + validate_trace(events)
    else:
        r = run_calibration()
        errs = [] if r["separated"] else [f"calibration did not separate states: {r['verdicts']}"]
    for e in errs:
        print("FAIL:", e)
    print("OK" if not errs else f"{len(errs)} error(s)")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
