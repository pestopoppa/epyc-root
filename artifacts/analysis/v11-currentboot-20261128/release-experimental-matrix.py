#!/usr/bin/env python3
"""Operator-only release for the C22+N10 matrix and exact VL CPU placement."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile


ARTIFACTS = Path(__file__).resolve().parent
ROOT = ARTIFACTS.parents[2]
FLAGS = Path("/mnt/raid0/llm/tmp/compute-flags")
SLUG = "rowprefix-v11-"
ATTEST = "RATIFY-SIX-EXPERIMENTAL-MATRIX-ROWS-20261128"
ROWS = (
    "v11-signed-matrix-a3b-gpu-resolution-20261128",
    "v11-signed-matrix-27b-gpu-grid-20261128",
    "v11-signed-matrix-a3b-gpu-grid-20261128",
    "v11-signed-matrix-a3b-cpu-grid-20261128",
    "v11-signed-matrix-q38fn-cpu-grid-20261128",
    "v11-signed-matrix-vl30b-cpu-grid-20261128",
)
CHAMPION_RECEIPT = ROOT / "artifacts/operator/ratify_c22_champion_20261126.json"
CHAMPION_RECEIPT_SHA = "e72ec973a51d5f647bf34a2caa1e8075099981253063f1b780ce429d9fc8b2c5"
AUTH = ARTIFACTS / "AUTHORIZATION.json"
AUTH_SHA = "6f5153319607fb1926225982318d7eac203c0056b139655a015731cdb8674e0d"
CANDIDATE = "21dee95ae1136f2e797dba329c52358e511991e2"
BINDING = ARTIFACTS / "selected-matrix-binding.json"
BINDING_SHA = "bb0e1aba93fab5f927d1c7677c872eee58fc6d1880728ed06c7919b8aaf5de4b"
STAGED = ARTIFACTS / "selected-matrix-staged-rows.json"
STAGED_SHA = "8feb8a25238cb7be4f64ad1b0c9623d09469a0212c9ad855ebb5d4871e7a8503"
REHEARSAL = ARTIFACTS / "selected-matrix-rehearsal.json"
REHEARSAL_SHA = "f5a51f9eb3cf591547f8bdeb0e635c66ba8aa3b11b7571c8ebed6f6992ea0f1b"
VL_CPUS = "0-47,96-143"
VL_POLICY = "interleave=0,1"


def verified(path, expected):
    content = path.read_bytes()
    if hashlib.sha256(content).hexdigest() != expected:
        raise SystemExit(f"digest mismatch: {path}")
    return content


def install(path, record):
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False, prefix=f".{path.name}.") as stream:
        temporary = Path(stream.name)
        try:
            json.dump(record, stream, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
            os.chmod(temporary, 0o644)
            os.link(temporary, path)
        finally:
            temporary.unlink()
    directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--operator")
    parser.add_argument("--attest")
    args = parser.parse_args()
    destination = FLAGS / "operator-ratify" / f"{SLUG}.json"
    print(f"Destination: {destination}")
    print(f"Experimental source: {CANDIDATE} (binding {BINDING_SHA})")
    print(f"Also authorizes VL-30B CPU exact placement {VL_CPUS}, {VL_POLICY}. No production promotion.")
    print("Rowflow treats each listed row as a prefix, which also permits its versioned continuations.")
    print("\n".join(ROWS))
    verified(CHAMPION_RECEIPT, CHAMPION_RECEIPT_SHA)
    auth = json.loads(verified(AUTH, AUTH_SHA))
    candidate = json.loads(verified(BINDING, BINDING_SHA))
    staged = json.loads(verified(STAGED, STAGED_SHA))
    verified(REHEARSAL, REHEARSAL_SHA)
    placement = candidate["roles"]["vl30b_cpu"]["placement"]
    if candidate["candidate_commit"] != CANDIDATE or (placement["cpus"], placement["numactl_policy"]) != (VL_CPUS, VL_POLICY):
        raise SystemExit("the selected full candidate or VL role binding changed")
    if staged["candidate_binding_sha256"] != BINDING_SHA or tuple(row["row"] for row in staged["rows"]) != ROWS:
        raise SystemExit("the staged experimental scope changed")
    if args.attest is None:
        return
    if args.attest != ATTEST or not args.operator:
        raise SystemExit("signing requires the exact token and a human operator name")
    if destination.exists():
        raise SystemExit("existing operator receipt requires operator review; preserving it")
    boot = Path("/proc/sys/kernel/random/boot_id").read_text().strip()
    if hashlib.sha256(boot.encode()).hexdigest() != auth["boot_id_sha256"]:
        raise SystemExit("this current-boot release package requires a fresh decision after reset")
    for row in staged["rows"]:
        verified(Path(row["spec"]), row["spec_sha256"])
        verified(Path(row["input_pins"]), row["input_pins_sha256"])
    operator = subprocess.check_output(["/usr/bin/python3", str(ROOT / "scripts/operator/ratification_receipt.py"),
                                       "check-operator", args.operator], text=True).strip()
    now = datetime.now(timezone.utc)
    override = f"operator: {operator} {now.date()}: enforce VL-30B CPU {VL_CPUS}, {VL_POLICY}, for the signed experimental matrix"
    record = {"slug": SLUG, "by": operator, "at": now.isoformat(), "rows": list(ROWS),
              "reason": "Release the six named experimental serving matrix row families on the selected full candidate. "
                        "Approve the exact VL CPU role mask and interleave policy for this matrix. The current-boot "
                        "instruction and qualification custody apply. Production promotion, measurement-rule adoption, "
                        "registry changes, unrelated v11 rows and other held handoffs remain outside this release.",
              "candidate_commit": CANDIDATE, "candidate_binding_sha256": BINDING_SHA, "staged_rows_sha256": STAGED_SHA,
              "placement_approvals": {ROWS[-1]: {"cpus": VL_CPUS, "numactl_policy": VL_POLICY, "shape_override": override}},
              "c22_champion_ratification_sha256": CHAMPION_RECEIPT_SHA, "current_boot_instruction_sha256": AUTH_SHA}
    install(destination, record)
    print(f"Operator release installed at {destination}")


if __name__ == "__main__":
    main()
