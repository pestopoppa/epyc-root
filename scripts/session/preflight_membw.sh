#!/bin/bash
set -euo pipefail
# Fail-closed CPU memory-bandwidth and thermal preflight guard (2026-11-29 era).
#
# Prevents silent BIOS regressions (e.g. DDR5 4800 MT/s + DF channel interleave OFF:
# 36.3 GB/s 1-NUMA / 155.4 GB/s socket) from invalidating CPU benchmarks.
# Replaces hsmp.py (/dev/hsmp absent).
#
# Usage:
#   scripts/session/preflight_membw.sh [--all-quarters] [--out PATH] [--min-node 105] [--min-socket 420] [--max-dimm-c 80] [--reclaim-stale-cache DIR]...

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
STREAM_BIN="${STREAM_BIN:-${REPO_ROOT}/scripts/membw/stream}"
STREAM_SRC="${REPO_ROOT}/scripts/membw/stream.cpp"
OUT_JSON="/mnt/raid0/llm/tmp/preflight-membw-latest.json"
ALL_QUARTERS=0
MIN_NODE_GBS=105
MIN_SOCKET_GBS=420
MAX_DIMM_C=80
GIB=2.0
REPS=8
RECLAIM_DIRS=()

while [[ $# -gt 0 ]]; do
  case "$1" in
    --all-quarters) ALL_QUARTERS=1; shift ;;
    --out) OUT_JSON="$2"; shift 2 ;;
    --min-node) MIN_NODE_GBS="$2"; shift 2 ;;
    --min-socket) MIN_SOCKET_GBS="$2"; shift 2 ;;
    --max-dimm-c) MAX_DIMM_C="$2"; shift 2 ;;
    --gib) GIB="$2"; shift 2 ;;
    --reps) REPS="$2"; shift 2 ;;
    --reclaim-stale-cache) RECLAIM_DIRS+=("$2"); shift 2 ;;
    *) echo "Unknown arg: $1" >&2; exit 2 ;;
  esac
done

