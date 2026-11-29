#!/usr/bin/env python3
"""Stage the signed Q2 accuracy successor and seal its reused input and harness."""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import shutil


HERE = Path(__file__).resolve().parent
TMP = Path("/mnt/raid0/llm/tmp")
PREDECESSOR = TMP / "ak-c22-prodcfg-quality-q38fn-cpu-20261126-r2"
PACKET = TMP / "v11-native-matrix-packet-20261128"
SELECTED = PACKET / "bindings/c22-plus-n10"
MATRIX = TMP / "codex-v11-campaign-matrix-20261128/scripts/benchmark/np_ctx_depth_matrix.py"
ENGINE = TMP / "compute-flags/bin/rowflow/filler_run15.sh"
ROW_ID = "ak-c22-prodcfg-quality-q38fn-cpu-20261126-r3"
BINDING_SHA = "bb0e1aba93fab5f927d1c7677c872eee58fc6d1880728ed06c7919b8aaf5de4b"
AUTH_SHA = "6f5153319607fb1926225982318d7eac203c0056b139655a015731cdb8674e0d"
PREDECESSOR_INPUTS = ("job.py", "ak_gate.py", "ak_row_harness.py", "answer_scoring.py", "v7_quality_gate_compare.py",
                      "gate_verdict_vocab.py", "rocprof_trace.py", "inputs/promotion_quality_questions.json")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def write(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n")


def stage(row):
    if row.name != ROW_ID:
        raise ValueError(f"expected staged row ID {ROW_ID}")
    config = SELECTED / "c22_matrix.json"
    selected = SELECTED / "candidate-binding.json"
    authorization = HERE / "AUTHORIZATION.json"
    if sha(selected) != BINDING_SHA or sha(authorization) != AUTH_SHA:
        raise ValueError("current-boot authorization or candidate binding changed")
    predecessor_seal = dict((name, checksum) for checksum, name in (line.split(maxsplit=1) for line in
                            (PREDECESSOR / "SOURCE.sha256").read_text().splitlines()))
    for name in PREDECESSOR_INPUTS:
        if sha(PREDECESSOR / name) != predecessor_seal[name]:
            raise ValueError(f"changed predecessor source: {name}")
    stem = read(PREDECESSOR / "spec.json")
    legacy = stem["served_ref"]
    old_argv = legacy["argv"]
    config_argv = read(SELECTED / "argv_q38fn_cpu.json")
    if config_argv[1:] != old_argv[1:-2] or old_argv[-2:] != ["-lv", "4"]:
        raise ValueError("Q2 and selected architect_general argv diverge")
    prepare = importlib.util.spec_from_file_location("row_harness", PREDECESSOR / "ak_row_harness.py")
    harness = importlib.util.module_from_spec(prepare)
    prepare.loader.exec_module(harness)
    port, = harness.alloc_ports(ROW_ID, 1)

    row.mkdir(parents=True)
    (row / "inputs").mkdir()
    (row / "q2").mkdir()
    for name in PREDECESSOR_INPUTS:
        destination = row / name if name.startswith("inputs/") else row / "q2" / name
        shutil.copyfile(PREDECESSOR / name, destination)
    shutil.copyfile(HERE / "q38fn-signed-accuracy.py", row / "job.py")
    shutil.copyfile(MATRIX, row / "q2/matrix_custody.py")
    shutil.copyfile(authorization, row / "authorization.json")
    binding = {"selected": str(selected), "selected_sha256": BINDING_SHA, "config": str(config),
               "config_sha256": sha(config), "input_pins": str(SELECTED / "q38fn_cpu-input-pins.json"),
               "authorization_sha256": AUTH_SHA, "port": port, "row_id": ROW_ID}
    binding["input_pins_sha256"] = sha(Path(binding["input_pins"]))
    write(row / "binding.json", binding)
    launch = row / "launch.sh"
    launch.write_text(f"#!/bin/bash\nset -euo pipefail\nD={row}\ncd \"$D\"\nulimit -c 0\n"
                      f"exec /bin/bash {ENGINE} --id {ROW_ID} --class cpu --role bench --min-window 3600 --port {port} \\\n"
                      '  --cmd "/usr/bin/python3 -I -B $D/job.py" \\\n'
                      '  --complete-cmd "/usr/bin/python3 -I -B $D/job.py --complete" \\\n'
                      '  --stop "$D/STOP" --workdir "$D"\n')
    launch.chmod(0o755)
    terminal = row / "out/TERMINAL-smoke.json"
    legacy["argv_delta"] += [{"flag": "--no-kv-unified", "value": "explicit", "reason": "same split-KV default as R2"}]
    for delta in legacy["argv_delta"]:
        if delta.get("arm") == "C22":
            delta["value"] = str(Path(read(selected)["stores"]["cpu"]["path"]) / "bin/llama-server")
    stem.update({"id": ROW_ID, "owner": "codex-ni-main", "regions": "0-95", "claim_cpus": "0-95", "launcher": str(launch),
                 "scratch_root": str(row), "workdir": str(row), "stop_file": str(row / "STOP"), "ports": [port],
                 "result_path": str(row / "out/RESULT.json"), "estimate_s": 57600,
                 "min_window_s": 3600, "max_window_s": 68400, "declared_threads": 96, "first_progress_s": 1140,
                 "handoff_task": "kernel-champion-and-promotion.md:C22-Q38FN-SIGNED-ACCURACY", "requires_quiet_host": True,
                 "width_justification": "architect_general full 96 physical CPUs, np1, context 262144, NUMA interleave=all",
                 "supersedes": PREDECESSOR.name,
                 "decision_rule": "Signed MMLU-Pro 200 and GPQA 195 paired against v10, seed 42, T=0, reasoning off, "
                                  "4096 token cap on both arms, zero technical errors, report truncation and compare "
                                  "common untruncated questions with the original 0.05 regression comparator.",
                 "estimate_basis": {"units": 790, "provisional": True, "rebook_from": str(row / "out-smoke/smoke_measure.json"),
                                    "reason": "Both 395-item arms, up to 4096 tokens per answer, 60 tokens/s planning prior plus load and prompt overhead"},
                 "expects_created": [str(terminal)],
                 "smoke_predicate": f"/usr/bin/grep -q '\"ok\": true' {terminal} && [ \"$(/usr/bin/stat -c %Y {terminal})\" -ge \"${{FILLER_SMOKE_T0:?}}\" ]",
                 "selftest": f"/usr/bin/python3 -I -B {row / 'job.py'} --selftest",
                 "generator": {"tool": "stage-q38fn-signed-accuracy.py", "version": "1",
                               "predecessor_harness_sha256": predecessor_seal["ak_gate.py"]},
                 "keep": ["binding.json", "SOURCE.sha256", "authorization.json", "out", "out-smoke"],
                 "notes": "Per-item custody successor of the signed Q2 r2 declaration; original scorer, comparison and request body."})
    for key in ("futility", "keep_rule", "fresh_server_per_visit", "fresh_server_reason"):
        stem.pop(key, None)
    write(row / "spec.json", stem)
    files = sorted(path for path in row.rglob("*") if path.is_file() and path.name != "spec.json")
    (row / "SOURCE.sha256").write_text("".join(f"{sha(path)}  {path.relative_to(row)}\n" for path in files))
    print(row / "spec.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=PACKET / "accuracy" / ROW_ID)
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9/_.-]+", str(args.out)):
        raise SystemExit("scratch path has unsupported shell characters")
    stage(args.out.resolve())
