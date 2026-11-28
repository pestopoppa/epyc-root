#!/usr/bin/env python3
"""Bind the independently generated reports and verify the finite screen contract."""
import gzip
import hashlib
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
LLAMA = Path("/mnt/raid0/llm/llama.cpp-experimental")
C22 = "b1e1864cb6e9f8a012b0be422e6c72ab477ded62"
STORE = "ce6fcbbde1ee58f165283fbfe74910f47bb2efba"
UPSTREAM = "a3d75cb79f56a4325be4758cfc179031a6c164b6"
C22_FILES = (
    "ggml/src/ggml-common.h", "ggml/src/ggml-cuda/vendors/hip.h",
    "ggml/src/ggml-cuda/vecdotq.cuh", "ggml/src/ggml-cuda/mmq-load-tiles.cuh",
    "ggml/src/ggml-cuda/mmvq.cu", "ggml/src/ggml-cuda/mmq.cuh",
    "ggml/include/ggml.h", "ggml/src/ggml-cpu/iqk/iqk_gemm_iquants.cpp",
)
UPSTREAM_FILES = {
    "ggml/src/ggml-cuda/vendors/hip.h": "a003255d789f6b68fd9971c750ecfe19bf7a074b3f519176e8b4c6b68e18bc4a",
    "ggml/src/ggml-cuda/vecdotq.cuh": "44aefc3b15e3b3457ecc231df1a35b38beff9857d35d95c647de03328c495143",
    "ggml/src/ggml-cuda/mmq-load-tiles.cuh": "4a480b0082cd296dbdbc129c709d7140d0337fb11a03c5f0e33374b077a7f254",
}
TYPES = ("IQ2_XXS", "IQ2_XS", "IQ2_S", "IQ3_XXS", "IQ3_S")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def git(*args):
    return subprocess.check_output(["git", "-C", str(LLAMA), *args])


def pin_sources(scratch):
    head_tree = git("rev-parse", f"{C22}^{{tree}}").decode().strip()
    store_tree = git("rev-parse", f"{STORE}^{{tree}}").decode().strip()
    assert head_tree == store_tree == "260f90a4b83e1d113761b2302caeec32fb501333"
    stock_sources = {}
    for path in C22_FILES:
        value = git("show", f"{C22}:{path}")
        local_path = scratch / ("c22-" + Path(path).name)
        if local_path.is_file():
            assert value == local_path.read_bytes()
        stock_sources[path] = {
            "git_blob": git("rev-parse", f"{C22}:{path}").decode().strip(),
            "sha256": sha(value),
        }
    for path, expected in UPSTREAM_FILES.items():
        raw = scratch / ("upstream-" + Path(path).name)
        assert sha(raw.read_bytes()) == expected
    return {
        "c22": {"champion_commit": C22, "store_commit": STORE, "git_tree": head_tree,
                "sources": stock_sources},
        "upstream": {"pr": "https://github.com/ggml-org/llama.cpp/pull/33207",
                     "commit": UPSTREAM, "source_sha256": UPSTREAM_FILES},
    }


