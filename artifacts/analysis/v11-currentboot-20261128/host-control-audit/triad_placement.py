"""Sample only the task affinities of the captured loud treatment process."""

import os
from pathlib import Path


def affinity_receipt(process, expected_cpus, threads):
    allowed = set(expected_cpus)
    masks = {}
    try:
        for task in Path(f"/proc/{process.pid}/task").iterdir():
            masks[task.name] = sorted(os.sched_getaffinity(int(task.name)))
    except OSError as error:
        return {"pid": process.pid, "ok": False, "task_masks": masks, "error": str(error)}
    return {"pid": process.pid, "expected_cpus": sorted(allowed), "task_masks": masks,
            "ok": process.poll() is None and len(masks) >= threads
            and all(mask and set(mask) <= allowed for mask in masks.values())}
