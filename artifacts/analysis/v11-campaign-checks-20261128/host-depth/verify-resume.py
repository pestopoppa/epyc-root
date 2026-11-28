#!/usr/bin/env python3
"""Verify the same-boot ledger boundary in both direct and keeper launches."""

import json
import os
import subprocess
import sys
from pathlib import Path

ROW = Path(__file__).resolve().parent


def checked_boot(row, boot, *, seed=False):
    state = json.loads((row / "resume-source.json").read_text())
    if boot != state["boot_id"]:
        raise ValueError("host boot changed; stage a fresh complete block")
    predecessor = (row / "predecessor-results.jsonl").read_bytes()
    ledger = row / "out/results.jsonl"
    if ledger.exists() and not ledger.read_bytes().startswith(predecessor):
        raise ValueError("the native ledger no longer begins with the sealed predecessor")
    if seed and not ledger.exists():
        # Rowflow owns the launch lock. An incomplete write must refuse on the next entry.
        with ledger.open("xb") as stream:
            stream.write(predecessor)
            stream.flush()
            os.fsync(stream.fileno())


def main(args):
    subprocess.run(["/usr/bin/sha256sum", "--check", "--status", "SOURCE.sha256"], cwd=ROW, check=True)
    boot = Path("/proc/sys/kernel/random/boot_id").read_text().strip()
    if args == ["--check"]:
        checked_boot(ROW, boot)
        return 0
    cpus = os.environ.get("FILLER_CPUS")
    if not cpus or not os.environ.get("FILLER_ID"):
        raise ValueError("an active Rowflow grant with CPU placement is required")
    smoke = os.environ.get("FILLER_SMOKE") == "1" or os.environ.get("FILLER_DRYRUN") == "1"
    checked_boot(ROW, boot, seed=not smoke)
    os.execv("/usr/bin/taskset", ["taskset", "-c", cpus, "/usr/bin/python3", "-I", "-B", str(ROW / "job.py"), *args])


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(f"host-depth resume: {exc}")
