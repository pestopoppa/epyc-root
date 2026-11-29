"""Read normalized capture intervals and report optimistic elimination bounds."""
import argparse
import json
from pathlib import Path


KINDS = {
    "decode": ("rf7_proven", "rf7_possible", "q8pc_decode", "v5i_decode"),
    "prefill": ("prefill_conversion_proven", "prefill_conversion_possible"),
}


def union_ns(intervals):
    end_of_union = 0
    total = 0
    for start, end in sorted(intervals):
        total += max(0, end - max(start, end_of_union))
        end_of_union = max(end_of_union, end)
    return total


def summarize(cell):
    phase = cell["phase"]
    kinds = KINDS[phase]
    start, end = cell["phase_ns"]
    if not (isinstance(start, int) and isinstance(end, int) and 0 <= start < end):
        raise ValueError("invalid phase window")
    if not all(cell["validity"].get(key) is True for key in (
        "exact_image", "tuned_route", "residency", "complete_timeline", "matched_panel",
    )):
        raise ValueError("missing required capture witness")
    if not cell.get("events"):
        raise ValueError("empty timeline is not zero work")
    selected = {kind: [] for kind in kinds}
    observed_events = []
    event_ids = set()
    for event in cell["events"]:
        event_id = event["id"]
        if not event_id or event_id in event_ids:
            raise ValueError("missing or duplicate dispatch identity")
        event_ids.add(event_id)
        left, right = event["interval_ns"]
        if not (isinstance(left, int) and isinstance(right, int) and 0 <= left < right):
            raise ValueError("invalid dispatch interval")
        left, right = max(start, left), min(end, right)
        if left >= right:
            continue
        observed_events.append((left, right))
        kind = event["kind"]
        if kind == "other":
            continue
        if kind not in selected:
            raise ValueError(f"incompatible or unclassified dispatch kind {kind!r}")
        if not event.get("route_receipt"):
            raise ValueError(f"missing route receipt for {event_id!r}")
        selected[kind].append((left, right))
    if not observed_events:
        raise ValueError("no dispatch overlaps the phase")
    wall_ns = end - start
    output = {
        "panel": cell["panel"],
        "phase": phase,
        "phase_wall_ns": wall_ns,
        "gpu_busy_union_ns": union_ns(observed_events),
        "families": {},
    }
    if phase == "decode":
        if not isinstance(cell.get("emitted_tokens"), int) or cell["emitted_tokens"] <= 0:
            raise ValueError("missing emitted tokens")
        rounds = cell.get("target_rounds")
        request_rounds = cell.get("request_target_rounds")
        if not isinstance(rounds, int) or rounds <= 0:
            if not isinstance(request_rounds, int) or request_rounds <= 0:
                raise ValueError("target round count unavailable")
            output["phase_wall_ms_per_target_round"] = None
        else:
            output["phase_wall_ms_per_target_round"] = wall_ns / rounds / 1e6
        output["request_target_rounds"] = request_rounds
        output["phase_wall_ms_per_emitted_token"] = wall_ns / cell["emitted_tokens"] / 1e6
        scope = {"rf7": selected["rf7_proven"] + selected["rf7_possible"]}
    else:
        scope = {
            "prefill_conversion": (
                selected["prefill_conversion_proven"] + selected["prefill_conversion_possible"]
            ),
        }
    for kind, intervals in {**selected, **scope}.items():
        union = union_ns(intervals)
        output["families"][kind] = {
            "summed_gpu_ns": sum(right - left for left, right in intervals),
            "union_gpu_ns": union,
            "optimistic_removable_wall_fraction": union / wall_ns,
            "elimination_can_reach_1_20": union * 6 >= wall_ns,
        }
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", type=Path)
    args = parser.parse_args()
    source = json.loads(args.capture.read_text(encoding="utf-8"))
    if not source.get("cells"):
        parser.error("no capture cells")
    output = []
    for cell in source["cells"]:
        try:
            output.append(summarize(cell))
        except (KeyError, TypeError, ValueError) as error:
            parser.error(f"{cell.get('panel', 'unknown panel')}: {error}")
    print(json.dumps({"cells": output}, indent=2))


if __name__ == "__main__":
    main()
