"""Materialize one independently resumable row per matched task comparison."""
from pathlib import Path
from secrets import token_hex
import sys

from prepare import json_write

HERE = Path(__file__).resolve().parent
DATE = "20261128"
SLOTS = (
    ("w66-repair", 1, 1320),
    ("pfxc-summary", 1, 1080),
    ("w66-repair", 2, 1320),
    ("pfxc-summary", 2, 1080),
)
FLAGS = "/mnt/raid0/llm/tmp/compute-flags/bin/rowflow"

if __name__ == "__main__":
    rows = HERE / "rows"
    rows.mkdir(exist_ok=True)
    blind = HERE / "blind-map.json"
    if not blind.exists():
        json_write(blind, {"schedule_ids": [token_hex(7) for _ in range(8)]})
        blind.chmod(0o600)
    sys.path.insert(0, FLAGS)
    from ak_row_harness import alloc_ports

    for case, repeat, estimate in SLOTS:
        pair = f"{case}-{repeat}"
        row_id = f"codexni-ap-w66-preserve-{pair}-{DATE}"
        port, = alloc_ports(row_id, 1)
        stage = rows / pair
        stage.mkdir(exist_ok=True)
        out = HERE / "out" / pair
        launch = stage / "launch.sh"
        min_window = 840 if case == "w66-repair" else 800
        smoke_marker = out / "TERMINAL-smoke.json"
        launch.write_text(f"""#!/bin/bash
set -euo pipefail
umask 077
cd {HERE}
ulimit -c 0
exec /bin/bash {FLAGS}/filler_run15.sh \\
  --id {row_id} --class gpu \\
  --claim-cpus 88-95 --role bench --gpu-quiet exclusive --gpu-threads 88-95 \\
  --min-window {min_window} --port {port} --cmd "/bin/bash {HERE}/guarded_run.sh --pair {pair}" \\
  --complete-cmd "/usr/bin/python3 -I -B {HERE}/check_complete.py {pair}" --stop "{stage}/STOP" --workdir "{HERE}"
""")
        launch.chmod(0o700)
        spec = {
            "schema": "epyc.row.v3", "kind": "compute", "lane": "gpu", "owner": "codexni",
            "id": row_id, "handoff_task": "autopilot-program.md:AP-W66-PRESERVE-QUALITY",
            "regions": "mi210_0,88-95,184-191", "claim_cpus": "88-95", "declared_threads": 8,
            "launcher": str(launch),
            "workdir": str(HERE), "scratch_root": str(HERE), "result_path": str(out / "run/RESULT.json"),
            "result_format": "json", "stop_file": str(stage / "STOP"), "estimate_s": estimate,
            "min_window_s": min_window, "priority_rank": 2,
            "estimate_basis": {
                "provisional": True, "units": 2,
                "reason": "Two independent C22 predecessor rebuilds and natural worker sessions with up to 300 s each, plus GPU startup/cleanup and independent grading. Historical W66 took 39.7 s for seven requests on a pre-existing server. PFXC starts from ~70K archived native tokens.",
                "rebook_from": str(out / "smoke/smoke_measure.json"),
            },
            "ports": [port], "scratch_gb": 2, "first_progress_s": 230,
            "model": "Qwen3.6-35B-A3B-MTP Q8_0 C22 ce6fcbbde with four split f16-KV slots, 131072 tokens per slot, MTP D2, scheduler 0/0",
            "decision_rule": "Natural completion within equal limits. Independently qualify exact-identity W66 repair or strict format plus blinded PFXC substance. Compare accepted work per elapsed hour, native prefill and TTFT, with initial opposite order and at most one reverse per case.",
            "futility": {"rule": "Stop runtime on frozen-input, paired first-wire, native residency or grading infrastructure failure. Stop at pair boundary and preserve both attempts, including truncation and timeout. Both failed arms are inconclusive."},
            "verdict_by": "agent", "requires_quiet_host": True, "resumable": False,
            "smoke_predicate": f"/usr/bin/grep -q '\"ok\": true' {smoke_marker} && "
                        f"[ \"$(stat -c %Y {smoke_marker})\" -ge \"${{FILLER_SMOKE_T0:?}}\" ]",
            "expects_created": [str(smoke_marker)],
            "keep": [f"out/{pair}/*", f"out/{pair}/run/*", f"out/{pair}/smoke/*",
                     "SOURCE.sha256", "protocol.json", "cases.json"],
        }
        json_write(stage / "spec.json", spec)
        from hashlib import sha256
        (stage / "SOURCE.sha256").write_text("".join(
            f"{sha256((stage / name).read_bytes()).hexdigest()}  {name}\n"
            for name in ("launch.sh",)))

