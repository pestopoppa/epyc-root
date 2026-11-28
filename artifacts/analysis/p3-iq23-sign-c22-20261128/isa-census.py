#!/usr/bin/env python3
"""Collect static resource and instruction inventories for the read-only targets."""
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

LLVM = Path("/opt/rocm/llvm/bin")
ROOT = Path(__file__).resolve().parents[3]
WRAP = ROOT / "research/deep-dives/fattn-private-segment-20261127/audit.py"


def command(*args, **kwargs):
    return subprocess.check_output(args, text=True, **kwargs)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_notes(text):
    notes = []
    for block in re.split(r"(?m)^  - ", text)[1:]:
        item = dict(re.findall(r"(?m)^    \.(\w+):\s+(\S+)\s*$", block))
        if "name" in item:
            notes.append(item)
    return notes


def instruction_classes(body):
    histogram = Counter(line.split()[0] for line in body)
    return {
        "instructions": sum(histogram.values()),
        "valu_excluding_vector_memory": sum(n for op, n in histogram.items() if op.startswith("v_")),
        "vector_memory": sum(n for op, n in histogram.items()
                             if op.startswith(("flat_", "global_", "buffer_", "scratch_"))),
        "scratch_opcode_count": sum(n for op, n in histogram.items() if op.startswith("scratch_")),
        "popcount_opcodes": sum(n for op, n in histogram.items() if "bcnt" in op),
        "histogram": dict(sorted(histogram.items())),
    }


def registers(note):
    fields = ("vgpr_count", "sgpr_count", "agpr_count", "vgpr_spill_count", "sgpr_spill_count",
              "private_segment_fixed_size", "group_segment_fixed_size")
    return {key: int(note[key]) if key in note else None for key in fields}


def gfx90a_probe(scratch):
    assembly = scratch / "sign-probe.s"
    obj = scratch / "sign-probe.o"
    text = assembly.read_text()
    assert '.amdgcn_target "amdgcn-amd-amdhsa--gfx90a"' in text
    notes = {n["name"]: n for n in read_notes(text)}
    bodies = {}
    names = ["incumbent_parity", "candidate_parity", "incumbent_direct", "candidate_direct"]
    for name in names:
        body = text.split(f"\n{name}:", 1)[1].split("\n\t.section\t.rodata", 1)[0]
        instructions = [s.strip() for s in body.splitlines()[1:] if re.match(r"^\t\w+", s)]
        assert instructions[-1] == "s_endpgm"
        bodies[name] = {**registers(notes[name]), **instruction_classes(instructions)}
    return {
        "evidence_scope": "offline two-word sign helpers in artificial kernels with the same I/O. Whole-kernel optimizer and runtime effects are unmeasured.",
        "compiler": command(LLVM / "clang++", "--version").splitlines()[0],
        "assembly_sha256": sha(assembly), "object_sha256": sha(obj), "functions": bodies,
    }


def historical_bolt(scratch, trace):
    base = Path(trace["build_bin"])
    library = (base / "libggml-hip.so").resolve()
    manifest = base.parent / "SHA256SUMS"
    library_sha = sha(library)
    recorded, = [line.split()[0] for line in manifest.read_text().splitlines()
                 if line.split()[-1].removeprefix("./").removeprefix("bin/") == library.name]
    assert recorded == library_sha
    script = importlib.util.spec_from_file_location("fatbin_reader", WRAP)
    helper = importlib.util.module_from_spec(script)
    script.loader.exec_module(helper)

    raw_shapes = trace["whole_non_runtime_trace"]["geometry"]
    expected = {row["name"] for row in raw_shapes}
    candidates = defaultdict(list)
    path = scratch / "bolt-inspection.hsaco"
    for offset, code in helper.hip_objects(library, library.read_bytes()):
        if b"mul_mat_vec_q" not in code and b"mul_mat_q" not in code:
            continue
        path.write_bytes(code)
        metadata = read_notes(command(LLVM / "llvm-readelf", "-n", path))
        if not metadata:
            continue
        names = [row["name"] for row in metadata]
        demangled = command("c++filt", input="\n".join(names) + "\n").splitlines()
        for name, note in zip(demangled, metadata, strict=True):
            if name in expected:
                candidates[name].append((offset, code, note))
    results = []
    for name in sorted(expected):
        matched = candidates[name]
        if len(matched) != 1:
            results.append({"trace_name": name, "joins_found": len(matched)})
            continue
        (offset, code, note), = matched
        symbol = note["name"]
        reg = registers(note)
        assert reg["private_segment_fixed_size"] is not None
        assert {x["Private_Segment_Size"] for x in raw_shapes if x["name"] == name} == {reg["private_segment_fixed_size"]}
        path.write_bytes(code)
        isa = command(LLVM / "llvm-objdump", "-d", f"--disassemble-symbols={symbol}", path)
        result = instruction_classes(helper.isa_instructions(isa, symbol))
        results.append({
            "trace_name": name, "joins_found": 1, "symbol": symbol, "code_object_offset": offset,
            "code_object_sha256": hashlib.sha256(code).hexdigest(), **reg, **result,
        })
    path.unlink()
    return {
        "library": str(library), "library_sha256": library_sha, "store_manifest_sha256": sha(manifest),
        "evidence_scope": "Historical C3 static whole-symbol ISA. Runtime dynamic instructions were not captured and no per-helper cycle count is available.",
        "symbol_joins": results,
    }


if __name__ == "__main__":
    scratch = Path(sys.argv[1])
    raw = json.loads((scratch / "trace-census.json").read_text())
    report = {
        "offline_gfx90a_helper_probe": gfx90a_probe(scratch),
        "historical_bolt_symbols": historical_bolt(scratch, raw["historical_bolt_mi210"]),
    }
    (scratch / "isa-census.json").write_text(json.dumps(report, indent=2) + "\n")
