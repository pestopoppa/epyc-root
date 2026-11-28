#!/usr/bin/env python3
"""Reproduce the retained GPU dispatch and CPU graph-operation census."""
import csv
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LLM = Path("/mnt/raid0/llm")
P2 = LLM / "tmp/codex-ni-ak-pm16-20261030/p2-p5-c22-dispatch-20261128/out/native"
BOLT = LLM / "epyc-inference-research/data/nemo-gpu-prof/retained-raw-20261025/pass-B"
C22 = "ce6fcbbde1ee58f165283fbfe74910f47bb2efba"
C22_TREE = "260f90a4b83e1d113761b2302caeec32fb501333"
BOLT_SOURCE = "dcc853b5559bef4e50acf251f4910f7f4e0ba538"
MODEL_TYPES = {16: "IQ2_XXS", 17: "IQ2_XS", 18: "IQ3_XXS", 21: "IQ3_S", 22: "IQ2_S"}
DEVICE_TYPE = re.compile(r"\b(\w+)<\(ggml_type\)(\d+)(?=[,>])")
SIGN_ROUTE = {
    "mul_mat_vec_q": "MMVQ",
    "mul_mat_vec_q_moe": "MMVQ-MoE",
    "mul_mat_q": "MMQ",
    "mul_mat_q_stream_k_fixup": "stream-K fixup, no sign decode",
}
SHAPE_FIELDS = [
    "Grid_Size_X", "Grid_Size_Y", "Grid_Size_Z",
    "Workgroup_Size_X", "Workgroup_Size_Y", "Workgroup_Size_Z",
    "Group_Segment_Size", "Private_Segment_Size",
]


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def data(path):
    return json.loads(path.read_text())


def raw_dispatches(path):
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            assert row["Kind"] == "KERNEL_DISPATCH"
            start = int(row["Start_Timestamp"])
            end = int(row["End_Timestamp"])
            assert end >= start
            yield start, end, row


def dispatch_stats(rows, request_wall_ns=None):
    total = Counter()
    typed = Counter()
    routes = defaultdict(Counter)
    shapes = defaultdict(Counter)
    unknown_typed = Counter()
    for start, end, row in rows:
        name = row["Kernel_Name"]
        duration = end - start
        total.update(rows=1, duration_ns=duration)
        match = DEVICE_TYPE.search(name)
        if match is None:
            # Do not silently create a zero for a new spelling of a known sign route.
            if re.search(r"\b(?:mul_mat_vec_q(?:_moe)?|mul_mat_q)<", name):
                unknown_typed[name] += 1
            continue
        function, raw_type = match.groups()
        quant = int(raw_type)
        if function in SIGN_ROUTE:
            typed[f"{function}:{quant}"] += 1
        if quant not in MODEL_TYPES:
            continue
        route = SIGN_ROUTE.get(function)
        if route is None:
            unknown_typed[name] += 1
            continue
        routes[(route, MODEL_TYPES[quant])].update(rows=1, duration_ns=duration)
        shape = tuple(int(row[key]) for key in SHAPE_FIELDS)
        shapes[(route, MODEL_TYPES[quant], name, int(row["Kernel_Id"]), shape)].update(
            rows=1, duration_ns=duration
        )

    eligible = Counter()
    for (route, _), count in routes.items():
        if route.startswith(("MMVQ", "MMQ")):
            eligible.update(count)
    eligible = {"rows": eligible["rows"], "duration_ns": eligible["duration_ns"]}
    return {
        "observed_gpu_dispatch": dict(total),
        "all_typed_matmul_dispatch_counts": dict(sorted(typed.items())),
        "eligible_sign_decode": eligible,
        "other_or_unknown_iq23_symbol_dispatch_counts": dict(sorted(unknown_typed.items())),
        "by_type_route": [{"route": route, "type": typ, **stats}
                          for (route, typ), stats in sorted(routes.items())],
        "geometry": [{"route": route, "type": typ, "name": name, "kernel_id": kid,
                      **dict(zip(SHAPE_FIELDS, shape)), **stats}
                     for (route, typ, name, kid, shape), stats in sorted(shapes.items())],
        "request_wall_ns": request_wall_ns,
        "whole_eligible_kernel_sum_over_request_wall_percent":
            (round(100 * eligible["duration_ns"] / request_wall_ns, 6)
             if request_wall_ns else None),
    }


