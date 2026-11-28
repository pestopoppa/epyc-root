#!/usr/bin/env python3
"""Bind a fresh host observation to the operator's current-boot instruction."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path


def read(path):
    return Path(path).read_text().strip()


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--authorization", type=Path, required=True)
    parser.add_argument("--authorization-sha256", required=True)
    parser.add_argument("--health-log", type=Path, required=True)
    parser.add_argument("--tunables-log", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if digest(args.authorization) != args.authorization_sha256:
        raise SystemExit("operator instruction digest changed")
    instruction = json.loads(read(args.authorization))
    boot = read("/proc/sys/kernel/random/boot_id")
    if (instruction.get("operator_directed_current_boot_execution") is not True
            or instruction.get("host_reboot_authorized") is not False
            or hashlib.sha256(boot.encode()).hexdigest() != instruction.get("boot_id_sha256")):
        raise SystemExit("operator instruction does not authorize this boot")
    thp = Path("/sys/kernel/mm/transparent_hugepage")
    cpu = Path("/sys/devices/system/cpu")
    governors = sorted({read(path) for path in cpu.glob("cpu[0-9]*/cpufreq/scaling_governor")})
    state = {"numa_balancing": read("/proc/sys/kernel/numa_balancing"),
             "governors": governors, "thp_enabled": read(thp / "enabled"), "thp_defrag": read(thp / "defrag"),
             "perf_event_paranoid": int(read("/proc/sys/kernel/perf_event_paranoid"))}
    if (state["numa_balancing"] != "0" or governors != ["performance"] or "[always]" not in state["thp_enabled"]
            or "[always]" not in state["thp_defrag"] or state["perf_event_paranoid"] > 1):
        raise SystemExit(f"host tunables failed: {state}")
    kfd = sorted(int(path.name) for path in Path("/sys/class/kfd/kfd/proc").iterdir() if path.name.isdecimal())
    uptime = float(read("/proc/uptime").split()[0])
    receipt = {"schema": "epyc.v11_current_boot_health.v1", "boot_id": boot, "uptime_seconds": uptime,
               "recorded_utc": datetime.now(timezone.utc).isoformat(), "preflight": "AGED_BOOT_OPERATOR_DIRECTED",
               "standard_uptime_preflight_met": uptime < 7 * 24 * 3600, "standing_measurement_policy_amended": False,
               "global_cache_drop_performed": False, "authorization_sha256": args.authorization_sha256,
               "health_log_sha256": digest(args.health_log), "tunables_log_sha256": digest(args.tunables_log),
               "tunables": state, "kfd_pids_at_snapshot": kfd,
               "q2_meminfo": Path("/sys/devices/system/node/node2/meminfo").read_text().splitlines()}
    with args.out.open("x") as stream:
        stream.write(json.dumps(receipt, indent=2) + "\n")
    print(digest(args.out), args.out)


if __name__ == "__main__":
    main()
