#!/usr/bin/env python3
"""Stage the same CPU gate under a new Rowflow ID after a stopped direct grant."""
import hashlib
import json
import shutil
import sys
from pathlib import Path

FLAGS = Path("/mnt/raid0/llm/tmp/compute-flags")
PRIOR = FLAGS.parent / "ak-q38fn-cpu-hostdepth-gate-20261125-r2"
ROW = FLAGS.parent / "ak-q38fn-cpu-hostdepth-gate-20261125-r3"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    end = (FLAGS / "grants" / (PRIOR.name + ".ended")).read_text().splitlines()[0]
    if not end.startswith("rc=75 ") or "reason=direct-run" not in end or not (PRIOR / "STOP").is_file():
        raise SystemExit(f"the predecessor does not have a paused direct receipt: {end}")
    if (PRIOR / "out/RESULT.json").exists():
        raise SystemExit("the predecessor already wrote a terminal native result")
    for line in (PRIOR / "SOURCE.sha256").read_text().splitlines():
        wanted, name = line.split(maxsplit=1)
        if digest(PRIOR / name) != wanted:
            raise SystemExit(f"predecessor source changed: {name}")
    ledger = PRIOR / "out/results.jsonl"
    rows = [json.loads(line) for line in ledger.read_text().splitlines()]
    if len({row["unit_id"] for row in rows}) != len(rows):
        raise SystemExit("the native ledger contains duplicate units")
    boundary = json.loads(Path(__file__).with_name("pause-boundary.json").read_text())
    if boundary["ledger_sha256"] != digest(ledger):
        raise SystemExit("the paused ledger has changed")
    current_boot = Path("/proc/sys/kernel/random/boot_id").read_text().strip()
    same_boot = current_boot == boundary["boot_id_observed_at_pause"]
    sys.path.insert(0, str(PRIOR))
    import ak_row_harness
    ports = ak_row_harness.alloc_ports(ROW.name, 3)

    ROW.mkdir()
    for directory in ("inputs", "out", "out/servers"):
        (ROW / directory).mkdir()
    for name in ("ak_row_harness.py", "inputs/long50k.txt"):
        shutil.copy2(PRIOR / name, ROW / name)
    for name in ("job.py", "launch.sh", "check_complete.py"):
        text = (PRIOR / name).read_text().replace(PRIOR.name, ROW.name)
        if name == "launch.sh":
            old = json.loads((PRIOR / "spec.json").read_text())["ports"]
            text = text.replace(",".join(map(str, old)), ",".join(map(str, ports)))
        (ROW / name).write_text(text)
        (ROW / name).chmod((PRIOR / name).stat().st_mode & 0o777)
    spec = json.loads((PRIOR / "spec.json").read_text().replace(PRIOR.name, ROW.name))
    spec["supersedes"], spec["ports"] = PRIOR.name, ports
    spec["notes"] += (" Resume of grant stopped at the visit boundary; retain every registered decision parameter. "
                      + ("Resume the native ledger on the same boot." if same_boot else
                         "Host reboot separates attempts. Preserve the unmatched pre-reboot visit as provenance and start a fresh block."))
    spec["generator"]["derived_from"] = str(PRIOR / "SOURCE.sha256")
    (ROW / "spec.json").write_text(json.dumps(spec, indent=2) + "\n")
    receipt_dir = ROW / "out" if same_boot else ROW / "pre-reset"
    receipt_dir.mkdir(exist_ok=True)
    shutil.copy2(ledger, receipt_dir / "results.jsonl")
    log_dir = receipt_dir / "servers"
    log_dir.mkdir(exist_ok=True)
    for log in (PRIOR / "out/servers").glob("*.log"):
        shutil.copy2(log, log_dir / (PRIOR.name + "-" + log.name))
    names = ["job.py", "check_complete.py", "launch.sh", "ak_row_harness.py", "inputs/long50k.txt"]
    (ROW / "SOURCE.sha256").write_text("".join(f"{digest(ROW / name)}  {name}\n" for name in names))
    (ROW / "resume-source.json").write_text(json.dumps({
        "row": PRIOR.name, "end": end, "ledger_sha256": digest(ledger),
        "visits": [row["unit_id"] for row in rows if row.get("kind") == "visit"],
        "same_host_boot": same_boot, "score_predecessor_visit": same_boot,
    }, indent=2) + "\n")
    print(ROW / "spec.json")


if __name__ == "__main__":
    main()
