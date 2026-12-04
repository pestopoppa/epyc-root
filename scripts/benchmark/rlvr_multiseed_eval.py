#!/usr/bin/env python3
"""Summarize seeded RLVR evaluations and deterministic agent trace signals.

Input records for pass@k are per problem: {"n": samples, "c": successes}.
Trace events are mappings with an "action" and optional "target" and "status".
"""

import argparse
import json
import math
import statistics
from collections import Counter


def aggregate_multiseed(seeds):
    """Aggregate one pass@1 proportion per distinct seed (population std)."""
    if len(seeds) < 3:
        raise ValueError("at least three distinct seeds are required")
    values = list(seeds.values())
    if any(not isinstance(v, (int, float)) or not math.isfinite(v) or not 0 <= v <= 1 for v in values):
        raise ValueError("seed scores must be finite proportions")
    return {"mean": statistics.mean(values), "min": min(values), "max": max(values),
            "spread": max(values) - min(values), "std": statistics.pstdev(values),
            "seeds": dict(seeds)}


def pass_at_k(n, c, k):
    """Unbiased estimator for a problem with n samples and c successes."""
    if any(isinstance(v, bool) or not isinstance(v, int) for v in (n, c, k)):
        raise ValueError("n, c, and k must be integers")
    if n < 1 or not 0 <= c <= n or not 1 <= k <= n:
        raise ValueError("require n >= 1, 0 <= c <= n, and 1 <= k <= n")
    return 1 - math.comb(n - c, k) / math.comb(n, k) if n - c >= k else 1.0


def compare_pass_at_k(candidate, base, ks, tolerance=0.0):
    """Compare macro-averaged per-problem estimates over matching problem IDs."""
    if not candidate or candidate.keys() != base.keys():
        raise ValueError("candidate and base must have the same nonempty problem IDs")
    if not math.isfinite(tolerance) or tolerance < 0:
        raise ValueError("tolerance must be finite and nonnegative")
    if not ks or len(set(ks)) != len(ks):
        raise ValueError("declare at least one unique k")
    result = {}
    for k in ks:
        cand = statistics.mean(pass_at_k(row["n"], row["c"], k) for row in candidate.values())
        baseline = statistics.mean(pass_at_k(row["n"], row["c"], k) for row in base.values())
        result[str(k)] = {"candidate": cand, "base": baseline, "delta": cand - baseline,
                          "pass_at_k_regression": cand < baseline - tolerance}
    return result


def tag_agent_behavior(trace):
    """Tag event sequences using explicit, reproducible heuristics.

    Actions: edit, verify, backtrack, tool, timeout. A successful verify has
    status 'passed'; tools loop when the same target occurs three times in a row.
    Scope creep is an edit marked out_of_scope=True. Tags can co-occur.
    """
    tags = []
    if sum(e.get("action") == "backtrack" for e in trace) >= 3:
        tags.append("excessive_backtracking")
    run, previous = 0, None
    loop = False
    pending = False
    verified = False
    for event in trace:
        action = event.get("action")
        target = event.get("target")
        if action == "tool" and target is not None:
            run = run + 1 if target == previous else 1
            previous = target
            loop |= run >= 3
        else:
            run, previous = 0, None
        if action == "edit":
            pending = True
        elif action == "verify" and event.get("status") == "passed":
            pending = False
            verified = True
    if loop:
        tags.append("tool_loop")
    if pending:
        tags.append("unverified_edit")
    if any(e.get("action") == "edit" and e.get("out_of_scope") is True for e in trace):
        tags.append("scope_creep")
    if verified and not pending:
        tags.append("clean_verification")
    if any(e.get("action") == "timeout" for e in trace):
        tags.append("timeout_exhaustion")
    return tags


def cohens_kappa(rater_a, rater_b):
    """Cohen's kappa for paired categorical ratings; degenerate agreement is 1."""
    if not rater_a or len(rater_a) != len(rater_b):
        raise ValueError("ratings must be nonempty and paired")
    n = len(rater_a)
    observed = sum(a == b for a, b in zip(rater_a, rater_b)) / n
    a_counts, b_counts = Counter(rater_a), Counter(rater_b)
    expected = sum(a_counts[label] * b_counts[label] for label in a_counts) / (n * n)
    return 1.0 if expected == 1 else (observed - expected) / (1 - expected)


def emit_report(pass_at_1, seeds, candidate, base, ks, traces, tolerance=0.0):
    """Build a JSON-serializable report retaining the legacy scalar."""
    if not isinstance(pass_at_1, (int, float)) or not math.isfinite(pass_at_1) or not 0 <= pass_at_1 <= 1:
        raise ValueError("pass_at_1 must be a finite proportion")
    comparison = compare_pass_at_k(candidate, base, ks, tolerance)
    return {"pass_at_1": pass_at_1, "multiseed": aggregate_multiseed(seeds),
            "pass_at_k_vs_base": comparison,
            "behavior_taxonomy": {name: tag_agent_behavior(trace) for name, trace in traces.items()},
            "regression_flags": {"pass_at_k_regression": any(
                row["pass_at_k_regression"] for row in comparison.values())}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="JSON object with emit_report keyword arguments")
    args = parser.parse_args()
    with open(args.input, encoding="utf-8") as source:
        report = emit_report(**json.load(source))
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
