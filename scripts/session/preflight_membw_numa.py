"""NUMA per-node page-cache diagnostics and opt-in POSIX_FADV_DONTNEED helper.

Used by scripts/session/preflight_membw.sh (POST1129-PREFLIGHT-PAGECACHE-GUARD) to:
1. Parse /sys/devices/system/node/node*/meminfo for MemTotal, MemFree, and Inactive(file).
2. Warn when any NUMA node has MemFree < min_free_mib alongside high Inactive(file), which
   under vm.zone_reclaim_mode=0 causes 96T stream allocations to spill onto remote nodes.
3. Reclaim stale file-backed page cache on explicitly specified directories via unprivileged
   os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED) — never touching /proc/sys/vm/drop_caches
   or mutating kernel sysctls.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import pathlib
import re
from typing import Any

_MEMINFO_LINE_RE = re.compile(r"^Node\s+(\d+)\s+([^:]+):\s+(\d+)\s+kB$")

DEFAULT_MIN_FREE_MIB = 4096.0
DEFAULT_HIGH_INACTIVE_FILE_MIB = 16384.0
DEFAULT_RECLAIM_MIN_FILE_MIB = 64.0
# DS41-W-25: MemFree in [4, 32) GiB with >= 32 GiB stale Inactive(file) escapes the
# 4 GiB pressure guard, yet a large --no-mmap load under numactl --interleave=all
# silently lands CPU_REPACK on the one unstarved node (75 pp skew, -15% decode BW).
DEFAULT_NOMMAP_MIN_FREE_MIB = 32768.0
DEFAULT_NOMMAP_HIGH_INACTIVE_FILE_MIB = 32768.0


def parse_node_meminfo_text(text: str) -> dict[str, float]:
    """Parse a single /sys/devices/system/node/nodeN/meminfo file into MiB fields."""
    fields_kb: dict[str, int] = {}
    for line in text.splitlines():
        m = _MEMINFO_LINE_RE.match(line.strip())
        if not m:
            continue
        key = m.group(2).strip()
        val_kb = int(m.group(3))
        fields_kb[key] = val_kb

    def to_mib(k: str) -> float | None:
        return round(fields_kb[k] / 1024.0, 1) if k in fields_kb else None

    return {
        "mem_total_mib": to_mib("MemTotal"),
        "mem_free_mib": to_mib("MemFree"),
        "mem_used_mib": to_mib("MemUsed"),
        "active_file_mib": to_mib("Active(file)"),
        "inactive_file_mib": to_mib("Inactive(file)"),
        "file_pages_mib": to_mib("FilePages"),
    }


def collect_numa_meminfo(sys_node_root: str | pathlib.Path = "/sys/devices/system/node") -> dict[str, dict[str, float]]:
    """Collect per-NUMA-node meminfo across all node*/meminfo entries under sys_node_root."""
    root = pathlib.Path(sys_node_root)
    result: dict[str, dict[str, float]] = {}
    for path_str in sorted(glob.glob(str(root / "node*" / "meminfo"))):
        p = pathlib.Path(path_str)
        node_name = p.parent.name
        try:
            result[node_name] = parse_node_meminfo_text(p.read_text(encoding="utf-8"))
        except OSError:
            continue
    return result


def detect_pagecache_pressure(
    numa_meminfo: dict[str, dict[str, float | None]],
    *,
    min_free_mib: float = DEFAULT_MIN_FREE_MIB,
    high_inactive_file_mib: float = DEFAULT_HIGH_INACTIVE_FILE_MIB,
) -> list[str]:
    """Return diagnostic warnings for any node starved by Inactive(file) page cache."""
    warnings: list[str] = []
    for node_name in sorted(numa_meminfo):
        stats = numa_meminfo[node_name]
        free_mib = stats.get("mem_free_mib")
        inact_mib = stats.get("inactive_file_mib")
        if free_mib is None or inact_mib is None:
            continue
        if free_mib < min_free_mib and inact_mib >= high_inactive_file_mib:
            warnings.append(
                f"PREFLIGHT_WARN_NUMA_PAGECACHE_PRESSURE: {node_name} has MemFree={free_mib:.1f} MiB "
                f"(< {min_free_mib:.0f} MiB) with Inactive(file)={inact_mib:.1f} MiB "
                f"(>= {high_inactive_file_mib:.0f} MiB); under zone_reclaim_mode=0 this can depress "
                f"96T stream bandwidth. Re-run with --reclaim-stale-cache <dir>."
            )
    return warnings


def detect_nommap_interleave_skew(
    numa_meminfo: dict[str, dict[str, float | None]],
    *,
    nommap_min_free_mib: float = DEFAULT_NOMMAP_MIN_FREE_MIB,
    nommap_high_inactive_file_mib: float = DEFAULT_NOMMAP_HIGH_INACTIVE_FILE_MIB,
) -> list[str]:
    """DS41-W-25: warn when a node's free memory cannot absorb its interleave share of a
    large --no-mmap load because stale Inactive(file) is not reclaimed (zone_reclaim_mode=0)."""
    warnings: list[str] = []
    for node_name in sorted(numa_meminfo):
        stats = numa_meminfo[node_name]
        free_mib = stats.get("mem_free_mib")
        inact_mib = stats.get("inactive_file_mib")
        if free_mib is None or inact_mib is None:
            continue
        if free_mib < nommap_min_free_mib and inact_mib >= nommap_high_inactive_file_mib:
            warnings.append(
                f"PREFLIGHT_WARN_NUMA_NOMMAP_INTERLEAVE_SKEW: {node_name} has MemFree={free_mib:.1f} MiB "
                f"(< {nommap_min_free_mib:.0f} MiB) with Inactive(file)={inact_mib:.1f} MiB "
                f"(>= {nommap_high_inactive_file_mib:.0f} MiB); a large --no-mmap load under "
                f"numactl --interleave=all can silently skew CPU_REPACK onto other nodes (DS41-W-25). "
                f"Run --reclaim-stale-cache <dir> before large --no-mmap interleaved runs."
            )
    return warnings


def summarize_numa_meminfo(numa_meminfo: dict[str, dict[str, float | None]]) -> dict[str, float | None]:
    """Return min MemFree and max Inactive(file) across nodes (None if unavailable)."""
    frees = [v["mem_free_mib"] for v in numa_meminfo.values() if v.get("mem_free_mib") is not None]
    inacts = [v["inactive_file_mib"] for v in numa_meminfo.values() if v.get("inactive_file_mib") is not None]
    return {
        "min_node_mem_free_mib": min(frees) if frees else None,
        "max_node_inactive_file_mib": max(inacts) if inacts else None,
    }


def reclaim_stale_cache(
    directories: list[str | pathlib.Path],
    *,
    min_file_mib: float = DEFAULT_RECLAIM_MIN_FILE_MIB,
    fadvise_fn: Any = None,
) -> dict[str, Any]:
    """Invoke POSIX_FADV_DONTNEED on regular files >= min_file_mib under directories."""
    if fadvise_fn is None:
        fadvise_fn = getattr(os, "posix_fadvise", None)
    dontneed = getattr(os, "POSIX_FADV_DONTNEED", 4)
    min_bytes = int(min_file_mib * 1024 * 1024)

    reclaimed_files = 0
    reclaimed_bytes = 0
    errors: list[str] = []
    scanned_dirs: list[str] = []

    for d in directories:
        dp = pathlib.Path(d)
        scanned_dirs.append(str(dp))
        if not dp.exists():
            errors.append(f"missing path: {dp}")
            continue
        candidates = [dp] if dp.is_file() else (p for p in dp.rglob("*") if p.is_file() and not p.is_symlink())
        for fp in candidates:
            try:
                st = fp.stat()
            except OSError as exc:
                errors.append(f"stat {fp}: {exc}")
                continue
            if st.st_size < min_bytes:
                continue
            fd = -1
            try:
                fd = os.open(str(fp), os.O_RDONLY)
                if fadvise_fn is not None:
                    fadvise_fn(fd, 0, 0, dontneed)
                reclaimed_files += 1
                reclaimed_bytes += st.st_size
            except OSError as exc:
                errors.append(f"fadvise {fp}: {exc}")
            finally:
                if fd >= 0:
                    os.close(fd)

    return {
        "directories": scanned_dirs,
        "min_file_mib": min_file_mib,
        "files_advised": reclaimed_files,
        "bytes_advised": reclaimed_bytes,
        "gib_advised": round(reclaimed_bytes / (1024.0 ** 3), 2),
        "errors": errors,
    }


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="NUMA page-cache inspector & POSIX_FADV_DONTNEED helper")
    p.add_argument("--reclaim-dir", action="append", default=[], help="Directory/file to advise POSIX_FADV_DONTNEED")
    p.add_argument("--min-file-mib", type=float, default=DEFAULT_RECLAIM_MIN_FILE_MIB)
    p.add_argument("--sys-node-root", default="/sys/devices/system/node")
    p.add_argument("--nommap-min-free-mib", type=float, default=DEFAULT_NOMMAP_MIN_FREE_MIB)
    p.add_argument("--nommap-high-inactive-file-mib", type=float, default=DEFAULT_NOMMAP_HIGH_INACTIVE_FILE_MIB)
    args = p.parse_args(argv)

    reclaim_report = None
    if args.reclaim_dir:
        reclaim_report = reclaim_stale_cache(args.reclaim_dir, min_file_mib=args.min_file_mib)
    numa_meminfo = collect_numa_meminfo(args.sys_node_root)
    warnings = detect_pagecache_pressure(numa_meminfo) + detect_nommap_interleave_skew(
        numa_meminfo,
        nommap_min_free_mib=args.nommap_min_free_mib,
        nommap_high_inactive_file_mib=args.nommap_high_inactive_file_mib,
    )
    print(json.dumps({
        "reclaim": reclaim_report,
        "numa_meminfo": numa_meminfo,
        **summarize_numa_meminfo(numa_meminfo),
        "warnings": warnings,
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
