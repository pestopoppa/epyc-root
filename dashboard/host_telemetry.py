"""Live host hardware telemetry reader for `/api/host_telemetry` (stdlib-only).

Reads Linux `/proc` and `/sys/class/drm` directly so `/machine` always renders
live btop/htop-style CPU, RAM, MI210 GPU, and top-process stats even when the
`:8000` orchestrator API is stopped.
"""
from __future__ import annotations

import copy
import glob
import os
import threading
import time
from collections import deque
from typing import Any

_PREV_CPU: tuple[float, int, int] | None = None
_PREV_CORES: dict[int, tuple[int, int]] = {}
_LOCK = threading.Lock()
_HISTORY: deque[dict[str, Any]] = deque(maxlen=60)
_SAMPLER: threading.Thread | None = None
_CADENCE = 2.5


def _read_text(path: str) -> str | None:
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            return fh.read().strip()
    except OSError:
        return None


def _read_int(path: str) -> int | None:
    raw = _read_text(path)
    if raw is None:
        return None
    try:
        return int(raw)
    except ValueError:
        return None


def _cpu_usage() -> dict[str, Any]:
    global _PREV_CPU
    now = time.monotonic()
    cpus = os.cpu_count() or 1
    load1 = load5 = load15 = None
    running = total_tasks = None
    la = _read_text("/proc/loadavg")
    if la:
        parts = la.split()
        if len(parts) >= 4:
            try:
                load1, load5, load15 = float(parts[0]), float(parts[1]), float(parts[2])
            except ValueError:
                pass
            if "/" in parts[3]:
                r, t = parts[3].split("/", 1)
                try:
                    running, total_tasks = int(r), int(t)
                except ValueError:
                    pass

    pct = None
    per_core: list[float] = []
    stat = _read_text("/proc/stat")
    if stat:
        for line in stat.splitlines():
            parts = line.split()
            if not parts:
                continue
            if parts[0] == "cpu" and len(parts) >= 5:
                vals = [int(x) for x in parts[1:9] if x.isdigit()]
                idle = vals[3] + (vals[4] if len(vals) > 4 else 0)
                total = sum(vals)
                if _PREV_CPU is not None:
                    dt_total = total - _PREV_CPU[1]
                    dt_idle = idle - _PREV_CPU[2]
                    if dt_total > 0:
                        pct = round(max(0.0, min(100.0, 100.0 * (1.0 - dt_idle / dt_total))), 1)
                _PREV_CPU = (now, total, idle)
            elif parts[0].startswith("cpu") and parts[0][3:].isdigit() and len(parts) >= 5:
                idx = int(parts[0][3:])
                vals = [int(x) for x in parts[1:9] if x.isdigit()]
                idle = vals[3] + (vals[4] if len(vals) > 4 else 0)
                total = sum(vals)
                prev = _PREV_CORES.get(idx)
                cpct = 0.0
                if prev is not None:
                    dt_t = total - prev[0]
                    dt_i = idle - prev[1]
                    if dt_t > 0:
                        cpct = round(max(0.0, min(100.0, 100.0 * (1.0 - dt_i / dt_t))), 1)
                _PREV_CORES[idx] = (total, idle)
                per_core.append(cpct)

    return {
        "logical_cpus": cpus,
        "util_pct": pct,
        "per_core_pct": per_core,
        "load1": load1,
        "load5": load5,
        "load15": load15,
        "running_tasks": running,
        "total_tasks": total_tasks,
    }


def _mem_usage() -> dict[str, Any]:
    raw = _read_text("/proc/meminfo") or ""
    kv: dict[str, int] = {}
    for line in raw.splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[0].endswith(":"):
            try:
                kv[parts[0][:-1]] = int(parts[1]) * 1024  # bytes
            except ValueError:
                pass
    total = kv.get("MemTotal")
    avail = kv.get("MemAvailable", kv.get("MemFree"))
    used = (total - avail) if (total is not None and avail is not None) else None
    pct = round(100.0 * used / total, 1) if (used is not None and total) else None
    return {
        "total_bytes": total,
        "available_bytes": avail,
        "used_bytes": used,
        "used_pct": pct,
        "cached_bytes": kv.get("Cached"),
        "swap_total_bytes": kv.get("SwapTotal"),
        "swap_free_bytes": kv.get("SwapFree"),
    }