def exact_c22():
    maps = {}
    for mode in ("df2", "mtp"):
        base = P2 / mode
        run = data(base / "run.json")
        assert run["source_sha"] == C22 and run["source_tree"] == C22_TREE
        trace = base / f"{mode}_kernel_trace.csv"
        requests_file = base / "requests.json"
        requests = list(data(requests_file))
        selected = {req["id"]: [] for req in requests}
        full = []
        boundary_crossings = Counter()
        for row in raw_dispatches(trace):
            start, end, _ = row
            full.append(row)
            for req in requests:
                window = req["request"]
                if window["start_ns"] <= start and end <= window["end_ns"]:
                    selected[req["id"]].append(row)
                elif start < window["end_ns"] and end > window["start_ns"]:
                    boundary_crossings[req["id"]] += 1
        result = []
        for req in requests:
            identity = req["id"]
            residency = req["residency"]
            assert residency and all(w["hip_store_mapped"] and w["vram_b"] > 0 for w in residency)
            window = req["request"]
            wall = window["end_ns"] - window["start_ns"]
            payload = dispatch_stats(selected[identity], wall)
            assert payload["observed_gpu_dispatch"]["rows"] > 0
            assert not payload["other_or_unknown_iq23_symbol_dispatch_counts"]
            result.append({
                "id": identity, "request_body_sha256": window["body_sha256"],
                "timings": window["timings"], "crossing_rows_outside_strict_window": boundary_crossings[identity],
                "residency_samples": len(residency), **payload
            })
        argv = run["argv"]
        model_paths = [argv[argv.index(flag) + 1] for flag in ["-m", "-md"] if flag in argv]
        maps[mode] = {
            "trace": str(trace), "trace_sha256": sha(trace),
            "requests_file": str(requests_file), "requests_sha256": sha(requests_file),
            "run_file": str(base / "run.json"), "run_sha256": sha(base / "run.json"),
            "server_log_sha256": sha(base / "server.log"), "source": C22, "source_tree": C22_TREE,
            "model_sha256_as_recorded": {path: run["identity"][path] for path in model_paths},
            "windows": result, "whole_trace": dispatch_stats(full),
        }
    return maps


def fingerprint(rows):
    return hashlib.sha256("\n".join(x[2]["Kernel_Name"] for x in rows).encode()).hexdigest()


def historical_bolt():
    # Use the original accepted graph boundary and fingerprint. No time-gap
    # threshold is used to distinguish successive graphs.
    accepted = data(ROOT / "docs/reference/autokernel/nemo-gpu-prof-reseg-20261031/resegmentation.json")["passes"]["B"]
    trace = BOLT / "trace/prof_kernel_trace.csv"
    run_file = BOLT / "run.json"
    assert sha(trace) == accepted["source_csv_sha256"]
    assert sha(run_file) == accepted["source_run_sha256"]
    run = data(run_file)
    assert run["status"] == "complete" and run["teardown"]["verified_dead"]
    assert run["vram"]["nonzero_samples"] >= 5 and all(x["graphs"] == "ON" for x in run["proofs"])
    assert BOLT_SOURCE[:9] in run["bin_dir"]
    rows = sorted((row for row in raw_dispatches(trace)
                   if not row[2]["Kernel_Name"].startswith("__amd_rocclr")),
                  key=lambda row: (row[0], row[1], row[2]["Kernel_Name"]))
    gaps = [0]
    high_end = 0
    for i, (start, end, _) in enumerate(rows):
        if i and start - high_end > 2_000_000_000:
            gaps.append(i)
        high_end = max(high_end, end)
    assert len(gaps) == 2
    burst = rows[gaps[-1]:]
    assert len(burst) == accepted["source_burst_dispatches"]
    scans = [idx for idx, row in enumerate(burst) if "ssm_scan_f32_group" in row[2]["Kernel_Name"]]
    assert len(scans) == 3880
    starts = [scans[index * 40] - 8 for index in range(2, 97)]
    assert (len(starts), starts[0], starts[-1]) == (95, 4342, 177788)
    graphs = [burst[a:b] for a, b in zip(starts, starts[1:] + [len(burst)])]
    accepted_fingerprint = accepted["fingerprints_by_dispatch_count"]["1845"]
    inside = [(index, graph) for index, graph in enumerate(graphs)
              if len(graph) == 1845 and fingerprint(graph) == accepted_fingerprint]
    assert len(inside) == accepted["complete_steady_graphs"] == 94
    included = {index for index, _ in inside}
    graph_records = [
        {"index": index, "start_ns": graph[0][0], "end_ns": max(row[1] for row in graph),
         "gpu_busy_ns": sum(row[1] - row[0] for row in graph),
         "eligible": dispatch_stats(graph)["eligible_sign_decode"]}
        for index, graph in inside
    ]
    stats = dispatch_stats(row for _, graph in inside for row in graph)
    stats["frames"] = graph_records
    stats["mean_eligible_ms_per_steady_frame"] = round(stats["eligible_sign_decode"]["duration_ns"] / len(inside) / 1e6, 6)
    stats["eligible_fraction_of_summed_kernel_duration_percent"] = round(
        100 * stats["eligible_sign_decode"]["duration_ns"] / stats["observed_gpu_dispatch"]["duration_ns"], 6)
    return {
        "role": "historical alternate model, 2026-10-25, HIP graphs ON",
        "build_source": BOLT_SOURCE, "build_bin": run["bin_dir"],
        "model": run["argv"][run["argv"].index("-m") + 1],
        "trace": str(trace), "trace_sha256": sha(trace), "run_sha256": sha(run_file),
        "nonzero_owned_vram_samples": run["vram"]["nonzero_samples"],
        "request_mark": "M", "server_wall_ms_per_generated_token": accepted["server_wall_ms_per_generated_token"],
        "steady_frame_count": len(inside), "steady_graph_fingerprint": accepted_fingerprint,
        "excluded_before_steady_frame_dispatches": starts[0],
        "excluded_graphs": [
            {"index": i, "dispatches": len(graph), "fingerprint": fingerprint(graph)}
            for i, graph in enumerate(graphs) if i not in included
        ],
        "steady": stats,
        "whole_non_runtime_trace": dispatch_stats(rows),
        "other_historical_panel": {
            "status": "raw input unavailable at retained scratch path; cannot classify or time sign work",
            "source": str(LLM / "tmp/codex-ni-next-gpu-backlog-20261030/smoke-normal/native/trace/prof_kernel_trace.csv"),
            "sha256_from_documentation": "63fb84108d0701071aa83eb7c13999d571b9cc2aa2a46136f4286f4917cb2fe2",
            "accepted_bulk_matmul_attribution_is_not_type_specific": True,
        },
    }


