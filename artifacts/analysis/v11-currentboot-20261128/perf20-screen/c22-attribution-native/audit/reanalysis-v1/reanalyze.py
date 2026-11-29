"""Exploratory reconstruction of the completed C22 capture. Never replace its verdict."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from copy import deepcopy
import hashlib
import importlib
import json
from pathlib import Path
import re
import sys
from typing import Any

ACCEPTED = re.compile(r"accepted\s+(\d+)\s*/\s*(\d+)\s+draft tokens(?:\s*\(restore checkpoint\))?\s*$")
UNPACK = "q8pc_unpack"
H20 = "h20_q8_0_to_f16_vec"
H20_ACT = "h20_f32_to_f16_vec"
BLAS = "Cijk"
MMQ = re.compile(r"mul_mat_q(?:[A-Z_<]|I)|(?:^|_)mmq", re.I)


def sha(path: Path) -> str:
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def slot_stamp(match: re.Match[str]) -> int:
    m, s, ms, us = (int(match[i]) for i in range(1, 5))
    return ((m * 60 + s) * 1_000_000 + ms * 1000 + us) * 1000


def accepted_rounds(lines: list[str], slot_log: re.Pattern[str]) -> dict[tuple[int, int], dict[str, Any]]:
    result: dict[tuple[int, int], dict[str, Any]] = defaultdict(lambda: {"committed": [], "restores": []})
    for line in lines:
        slot = slot_log.match(line)
        if not slot:
            continue
        text = slot[7]
        match = ACCEPTED.fullmatch(text)
        if match:
            rows = result[(int(slot[5]), int(slot[6]))]
            kind = "restores" if "restore checkpoint" in text else "committed"
            rows[kind].append([slot_stamp(slot), int(match[1]), int(match[2])])
    return result


def reconcile(timing: dict[str, Any], rounds: dict[str, Any]) -> dict[str, int]:
    committed, restores = rounds["committed"], rounds["restores"]
    accepted = sum(row[1] for row in committed)
    submitted = sum(row[2] for row in committed)
    if len(committed) != timing["draft_rounds"] or accepted != timing["draft_n_accepted"]:
        raise ValueError("committed draft-round/accepted counter disagrees with exact C22 API")
    if not restores and submitted != timing["draft_n"]:
        raise ValueError("no restore recorded, but committed proposals disagree with generated drafts")
    return {"api_committed_rounds": timing["draft_rounds"], "log_committed_rounds": len(committed),
            "api_draft_generated": timing["draft_n"], "log_commit_proposed_tokens": submitted,
            "log_committed_accepted_excluding_bonus": accepted, "uncommitted_restore_log_events": len(restores)}


def queue_members(events: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    queues = defaultdict(list)
    for event in sorted(events, key=lambda x: (x["interval_ns"][0], x["id"])):
        queues[event["queue"]].append(event)
    return queues


def prefill_staging(events: list[dict[str, Any]], union) -> dict[str, Any]:
    all_unpack = []
    observed_h20 = []
    accepted = []
    categories = Counter()
    example = None
    for queue in queue_members(events).values():
        for index, row in enumerate(queue):
            if H20 in row["raw_symbol"]:
                observed_h20.append(row)
            if UNPACK not in row["raw_symbol"]:
                continue
            all_unpack.append(row)
            tail = queue[index + 1:index + 4]
            if not tail:
                categories["no_consumer_in_window"] += 1
                continue
            if MMQ.search(tail[0]["raw_symbol"]):
                categories["immediate_mmq_like"] += 1
                continue
            if H20 not in tail[0]["raw_symbol"]:
                categories["non_h20_immediate_successor"] += 1
                continue
            convert = tail[0]
            bs = 2 if len(tail) > 1 and H20_ACT in tail[1]["raw_symbol"] else 1
            if len(tail) <= bs or BLAS not in tail[bs]["raw_symbol"]:
                categories["h20_without_immediate_blas_suffix"] += 1
                continue
            if row["workgroup"] != (256, 1, 1) or convert["workgroup"] != (256, 1, 1) or row["groups"][0] >= 65535:
                categories["h20_blas_capped_or_ambiguous_geometry"] += 1
                continue
            if convert["groups"] != [row["groups"][0] * 4, 1, 1]:
                categories["h20_blas_geometry_mismatch"] += 1
                continue
            categories["h20_blas_queue_geometry_supported"] += 1
            accepted.append((row, convert))
            if example is None:
                example = [{"id": event["id"], "symbol": event["raw_symbol"], "groups": event["groups"],
                            "correlation": event["correlation"]} for event in (row, convert, tail[bs])]
    split = {
        "all_unpack": all_unpack,
        "all_h20_weight_conversion": observed_h20,
        "joined_unpack": [a for a, _ in accepted],
        "joined_h20": [b for _, b in accepted],
        "joined_unpack_plus_h20": [event for pair in accepted for event in pair],
        "all_unpack_plus_h20_upper_scope": all_unpack + observed_h20,
    }
    blas_rows = [row for row in events if BLAS in row["raw_symbol"]]
    strict_elements = sum(row["groups"][0] * 8192 for row, _ in accepted)
    overlap_union = union([row["interval_ns"] for row in blas_rows + split["joined_unpack_plus_h20"]])
    busy = union([row["interval_ns"] for row in events])
    return {"members": dict(categories), "first_supported_chain": example,
            "confirmed_queue_geometry_weight_elements": strict_elements,
            "observed_tensile_blas_union_ns": union([row["interval_ns"] for row in blas_rows]),
            "observed_tensile_blas_dispatches": len(blas_rows),
            "outside_joined_stage_and_blas_busy_ns": busy - overlap_union,
            "membership_limit": "same queue, immediate chain and independent work-count geometry; no tensor pointer payload",
            "observed_mmq_symbols": sum(bool(MMQ.search(row["raw_symbol"])) for row in events),
            "staging": {name: {"dispatches": len(rows),
                               "union_ns": union([row["interval_ns"] for row in rows])}
                        for name, rows in split.items()}}


def decode_attention(events: list[dict[str, Any]], classify, accounting, union) -> dict[str, Any]:
    classify(sorted(events, key=lambda row: (row["interval_ns"][0], row["id"])), "decode")
    groups = Counter()
    widths = Counter()
    merge_pairs = 0
    for queue in queue_members(events).values():
        for i, row in enumerate(queue[:-1]):
            next_row = queue[i + 1]
            if "gv_fattn_kernel" not in row["raw_symbol"] or "gv_merge_kernel" not in next_row["raw_symbol"]:
                continue
            if row["groups"][1:] != next_row["groups"][1:]:
                continue
            merge_pairs += 1
            groups[f"effective_sequences={row['groups'][2]}"] += 1
            r, kv_h, g = next_row["groups"]
            if kv_h == 4 and r % 6 == 0:
                widths[f"width_per_gqa_group={r // 6}, effective_sequences={g}"] += 1
    result = accounting(events)
    result.update(
        stock_gqa_main_merge_pairs=merge_pairs,
        gqa_effective_sequence_histogram=dict(groups),
        inferred_27b_query_width_histogram=dict(widths),
        rf7_possible_union_ns=union([x["interval_ns"] for x in events if x["kind"] == "rf7_possible"]),
        rf7_proven_union_ns=None,
        rf7_proof_note="no per-dispatch complete RF7 base/stride alignment witness",
        i8pc_decode_union_ns=union([x["interval_ns"] for x in events if x["kind"] == "q8pc_decode"]),
        v5i_decode_union_ns=union([x["interval_ns"] for x in events if x["kind"] == "v5i_decode"]),
    )
    return result


def load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def run(packet: Path) -> dict[str, Any]:
    sys.path.insert(0, str(packet))
    job = importlib.import_module("job")
    ta = importlib.import_module("trace_analysis")
    union = importlib.import_module("screen_bounds").union_ns
    native = packet / "out/native"
    paths = {name: native / f"{name}.json" for name in ("plain", "trace", "analysis", "input-proof")}
    paths["result"] = packet / "out/RESULT.json"
    orig, plain, traced = (load(paths[name]) for name in ("result", "plain", "trace"))
    if orig["row"] != job.ROW or orig.get("complete") is not True or orig["verdict"] != "INVALID_CAPTURE":
        raise ValueError("expected the exact original INVALID_CAPTURE terminal, without changing it")
    if orig["identity"] != load(paths["input-proof"])["identity"] or orig["identity"] != job.identity(packet, load(packet / "plan.json")):
        raise ValueError("sealed native/terminal input identity mismatch")
    sdk_clocks = traced["sdk_clock"]
    if abs(sdk_clocks[0]["realtime_minus_monotonic_ns"] - sdk_clocks[1]["realtime_minus_monotonic_ns"]) > 1_000_000:
        raise ValueError("original stable clock-domain witness fails")
    paths["server_log"] = Path(traced["server_log"])
    lines = paths["server_log"].read_text(encoding="utf-8").splitlines()
    frozen_tasks = ta.slot_events(lines)
    records = [request for panel in traced["panels"] if panel["state"] == "CAPTURED" for request in panel["requests"]]
    joined, offsets = ta.align_requests(records, frozen_tasks)
    token_rounds = accepted_rounds(lines, ta.SLOT_LOG)
    by_id = {}
    for record in joined:
        old_log = record["log"]
        row = deepcopy(record)
        counts = token_rounds[(row["slot"], row["server_task"])]
        if row["timings"].get("draft_n"):
            row["round_reconciliation"] = reconcile(row["timings"], counts)
            # Frozen phase plumbing has a stricter generated/committed check; this capture satisfies it.
            row["log"]["draft_rounds"] = counts["committed"]
        row["old_parser_rounds"] = len(old_log["draft_rounds"])
        by_id[row["request_id"]] = row
    panels = []
    for p, t in zip(plain["panels"], traced["panels"], strict=True):
        if p["id"] != t["id"]:
            raise ValueError("plain and traced panel order differs")
        own = [by_id[row["request_id"]] for row in t["requests"]]
        phase = job.phase_panel(t, own, offsets, traced["slot_samples"])
        parity = []
        for left, right in zip(p["requests"], t["requests"], strict=True):
            differences = [key for key in ("request_id", "slot", "prompt_sha256", "tokens_sha256", "emitted_n")
                           if left[key] != right[key]]
            differences += [key for key in ("prompt_n", "cache_n", "draft_n", "draft_n_accepted", "draft_rounds")
                            if left["timings"].get(key) != right["timings"].get(key)]
            parity.append({"request": right["request_id"], "mismatches": differences})
        panels.append({"panel": t["id"], "phase": t["phase"], **phase,
                       "matched_whole_panel": not any(item["mismatches"] for item in parity),
                       "parity": parity,
                       "plain_prompt_ms": [row["timings"]["prompt_ms"] for row in p["requests"]],
                       "traced_prompt_ms": [row["timings"]["prompt_ms"] for row in t["requests"]],
                       "plain_predicted_ms": [row["timings"]["predicted_ms"] for row in p["requests"]],
                       "traced_predicted_ms": [row["timings"]["predicted_ms"] for row in t["requests"]],
                       "traced_emitted_tokens": sum(row["emitted_n"] for row in t["requests"]),
                       "requests": [{"id": row["request_id"], "old_parser_rounds": row["old_parser_rounds"],
                                     "new_rounds": row.get("round_reconciliation"), "task": row["server_task"]}
                                    for row in own]})
    trace_paths = list((native / "trace/profile").rglob("*kernel_trace.csv"))
    if len(trace_paths) != 1:
        raise ValueError("expected one original kernel trace file")
    paths["raw_kernel_trace"] = trace_paths[0]
    windows = [panel["outer_ns"] for panel in panels]
    selected = list(ta.csv_events(trace_paths[0], windows))
    for panel in panels:
        left, right = panel["outer_ns"]
        events = [{**row, "interval_ns": [max(left, a), min(right, b)]}
                  for row in selected for a, b in (row["interval_ns"],) if a < right and b > left]
        if not events:
            raise ValueError(f"missing raw events in reconstructed panel {panel['panel']}")
        panel["gpu_busy_union_ns"] = union([row["interval_ns"] for row in events])
        if panel["phase"] == "prefill":
            staging = prefill_staging(events, union)
            plain_ns = round(panel["plain_prompt_ms"][0] * 1e6)
            joined_ns = staging["staging"]["joined_unpack_plus_h20"]["union_ns"]
            elements = staging["confirmed_queue_geometry_weight_elements"]
            staging["scope_arithmetic"] = {
                "plain_phase_wall_ns": plain_ns,
                "joined_stage_over_plain_wall_proxy": joined_ns / plain_ns,
                "all_unpack_plus_h20_over_plain_wall_proxy":
                    staging["staging"]["all_unpack_plus_h20_upper_scope"]["union_ns"] / plain_ns,
                "logical_stage_bytes_per_weight_incumbent": 5.125,
                "logical_stage_bytes_per_weight_fused": 3,
                "logical_removed_weight_bytes": 2.125 * elements,
                "apparent_joined_logical_GBs": (5.125 * elements / joined_ns) if joined_ns else None,
                "saving_proxy_under_proportional_stage_bytes_and_no_overlap_change_ns": joined_ns * 2.125 / 5.125,
                "saving_proxy_under_proportional_stage_bytes_and_no_overlap_change_over_plain_wall":
                    joined_ns * 2.125 / (5.125 * plain_ns),
            }
            panel["prefill"] = staging
        else:
            panel["decode"] = decode_attention(events, ta.classify, ta.attention_accounting, union)
            panel["paired_baseline_status"] = "UNKNOWN"
    return {"schema": "epyc.c22_postcapture_reanalysis.v1", "result_changed": False,
            "original_verdict": orig["verdict"], "same_raw_no_rerun": True,
            "scope": "exploratory attribution only; refuses treating mismatched decode as paired evidence",
            "source_source_tree": orig["identity"]["tree"], "global_clock_bracket_ns": offsets,
            "global_clock_width_ns": offsets[1] - offsets[0], "unchanged_clock_limit_ns": 20_000_000,
            "raw_and_compact_sha256": {name: sha(path) for name, path in paths.items()}, "panels": panels}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    print(json.dumps(run(parser.parse_args().packet), indent=2, allow_nan=False))
