"""Compare compact C22 trace receipts with plain baseline time; never file a verdict."""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import hashlib
import json
from math import isfinite
from pathlib import Path
from typing import Any, Literal

Phase = Literal["prefill", "decode"]
ROW = "perf20-c22-gpu-attribution-20261129"
TARGET_FRACTION = 1 / 6
SCALES = (0.75, 1.0, 1.25, 1.5, 2.0)
KINDS = {"prefill": ("prefill_conversion",), "decode": ("rf7", "q8pc_decode", "v5i_decode")}


@dataclass(frozen=True)
class Interval:
    lower_ns: int
    upper_ns: int


def wall_bounds(requests: list[dict[str, Any]], phase: Phase) -> Interval:
    """Bounds on enclosing phase makespan, conditional on phase containment within HTTP."""
    key = "prompt_ms" if phase == "prefill" else "predicted_ms"
    timed: list[tuple[int, int, int]] = []
    for request in requests:
        begin, end = request["begin_ns"], request["end_ns"]
        duration_ms = float(request["timings"][key])
        if not isfinite(duration_ms) or duration_ms <= 0:
            raise ValueError("nonpositive or nonfinite plain API phase duration")
        duration = round(duration_ms * 1e6)
        if not (type(begin) is int and type(end) is int and 0 < duration <= end - begin):
            raise ValueError("API phase duration cannot fit the observed HTTP interval")
        timed.append((begin, end, duration))
    if not timed:
        raise ValueError("missing plain request timings")
    if len(timed) == 1:
        duration = timed[0][2]
        return Interval(duration, duration)
    latest_earliest_end = max(start + duration for start, _, duration in timed)
    earliest_latest_start = min(end - duration for _, end, duration in timed)
    return Interval(
        max(max(duration for _, _, duration in timed), latest_earliest_end - earliest_latest_start),
        max(end for _, end, _ in timed) - min(start for start, _, _ in timed),
    )


def parity(plain: list[dict[str, Any]], traced: list[dict[str, Any]]) -> None:
    keys = ("request_id", "slot", "prompt_sha256", "tokens_sha256", "emitted_n")
    counters = ("prompt_n", "cache_n", "draft_n", "draft_n_accepted")
    for left, right in zip(plain, traced, strict=True):
        if any(left[k] != right[k] for k in keys) or any(
            left["timings"].get(k) != right["timings"].get(k) for k in counters
        ):
            raise ValueError("plain/traced prompt, token, cache, or acceptance mismatch")


def sensitivity(traced_union: int, baseline: Interval) -> dict[str, Any]:
    """Hypothetical upper bounds under C_plain <= alpha*U_trace + u."""
    if type(traced_union) is not int or traced_union < 0:
        raise ValueError("invalid traced union")
    at_target = baseline.lower_ns * TARGET_FRACTION
    return {
        "traced_family_union_ns": traced_union,
        "traced_union_over_plain_wall_proxy": [
            traced_union / baseline.upper_ns, traced_union / baseline.lower_ns,
        ],
        "critical_alpha_if_no_unmapped_work": at_target / traced_union if traced_union else None,
        "critical_unmapped_ns_if_alpha_1": at_target - traced_union,
        "hypothetical_upper_fraction_for_alpha_zero_unmapped": {
            str(alpha): min(1.0, alpha * traced_union / baseline.lower_ns) for alpha in SCALES
        },
        "paired_baseline_threshold_state": "UNKNOWN",
        "reason": "no independently established upper bound on baseline family time or tracing effect",
    }