RECLAIM_JSON=""
if [[ ${#RECLAIM_DIRS[@]} -gt 0 ]]; then
  RECLAIM_ARGS=()
  for d in "${RECLAIM_DIRS[@]}"; do
    RECLAIM_ARGS+=(--reclaim-dir "$d")
  done
  RECLAIM_JSON="$(python3 "${REPO_ROOT}/scripts/session/preflight_membw_numa.py" "${RECLAIM_ARGS[@]}")"
fi

if [[ ! -x "$STREAM_BIN" ]]; then
  echo "Building $STREAM_BIN from $STREAM_SRC ..." >&2
  g++ -O3 -march=native -fopenmp -o "$STREAM_BIN" "$STREAM_SRC"
fi

run_stream() {
  local nth="$1" cpulist="$2" numactl_arg="$3"
  if [[ -n "$numactl_arg" ]]; then
    OMP_NUM_THREADS="$nth" OMP_PROC_BIND=spread OMP_PLACES=cores OMP_WAIT_POLICY=active \
      taskset -c "$cpulist" numactl $numactl_arg "$STREAM_BIN" "$GIB" "$REPS" 0
  else
    OMP_NUM_THREADS="$nth" OMP_PROC_BIND=spread OMP_PLACES=cores OMP_WAIT_POLICY=active \
      taskset -c "$cpulist" "$STREAM_BIN" "$GIB" "$REPS" 0
  fi
}

parse_metric() {
  local txt="$1" key="$2"
  printf '%s\n' "$txt" | awk -v k="$key" '$1 == k { print $2; exit }'
}

# 1. Measure 1-NUMA node (q0, 24T) and optionally q1..q3
Q0_OUT="$(run_stream 24 0-23 "--membind=0")"
Q0_READ="$(parse_metric "$Q0_OUT" "read-sum")"
Q0_GEMV="$(parse_metric "$Q0_OUT" "gemv-2560")"
Q0_TRIAD="$(parse_metric "$Q0_OUT" "triad")"

Q1_READ=""; Q2_READ=""; Q3_READ=""
if [[ "$ALL_QUARTERS" == "1" ]]; then
  Q1_READ="$(parse_metric "$(run_stream 24 24-47 "--membind=1")" "read-sum")"
  Q2_READ="$(parse_metric "$(run_stream 24 48-71 "--membind=2")" "read-sum")"
  Q3_READ="$(parse_metric "$(run_stream 24 72-95 "--membind=3")" "read-sum")"
fi

# 2. Measure whole socket (96T local first-touch; avoids --interleave=all IF-hop variance).
#    Retry once after 1s if cold C-state wake dips on first pass (real BIOS defect is ~155 GB/s << 420).
SOCK_OUT="$(run_stream 96 0-95 "")"
SOCK_READ="$(parse_metric "$SOCK_OUT" "read-sum")"
if awk "BEGIN{exit !(${SOCK_READ:-0} < ${MIN_SOCKET_GBS})}"; then
  sleep 1
  SOCK_OUT="$(run_stream 96 0-95 "")"
  SOCK_READ="$(parse_metric "$SOCK_OUT" "read-sum")"
fi
SOCK_GEMV="$(parse_metric "$SOCK_OUT" "gemv-2560")"
SOCK_TRIAD="$(parse_metric "$SOCK_OUT" "triad")"

# 3. Collect thermal telemetry (CPU k10temp, GPU amdgpu, and any exposed DIMM/SPD/IPMI sensors),
#    per-NUMA-node meminfo (MemFree / Inactive(file)), and evaluate pass/fail cleanly in Python.
PYTHONPATH="${REPO_ROOT}:${PYTHONPATH:-}" RECLAIM_JSON="$RECLAIM_JSON" \
python3 - "$OUT_JSON" "$MIN_NODE_GBS" "$MIN_SOCKET_GBS" "$MAX_DIMM_C" \
  "$Q0_READ" "$Q0_GEMV" "$Q0_TRIAD" "$Q1_READ" "$Q2_READ" "$Q3_READ" \
  "$SOCK_READ" "$SOCK_GEMV" "$SOCK_TRIAD" <<'PY'
import datetime, glob, json, os, pathlib, shutil, subprocess, sys
from scripts.session.preflight_membw_numa import (
    collect_numa_meminfo,
    detect_nommap_interleave_skew,
    detect_pagecache_pressure,
    summarize_numa_meminfo,
)

(out_path, min_node, min_sock, max_dimm_c,
 q0_r, q0_g, q0_t, q1_r, q2_r, q3_r,
 s_r, s_g, s_t) = sys.argv[1:]

min_node = float(min_node)
min_sock = float(min_sock)
max_dimm_c = float(max_dimm_c)

def f_or_none(x):
    return float(x) if x else None

thermals = {"hwmon": {}, "dimm_temps_c": {}, "dimm_sensor_note": None}
for hdir in sorted(glob.glob("/sys/class/hwmon/hwmon*")):
    name_p = pathlib.Path(hdir) / "name"
    if not name_p.is_file():
        continue
    name = name_p.read_text().strip()
    readings = {}
    for inp in sorted(glob.glob(f"{hdir}/temp*_input")):
        base = inp[:-6]
        lbl_p = pathlib.Path(f"{base}_label")
        lbl = lbl_p.read_text().strip() if lbl_p.is_file() else pathlib.Path(base).name
        try:
            val_c = int(pathlib.Path(inp).read_text().strip()) / 1000.0
            readings[lbl] = round(val_c, 1)
            if any(k in name.lower() or k in lbl.lower() for k in ("dimm", "spd", "ddr")):
                thermals["dimm_temps_c"][f"{name}:{lbl}"] = round(val_c, 1)
        except Exception:
            pass
    if readings:
        thermals["hwmon"][f"{pathlib.Path(hdir).name}:{name}"] = readings

if not thermals["dimm_temps_c"]:
    if shutil.which("ipmitool") and os.path.exists("/dev/ipmi0"):
        r = subprocess.run(["ipmitool", "sdr", "type", "Temperature"], capture_output=True, text=True, timeout=10)
        for line in r.stdout.splitlines():
            if "DIMM" in line.upper():
                parts = [p.strip() for p in line.split("|")]
                if len(parts) >= 5 and "degrees" in parts[4].lower():
                    try:
                        thermals["dimm_temps_c"][parts[0]] = float(parts[4].split()[0])
                    except Exception:
                        pass
    if not thermals["dimm_temps_c"]:
        thermals["dimm_sensor_note"] = (
            "No DIMM/SPD5118/IPMI sensors exposed inside container; monitor host DIMMA~F "
            "(44-45C idle; 85C alarm) on host during sustained DDR5-5600 load."
        )

q0_val = f_or_none(q0_r) or 0.0
sock_val = f_or_none(s_r) or 0.0
failures = []
if q0_val < min_node:
    failures.append(f"PREFLIGHT_FAIL_MEMBW_NODE: q0 read-sum {q0_val:.1f} GB/s < {min_node:.1f} GB/s floor")
if sock_val < min_sock:
    failures.append(f"PREFLIGHT_FAIL_MEMBW_SOCKET: 96T read-sum {sock_val:.1f} GB/s < {min_sock:.1f} GB/s floor")
for k, v in thermals["dimm_temps_c"].items():
    if v >= max_dimm_c:
        failures.append(f"PREFLIGHT_FAIL_DIMM_THERMAL: {k} = {v:.1f}C >= {max_dimm_c:.1f}C limit (85C alarm)")

numa_meminfo = collect_numa_meminfo()
warnings = detect_pagecache_pressure(numa_meminfo) + detect_nommap_interleave_skew(numa_meminfo)
numa_summary = summarize_numa_meminfo(numa_meminfo)
reclaim_raw = os.environ.get("RECLAIM_JSON", "").strip()
reclaim_info = json.loads(reclaim_raw).get("reclaim") if reclaim_raw else None

rec = {
    "schema": "epyc.preflight_membw.v1",
    "era": "post-2026-11-29-ddr5-5600-df-interleave-on",
    "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "uptime_s": float(pathlib.Path("/proc/uptime").read_text().split()[0]),
    "thresholds": {
        "min_node_gbs": min_node,
        "min_socket_gbs": min_sock,
        "max_dimm_c": max_dimm_c,
    },
    "measured_gbs": {
        "q0_24t_read_sum": q0_val,
        "q0_24t_gemv_2560": f_or_none(q0_g),
        "q0_24t_triad": f_or_none(q0_t),
        "q1_24t_read_sum": f_or_none(q1_r),
        "q2_24t_read_sum": f_or_none(q2_r),
        "q3_24t_read_sum": f_or_none(q3_r),
        "socket_96t_read_sum": sock_val,
        "socket_96t_gemv_2560": f_or_none(s_g),
        "socket_96t_triad": f_or_none(s_t),
    },
    "numa_meminfo": numa_meminfo,
    "min_node_mem_free_mib": numa_summary["min_node_mem_free_mib"],
    "max_node_inactive_file_mib": numa_summary["max_node_inactive_file_mib"],
    "pagecache_reclaim": reclaim_info,
    "thermals": thermals,
    "warnings": warnings,
    "status": "PASS" if not failures else "FAIL",
    "failures": failures,
}

out = pathlib.Path(out_path)
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(rec, indent=2) + "\n")
print(json.dumps(rec, indent=2))
sys.exit(0 if not failures else 1)
PY
