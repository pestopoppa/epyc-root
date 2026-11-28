#!/usr/bin/env python3
"""Seal the staged same-boot host-depth successor before publication."""

import json
import runpy
import shutil
import sys
from pathlib import Path
from types import SimpleNamespace

resume = SimpleNamespace(**runpy.run_path(str(Path(__file__).with_name("prepare-resume.py"))))
BOOT_ID = Path("/proc/sys/kernel/random/boot_id")


def main():
    boundary = json.loads(Path(__file__).with_name("pause-boundary.json").read_text())
    boot = BOOT_ID.read_text().strip()
    if boot != boundary["boot_id_observed_at_pause"]:
        raise SystemExit("current-boot packet requires the paused attempt's boot")
    for staged, filed in (("SOURCE.sha256", "source.sha256"), ("spec.json", "row-spec.json")):
        if (resume.PRIOR / staged).read_bytes() != Path(__file__).with_name(filed).read_bytes():
            raise SystemExit(f"predecessor {staged} differs from the filed copy")
    if not resume.ROW.exists():
        resume.main()
    row = resume.ROW
    ledger = row / "out/results.jsonl"
    predecessor = row / "predecessor-results.jsonl"
    if (resume.FLAGS / "ready" / f"{row.name}.json").exists():
        raise SystemExit("the successor is already published")
    staged_ledger = predecessor if predecessor.exists() else ledger
    if ((ledger.exists() and resume.digest(ledger) != boundary["ledger_sha256"])
            or resume.digest(staged_ledger) != boundary["ledger_sha256"] or (row / "out/RESULT.json").exists()):
        raise SystemExit("the successor ledger has advanced")
    state = json.loads((row / "resume-source.json").read_text())
    if not state["score_predecessor_visit"] or state["visits"] != ["r0-off"]:
        raise SystemExit("expected exactly the registered OFF visit to carry forward")
    state.update({"boot_id": boot, "uptime_seconds_at_staging": float(Path("/proc/uptime").read_text().split()[0]),
                  "host_health_deviation": "operator directed execution without reboot; host >= 1 week uptime"})
    (row / "resume-source.json").write_text(json.dumps(state, indent=2) + "\n")
    if ledger.exists():
        ledger.replace(predecessor)
    prior_logs = row / "predecessor-servers"
    prior_logs.mkdir(exist_ok=True)
    for log in (row / "out/servers").glob(resume.PRIOR.name + "-*.log"):
        log.replace(prior_logs / log.name)
    shutil.copyfile(Path(__file__).with_name("verify-resume.py"), row / "verify-resume.py")
    launcher = row / "launch.sh"
    text = launcher.read_text()
    original = '  --cmd "/usr/bin/python3 -I -B $D/job.py"'
    checked = '  --cmd "/usr/bin/python3 -I -B $D/verify-resume.py"'
    if original not in text and checked not in text:
        raise SystemExit("unexpected launcher command")
    launcher.write_text(text.replace(original, checked))
    spec = row / "spec.json"
    spec_data = json.loads(spec.read_text())
    # The deployed publisher currently reads first_progress_s for its smoke timeout.
    spec_data["first_progress_s"] = spec_data["smoke"]["budget_s"]
    note = " Current-boot execution was directed by the operator. The sealed resume guard refuses a changed boot or a changed predecessor-ledger prefix."
    if note not in spec_data["notes"]:
        spec_data["notes"] += note
    spec_data["keep"] = list(dict.fromkeys(spec_data["keep"] + ["resume-source.json", "predecessor-results.jsonl",
                                                              "predecessor-servers", "verify-resume.py"]))
    spec.write_text(json.dumps(spec_data, indent=2) + "\n")
    seal = row / "SOURCE.sha256"
    files = ["job.py", "check_complete.py", "launch.sh", "ak_row_harness.py", "inputs/long50k.txt",
             "verify-resume.py", "resume-source.json", predecessor.name]
    seal.write_text("".join(f"{resume.digest(row / name)}  {name}\n" for name in files))
    print(spec)


if __name__ == "__main__":
    sys.exit(main())