def cpu_iq3_exposure():
    panels = {
        "C21 profiler q0q2 holdout": ("ak-c21-census-refresh-cpu-20261125-r5",
                                     ["q0q2-72t-plain-greedy-d32k-L1"]),
        "C21 profiler q0q2 served config": ("ak-q38fn-served-census-q0q2-cpu-20261125",
                                           ["q0q2-72t-mtp-greedy-d1k-L1", "q0q2-72t-mtp-greedy-d32k-L1"]),
        "2026-11-22 quarter": ("ak-q38fn-cpu-gap-census-20261122",
                              ["plain-greedy-d1k-L1", "plain-greedy-d32k-L1",
                               "mtp-greedy-d1k-L1", "mtp-greedy-d32k-L1"]),
    }
    result = []
    for role, (name, files) in panels.items():
        build = LLM / "tmp" / name / "out/BUILD.json"
        for stem in files:
            path = build.parent / "servers" / f"{stem}.prof.json"
            prof = data(path)
            exact = [x for x in prof["nodes"] if x.get("src0_type", "").upper() in MODEL_TYPES.values()]
            assert prof["schema"] == "ggml-cpu-prof/1" and len(exact) == 94
            assert all(x["op"] == "MUL_MAT_ID" and x["src0_type"] == "iq3_s" for x in exact)
            nodes = []
            for x in exact:
                nodes.append({k: x[k] for k in ("idx", "op", "name", "src0_type", "src0_ne", "dst_ne",
                                                "evals", "compute_us", "wall_us")})
            sum_node_wall = sum(Decimal(str(x["wall_us"])) for x in exact)
            result.append({
                "role": role, "profile": str(path), "profile_sha256": sha(path),
                "profile_build_source": data(build)["source_sha"], "build_manifest_sha256": sha(build),
                "profile_unit": prof["units"], "threads": prof["n_threads"],
                "graph_shapes_seen": prof["shapes"],
                "timing_scope": "Whole index-slot times normalized over every accumulated graph. "
                    "Node type and dimensions are from the first accumulated graph. "
                    "Prefill/decode and different graphs can share an index.",
                "graph_evals_accumulated": prof["graph_evals_accumulated"],
                "profiler_total_wall_us": prof["total_wall_us"], "distinct_iq3s_nodes": len(exact),
                "sum_of_profiled_node_eval_counts": sum(x["evals"] for x in exact),
                "sum_of_reported_node_wall_us": float(sum_node_wall),
                "sum_of_reported_node_compute_us": float(sum(Decimal(str(x["compute_us"])) for x in exact)),
                "observed_graph_node_shapes": [
                    {"src0_ne": list(src), "dst_ne": list(dst), "nodes": n}
                    for (src, dst), n in sorted(Counter(
                        (tuple(x["src0_ne"]), tuple(x["dst_ne"])) for x in exact).items())
                ],
                "nodes": nodes,
            })
    return result


if __name__ == "__main__":
    result = {
        "timing_scope": "GPU durations sum rocprof dispatch End-Start. CPU times are whole-node profiler values. Neither measures time spent in the sign helper alone.",
        "exact_c22_mi210": exact_c22(),
        "historical_bolt_mi210": historical_bolt(),
        "historical_q38fn_cpu": cpu_iq3_exposure(),
    }
    Path(sys.argv[1]).write_text(json.dumps(result, indent=2) + "\n")
