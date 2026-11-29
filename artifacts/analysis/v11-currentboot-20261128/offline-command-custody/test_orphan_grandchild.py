#!/usr/bin/env python3
"""Model-free fixture and self-test for run_and_reap.py."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time


def fixture(marker):
    wrapper_pid = os.getppid()
    if os.fork():
        os._exit(11)
    os.setsid()
    if os.fork():
        os._exit(7)

    deadline = time.monotonic() + 5
    while os.getppid() != wrapper_pid:
        if time.monotonic() >= deadline:
            os._exit(42)
        time.sleep(0.005)
    marker.write_text(
        json.dumps({"pid": os.getpid(), "parent_pid": os.getppid(), "sid": os.getsid(0)}),
        encoding="utf-8",
    )
    os._exit(23)


def selftest():
    fixture_path = Path(__file__).resolve()
    wrapper = fixture_path.with_name("run_and_reap.py")
    with tempfile.TemporaryDirectory() as directory:
        receipt_path = Path(directory) / "receipt.json"
        marker = Path(directory) / "orphan.json"
        completed = subprocess.run(
            [sys.executable, str(wrapper), "--receipt", str(receipt_path), "--",
             sys.executable, str(fixture_path), "--fixture", str(marker)],
            check=False,
        )
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        observed = json.loads(marker.read_text(encoding="utf-8"))
        assert completed.returncode == receipt["primary_rc"] == 11
        assert receipt["all_descendants_retired"] is True
        assert observed["parent_pid"] == receipt["wrapper_pid"]
        assert observed["sid"] != os.getsid(0)
        exits = receipt["child_exits"]
        assert sorted((child["primary"], child["exit_status"]) for child in exits) == [
            (False, 7), (False, 23), (True, 11)
        ]
        assert all(child["signal"] is None for child in exits)
        assert next(child["pid"] for child in exits if child["primary"]) == receipt["primary_pid"]
        assert next(child["pid"] for child in exits if child["exit_status"] == 23) == observed["pid"]
    print("Detached grandchild was adopted and reaped before the receipt was published.")


def test_all():
    """Expose the same orphan/reaping assertions to pytest collection."""
    selftest()


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--fixture":
        fixture(Path(sys.argv[2]))
    else:
        selftest()