def _gpu_usage() -> list[dict[str, Any]]:
    gpus: list[dict[str, Any]] = []
    for busy_path in sorted(glob.glob("/sys/class/drm/card*/device/gpu_busy_percent")):
        dev = os.path.dirname(busy_path)
        card = os.path.basename(os.path.dirname(dev))
        busy = _read_int(busy_path)
        vram_used = _read_int(os.path.join(dev, "mem_info_vram_used"))
        vram_total = _read_int(os.path.join(dev, "mem_info_vram_total"))
        vram_pct = round(100.0 * vram_used / vram_total, 1) if (vram_used is not None and vram_total) else None

        temp_c = None
        power_w = None
        for hm in sorted(glob.glob(os.path.join(dev, "hwmon", "hwmon*"))):
            if temp_c is None:
                t = _read_int(os.path.join(hm, "temp1_input"))
                if t is not None:
                    temp_c = round(t / 1000.0, 1)
            if power_w is None:
                p = _read_int(os.path.join(hm, "power1_average")) or _read_int(os.path.join(hm, "power1_input"))
                if p is not None:
                    power_w = round(p / 1_000_000.0, 1)

        gpus.append({
            "card": card,
            "busy_pct": busy,
            "vram_used_bytes": vram_used,
            "vram_total_bytes": vram_total,
            "vram_used_pct": vram_pct,
            "temp_c": temp_c,
            "power_w": power_w,
        })
    return gpus


def _top_processes(limit: int = 10) -> list[dict[str, Any]]:
    procs: list[dict[str, Any]] = []
    try:
        entries = os.listdir("/proc")
    except OSError:
        return procs
    for name in entries:
        if not name.isdigit():
            continue
        status = _read_text(f"/proc/{name}/status")
        if not status:
            continue
        comm = ""
        state = ""
        rss_kb = 0
        threads = 1
        for line in status.splitlines():
            if line.startswith("Name:"):
                comm = line.split(":", 1)[1].strip()
            elif line.startswith("State:"):
                state = line.split(":", 1)[1].strip()[:1]
            elif line.startswith("VmRSS:"):
                parts = line.split()
                if len(parts) >= 2 and parts[1].isdigit():
                    rss_kb = int(parts[1])
            elif line.startswith("Threads:"):
                parts = line.split()
                if len(parts) >= 2 and parts[1].isdigit():
                    threads = int(parts[1])
        if rss_kb <= 0:
            continue
        procs.append({
            "pid": int(name),
            "name": comm,
            "state": state,
            "rss_bytes": rss_kb * 1024,
            "threads": threads,
        })
    procs.sort(key=lambda p: p["rss_bytes"], reverse=True)
    return procs[:limit]


def _sample_locked() -> None:
    """Capture one sample; caller holds _LOCK."""
    snapshot = {
        "schema": "epyc.dashboard.host_telemetry.v1",
        "sampled_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "cpu": _cpu_usage(),
        "memory": _mem_usage(),
        "gpus": _gpu_usage(),
        "top_processes": _top_processes(10),
    }

    _HISTORY.append(snapshot)


def _history_locked() -> dict[str, Any]:
    samples = list(_HISTORY)
    cards = {g["card"] for sample in samples for g in sample["gpus"]}
    gpu_history = {}
    for card in sorted(cards):
        readings = [next((g for g in s["gpus"] if g["card"] == card), {}) for s in samples]
        gpu_history[card] = {
            "busy_pct": [g.get("busy_pct") for g in readings],
            "vram_used_pct": [g.get("vram_used_pct") for g in readings],
        }
    return {
        "max_points": 60,
        "cadence_s": _CADENCE,
        "timestamps": [s["sampled_at"] for s in samples],
        "cpu_pct": [
            s["cpu"].get("util_pct")
            if s["cpu"].get("util_pct") is not None
            else (
                round(min(100.0, 100.0 * s["cpu"]["load1"] / s["cpu"]["logical_cpus"]), 1)
                if s["cpu"].get("load1") is not None and s["cpu"].get("logical_cpus")
                else 0.0
            )
            for s in samples
        ],
        "mem_used_pct": [s["memory"].get("used_pct") for s in samples],
        "gpus": gpu_history,
    }


def _sampler_loop() -> None:
    while True:
        time.sleep(_CADENCE)
        with _LOCK:
            _sample_locked()


def start_background_sampler() -> None:
    """Start the single sampler and capture its initial snapshot."""
    global _SAMPLER
    with _LOCK:
        if _SAMPLER is not None and _SAMPLER.is_alive():
            return
        if not _HISTORY:
            _sample_locked()
        _SAMPLER = threading.Thread(target=_sampler_loop, name="host-telemetry", daemon=True)
        _SAMPLER.start()


def read_host_telemetry() -> dict[str, Any]:
    start_background_sampler()
    with _LOCK:
        snapshot = copy.deepcopy(_HISTORY[-1])
        snapshot["history"] = _history_locked()
        return snapshot
