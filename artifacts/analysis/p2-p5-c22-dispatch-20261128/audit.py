#!/usr/bin/env python3
"""Reconstruct the C22 GDN and short-reduction dispatch audit from raw traces."""

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import re
import runpy
import struct
import subprocess
import sys

HERE = Path(__file__).resolve().parent
DEEP = HERE.parents[2] / "research/deep-dives"
LLM = Path("/mnt/raid0/llm")
OLD = LLM / "tmp/ak-27b-served-decode-profile-gpu-20261125"
V10 = LLM / "tmp/codex-mi210-matmul-census-20261127/out/native"
NATIVE = LLM / "tmp/codex-ni-ak-pm16-20261030/p2-p5-c22-dispatch-20261128/out/native"
BUILD_NAMES = {
    "trace-20261125": "gpu-20261125-13b59e593-q8wpip",
    "c22": "gpu-20261126-ce6fcbbde-c22-composite",
    "v10-control": "gpu-20260921-ffc1bac82",
}
GDN = re.compile(r"gated_delta_net_cuda|gdn_(?:fused_cuda|rows_cuda|ch_prep|ch_scan)", re.I)
SOFT = re.compile(r"soft_?max", re.I)
SUM = re.compile(r"reduce_rows_f32|sum_?rows", re.I)
FUSED = re.compile(r"topk_moe|moe_topk|topk_?soft_?max", re.I)
SOFT_STATIC = re.compile(r"soft_max_f32I(?:Lb[01]E)Li(\d+)E")
LLVM = Path("/opt/rocm/llvm/bin")
GROUP = "Group_Segment_Size"
PRIVATE = "Private_Segment_Size"
THRESHOLD = 0.0074


