#!/usr/bin/env python3
"""Inventory GGUF metadata and tensor directories without reading weight payloads."""
import hashlib
import json
import re
import struct
import subprocess
import sys
from collections import Counter
from pathlib import Path

LLM = Path("/mnt/raid0/llm")
MODELS = LLM / "models"
GGUF_QUANT_SCOPES = {"IQ2_XXS", "IQ2_XS", "IQ2_S", "IQ3_XXS", "IQ3_S"}
C22 = "b1e1864cb6e9f8a012b0be422e6c72ab477ded62"
FIXED_KV_WIDTH = {0: 1, 1: 1, 2: 2, 3: 2, 4: 4, 5: 4, 6: 4, 7: 1, 10: 8, 11: 8, 12: 8}


def ggml_types():
    text = subprocess.check_output([
        "git", "-C", str(LLM / "llama.cpp-experimental"), "show", f"{C22}:ggml/include/ggml.h"
    ])
    enum = text.split(b"enum ggml_type {", 1)[1].split(b"};", 1)[0].decode()
    return {int(value): name for name, value in re.findall(r"GGML_TYPE_(\w+)\s*=\s*(\d+),", enum)}


def unpack(stream, layout):
    return struct.unpack("<" + layout, stream.read(struct.calcsize("<" + layout)))


def string(stream, want):
    size, = unpack(stream, "Q")
    if want:
        if size >= (1 << 20):
            raise ValueError(f"GGUF name out of range: {size}")
        return stream.read(size).decode("utf-8")
    stream.seek(size, 1)


def skip_value(stream, kind):
    if kind in FIXED_KV_WIDTH:
        stream.seek(FIXED_KV_WIDTH[kind], 1)
    elif kind == 8:
        string(stream, False)
    elif kind == 9:
        item_type, size = unpack(stream, "IQ")
        if item_type in FIXED_KV_WIDTH:
            stream.seek(size * FIXED_KV_WIDTH[item_type], 1)
        else:
            for _ in range(size):
                skip_value(stream, item_type)
    else:
        raise ValueError(f"unknown GGUF key-value type {kind}")


def manifest(path, names_by_type):
    with path.open("rb") as stream:
        magic, version, num_tensors, num_keys = unpack(stream, "4sIQQ")
        assert magic == b"GGUF" and version == 3
        for _ in range(num_keys):
            string(stream, False)
            kind, = unpack(stream, "I")
            skip_value(stream, kind)
        entries = []
        for _ in range(num_tensors):
            name = string(stream, True)
            rank, = unpack(stream, "I")
            assert 1 <= rank <= 4
            shape = unpack(stream, "Q" * rank)
            code, offset = unpack(stream, "IQ")
            entries.append({
                "name": name, "shape": shape, "type_code": code,
                "type": names_by_type.get(code, f"UNKNOWN_{code}"), "offset": offset,
            })
        end = stream.tell()
        assert end < path.stat().st_size
        # Checksum only the already-parsed prefix; the tensor data starts after it.
        stream.seek(0)
        prefix_sha = hashlib.sha256()
        left = end
        while left:
            chunk = stream.read(min(left, 1 << 20))
            if not chunk:
                raise EOFError(f"short GGUF prefix: {path}")
            prefix_sha.update(chunk)
            left -= len(chunk)

    sidecar = path.with_name(path.name + ".sha256")
    return {
        "file": str(path), "size_bytes": path.stat().st_size, "gguf_version": version,
        "metadata_and_tensor_directory_prefix_bytes": end, "prefix_sha256": prefix_sha.hexdigest(),
        "stored_full_file_sha256_sidecar": sidecar.read_text().split()[0] if sidecar.is_file() else None,
        "num_metadata_keys": num_keys, "num_tensors": num_tensors,
    }, entries


def main(destination):
    q38fn_dir = MODELS / "unsloth/Qwen3.8-Flash-Next-GGUF"
    q38fn = sorted((q38fn_dir / "UD-IQ4_XS").glob("*.gguf"))
    assert len(q38fn) == 3
    vl_dir = MODELS / "lmstudio-community/Qwen3-VL-30B-A3B-Instruct-GGUF"
    bolt_dir = MODELS / "nvidia/NVIDIA-Nemotron-3.5-Bolt-74B-A9B-24GB-GGUF"
    groups = {
        "27B MI210 target": [MODELS / "Qwen3.8-27B-Q8_0.gguf"],
        "27B MI210 DFlash2 drafter": [MODELS / "Qwen3.8-27B-DFlash2-Q8_0.gguf"],
        "A3B Q8_0 target and self-MTP": [MODELS / "Qwen3.6-35B-A3B-MTP-Q8_0.gguf"],
        "Q38FN CPU target": q38fn,
        "Q38FN CPU draft": [q38fn_dir / "MTP/mtp-Qwen3.8-Flash-Next-shared-Q8_0.gguf"],
        "VL30B CPU text target": [vl_dir / "Qwen3-VL-30B-A3B-Instruct-Q4_K_M.gguf"],
        "VL30B projector sibling, no captured execution": [vl_dir / "mmproj-Qwen3-VL-30B-A3B-Instruct-F16.gguf"],
        "Bolt historical alternate": [bolt_dir / "NVIDIA-Nemotron-3.5-Bolt-74B-A9B-24GB.gguf"],
    }
    names_by_type = ggml_types()
    result = {}
    tsv = destination / "tensor-directory.tsv"
    with tsv.open("w") as output:
        print("model\tshard\ttensor\tquant_code\tquant_type\tne\tdata_offset", file=output)
        for group, files in groups.items():
            headers = []
            counts = Counter()
            names = set()
            eligible = []
            for shard, file in enumerate(files, 1):
                header, entries = manifest(file, names_by_type)
                headers.append(header)
                for entry in entries:
                    name, kind = entry["name"], entry["type"]
                    shape = ",".join(map(str, entry["shape"]))
                    assert name not in names
                    names.add(name)
                    counts[kind] += 1
                    if kind in GGUF_QUANT_SCOPES:
                        eligible.append(entry)
                    print(group, shard, name, entry["type_code"], kind, shape, entry["offset"],
                          sep="\t", file=output)
            result[group] = {
                "headers": headers, "type_counts": dict(sorted(counts.items())),
                "iq2_iq3_storage_type_counts": {k: counts[k] for k in sorted(GGUF_QUANT_SCOPES)},
                "iq2_iq3_tensors": eligible,
            }
    evidence = {
        "scope": "GGUF metadata and full per-tensor directory only. Bytes past the directory were never read.",
        "tensor_directory_sha256": hashlib.sha256(tsv.read_bytes()).hexdigest(),
        "models": result,
    }
    (destination / "tensor-inventory.json").write_text(json.dumps(evidence, indent=2) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
