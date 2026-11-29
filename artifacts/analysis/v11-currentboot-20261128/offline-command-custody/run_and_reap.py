#!/usr/bin/env python3
"""Run one offline rehearsal or Git command under a Linux child subreaper.

Extra file descriptors close at launch, so use a separate launcher for native
jobs that must inherit lease descriptors. This wrapper sends no signals and
has no timeout. It tracks its process tree, with external daemon work outside
that boundary.
"""

import argparse
import ctypes
from datetime import datetime, timezone
import errno
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time


PR_SET_CHILD_SUBREAPER = 36


def become_subreaper():
    libc = ctypes.CDLL(None, use_errno=True)
    prctl = libc.prctl
    prctl.argtypes = [ctypes.c_int, *([ctypes.c_ulong] * 4)]
    prctl.restype = ctypes.c_int
    if prctl(PR_SET_CHILD_SUBREAPER, 1, 0, 0, 0) != 0:
        error = ctypes.get_errno()
        raise OSError(error, os.strerror(error))

    # A caller can pass SIG_IGN through exec. Restore waitable child exits.
    signal.signal(signal.SIGCHLD, signal.SIG_DFL)


def run(argv):
    started_utc = datetime.now(timezone.utc)
    started_ns = time.monotonic_ns()
    receipt = {
        "started_utc": started_utc.isoformat(),
        "wrapper_pid": os.getpid(),
        "primary_pid": None,
        "primary_rc": None,
        "child_exits": [],
        "all_descendants_retired": False,
    }
    process = None
    launch_rc = 0
    try:
        process = subprocess.Popen(argv, close_fds=True)
        receipt["primary_pid"] = process.pid
    except (OSError, ValueError) as error:
        receipt["launch_error"] = str(error)
        launch_rc = 127 if isinstance(error, FileNotFoundError) else 126

    while True:
        try:
            pid, status = os.waitpid(-1, 0)
        except InterruptedError:
            continue
        except ChildProcessError as error:
            if error.errno != errno.ECHILD:
                raise
            break

        returncode = os.waitstatus_to_exitcode(status)
        primary = process is not None and pid == process.pid and process.returncode is None
        if primary:
            process.returncode = returncode
            receipt["primary_rc"] = returncode if returncode >= 0 else 128 - returncode
        receipt["child_exits"].append(
            {
                "pid": pid,
                "primary": primary,
                "exit_status": returncode if returncode >= 0 else None,
                "signal": -returncode if returncode < 0 else None,
            }
        )

    if process is not None and process.returncode is None:
        raise RuntimeError("children disappeared before the primary exit was collected")
    elapsed_ns = time.monotonic_ns() - started_ns
    receipt["ended_utc"] = datetime.now(timezone.utc).isoformat()
    receipt["elapsed_monotonic_ns"] = elapsed_ns
    receipt["all_descendants_retired"] = True
    return receipt, receipt["primary_rc"] if process is not None else launch_rc


def main():
    parser = argparse.ArgumentParser(description=__doc__, usage="%(prog)s --receipt PATH -- COMMAND [ARG ...]")
    parser.add_argument("--receipt", required=True, type=Path)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if len(args.command) < 2 or args.command[0] != "--":
        parser.error("supply command argv after --")
    if sys.platform != "linux":
        parser.error("Linux is required")
    if os.path.lexists(args.receipt):
        parser.error("receipt path already exists")

    try:
        become_subreaper()
        # Stage the receipt in its destination directory before starting the command.
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=args.receipt.parent) as staged:
            receipt, rc = run(args.command[1:])
            json.dump(receipt, staged, indent=2)
            staged.write("\n")
            staged.flush()
            os.fsync(staged.fileno())
            # Publish atomically without overwriting a receipt from a concurrent invocation.
            os.link(staged.name, args.receipt)
    except (OSError, RuntimeError) as error:
        print(f"{parser.prog}: {error}", file=sys.stderr)
        return 125

    if "launch_error" in receipt:
        print(f"{parser.prog}: {receipt['launch_error']}", file=sys.stderr)
    return rc


if __name__ == "__main__":
    sys.exit(main())
