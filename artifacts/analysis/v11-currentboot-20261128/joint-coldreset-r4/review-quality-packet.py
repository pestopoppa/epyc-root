#!/usr/bin/env python3
"""Verify a selected quality successor's real executable, argv and cached input stats without serving."""

import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import time


def load(path):
    spec = importlib.util.spec_from_file_location("quality_worker", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def flag(argv, name):
    return argv[argv.index(name) + 1]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_role_argv(argv, *, threads, context, port):
    for name, expected in (("-t", threads), ("-np", 1), ("-c", context), ("--port", port)):
        require(flag(argv, name) == str(expected), f"incorrect planned launch flag {name}")
    require(argv.count("--no-kv-unified") == 1 and flag(argv, "-ctk") == flag(argv, "-ctv") == "f16",
            "signed split f16 KV recipe drift")


def review_joint(job, row, spec):
    meta, plan, role, store, matrix, _ = job.packet()
    cases = job.case_map(meta)
    require(len(plan["primary_order"]) == 6 and len(cases) == 2, "joint corpus or frozen visit order is incomplete")
    input_pins = job.read(job.bound(meta, "input_pins"))
    arm_inputs = {path: input_pins["files"][path] for path in input_pins["arm_paths"]["C22"]}
    port, = spec["ports"]
    require(plan["port"] == port == job.H.expected_ports(spec["id"], 1)[0], "joint port is not keeper-deterministic")
    exposures = []
    for smoke, booked, threads, context in ((True, set(range(116, 120)), 4, 4096),
                                             (True, {20, 21, 116, 117}, 2, 4096),
                                             (False, set(range(96)), 96, 262144)):
        scope = job.serving_scope(booked, booked, smoke)
        require(scope == booked, "joint did not honor booked SMT scope or exact native scope")
        deadline = str(int(time.time()) + 120)
        offered = {"FILLER_ID": spec["id"], "FILLER_CPUS": ",".join(map(str, sorted(booked))),
                   "FILLER_PORTS": str(port), "FILLER_THREADS": str(threads), "FILLER_DEADLINE": deadline,
                   "FILLER_STOPFILE": str(row / "STOP"), "FILLER_NEEDGPU": "0"}
        grant = matrix.grant_contract("cpu", port, environ=offered, affinity=scope,
                                      serving_cpus=",".join(map(str, sorted(scope))))
        require(grant["threads"] == threads and set(grant["cpus"]) == scope and grant["id"] == spec["id"],
                "matrix grant adapter drift")
        for arm in ("baseline", "joint"):
            executable, _, argv, env = job.prepare_visit_image(matrix, meta, role, store, grant, arm_inputs, arm, smoke)
            require(executable == (Path(store["path"]) / "bin/llama-server").resolve(), "selected CPU executable mismatch")
            require(env.get("LLAMA_KV_PREV_FAST") == role["candidate_env"].get("LLAMA_KV_PREV_FAST"),
                    "host-depth control differs across joint arms")
            require(("LLAMA_MTP_DRAFT_VOCAB" in env) == (arm == "joint"), "joint arm vocabulary toggle drift")
            require(argv[:3] == ["/usr/bin/numactl", "--interleave=all", "--"] if not smoke else argv[0] == str(executable),
                    "native NUMA or smoke executable prefix drift")
            check_role_argv(argv, threads=threads, context=context, port=port)
        exposures.append({"scope": sorted(scope), "threads": threads, "context": context})
    try:
        job.serving_scope(set(range(116, 120)), set(range(116, 120)), False)
    except ValueError:
        pass
    else:
        raise ValueError("native incorrectly accepted an SMT-only grant")
    return {"candidate_commit": plan["candidate"], "scope_cases": exposures, "cached_input_count": len(arm_inputs)}


def review_accuracy(job, row, spec):
    binding, server, input_rows, worker_spec, evidence = job.load_recipe(native=False)
    gate = job.Q2.Gate(worker_spec, str(row))
    port, = spec["ports"]
    require(binding["port"] == port == job.H.expected_ports(spec["id"], 1)[0], "accuracy port is not keeper-deterministic")
    items = job.Q2.load_promotion_items(str(job.QUESTIONS))
    require(len(items) == 395 and job.SAMPLING == {"temperature": 0.0, "seed": 42, "max_tokens": 4096, "enable_thinking": False},
            "signed accuracy corpus or sampling drift")
    for arm in job.ARMS:
        executable, _ = job.custody.stored_artifacts(server["arms"][arm])
        argv = gate.llama_argv(worker_spec["server"]["argv"], arm, port)
        require(Path(argv[0]).resolve() == executable, "accuracy arm executable mismatch")
        check_role_argv(argv, threads=96, context=262144, port=port)
        require(flag(argv, "--reasoning") == "off", "signed accuracy reasoning drift")
    return {"candidate_commit": evidence["candidate_commit"], "items_per_arm": len(items), "arms": list(job.ARMS),
            "cached_inputs": {arm: len(inputs) for arm, inputs in input_rows.items()}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("joint", "accuracy"))
    parser.add_argument("row", type=Path)
    args = parser.parse_args()
    row = args.row.resolve()
    subprocess.run(["/usr/bin/sha256sum", "--check", "--status", "SOURCE.sha256"], cwd=row, check=True)
    subprocess.run(["/bin/bash", "-n", row / "launch.sh"], check=True)
    spec = json.loads((row / "spec.json").read_text())
    launcher = (row / "launch.sh").read_text()
    require("--ports " not in launcher and f"--port {spec['ports'][0]} " in launcher, "launcher uses wrong port flag or value")
    job = load(row / "job.py")
    result = review_joint(job, row, spec) if args.mode == "joint" else review_accuracy(job, row, spec)
    print(json.dumps({"row": spec["id"], "model_loaded": False, "verified": result}, indent=2))


if __name__ == "__main__":
    main()