def table_digests(scratch):
    source = (scratch / "c22-ggml-common.h").read_text()
    names = ["ksigns_iq2xs", *(name.lower().replace("_", "") + "_grid" for name in TYPES)]
    results = {}
    for name in names:
        match = re.search(
            r"GGML_TABLE_BEGIN\(uint(\d+)_t, " + name + r", (\d+)\)(.*?)GGML_TABLE_END\(\)",
            source, re.S,
        )
        width, count, data = match.groups()
        values = [int(value, 0) for value in re.findall(r"\b(?:0x[a-fA-F0-9]+|\d+)\b", data)]
        assert len(values) == int(count)
        raw = b"".join(value.to_bytes(int(width) // 8, "little") for value in values)
        results[name] = {"elements": int(count), "element_bits": int(width),
                         "packed_little_endian_sha256": sha(raw)}
    return results


def parse_oracle(scratch):
    file = scratch / "arith.tsv"
    types = {}
    affinity = []
    excluded = Counter()
    mismatches = []
    witnesses = {}
    exclusions = []
    for line in file.read_text().splitlines():
        kind, *values = line.split("\t")
        if kind == "table":
            name, *numbers = values
            fields = ("codes_per_grid", "canonical_sign_encodings", "caller_uint8_values",
                      "canonical_sign_grid_pair_vectors", "caller_sign_grid_pair_vectors",
                      "minimum_codebook_byte", "maximum_codebook_byte",
                      "zero_codebook_lanes", "minus_128_codebook_lanes")
            types[name] = dict(zip(fields, map(int, numbers), strict=True))
        elif kind == "affinity":
            affinity.extend(map(int, values))
        elif kind == "parity":
            parity, parity_mismatches = map(int, values)
        elif kind == "stress":
            stress, = map(int, values)
        elif kind == "mismatch_count":
            mismatch_count, = map(int, values)
        elif kind in ("mismatch", "parity_mismatch"):
            mismatches.append(values)
        elif kind == "excluded":
            byte, lane, fill, sign, word, stock, candidate, oracle = values
            assert stock == oracle
            label = "zero" if byte == "0" else "minus_128"
            excluded[label + "_cases"] += 1
            mismatch = stock != candidate
            excluded[label + "_mismatches"] += mismatch
            row = {
                "input_byte": int(byte), "lane": int(lane), "fill_bitmap": int(fill),
                "sign_nibble": int(sign), "input_word": word, "c22": stock, "swar": candidate,
                "oracle": oracle,
            }
            exclusions.append(row)
            if mismatch and label not in witnesses:
                witnesses[label] = row
        else:
            raise ValueError(f"unknown oracle row {kind}")

    assert tuple(types) == TYPES
    assert all(v["zero_codebook_lanes"] == v["minus_128_codebook_lanes"] == 0 for v in types.values())
    canonical = sum(t["canonical_sign_grid_pair_vectors"] for t in types.values())
    caller = sum(t["caller_sign_grid_pair_vectors"] for t in types.values())
    assert (canonical, caller, parity, stress) == (75_857_920, 84_279_296, 256, 1_548_384)
    assert mismatch_count == parity_mismatches == len(mismatches) == 0
    assert (scratch / "arith-ubsan.tsv").read_bytes() == file.read_bytes()
    assert excluded == {
        "zero_cases": 512, "zero_mismatches": 192,
        "minus_128_cases": 512, "minus_128_mismatches": 256,
    }
    return {
        "test": "compiled pinned helpers compared against a separate scalar signed-lane oracle on CPU",
        "observed_affinity": affinity, "nice": 19,
        "c22_codebooks_and_parity_table": table_digests(scratch),
        "per_type": types, "canonical_sign_grid_pair_vectors": canonical,
        "caller_sign_grid_pair_vectors": caller,
        "caller_input_overlap_vectors_beyond_canonical": caller - canonical,
        "two_word_assertions": 2 * caller,
        "independent_adjacent_positive_byte_stress_cases": stress,
        "parity_unpack_all_uint8_cases": parity, "parity_mismatches": parity_mismatches,
        "in_domain_mismatches": mismatches,
        "exclusions": {
            "negative_controls": dict(excluded), "example_counterexamples": witnesses,
            "IQ1_S_and_IQ1_M": "Different IQ1 grid/delta arithmetic.",
            "IQ4_NL_and_IQ4_XS": "Signed 16-entry weight codebook with no IQ2/IQ3 sign stream.",
            "other_formats": "No selected sign helper call site.",
        },
        "oracle_raw_sha256": sha(file.read_bytes()),
        "ubsan_replay_matches_output_bytes": True,
        "oracle_binary_sha256_at_collection": sha((scratch / "sign-oracle").read_bytes()),
        "raw_excluded_cases": exclusions,
    }


def validate_trace_join(traces, generations):
    exact = traces["exact_c22_mi210"]
    windows = [x for run in exact.values() for x in run["windows"]]
    assert len(windows) == 5 and sum(x["observed_gpu_dispatch"]["rows"] for x in windows) == 225_778
    assert all(x["eligible_sign_decode"] == {"rows": 0, "duration_ns": 0} for x in windows)
    assert not any(x["other_or_unknown_iq23_symbol_dispatch_counts"] for x in windows)
    match = re.compile(r"ffn_moe_(gate|up)-(\d+)")
    stored = generations["models"]["Q38FN CPU target"]["iq2_iq3_tensors"]
    expected = {x["name"]: tuple(x["shape"]) for x in stored}
    assert len(expected) == 94
    for profile in traces["historical_q38fn_cpu"]:
        resolved = {}
        for node in profile["nodes"]:
            kind, layer = match.fullmatch(node["name"]).groups()
            resolved[f"blk.{layer}.ffn_{kind}_exps.weight"] = tuple(node["src0_ne"])
        assert expected == resolved

    bolt = traces["historical_bolt_mi210"]
    assert bolt["steady_frame_count"] == 94
    assert bolt["steady"]["eligible_sign_decode"] == {"rows": 15040, "duration_ns": 664877327}
    assert not bolt["steady"]["other_or_unknown_iq23_symbol_dispatch_counts"]
    assert {(x["route"], x["type"]) for x in bolt["steady"]["geometry"]} == {("MMVQ", "IQ2_XXS")}


def pin_payloads(scratch, destination):
    paths = ["arith.tsv", "trace-census.json", "tensor-directory.tsv", "tensor-inventory.json",
             "isa-census.json", "sign-probe.s"]
    result = {}
    for name in paths:
        value = (scratch / name).read_bytes()
        compressed = gzip.compress(value, mtime=0)
        output = destination / f"{name}.gz"
        output.write_bytes(compressed)
        assert gzip.decompress(output.read_bytes()) == value
        result[name] = {"artifact": output.name, "raw_sha256": sha(value),
                        "compressed_sha256": sha(compressed), "raw_bytes": len(value)}
    return result


def mini_trace(traces):
    exact = {
        name: {
            **{k: v for k, v in group.items() if k not in ("windows", "whole_trace")},
            "whole_trace": {
                k: group["whole_trace"][k]
                for k in ("observed_gpu_dispatch", "eligible_sign_decode", "other_or_unknown_iq23_symbol_dispatch_counts")
            },
            "windows": [
                {k: v for k, v in row.items() if k not in ("all_typed_matmul_dispatch_counts", "geometry")}
                for row in group["windows"]
            ],
        }
        for name, group in traces["exact_c22_mi210"].items()
    }
    bolt = traces["historical_bolt_mi210"]
    return {
        "exact_c22_mi210": exact,
        "historical_bolt_mi210": {
            **{k: v for k, v in bolt.items() if k not in ("steady", "whole_non_runtime_trace")},
            "steady": {k: v for k, v in bolt["steady"].items()
                       if k not in ("frames", "all_typed_matmul_dispatch_counts")},
            "whole_non_runtime_trace": {k: v for k, v in bolt["whole_non_runtime_trace"].items()
                                       if k not in ("geometry", "all_typed_matmul_dispatch_counts")},
        },
        "historical_q38fn_cpu": [
            {k: v for k, v in profile.items() if k != "nodes"}
            for profile in traces["historical_q38fn_cpu"]
        ],
    }


def main(scratch, destination):
    traces = json.loads((scratch / "trace-census.json").read_text())
    inventory = json.loads((scratch / "tensor-inventory.json").read_text())
    validate_trace_join(traces, inventory)
    arithmetic = parse_oracle(scratch)
    del arithmetic["raw_excluded_cases"]  # All individual cases are in the digested TSV.
    isa = json.loads((scratch / "isa-census.json").read_text())
    joins = isa["historical_bolt_symbols"]["symbol_joins"]
    assert len(joins) == 10 and all(item["joins_found"] == 1 for item in joins)
    result = {
        "schema": "epyc.iq23-swar-coverage.v1", "task": "IQ23-SWAR-COVERAGE", "date": "2026-11-28",
        "status": "PROPOSED", "disposition": "ARITHMETIC_PASS_NO_SERVING_PORT_NOMINATION",
        "applies_to": "Sign application to positive standard IQ2/IQ3 grid bytes on audited C22 HIP MMVQ and MMQ paths.",
        "source_pins": pin_sources(scratch),
        "proof": arithmetic,
        "route_scope": {
            "mmvq": "C22 mmvq.cu:432-455,1215,1677 resolves typed vecdotq functions.",
            "mmq": "C22 mmq.cuh:574-598,732-756 selects typed tile loaders in mmq-load-tiles.cuh:1022-1352.",
            "parity": "IQ2_XXS, IQ2_XS, IQ3_XXS already use popcount and byte broadcast in C22 vecdotq.cuh:97-103.",
            "explicit_signs": "IQ2_S and IQ3_S carry eight independent sign bits.",
            "outside_scope": "Stream-K fixup reduces partials. CPU and non-IQ2/IQ3 GPU paths are outside this helper.",
            "q38fn_cpu": "C22 IQK x86 single-row and reuse code use AVX-512 masked byte subtract on Q8 activations and unsigned-grid VNNI. The upstream HIP transformation applies to the weight grid and has no drop-in CPU call site."
        },
        "model_inventory": {
            "tensor_directory_sha256": inventory["tensor_directory_sha256"],
            "models": {name: {k: v for k, v in model.items() if k != "iq2_iq3_tensors"}
                       for name, model in inventory["models"].items()},
        },
        "native_exposure": mini_trace(traces),
        "static_isa": isa,
        "unmeasured": [
            "C22 candidate runtime on a HIP workload already approved for serving.",
            "Per-helper cycle share and dynamic ISA counts in real kernels.",
            "Exact C22 Q38FN CPU per-node timing. Retained CPU node timing is historical and aggregates index slots.",
            "Logical K/M/N and precise runtime tensor names for historical Bolt dispatches. Launch geometry is retained.",
            "External Inkling IQ3_S and alternate 27B IQ3_S workload execution. Neither has a local serving witness in this screen.",
        ],
        "retained_artifacts": pin_payloads(scratch, destination),
        "custody": {"compute_role": "build", "cpu_region": "q1",
                    "grant_id": "build-codex-p3-iq23-sign-c22-20261128T201114Z-bb3c48",
                    "native_work": "host and offline gfx90a code generation only",
                    "new_gpu_dispatches": 0, "new_inference_runs": 0},
        "analysis_limit": "GitNexus reported stale root index and DB storage v41 vs CLI v40. Reviewed immutable Git call sites directly.",
    }
    (destination / "IQ23-SWAR-COVERAGE.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
