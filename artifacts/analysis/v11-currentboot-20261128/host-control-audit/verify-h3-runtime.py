#!/usr/bin/env python3
"""Verify the resumed visit's C18 binaries and sealed model/template file identities."""

import hashlib
import json
from pathlib import Path

STORE = Path("/mnt/raid0/llm/kernels/builds/cpu-20261122-74c18e2d8-c18")
BINARIES = (
    "llama-server", "llama-tokenize", "libggml-base.so.0.16.0", "libggml-cpu.so.0.16.0",
    "libggml.so.0.16.0", "libllama-common.so.0.0.10682", "libllama-server-impl.so", "libllama.so.0.0.10682",
)
STAT_KEYS = ("device", "inode", "size", "mtime_ns", "ctime_ns")
STAT_FIELDS = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")

manifest = {line.split()[1]: line.split()[0] for line in (STORE / "SHA256SUMS.c18").read_text().splitlines()}
for binary in BINARIES:
    rel = f"bin/{binary}"
    with (STORE / rel).open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != manifest[rel]:
            raise SystemExit(f"C18 artifact changed: {rel}")

pins = json.loads(Path(__file__).with_name("input-pins.json").read_text())
for path, entry in pins["files"].items():
    actual = Path(path).stat()
    if any(getattr(actual, field) != entry[key] for key, field in zip(STAT_KEYS, STAT_FIELDS, strict=True)):
        raise SystemExit(f"legacy H3 input no longer matches its stat-to-hash pin: {path}")
