"""Compile-only gfx90a probe checks; no GPU executable is ever launched."""

import os
from pathlib import Path
import re
import subprocess

import pytest


ROOT = Path(__file__).resolve().parents[1]
HEADER = ROOT / "scripts/autokernel/wave64_s_memrealtime_probe.hpp"
HIPCC = Path("/opt/rocm/bin/hipcc")
PIN = ["nice", "-n", "19", "taskset", "-c", "20-23"]


def run(command):
    result = subprocess.run(
        PIN + [str(arg) for arg in command],
        env={**os.environ, "HIP_VISIBLE_DEVICES": "-1"},
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    return result


HIP_SOURCE = r"""
#include "scripts/autokernel/wave64_s_memrealtime_probe.hpp"
extern "C" __global__ void probe(akx_wave64::Record* records, uint64_t slots,
                               uint32_t capacity) {
    uint32_t cursor = 0;
    uint64_t start = akx_wave64::clock_now();
    akx_wave64::stamp(records, slots, capacity, cursor, 3, start);
    start = akx_wave64::clock_now();
    akx_wave64::stamp(records, slots, capacity, cursor, 4, start);
}
extern "C" __global__ void empty(akx_wave64::Record*, uint64_t, uint32_t) {}
"""


@pytest.mark.parametrize("enabled", [0, 1])
def test_real_gfx90a_compile_and_resources(tmp_path, enabled):
    assert HIPCC.is_file(), "The real ROCm compiler is required for this gate"
    assert "__shared__" not in HEADER.read_text()
    source = tmp_path / "probe.hip"
    source.write_text(HIP_SOURCE)
    common = [
        HIPCC, "--offload-arch=gfx90a", "-O2", "-std=c++17", "-I", ROOT,
        f"-DAKX_WAVE64_PROBE_ENABLE={enabled}", source,
    ]
    obj = tmp_path / "probe.o"
    run([*common, "-c", "-o", obj])
    assert obj.stat().st_size > 0
    assembly = tmp_path / "probe.s"
    run([*common, "--cuda-device-only", "-S", "-o", assembly])
    text = assembly.read_text()
    lds = re.findall(r"\.amdhsa_group_segment_fixed_size\s+(\d+)", text)
    assert len(lds) == 2 and set(lds) == {"0"}
    assert not re.search(r"\bds_(?:read|write|bpermute|permute)", text)
    if enabled:
        assert re.search(r"\bs_memrealtime\s", text)
    else:
        assert "s_memrealtime" not in text

        def instructions(name):
            body = text.split(f"{name}:", 1)[1].split(".Lfunc_end", 1)[0]
            return [
                line.split(";", 1)[0].strip()
                for line in body.splitlines()
                if re.match(r"\s+[sv]_[a-z]", line)
            ]

        assert instructions("probe") == instructions("empty") == ["s_endpgm"]


HOST_SOURCE = r"""
#include "scripts/autokernel/wave64_s_memrealtime_probe.hpp"
#include <cassert>
#include <limits>
#include <set>
#include <vector>
using namespace akx_wave64;
int main() {
    assert(clock_now() == 0);
    const Dim3 grid{2, 3, 2};
    for (Dim3 block : {Dim3{64,4,1}, Dim3{32,4,2}, Dim3{16,8,2},
                       Dim3{128,2,1}, Dim3{17,3,3}}) {
        const uint64_t waves = waves_per_block(block);
        const uint64_t total_waves = waves * grid.x * grid.y * grid.z;
        std::set<uint64_t> leaders;
        for (uint32_t capacity : {0u, 1u, 3u}) {
            const uint64_t slots = total_waves * capacity;
            const Record sentinel{99, 99, 99, 99};
            std::vector<Record> storage(slots + 2, sentinel);
            for (uint32_t bz = 0; bz < grid.z; ++bz)
            for (uint32_t by = 0; by < grid.y; ++by)
            for (uint32_t bx = 0; bx < grid.x; ++bx)
            for (uint32_t tz = 0; tz < block.z; ++tz)
            for (uint32_t ty = 0; ty < block.y; ++ty)
            for (uint32_t tx = 0; tx < block.x; ++tx) {
                const uint64_t tid = linear_id({tx,ty,tz}, block);
                const uint32_t wave = tid >> 6, lane = tid & 63;
                const uint64_t bid = linear_id({bx,by,bz}, grid);
                const uint64_t global_wave = bid * waves + wave;
                if (capacity == 0 && lane == 0)
                    assert(leaders.insert(global_wave).second);
                uint32_t cursor = 0;
                for (uint32_t stage = 0; stage < capacity + 4; ++stage) {
                    write_stamp(storage.data() + 1, slots, capacity, cursor,
                                global_wave, wave, lane, stage, 10, 20);
                    assert(cursor <= capacity);
                    if (lane == 0 && stage < capacity) {
                        const uint64_t idx = global_wave * capacity + stage;
                        assert(idx < slots);
                        const Record& r = storage[idx + 1];
                        assert(r.t_start == 10 && r.t_end == 20);
                        assert(r.wave_id == wave && r.stage_id == stage);
                    }
                }
            }
            assert(storage.front().t_start == 99 && storage.back().t_start == 99);
            for (uint64_t idx = 0; idx < slots; ++idx) {
                assert(storage[idx + 1].t_start == 10);
                assert(storage[idx + 1].stage_id == idx % capacity);
            }
        }
        assert(leaders.size() == total_waves);
    }
    Record records[3] = {{99,99,99,99}, {99,99,99,99}, {99,99,99,99}};
    uint32_t cursor = 0;
    write_stamp(records + 1, 1, 3, cursor, 0, 0, 1, 7, 1, 2);
    assert(records[1].t_start == 99);  // Non-leader cannot write.
    cursor = 0;
    write_stamp(records + 1, 1, 3, cursor, 0, 0, 0, 7, 1, 2);
    write_stamp(records + 1, 1, 3, cursor, 0, 0, 0, 8, 3, 4);
    assert(records[1].t_start == 1 && records[1].stage_id == 7);
    assert(records[0].t_start == 99 && records[2].t_start == 99);
    for (uint64_t global : {uint64_t(1), std::numeric_limits<uint64_t>::max()}) {
        cursor = 0;
        write_stamp(records + 1, 1, 3, cursor, global, 0, 0, 9, 8, 8);
        assert(records[1].t_start == 1);
    }
    cursor = std::numeric_limits<uint32_t>::max();
    write_stamp(records, 3, cursor, cursor, 0, 0, 0, 0, 0, 0);
    assert(cursor == std::numeric_limits<uint32_t>::max());
    cursor = 0;
    write_stamp(nullptr, 3, 3, cursor, 0, 0, 0, 0, 0, 0);
    write_stamp(records, 0, 3, cursor, 0, 0, 0, 0, 0, 0);
    assert(linear_id({1, 2, 3}, {0xffffffffu, 4, 5}) ==
           1 + uint64_t(0xffffffffu) * 14);
}
"""


def test_compiled_host_indexing_and_bounded_writes(tmp_path):
    source = tmp_path / "probe.cpp"
    source.write_text(HOST_SOURCE)
    executable = tmp_path / "host_probe"
    run(["c++", "-std=c++17", "-O2", "-I", ROOT, source, "-o", executable])
    run([executable])  # Plain CPU executable, compiled without HIP.


def test_stage3_links_header():
    runbook = (ROOT / "docs/guides/kernel-performance-runbook.md").read_text()
    stage3 = runbook.split("- [x] Stage 3:", 1)[1].split("- [x] Stage 4a", 1)[0]
    assert "scripts/autokernel/wave64_s_memrealtime_probe.hpp" in stage3
    assert "../../scripts/autokernel/wave64_s_memrealtime_probe.hpp)" in stage3
