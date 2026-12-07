#!/usr/bin/env python3
"""Compile separately; execute this keep gate on the coordinator's MI210 host."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import time

OPS = ("FLASH_ATTN_EXT", "QSA_SPARSE_ATTN", "SOFT_MAX", "ARGSORT", "CONCAT",
       "TOP_K", "TOPK_MOE", "MOE_WEIGHTED_REDUCTION")
ROW = re.compile(r"P8_CANARY op=(\w+) case=(\d+) repeats=(\d+) injected=([01]) "
                 r"caught=([01]) passed=([01]) elapsed_us=(\d+) shape=([^\n]*)")


def expected(boundary, race):
    counts = {op: 13 * boundary + race for op in OPS}
    counts["FLASH_ATTN_EXT"] *= 3
    counts["QSA_SPARSE_ATTN"] *= 2
    counts["TOPK_MOE"] *= 2
    counts["CONCAT"] = 4 * (13 * boundary + race) + boundary
    return counts


def run_pass(args, name, flags, counts):
    command = ["nice", "-n", "19", "taskset", "-c", args.cpu_list, str(args.binary),
               "test", "-b", args.backend, "-j", "1", "--suite-seed", str(args.seed),
               "-o", ",".join(OPS), "-p", "canary=p8", *flags]
    log_path = args.receipt.parent / (args.receipt.stem + "." + name + ".log")
    start = time.monotonic()
    timed_out = False
    ld_prev = os.environ.get("LD_LIBRARY_PATH", "")
    ld_new = f"{args.binary.parent}:{ld_prev}" if ld_prev else str(args.binary.parent)
    env = dict(os.environ, AUTOKERNEL_CPU_N_THREADS=str(args.threads),
               OMP_NUM_THREADS=str(args.threads), LD_LIBRARY_PATH=ld_new)
    if args.backend.upper() == "CPU":
        env["HIP_VISIBLE_DEVICES"] = "-1"
    with log_path.open("w") as log:
        proc = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT,
                                env=env, start_new_session=True)
        try:
            proc.wait(timeout=args.budget)
        except subprocess.TimeoutExpired:
            timed_out = True
            os.killpg(proc.pid, signal.SIGKILL)
            proc.wait()
    elapsed = time.monotonic() - start
    rows = {op: [] for op in OPS}
    for match in ROW.finditer(log_path.read_text(errors="replace")):
        op, case, repeats, injected, caught, passed, elapsed_us, shape = match.groups()
        if op in rows:
            rows[op].append(dict(case=int(case), repeats=int(repeats),
                                 injected=bool(int(injected)), caught=bool(int(caught)),
                                 passed=bool(int(passed)), elapsed_seconds=int(elapsed_us) / 1e6, shape=shape))
    fault = name != "champion"
    matrix = {}
    for op in OPS:
        records = rows[op]
        good = len(records) == counts[op] and len({r["case"] for r in records}) == counts[op]
        if fault:
            good = good and all(r["injected"] and r["caught"] and not r["passed"] for r in records)
            if name == "race_fault":
                good = good and all(r["repeats"] == args.repeats for r in records)
        else:
            good = good and all(r["passed"] and not r["injected"] for r in records)
            good = good and sum(r["repeats"] == args.repeats for r in records) == expected(False, True)[op]
        matrix[op] = dict(expected_cases=counts[op], observed_cases=len(records),
                          elapsed_seconds=sum(r["elapsed_seconds"] for r in records),
                          valid=good, cases=records)
    valid = (not timed_out and elapsed <= args.budget and
             proc.returncode == (1 if fault else 0) and all(v["valid"] for v in matrix.values()))
    return dict(command=command, elapsed_seconds=elapsed, budget_seconds=args.budget,
                timeout=timed_out, returncode=proc.returncode, log=str(log_path),
                per_op=matrix, verdict="PASS" if valid else "FAIL")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--backend", default="ROCm0")
    parser.add_argument("--receipt", type=Path, required=True)
    parser.add_argument("--repeats", type=int, default=100)
    parser.add_argument("--seed", type=int, default=8)
    parser.add_argument("--budget", type=float, default=60)
    parser.add_argument("--cpu-list", default="22-23")
    parser.add_argument("--threads", type=int, default=2)
    args = parser.parse_args()
    if not 2 <= args.repeats <= 10000 or not 0 < args.budget <= 60 or not 0 <= args.seed < 2**64:
        parser.error("requires repeats 2..10000, budget (0,60], seed uint64")
    args.binary = args.binary.resolve(strict=True)
    args.receipt = args.receipt.resolve()
    args.receipt.parent.mkdir(parents=True, exist_ok=True)
    receipt = dict(schema="ak.p8.canaries.v1", binary=str(args.binary),
                   binary_sha256=hashlib.sha256(args.binary.read_bytes()).hexdigest(),
                   backend=args.backend, seed=args.seed, repeat_count=args.repeats,
                   timing_scope="each pass includes process startup and CPU reference; champion <=60s",
                   passes={}, verdict="FAIL")
    specifications = [
        ("champion", ["--canary-boundary", "--canary-race", str(args.repeats)], expected(True, True)),
        ("boundary_fault", ["--canary-boundary", "--canary-fault-inject", "boundary"], expected(True, False)),
        ("race_fault", ["--canary-race", str(args.repeats), "--canary-fault-inject", "race"], expected(False, True)),
    ]
    try:
        for name, flags, counts in specifications:
            receipt["passes"][name] = run_pass(args, name, flags, counts)
        receipt["seeded_fault_detection_matrix"] = {
            op: {name: receipt["passes"][name]["per_op"][op]["valid"]
                 for name in ("boundary_fault", "race_fault")} for op in OPS}
        receipt["verdict"] = "PASS" if all(p["verdict"] == "PASS" for p in receipt["passes"].values()) else "FAIL"
    except (OSError, ValueError) as error:
        receipt["error"] = str(error)
    args.receipt.write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"receipt": str(args.receipt), "verdict": receipt["verdict"]}))
    return 0 if receipt["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