def sha(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def data(path):
    return json.loads(path.read_text())


def command(*args):
    return subprocess.check_output(args, text=True)


def kind(name):
    low = name.lower()
    if GDN.search(name):
        return "GDN"
    if FUSED.search(name):
        return "FUSED_MOE"
    if SOFT.search(name) and "back" not in low:
        return "SOFT_MAX"
    if SUM.search(name) and not re.search(r"reduce_rows_f32I(?:Lb1E)|reduce_rows_f32<true", name):
        return "SUM_ROWS"
    return None


def retained(source, arm):
    sys.path.insert(0, str(source))
    job = runpy.run_path(str(source / "job.py"))
    sys.path.remove(str(source))
    base = source / "out/prof" / ("t-" + arm.lower())
    trace, = base.glob("*kernel_trace.csv")
    rows = job["read_trace"](str(base))
    segs = job["segments"](rows, int(job["SEG_IDLE_S"] * 1e9))[-2:]
    rows_saved = [json.loads(x) for x in (source / "out/results.jsonl").read_text().splitlines()]
    result, = [row for row in rows_saved if row.get("arm") == arm and row.get("kind") == "traced"]
    assert result["residency_ok"] and not result["exit_left_pids"]
    fw = [job["forwards"](seg) for seg in segs]
    max_q = max(f["nq8"] for fs in fw for f in fs)
    cases = []
    for i, (forwards, req) in enumerate(zip(fw, result["req"], strict=True)):
        pre_end = max(f["e"] for f in forwards
                      if f["nq8"] >= max_q / 2 and f["n"] and f["n"] > 16)
        selected = 0
        entries = {}
        for fwd in forwards:
            if fwd["s"] < pre_end:
                phase = "prefill"
            elif fwd["nq8"] >= max_q / 2 and fwd["n"]:
                phase = f"target_verify_width_{fwd['n']}"
                selected += 1
            else:
                phase = "drafter_or_other_decode"
            for tick in fwd["d"]:
                entries[(tick[0], tick[1], tick[2], tick[3])] = phase
        cases.append({
            "id": f"retained_{arm}_{i}", "build": "trace-20261125", "trace": trace,
            "role": ["discovery", "holdout"][i] if arm == "OFF" else "same-prompt-sensitivity",
            "timings": req, "witness": {"in_window_residency_ok": result["residency_ok"],
                                       "vram_b": result["vram_b"], "exit_left_pids": result["exit_left_pids"]},
            "trace_role": entries, "target_verify_forwards": selected,
            "start_ns": min(x[0] for x in segs[i]), "end_ns": max(x[1] for x in segs[i]),
        })
    assert sum(x["target_verify_forwards"] for x in cases) == result["analysis"]["verify_steps_traced"]
    return cases


def native(actual):
    root = actual.parent
    census = data(root / "RESULT.json")
    assert census["verdict"] == "CENSUS_CAPTURED"
    cases = []
    groups = {row["mode"]: row for row in census["captures"]}
    for mode in ("df2", "mtp"):
        base = actual / mode
        trace = base / (mode + "_kernel_trace.csv")
        assert sha(trace) == groups[mode]["trace_sha256"]
        args = base / "op-args.jsonl"
        assert sha(args) == groups[mode]["args_sha256"]
        raw_args = [json.loads(line) for line in args.read_text().splitlines()]
        run = data(base / "run.json")
        cleanup = data(base / "cleanup.json")
        assert not cleanup["leftover_processes"] and cleanup["pid"] not in cleanup["kfd_after"]
        for row in data(base / "requests.json"):
            req = row["request"]
            for witness in row["residency"]:

                assert witness["hip_store_mapped"] and witness["shim_mapped"] and witness["vram_b"] > 0
                for mask in witness["task_cpus_allowed_lists"].values():
                    assert all(184 <= int(cpu) <= 191 for cpu in re.split(r"[,-]", mask))
                assert witness["kfd_pids"] == [cleanup["pid"]]
            assert row["residency"]
            in_window = [x for x in raw_args if req["start_ns"] <= x["at_ns"] <= req["end_ns"]]
            cases.append({
                "id": row["id"], "build": "c22", "trace": trace,
                "timings": req["timings"], "body_sha256": req["body_sha256"],
                "native_run_sha256": sha(base / "run.json"),
                "native_request_sha256": sha(base / "requests.json"),
                "native_args_sha256": sha(args),
                "shim_sha256": run["shim_sha256"],
                "witness": {"pid": cleanup["pid"], "in_window_samples": len(row["residency"]),
                            "vram_b": min(x["vram_b"] for x in row["residency"]),
                            "kfd_after": cleanup["kfd_after"],
                            "all_server_threads_inside_grant": True},
                "start_ns": req["start_ns"], "end_ns": req["end_ns"],
                "args": in_window,
                "process_args": raw_args,
            })
    return cases


def optional_v10():
    if not (V10 / "requests.json").exists():
        return []
    return [
        {"id": "v10_" + panel["panel"] + "_" + str(i), "build": "v10-control",
         "role": "historical-shadow-context", "trace": V10 / "a3b-v10_kernel_trace.csv",
         "start_ns": req["start_ns"], "end_ns": req["end_ns"], "timings": req["timings"]}
        for panel in data(V10 / "requests.json") for i, req in enumerate(panel["requests"])
    ]


def pinned_inputs():
    result = {}
    for name, dirname in BUILD_NAMES.items():
        store = LLM / "kernels/builds" / dirname
        lib = (store / "bin/libggml-hip.so").resolve()
        manifest = store / "SHA256SUMS"
        expected = {line.split()[1].removeprefix("./"): line.split()[0]
                    for line in manifest.read_text().splitlines()}
        digest = sha(lib)
        assert expected[str(lib.relative_to(store))] == digest, lib
        identity = store / "BUILD-IDENTITY.json"
        if identity.exists():
            ident = data(identity)
        else:
            assert name == "v10-control"
            identity = V10 / "run.json"
            assert data(identity)["identity"][str(lib)] == digest, identity
            ident = {"source_sha": "ffc1bac82eeca6f9099e1ccd9ba49703c460a115"}
        result[name] = {
            "source_sha": ident["source_sha"], "source_tree": ident.get("source_tree"),
            "store": str(store), "lib": str(lib), "lib_sha256": digest,
            "manifest_sha256": sha(manifest), "identity_sha256": sha(identity),
        }
    return result


def pack_args(rows):
    counts = Counter(json.dumps({k: v for k, v in row.items() if k != "at_ns"}, sort_keys=True) for row in rows)
    return [{**json.loads(key), "host_entries": n} for key, n in sorted(counts.items())]


def sig_matches(entry, blocks, block, lds, op, name):
    src = entry["src"][0]
    ne = src["ne"]
    if op == "SUM_ROWS":
        return blocks == (ne[1] * ne[2] * ne[3], 1, 1)
    if blocks != tuple(ne[1:4]):
        return False
    if name.startswith("_Z") and ("ELi0ELi0E" in name or "<true, 0, 0" in name):
        width = 32
        dynamic = 4 * (width + ((ne[0] + width - 1) // width) * width)
        if lds > 4 * width and lds != dynamic:
            return False
    return True


def width_info(case, row, op, geometry):
    if op not in ("SOFT_MAX", "SUM_ROWS"):
        return None, [], ""
    name = row["Kernel_Name"]
    if op == "SOFT_MAX":
        match = SOFT_STATIC.search(name)
        if match and int(match[1]) > 0:
            width = int(match[1])
            return width, [], "compile-time exact source width"
        if "parallelize_cols" in name or "soft_max_f32ILb0ELi0ELi0E" in name:
            return None, [], "large/shared-limit branch excludes <=8 by C22 entry predicate"
        if geometry["block"][0] > 32:
            return None, [], "gfx90a block-size lower bound >8"
    elif geometry["block"][0] == 128:
        return None, [], "SUM_ROWS smaller block is selected below 1024 columns"
    matching = [
        ent for ent in case.get("process_args", [])
        if ent["op"] == op and sig_matches(ent, geometry["workgroups"], geometry["block"], geometry["lds"], op, name)
    ]
    widths = sorted({x["src"][0]["ne"][0] for x in matching})
    if not widths:
        return None, [], "unresolved dynamic ncols"
    if len(widths) == 1:
        return widths[0], widths, "unique host operand fingerprint matching launch geometry"
    if all(w > 8 for w in widths):
        return None, widths, "all matching host operand widths exceed cutoff"
    if all(w <= 8 for w in widths):
        return None, widths, "all matching host operand widths within cutoff"
    return None, widths, "ambiguous host operand fingerprint"


def census(cases):
    by_trace = defaultdict(list)
    for case in cases:
        case["bins"] = {}
        case["sum_rows_timeline"] = []
        case["total_rows"] = 0
        by_trace[case["trace"]].append(case)
    for trace, panels in by_trace.items():
        trace_sha = sha(trace)
        with trace.open(newline="") as source:
            for row in csv.DictReader(source):
                begin, end = int(row["Start_Timestamp"]), int(row["End_Timestamp"])
                assert end >= begin
                name = row["Kernel_Name"]
                op = kind(name)
                for panel in panels:
                    if begin < panel["start_ns"] or end > panel["end_ns"]:
                        continue
                    panel["total_rows"] += 1
                    if not op:
                        continue
                    grid = tuple(int(row["Grid_Size_" + axis]) for axis in "XYZ")
                    block = tuple(int(row["Workgroup_Size_" + axis]) for axis in "XYZ")
                    assert all(g > 0 and b > 0 for g, b in zip(grid, block))
                    groups = tuple((g + b - 1) // b for g, b in zip(grid, block))
                    geometry = {"grid": grid, "block": block, "workgroups": groups, "lds": int(row[GROUP]),
                                "private": int(row[PRIVATE])}
                    phase = panel.get("trace_role", {}).get((begin, end, row["Queue_Id"], name), "full_request")
                    width, candidates, basis = width_info(panel, row, op, geometry)
                    short = None
                    if width is not None:
                        short = width <= 8
                    elif "excludes" in basis or "lower bound >8" in basis or "below 1024" in basis or "exceed cutoff" in basis:
                        short = False
                    elif "within cutoff" in basis:
                        short = True
                    key = (op, name, row["Kernel_Id"], row["Queue_Id"], phase, grid, block, groups,
                           geometry["lds"], geometry["private"], width, tuple(candidates), basis, short)
                    entry = panel["bins"].setdefault(key, [0, 0, []])
                    entry[0] += 1
                    entry[1] += end - begin
                    entry[2].append(int(row["Correlation_Id"]))
                    if op == "SUM_ROWS":
                        panel["sum_rows_timeline"].append((begin, end - begin, groups[0], row["Correlation_Id"]))
        for panel in panels:
            panel["trace_sha256"] = trace_sha
            assert panel["total_rows"], panel["id"]
    fields = ["op", "trace_symbol", "kernel_id", "queue", "phase", "grid", "block", "workgroups",
              "lds_bytes", "private_bytes", "ncols", "matching_ncols", "ncols_basis", "short_ncols"]
    for panel in cases:
        panel["bins"] = [{**dict(zip(fields, key, strict=True)),
                          "dispatches": entry[0], "duration_ns": entry[1], "correlation_ids": entry[2]}
                         for key, entry in sorted(panel["bins"].items(), key=lambda kv: repr(kv[0]))]
        assert all(x["duration_ns"] >= 0 for x in panel["bins"])
    return cases


def f32(x):
    return struct.unpack("<f", struct.pack("<f", x))[0]


def dot_order_witness():
    values = [0.0] * 128
    values[0], values[1], values[64] = 16777216.0, 1.0, -16777216.0

    def reduce(lanes, row_indices):
        local = []
        for lane in range(lanes):
            total = 0.0
            for i in row_indices(lane):
                total = f32(total + values[i])
            local.append(total)
        offset = lanes // 2
        while offset:
            local = [f32(v + local[i ^ offset]) for i, v in enumerate(local)]
            offset //= 2
        return local[0]

    old = reduce(64, lambda lane: (lane, lane + 64))
    quad = reduce(16, lambda lane: (4 * lane + chunk * 64 + e for chunk in (0, 1) for e in range(4)))
    assert (old, quad) == (1.0, 0.0)
    return {"nonzero_dot_terms": {"0": values[0], "1": values[1], "64": values[64]},
            "old_stripe_wave64": old, "new_grouped_quad_wave16": quad,
            "same_order_if_qk_loaded_as_scalars_on_quad_mapping": False}


def mtp_decode_sum_bound(panel):
    log_path = panel["trace"].with_name("server.log")
    pure_prompt = [int(m) for m in re.findall(r"decode_rows = 0 \(slots 0\), prompt = (\d+)", log_path.read_text())]
    bulk = panel["timings"]["prompt_n"] - 4
    assert any(pure_prompt[i:i+2] == [bulk, 4] for i in range(len(pure_prompt) - 1))
    timeline = sorted(panel["sum_rows_timeline"])
    assert [rc[2] for rc in timeline[:82]] == [bulk] * 41 + [4] * 41
    assert len(timeline) - 82 == panel["timings"]["draft_rounds"] * 41
    assert all(group in (2, 3) for _, _, group, _ in timeline[82:])
    decode_ns = sum(x[1] for x in timeline[82:])
    decode_api_ns = panel["timings"]["predicted_ms"] * 1e6
    return {
        "method": "server logs plus first 41 bulk and next 41 four-row prompt dispatches",
        "server_log_sha256": sha(log_path),
        "excluded_prefill_ns": sum(x[1] for x in timeline[:82]),
        "exact_decode_sum_rows_ns": decode_ns,
        "exact_decode_dispatches": len(timeline) - 82,
        "decode_api_ns": decode_api_ns,
        "decode_elimination_upper_share": decode_ns / decode_api_ns,
        "fraction_of_target_time_needed_for_reference_threshold": THRESHOLD * decode_api_ns / decode_ns,
        "calibration_scope": "0.74% is 27B DF2 r3 A/A reference, not A3B measurement noise",
    }


def public_case(panel, wanted):
    info = {k: v for k, v in panel.items()
            if k not in ("args", "process_args", "trace_role", "bins", "sum_rows_timeline")}
    info["trace"] = str(info["trace"])
    info["matched_device_bins"] = [x for x in panel["bins"] if x["op"] in wanted]
    if "SUM_ROWS" in wanted and panel["build"] == "c22" and panel["id"].startswith("mtp-"):
        info["decode_sum_rows_bound"] = mtp_decode_sum_bound(panel)
    info["host_args_in_window"] = pack_args([
        row for row in panel.get("args", [])
        if row["op"] in wanted or (row["op"] == "GATED_DELTA_NET" and "GDN" in wanted)
    ])
    if panel["build"] == "c22" and "GDN" in wanted:
        assert info["host_args_in_window"], panel["id"]
    info["candidate_bound_by_op"] = {}
    for op in wanted:
        rows = [row for row in info["matched_device_bins"] if row["op"] == op]
        if op == "GDN":
            categories = {
                "fused": [x for x in rows if "gdn_fused_cuda" in x["trace_symbol"]],
                "rows": [x for x in rows if "gdn_rows_cuda" in x["trace_symbol"]],
                "recurrent": [x for x in rows if "gated_delta_net_cuda" in x["trace_symbol"]],
                "chunked": [x for x in rows if "gdn_ch_" in x["trace_symbol"]],
            }
            assert sum(len(x) for x in categories.values()) == len(rows)
            t = info["timings"]
            full_ns = (t.get("prompt_ms", 0) + t.get("predicted_ms", 0)) * 1e6
            fused_ns = sum(x["duration_ns"] for x in categories["fused"])
            info["candidate_bound_by_op"][op] = {
                k: {"dispatches": sum(x["dispatches"] for x in v), "duration_ns": sum(x["duration_ns"] for x in v)}
                for k, v in categories.items()
            }
            info["candidate_bound_by_op"][op]["fused_full_request_upper_share"] = fused_ns / full_ns if full_ns else None
            info["candidate_bound_by_op"][op]["literal_pr_eligible_dispatches"] = 0 if info["build"] == "c22" else None
            continue
        if op == "FUSED_MOE":
            info["candidate_bound_by_op"][op] = {
                "total_dispatches": sum(x["dispatches"] for x in rows),
                "total_ns": sum(x["duration_ns"] for x in rows),
                "scope": "fused selection excluded from standalone short-row treatment",
            }
            continue
        groups = {k: [x for x in rows if x["short_ncols"] is bound]
                  for k, bound in (("short", True), ("excluded", False), ("unknown", None))}
        t = info["timings"]
        full_ns = (t.get("prompt_ms", 0) + t.get("predicted_ms", 0)) * 1e6
        time_ns = lambda groups: sum(x["duration_ns"] for x in groups)
        hits = lambda groups: sum(x["dispatches"] for x in groups)
        eligible_upper = time_ns(groups["short"] + groups["unknown"])
        info["candidate_bound_by_op"][op] = {
            "total_dispatches": hits(rows), "total_ns": time_ns(rows),
            **{k + "_dispatches": hits(v) for k, v in groups.items()},
            **{k + "_ns": time_ns(v) for k, v in groups.items()},
            "possible_short_full_request_share": eligible_upper / full_ns if full_ns and op != "GDN" else None,
        }
    return info


def dump(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")

def cojoin(cases, builds, scratch):
    base = scratch / "isa"
    base.mkdir(exist_ok=True)
    helper = runpy.run_path(str(DEEP / "fattn-private-segment-20261127/audit.py"))
    names = {x["trace_symbol"].removesuffix(".kd") for c in cases
             for x in c["bins"] if x["op"] in ("GDN", "SOFT_MAX", "SUM_ROWS") and x["trace_symbol"].startswith("_Z")}
    entries = defaultdict(dict)
    for build, meta in builds.items():
        library = Path(meta["lib"])
        matches = set(names)
        if build == "c22":
            for keep in (0, 1):
                matches.add(f"_Z20gated_delta_net_cudaILi128ELb0ELb{keep}EfLb0EEvPKfS1_S1_S1_S1_PKT2_PS2_S5_"
                            "llllllllllll15HIP_vector_typeIjLj3EES7_fliPKi12gdn_rep_args")
        if build == "v10-control":
            matches &= {x["trace_symbol"].removesuffix(".kd") for c in cases if c["build"] == build for x in c["bins"]}
        for off, raw in helper["hip_objects"](library, library.read_bytes()):
            found = {n for n in matches if n.encode() in raw}
            if not found:
                continue
            obj_sha = hashlib.sha256(raw).hexdigest()
            coch = base / (obj_sha + ".hsaco")
            if not coch.exists():
                coch.write_bytes(raw)
            note = command(LLVM / "llvm-readelf", "-n", coch)
            assert "amdgcn-amd-amdhsa--gfx90a" in note
            for part in re.split(r"(?m)^  - ", note)[1:]:
                all_fields = dict(re.findall(r"(?m)^    \.([a-z0-9_]+):[ \t]+(\S+)", part))
                name = all_fields.get("name")
                if name not in found:
                    continue
                listing = command(LLVM / "llvm-objdump", "-d", f"--disassemble-symbols={name}", coch)
                assert f"<{name}>:" in listing and re.search(r"^\s+s_endpgm\b", listing, re.M), name
                insn = helper["isa_instructions"](listing, name)
                op_counts = Counter(i.split()[0] for i in insn)
                asm = base / (hashlib.sha256((obj_sha + name).encode()).hexdigest() + ".txt")
                asm.write_text(listing)
                record = {
                    "host_fatbin_offset": off, "code_object_sha256": obj_sha, "code_object_bytes": len(raw),
                    "gfx90a_metadata": {k: int(v) if v.isdigit() else v for k, v in all_fields.items()},
                    "instruction_count": len(insn),
                    "load_store_op_counts": {op: count for op, count in sorted(op_counts.items())
                                             if "load" in op or "read_b" in op or "store" in op or "write_b" in op},
                    "instruction_text_sha256": hashlib.sha256("\n".join(insn).encode()).hexdigest(),
                    "isa_path": str(asm),
                }
                entries[build].setdefault(name, []).append(record)
    for case in cases:
        for dispatch in case["bins"]:
            sym = dispatch["trace_symbol"].removesuffix(".kd")
            if dispatch["op"] not in ("GDN", "SOFT_MAX", "SUM_ROWS"):
                continue
            objs = entries[case["build"]].get(sym, [])
            matches = [
                entry for entry in objs
                if entry["gfx90a_metadata"]["private_segment_fixed_size"] == dispatch["private_bytes"]
                and entry["gfx90a_metadata"]["group_segment_fixed_size"] <= dispatch["lds_bytes"]
            ]
            dispatch["code_object_matches"] = [x["code_object_sha256"] for x in matches]
    return dict(entries)


def source_blobs(builds):
    repo = LLM / "llama.cpp-experimental"
    paths = ["ggml/src/ggml-cuda/" + filename
             for filename in ("gated_delta_net.cu", "softmax.cu", "sumrows.cu", "reduce_rows.cuh", "common.cuh",
                              "ggml-cuda.cu", "topk-moe.cu", "topk-moe-asm-gfx90a.cu", "gated_delta_net.cuh")]
    paths.extend(("src/llama-graph.cpp", "src/models/delta-net-base.cpp", "src/models/qwen35moe.cpp"))
    refs = [builds[x]["source_sha"] for x in ("trace-20261125", "c22")]
    refs.append("b1e1864cb6e9f8a012b0be422e6c72ab477ded62")
    return {ref: command("git", "-C", repo, "ls-tree", ref, "--", *paths).splitlines() for ref in refs}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--native", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--scratch", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(exist_ok=True)
    cases = retained(OLD, "OFF") + retained(OLD, "ON") + optional_v10()
    if args.native:
        cases.extend(native(args.native))
    builds = pinned_inputs()
    census(cases)
    objects = cojoin(cases, builds, args.scratch)
    exact_cases = [c for c in cases if c["build"] == "c22"]
    if exact_cases:
        for case in exact_cases:
            assert all(len(row["code_object_matches"]) == 1 for row in case["bins"]
                       if row["op"] in ("GDN", "SOFT_MAX", "SUM_ROWS")), case["id"]
            assert not any("gated_delta_net_cuda" in row["trace_symbol"] for row in case["bins"]), case["id"]
            assert not any(row["op"] in ("SOFT_MAX", "SUM_ROWS") and row["short_ncols"] is None
                           for row in case["bins"]), case["id"]
    provenance = {
        "builds": builds, "source_blobs": source_blobs(builds),
        "retained_original": {str(path): sha(path) for path in
                              (OLD / "job.py", OLD / "out/results.jsonl", OLD / "out/RESULT.json",
                               OLD / "out/logs/t-off-server.log", OLD / "out/logs/t-on-server.log")},
        "build_scope": "only ce6fcbbde exact windows count as direct C22 evidence",
        "native_result_sha256": sha(args.native.parent / "RESULT.json") if args.native else None,
    }
    for file, ops in (
        ("GDN-VEC4-ROUTE-AUDIT.json", ["GDN"]),
        ("SHORT-REDUCE-DISPATCH.json", ["SOFT_MAX", "SUM_ROWS", "FUSED_MOE"]),
    ):
        evidence = [public_case(case, ops) for case in cases]
        reductions = "SOFT_MAX" in ops
        all_objects = {
            build: {symbol: meta for symbol, meta in entries.items()
                    if kind(symbol) in ops}
            for build, entries in objects.items()
        }
        extra = {} if reductions else {"float32_order_witness": dot_order_witness()}
        dump(args.output / file, {**provenance, "cases": evidence, "device_objects": all_objects,
                                  **extra, "materiality_diagnostic": THRESHOLD})
    for case in cases:
        print(case["id"], case["total_rows"], {
            op: (sum(x["dispatches"] for x in case["bins"] if x["op"] == op),
                 sum(x["duration_ns"] for x in case["bins"] if x["op"] == op))
            for op in ("GDN", "SOFT_MAX", "SUM_ROWS", "FUSED_MOE")
        })


if __name__ == "__main__":
    main()
