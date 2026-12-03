"""Unit tests for NUMA per-node meminfo parsing, pressure warnings, and POSIX_FADV_DONTNEED."""

from __future__ import annotations

import os
import pathlib

from scripts.session.preflight_membw_numa import (
    collect_numa_meminfo,
    detect_nommap_interleave_skew,
    detect_pagecache_pressure,
    main,
    parse_node_meminfo_text,
    reclaim_stale_cache,
    summarize_numa_meminfo,
)

SAMPLE_NODE2_STARVED = """\
Node 2 MemTotal:       296394752 kB
Node 2 MemFree:          610304 kB
Node 2 MemUsed:        295784448 kB
Node 2 Active(file):     123456 kB
Node 2 Inactive(file): 161480704 kB
Node 2 FilePages:      161604160 kB
"""

SAMPLE_NODE0_HEALTHY = """\
Node 0 MemTotal:       296394752 kB
Node 0 MemFree:        250000000 kB
Node 0 MemUsed:         46394752 kB
Node 0 Active(file):     102400 kB
Node 0 Inactive(file):  1048576 kB
Node 0 FilePages:       1150976 kB
"""


def test_parse_node_meminfo_text() -> None:
    parsed = parse_node_meminfo_text(SAMPLE_NODE2_STARVED)
    assert parsed["mem_free_mib"] == 596.0
    assert parsed["inactive_file_mib"] == 157696.0
    assert parsed["mem_total_mib"] == 289448.0


def test_collect_and_detect_pagecache_pressure(tmp_path: pathlib.Path) -> None:
    (tmp_path / "node0").mkdir()
    (tmp_path / "node2").mkdir()
    (tmp_path / "node0" / "meminfo").write_text(SAMPLE_NODE0_HEALTHY, encoding="utf-8")
    (tmp_path / "node2" / "meminfo").write_text(SAMPLE_NODE2_STARVED, encoding="utf-8")

    meminfo = collect_numa_meminfo(tmp_path)
    assert set(meminfo.keys()) == {"node0", "node2"}

    warnings = detect_pagecache_pressure(meminfo)
    assert len(warnings) == 1
    assert "PREFLIGHT_WARN_NUMA_PAGECACHE_PRESSURE" in warnings[0]
    assert "node2" in warnings[0]
    assert "--reclaim-stale-cache" in warnings[0]

    # Healthy-only nodes trigger zero warnings
    assert detect_pagecache_pressure({"node0": meminfo["node0"]}) == []


def test_reclaim_stale_cache_invokes_fadvise_on_large_files_only(tmp_path: pathlib.Path) -> None:
    small = tmp_path / "tiny.bin"
    large = tmp_path / "model.gguf"
    small.write_bytes(b"a" * 1024)
    large.write_bytes(b"b" * (2 * 1024 * 1024))

    calls: list[tuple[int, int, int, int]] = []

    def fake_fadvise(fd: int, offset: int, length: int, advice: int) -> None:
        calls.append((fd, offset, length, advice))

    report = reclaim_stale_cache([tmp_path], min_file_mib=1.0, fadvise_fn=fake_fadvise)
    assert report["files_advised"] == 1
    assert report["bytes_advised"] == 2 * 1024 * 1024
    assert report["errors"] == []
    assert len(calls) == 1
    assert calls[0][1:] == (0, 0, getattr(os, "POSIX_FADV_DONTNEED", 4))


def _node(free_gib: float, inact_gib: float) -> dict[str, float]:
    return {"mem_free_mib": free_gib * 1024.0, "inactive_file_mib": inact_gib * 1024.0}


def test_ds41_w25_mid_free_high_inactive_warns_skew_but_not_pressure() -> None:
    meminfo = {
        "node0": _node(8.0, 200.0),
        "node1": _node(14.0, 128.0),
        "node2": _node(11.0, 160.0),
        "node3": _node(120.0, 20.0),
    }
    assert detect_pagecache_pressure(meminfo) == []  # legacy guard blind here
    warns = detect_nommap_interleave_skew(meminfo)
    assert len(warns) == 3
    assert all("PREFLIGHT_WARN_NUMA_NOMMAP_INTERLEAVE_SKEW" in w for w in warns)
    assert all("--reclaim-stale-cache" in w for w in warns)
    assert [w.split()[1] for w in warns] == ["node0", "node1", "node2"]
    summary = summarize_numa_meminfo(meminfo)
    assert summary == {"min_node_mem_free_mib": 8192.0, "max_node_inactive_file_mib": 204800.0}


def test_clean_free_at_or_above_32gib_no_skew_warning() -> None:
    meminfo = {f"node{i}": _node(32.0 + i, 200.0) for i in range(4)}
    assert detect_nommap_interleave_skew(meminfo) == []
    assert detect_pagecache_pressure(meminfo) == []
    # low free but small stale cache is not the DS41-W-25 pattern
    assert detect_nommap_interleave_skew({"node0": _node(8.0, 16.0)}) == []


def test_skew_threshold_configurable() -> None:
    meminfo = {"node0": _node(40.0, 64.0)}
    assert detect_nommap_interleave_skew(meminfo) == []
    assert len(detect_nommap_interleave_skew(meminfo, nommap_min_free_mib=65536.0)) == 1


def test_main_json_reports_summary_and_skew(tmp_path: pathlib.Path, capsys) -> None:
    import json

    (tmp_path / "node0").mkdir()
    (tmp_path / "node0" / "meminfo").write_text(
        "Node 0 MemFree:        10485760 kB\nNode 0 Inactive(file): 167772160 kB\n", encoding="utf-8"
    )
    assert main(["--sys-node-root", str(tmp_path)]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["min_node_mem_free_mib"] == 10240.0
    assert out["max_node_inactive_file_mib"] == 163840.0
    assert any("NOMMAP_INTERLEAVE_SKEW" in w for w in out["warnings"])
