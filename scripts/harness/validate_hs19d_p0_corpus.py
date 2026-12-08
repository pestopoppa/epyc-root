#!/usr/bin/env python3
"""Validate the frozen HS-19d.P0 gate and plan seed corpus (offline, no inference)."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

SCHEMA_VERSION = "epyc.hs19d.p0.corpus.v1"
PROVENANCE = "synthetic_seed"
REVIEW_STATUS = "provisional_pending_independent_review"
GATES = ("single", "decompose")
# Gate menu of dispatch design §5, projected onto the binary split decision.
SOURCE_LABEL_GATE = {
    "direct": "single",
    "scout": "single",
    "decompose": "decompose",
    "decompose_consult": "decompose",
}
CLASSES = (
    "decomposable_multi_step",
    "single_step",
    "ambiguous_refuse_split",
    "high_risk_escalation",
    "control",
)
STEP_TYPES = ("read", "search", "summarize", "code", "reason", "verify")
STEP_ID = re.compile(r"S[1-9][0-9]{0,2}")
SEED_IDS = tuple(f"HS19-SEED-{n:02d}" for n in range(1, 7))
MIN_CASES = 16
MIN_PER_GATE_FRACTION = 0.4
MIN_PER_CLASS = 2
MIN_STEPS, MAX_STEPS, MAX_DEPTH = 2, 8, 3  # design §6, §7 rules 2 and 7


def corpus_digest(cases: list) -> str:
    """SHA-256 over canonical JSON (sorted keys, compact, UTF-8) of ``cases``."""
    blob = json.dumps(
        cases, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    )
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def _text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _check_steps(cid: str, steps: list) -> list[str]:
    errors: list[str] = []
    if not MIN_STEPS <= len(steps) <= MAX_STEPS:
        errors.append(f"{cid}: decompose needs {MIN_STEPS}..{MAX_STEPS} steps, got {len(steps)}")
    depth: dict[str, int] = {}
    # Steps are listed in dependency order, so a forward reference (or cycle) is rejected.
    for step in steps:
        if not isinstance(step, dict):
            errors.append(f"{cid}: step is not an object")
            continue
        sid = step.get("id")
        if not isinstance(sid, str) or not STEP_ID.fullmatch(sid) or sid in depth:
            errors.append(f"{cid}: invalid or duplicate step id {sid!r}")
            continue
        if step.get("type") not in STEP_TYPES:
            errors.append(f"{cid}/{sid}: invalid step type {step.get('type')!r}")
        if not _text(step.get("instruction")):
            errors.append(f"{cid}/{sid}: empty instruction")
        deps = step.get("depends_on")
        if not isinstance(deps, list) or any(not isinstance(d, str) or d not in depth for d in deps):
            errors.append(f"{cid}/{sid}: depends_on must list earlier step ids")
            deps = []
        depth[sid] = 1 + max((depth[d] for d in deps), default=0)
        if depth[sid] > MAX_DEPTH:
            errors.append(f"{cid}/{sid}: critical path exceeds {MAX_DEPTH}")
    return errors


def validate_corpus(corpus: object) -> list[str]:
    """Return diagnostics; an empty list means the corpus is valid."""
    if not isinstance(corpus, dict):
        return ["corpus is not a JSON object"]
    errors: list[str] = []
    if corpus.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION!r}")
    cases = corpus.get("cases")
    if not isinstance(cases, list) or not all(isinstance(c, dict) for c in cases):
        return errors + ["cases must be a list of objects"]
    if corpus.get("corpus_sha256") != corpus_digest(cases):
        errors.append(f"corpus_sha256 mismatch: expected {corpus_digest(cases)}")

    seen: set[str] = set()
    gates = dict.fromkeys(GATES, 0)
    classes = dict.fromkeys(CLASSES, 0)
    for index, case in enumerate(cases):
        cid = case.get("id")
        if not _text(cid):
            errors.append(f"case[{index}]: missing id")
            cid = f"case[{index}]"
        elif cid in seen:
            errors.append(f"{cid}: duplicate case id")
        seen.add(cid)
        for field in ("prompt", "rationale"):
            if not _text(case.get(field)):
                errors.append(f"{cid}: empty {field}")
        if case.get("provenance") != PROVENANCE:
            errors.append(f"{cid}: provenance must be {PROVENANCE!r}")
        if case.get("review_status") != REVIEW_STATUS:
            errors.append(f"{cid}: review_status must be {REVIEW_STATUS!r}")
        if case.get("case_class") in CLASSES:
            classes[case["case_class"]] += 1
        else:
            errors.append(f"{cid}: invalid case_class {case.get('case_class')!r}")
        source = case.get("source")
        if not isinstance(source, dict) or not _text(source.get("path")):
            errors.append(f"{cid}: missing source.path")
        fixtures = case.get("fixtures")
        if not isinstance(fixtures, list):
            errors.append(f"{cid}: fixtures must be a list")
        else:
            for fx in fixtures:
                if not (
                    isinstance(fx, dict)
                    and _text(fx.get("path"))
                    and isinstance(fx.get("content"), str)
                    and fx.get("sha256") == hashlib.sha256(fx["content"].encode()).hexdigest()
                ):
                    errors.append(f"{cid}: fixture missing bytes or digest mismatch")

        gate = case.get("expected_gate")
        steps = case.get("expected_plan_steps")
        if gate not in GATES:
            errors.append(f"{cid}: invalid expected_gate {gate!r}")
            continue
        gates[gate] += 1
        label = case.get("source_label")
        if not isinstance(label, str) or SOURCE_LABEL_GATE.get(label) != gate:
            errors.append(f"{cid}: source_label {label!r} inconsistent with gate {gate!r}")
        if not isinstance(steps, list):
            errors.append(f"{cid}: expected_plan_steps must be a list")
        elif gate == "single" and steps:
            errors.append(f"{cid}: single gate must have empty expected_plan_steps")
        elif gate == "decompose":
            errors.extend(_check_steps(cid, steps))

    if len(cases) < MIN_CASES:
        errors.append(f"need at least {MIN_CASES} cases, got {len(cases)}")
    for gate, count in gates.items():
        if count < MIN_PER_GATE_FRACTION * len(cases):
            errors.append(f"class balance: gate {gate!r} has {count}/{len(cases)}")
    for name, count in classes.items():
        if count < MIN_PER_CLASS:
            errors.append(f"class balance: case_class {name!r} has {count} < {MIN_PER_CLASS}")
    missing = [s for s in SEED_IDS if s not in seen]
    if missing:
        errors.append(f"missing source seed cases: {', '.join(missing)}")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", type=Path)
    args = parser.parse_args(argv)
    try:
        corpus = json.loads(args.corpus.read_text(encoding="utf-8"))
        errors = validate_corpus(corpus)
    except (OSError, ValueError) as exc:
        errors = [f"cannot load {args.corpus}: {exc}"]
    if errors:
        for error in errors:
            print(f"INVALID: {error}", file=sys.stderr)
        return 1
    print(f"OK: {len(corpus['cases'])} cases, corpus_sha256={corpus['corpus_sha256']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
