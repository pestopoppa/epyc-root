"""Review sealed, generated host-control drafts without loading a model or running a launcher."""

import ast
import hashlib
import json
import math
from pathlib import Path
import statistics
import subprocess
import tempfile
from types import SimpleNamespace

AUDIT = Path(__file__).resolve().parent.parent
TMP = AUDIT.parents[1]
ROWS = {
    "H1": ("ak-gpu-cpuload-contam-20261124-r3", "ak-gpu-cpuload-contam-20261124-r4", 28827),
    "H2": ("ak-pernuma-contam-cpu-20261124-r3", "ak-pernuma-contam-cpu-20261124-r4", 27103),
    "H3": ("rka-a3b-d-remeasure-q-20261123-r5", "rka-a3b-d-remeasure-q-20261123-r6", 27064),
}
CHANGES = {
    "H1": {"loud_argv", "measure_window", "selftest"},
    "H2": {"start_loud", "measure_window", "preflight_inputs"},
    "H3": set(),
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def functions(path):
    result = ast.parse(path.read_text(), filename=str(path))
    return {node.name: node for node in result.body if isinstance(node, ast.FunctionDef)}


def evaluate_functions(path, names, namespace):
    nodes = functions(path)
    tree = ast.Module(body=[nodes[name] for name in names], type_ignores=[])
    exec(compile(tree, str(path), "exec"), namespace)
    return namespace


def review_row(kind, old_id, row_id, port):
    old, new = TMP / old_id, AUDIT / row_id
    for folder in (old, new):
        subprocess.run(["/usr/bin/sha256sum", "--check", "--status", "SOURCE.sha256"], cwd=folder, check=True)
    for script in ("launch.sh", "packet.sh"):
        subprocess.run(["/bin/bash", "-n", new / script], check=True)
    spec = json.loads((new / "spec.json").read_text())
    original_spec = json.loads((old / "spec.json").read_text())
    provenance = json.loads((new / "PREDECESSOR.json").read_text())
    assert spec["id"] == row_id and spec["supersedes"] == old_id and spec["ports"] == [port]
    assert Path(spec["workdir"]) == Path(spec["scratch_root"]) == new
    assert Path(spec["result_path"]) == new / "out/results.jsonl" and Path(spec["stop_file"]) == new / "STOP"
    assert Path(spec["launcher"]) == new / "launch.sh"
    for key in ("decision_rule", "stop_on_answer", "stop_on_futility", "handoff_task"):
        assert spec.get(key) == original_spec.get(key), key
    assert spec["futility"]["rule"] == original_spec["stop_on_futility"]
    assert provenance["predecessor_source_manifest_sha256"] == digest(old / "SOURCE.sha256")
    assert provenance["predecessor_spec_sha256"] == digest(old / "spec.json")
    assert f'--port {port} ' in (new / "launch.sh").read_text()
    assert str(new / "packet.sh") in (new / "launch.sh").read_text()
    assert str(new / "job.py") in (new / "packet.sh").read_text()
    assert str(new / "out/RESULT.json") in (new / "check_complete.py").read_text()
    old_functions, new_functions = functions(old / "job.py"), functions(new / "job.py")
    assert old_functions.keys() == new_functions.keys()
    actual = {name for name in new_functions if ast.dump(new_functions[name]) != ast.dump(old_functions[name])}
    assert actual == CHANGES[kind], (kind, sorted(actual))
    print(f"{kind} SOURCE.sha256 {digest(new / 'SOURCE.sha256')}")
    print(f"{kind} spec.json     {digest(new / 'spec.json')}")
    print(f"{kind} launch.sh     {digest(new / 'launch.sh')}")
    return old, new


def review_h2_argv(row):
    import os

    captured = []

    def capture(argv, *, stdout, stderr, env):
        captured.append((argv, env))
        stdout.close()
        return object()

    allowed = {"0": list(range(96, 120)), "3": [*range(72, 88), *range(168, 184)]}
    compressed = {tuple(allowed["0"]): "96-119", tuple(allowed["3"]): "72-87,168-183"}
    with tempfile.TemporaryDirectory() as folder:
        ns = evaluate_functions(row / "job.py", ["start_loud"], {
            "os": os, "json": json, "LOUD_DIR": folder, "TRIAD_BIN": "/fixture/triad",
            "loud_cpus": lambda quiet, loud: allowed[str(loud)], "_SERVERS": [],
            "H": SimpleNamespace(compress_cpus=lambda cpus: compressed[tuple(cpus)]),
            "subprocess": SimpleNamespace(Popen=capture, STDOUT=-2),
        })
        ns["start_loud"](0, 0, "positive-control")
        ns["start_loud"](0, 3, "node-3")
    for (argv, environment), (node, cpus) in zip(captured, (("0", "96-119"), ("3", "72-87,168-183")), strict=True):
        assert argv == ["/usr/bin/numactl", f"--membind={node}", "--",
                        "/usr/bin/taskset", "-c", cpus, "/fixture/triad", "600", "2"]
        assert environment["OMP_NUM_THREADS"] == "24"
    print("H2 positive-control and node-3 generated argv matched their exact CPU masks")


def review_h3(old, new):
    ledger = new / "out/results.jsonl"
    assert ledger.read_bytes() == (old / "out/results.jsonl").read_bytes()
    assert (new / "inputs/corpus.txt").read_bytes() == (old / "inputs/corpus.txt").read_bytes()
    provenance = json.loads((new / "PREDECESSOR.json").read_text())
    assert digest(ledger) == provenance["retained_ledger_sha256"]
    source_manifest = (new / "SOURCE.sha256").read_text()
    assert "  inputs/corpus.txt\n" in source_manifest and "  out/results.jsonl\n" not in source_manifest
    assert "D = os.path.dirname(os.path.abspath(__file__))" in (new / "job.py").read_text()
    assert provenance["retained_ledger_sha256"] in (new / "packet.sh").read_text()
    assert not (new / "out/RESULT.json").exists()
    namespace = {"math": math, "statistics": statistics}
    names = {"ARMS", "DEPTHS", "MAX_ROUNDS", "MIN_VALID", "T95", "NPROMPT", "NPRED", "RECOMMEND_GAIN", "WITHIN_GAIN"}
    for node in ast.parse((new / "job.py").read_text()).body:
        if isinstance(node, ast.Assign):
            targets = node.targets[0]
            if isinstance(targets, ast.Name) and targets.id in names:
                namespace[targets.id] = ast.literal_eval(node.value)
            if isinstance(targets, ast.Tuple) and all(isinstance(x, ast.Name) and x.id in names for x in targets.elts):
                values = ast.literal_eval(node.value)
                namespace.update(zip((x.id for x in targets.elts), values, strict=True))
    evaluate_functions(new / "job.py", ["schedule", "final_unit", "mpt", "tci", "analyze", "verdict"], namespace)
    entries = [json.loads(line) for line in ledger.read_text().splitlines()]
    missing = [f"r{rnd}-D{arm}-{depth}" for rnd, arm, depth in namespace["schedule"]()
               if namespace["final_unit"](entries, rnd, arm, depth) is None]
    reduced = namespace["analyze"](entries)
    assert len(entries) == 15 and missing == [provenance["expected_new_unit"]]
    assert reduced["valid_rounds"] == [1, 2, 3]
    for round_id in (2, 3):
        prefix = namespace["analyze"]([entry for entry in entries if entry["round"] <= round_id])
        assert namespace["verdict"](prefix, round_id, False) is None
    print(f"H3 retained ledger {digest(ledger)}")
    print(f"H3 15 retained units, three completed rounds, one scheduled missing unit {missing[0]}")


for kind, row_data in ROWS.items():
    old, new = review_row(kind, *row_data)
    if kind == "H2":
        review_h2_argv(new)
    if kind == "H3":
        review_h3(old, new)