def panel_reports(analysis: dict[str, Any], plain: dict[str, Any], trace: dict[str, Any]) -> list[dict[str, Any]]:
    p_map = {item["id"]: item for item in plain["panels"]}
    t_map = {item["id"]: item for item in trace["panels"]}
    result = []
    for panel in analysis["panels"]:
        name, phase = panel["panel"], panel["phase"]
        report: dict[str, Any] = {"panel": name, "phase": phase, "native_state": panel["state"]}
        try:
            p, t = p_map[name], t_map[name]
            if panel["state"] != "CAPTURED" or p["state"] != "CAPTURED" or t["state"] != "CAPTURED":
                raise ValueError(f"original panel invalid or absent: {panel.get('reason', panel['state'])}")
            parity(p["requests"], t["requests"])
            baseline = wall_bounds(p["requests"], phase)
            trace_lower, trace_upper = panel["wall_lower_ns"], panel["wall_upper_ns"]
            if not 0 < trace_lower <= trace_upper:
                raise ValueError("invalid traced phase wall bracket")
            busy_ns = panel["gpu_busy_union_ns"]
            if type(busy_ns) is not int or not 0 < busy_ns <= trace_upper:
                raise ValueError("traced busy union cannot fit observed wall")
            report.update(
                state="BOUNDED_OBSERVATION", plain_wall_ns=asdict(baseline),
                plain_wall_scope="single request API phase" if len(p["requests"]) == 1 else "shared makespan bracket",
                traced_wall_over_plain_wall_proxy=[trace_lower / baseline.upper_ns, trace_upper / baseline.lower_ns],
                traced_gpu_busy_union_ns=busy_ns,
                traced_gpu_busy_over_plain_wall_proxy=[busy_ns / baseline.upper_ns, busy_ns / baseline.lower_ns],
                traced_attention_union_ns=panel["attention_union_ns"],
                traced_observed_active_slots=panel["observed_active_slots"],
                families={kind: {
                    **sensitivity(panel["families"][kind]["union_gpu_ns"], baseline),
                    "original_traced_elimination_can_reach_1_20": panel["families"][kind]["elimination_can_reach_1_20"],
                } for kind in KINDS[phase]},
            )
        except (KeyError, TypeError, ValueError, ArithmeticError) as error:
            report.update(state="UNKNOWN", reason=str(error))
        result.append(report)
    return result


def load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def audit(packet: Path) -> dict[str, Any]:
    paths = {"result": packet / "out/RESULT.json", "plan": packet / "plan.json",
             "spec": packet / "spec.approved.json"}
    result = load(paths["result"])
    plan = load(paths["plan"])
    if result.get("row") != ROW or result.get("complete") is not True or result.get("diagnostic_only") is not True:
        raise ValueError("audit requires the exact original terminal diagnostic receipt")
    identity = result["identity"]
    if (identity["plan_sha256"], identity["approved_spec_sha256"], identity["compiled_commit"], identity["tree"]) != (
        digest(paths["plan"]), digest(paths["spec"]), plan["source"]["compiled_commit"], plan["source"]["tree"],
    ):
        raise ValueError("original terminal receipt disagrees with the frozen input identity")
    native = packet / "out/native"
    paths.update({name: native / f"{name}.json" for name in ("plain", "trace", "analysis", "input-proof")})
    if not all(paths[name].is_file() for name in ("plain", "trace", "analysis", "input-proof")):
        return {"row": ROW, "original_verdict": result["verdict"], "state": "UNKNOWN",
                "reason": "missing compact paired capture receipts; original outcome preserved",
                "receipt_sha256": {name: digest(path) for name, path in paths.items() if path.is_file()}}
    if load(paths["input-proof"]).get("identity") != identity:
        raise ValueError("capture input proof disagrees with terminal identity")
    analysis = load(paths["analysis"])
    if result["verdict"] == "ATTRIBUTION_COMPLETE" and result.get("analysis") != analysis:
        raise ValueError("analysis differs from the original successful terminal result")
    return {"row": ROW, "original_verdict": result["verdict"], "state": "DIAGNOSTIC_REVIEW",
            "target_removable_fraction": TARGET_FRACTION,
            "receipt_sha256": {name: digest(path) for name, path in paths.items()},
            "panels": panel_reports(analysis, load(paths["plain"]), load(paths["trace"]))}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path, help="terminal packet scratch directory")
    args = parser.parse_args()
    try:
        print(json.dumps(audit(args.packet), indent=2, allow_nan=False))
    except (OSError, KeyError, TypeError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
