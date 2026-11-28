#!/usr/bin/env python3
"""Extract exact sign helpers and grids for the isolated host oracle."""
import hashlib
import re
import sys
from pathlib import Path

PINNED = {
    "c22-ggml-common.h": "3e7a03c2deb30a27c04aaad631ccd38a7c0403b923fdda3dc34356673f1a7a5f",
    "c22-hip.h": "be138df594f9a10417a0783d8fca8a0449e453914fa1f36faf80cad0731ed841",
    "c22-vecdotq.cuh": "2ebb110e60890fd78bb636aaa3c3dcf4437a4e41642324bd175795910ebbc7e6",
    "upstream-hip.h": "a003255d789f6b68fd9971c750ecfe19bf7a074b3f519176e8b4c6b68e18bc4a",
}


def function(source, name):
    marker = re.search(r"^static __device__ __forceinline__ (?:\w+ )+" + name + r"\(", source, re.M)
    if marker is None:
        raise ValueError(f"missing function {name}")
    end = source.index("\n}", marker.start()) + 2
    return source[marker.start():end].replace("__device__ __forceinline__", "inline")


def main(scratch):
    sources = {}
    for name, expected in PINNED.items():
        data = (scratch / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError(f"unexpected source {name}")
        sources[name] = data.decode()
    functions = [
        ("c22-hip.h", "__vsubss4"),
        ("c22-hip.h", "__vsub4"),
        ("c22-hip.h", "__vcmpne4"),
        ("c22-vecdotq.cuh", "unpack_ksigns"),
        ("upstream-hip.h", "ggml_hip_unpack_ksigns_rep"),
        ("upstream-hip.h", "ggml_hip_apply_signs_nz_swar"),
    ]
    header = [
        "using int8x4_t = int8_t __attribute__((ext_vector_type(4)));",
        "using uint8x4_t = uint8_t __attribute__((ext_vector_type(4)));",
        "static inline unsigned __popc(unsigned value) { return __builtin_popcount(value); }",
    ]
    header.extend(function(sources[source], name) for source, name in functions)
    grid_names = ["ksigns_iq2xs", "iq2xxs_grid", "iq2xs_grid", "iq2s_grid", "iq3xxs_grid", "iq3s_grid"]
    for name in grid_names:
        match = re.search(
            r"GGML_TABLE_BEGIN\((\w+), " + name + r", (\d+)\)(.*?)GGML_TABLE_END\(\)",
            sources["c22-ggml-common.h"], re.S,
        )
        if match is None:
            raise ValueError(f"missing grid {name}")
        element, size, values = match.groups()
        count = len(re.findall(r"\b(?:0x[a-fA-F0-9]+|\d+)\b", values))
        if count != int(size):
            raise ValueError(f"wrong C22 grid {name} size {count}")
        header.append(f"constexpr {element} {name}[{size}] = {{{values}}};")
    print("\n\n".join(header))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
