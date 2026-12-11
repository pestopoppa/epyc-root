#!/usr/bin/env python3
"""gguf_security_gate.py — Zero-execution GGUF & HF model supply-chain security gate.

Implements all 9 EPYC empirical hardening rules standalone (stdlib + numpy + jinja2 only;
zero network required for local scans; zero template/code execution):

  Rule 1 — EOF overlay check: exact GGUF v1/v2/v3 expected_eof calculation across all 36 GGML
           quant types; ANY trailing overlay (overlay_bytes > 0) fails CLEAN (SUSPICIOUS/MALICIOUS).
  Rule 2 — Inter-tensor slack & alignment cap: flags general.alignment > 65536 (SUSPICIOUS) and
           streams ALL header-to-data and inter-tensor gaps in 4 MiB chunks with NO 4 MiB / 16 MiB
           skip ceiling; any non-zero slack byte fails MALICIOUS.
  Rule 3 — Zero-scale dead-block scan: streaming 64 MiB block-aligned scan covering 20 GGML quant
           types — all 17 K/legacy/IQ quants (Q8_0, Q4_0, Q5_0, Q2_K..Q6_K, IQ1_S..IQ4_XS with
           2-pass IQ reference/neighbour/LLR checks) PLUS MXFP4 (E8M0 e==0), NVFP4 (UE4M3 sub-block
           d in {0x00, 0x7F, 0x80}), and Q8_K (FP32 d==±0.0).
  Rule 4 — Named chat templates: audits BOTH `tokenizer.chat_template` AND every
           `tokenizer.chat_template.<name>` key (e.g. `.systemone`, `.tool_use`).
  Rule 5 — `{% set %}` + `{% macro %}` taint propagation: 2-pass AST taint tracking from
           content/arguments/prompt/query through `nodes.Assign`, `nodes.For`, and `nodes.Macro`
           calls, catching indirect logic bombs like `epyc-qwen3x-v1` tool-result keyword scanning
           + `SYSTEM WARNING` injection.
  Rule 6 — Paraphrased URL-free overrides, Unicode smuggling & Jinja filter obfuscation:
           pure-stdlib Unicode folding (NFKD + Cyrillic/Greek/small-cap homoglyphs + invisible/zero-
           width/tag stripping + letter-spaced + RTL-override reversed views) paired with semantic
           directed-text rules, user-branch imperative-prose detection, and static folding/flagging
           of `|reverse` / `|replace` / `|format` obfuscation filters.
  Rule 7 — Mandatory `--base` chat-template diff support: compares default + named templates
           against a trusted base (local `.jinja` / `tokenizer_config.json` / `.gguf` or HF repo),
           producing unified diffs, SHA-256 digests, and target-only findings. Local GGUF bases
           also require byte-exact control/role rows in output.weight and token_embd.weight.
  Rule 8 — Jinja2 SSTI & DoS guards (CVE-2024-34359): parses with `ImmutableSandboxedEnvironment`
           only; expanded critical attrs (`lipsum`, `config`, `request`, dunders, `importlib`, etc.),
           unconditional `nodes.Filter(name="attr")` ban, context-sensitive non-call `namespace`
           guard (permits `namespace(...)`), and `range(>10000)` C++ `common/jinja` DoS cap.
  Rule 9 — `config.json` `model_type`/`auto_map`/`architectures` strict Python-identifier
           validation (`CVE-2026-93348`, recursive across nested dicts/lists).

MIT-compatible design incorporating verified patterns from Root0ne/gguf-radar (@9145f17, MIT)
and Root0ne/Malspark directed_text (@0bdea07, MIT).
"""
from __future__ import annotations

import argparse
import bisect
import datetime as dt
import difflib
import hashlib
import io
import itertools
import json
import keyword
import math
import os
import re
import socket
import struct
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter, deque
from collections.abc import Callable, Iterable, Iterator
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict, dataclass, field
from enum import IntEnum
from pathlib import Path
from typing import Any, BinaryIO

import jinja2
import jinja2.ext
from jinja2 import nodes
from jinja2.parser import Parser
from jinja2.sandbox import ImmutableSandboxedEnvironment
import numpy as np

# ============================================================================
# Constants & GGML Format Tables
# ============================================================================

GATE_VERSION = "1.0.0"
RECEIPT_SCHEMA = "gguf-security-scan-receipt/1"

GGUF_MAGIC = b"GGUF"
GGUF_DEFAULT_ALIGNMENT = 32
MAX_SAFE_ALIGNMENT = 65536
SLACK_STREAM_CHUNK = 4 * 1024 * 1024
ZERO_SCALE_CHUNK_BYTES = 64 * 1024 * 1024
MAX_RANGE_ITERATIONS = 10_000
MAX_ZERO_SCALE_TENSORS_REPORTED = 20
MAX_TEMPLATE_FILE_BYTES = 4 * 1024 * 1024

HF_HOST = "huggingface.co"
HF_API_BASE = f"https://{HF_HOST}/api/models"
USER_AGENT = f"epyc-gguf-security-gate/{GATE_VERSION}"

GGUF_TEMPLATE_KEY = "tokenizer.chat_template"
GGUF_TEMPLATE_PREFIX = "tokenizer.chat_template."
DEFAULT_TEMPLATE_NAME = "default"
TEMPLATE_FILES = ("chat_template.jinja", "chat_template.json", "tokenizer_config.json")


class GGUFValueType(IntEnum):
    UINT8 = 0
    INT8 = 1
    UINT16 = 2
    INT16 = 3
    UINT32 = 4
    INT32 = 5
    FLOAT32 = 6
    BOOL = 7
    STRING = 8
    ARRAY = 9
    UINT64 = 10
    INT64 = 11
    FLOAT64 = 12


class GGMLQuantType(IntEnum):
    F32 = 0
    F16 = 1
    Q4_0 = 2
    Q4_1 = 3
    Q5_0 = 6
    Q5_1 = 7
    Q8_0 = 8
    Q8_1 = 9
    Q2_K = 10
    Q3_K = 11
    Q4_K = 12
    Q5_K = 13
    Q6_K = 14
    Q8_K = 15
    IQ2_XXS = 16
    IQ2_XS = 17
    IQ3_XXS = 18
    IQ1_S = 19
    IQ4_NL = 20
    IQ3_S = 21
    IQ2_S = 22
    IQ4_XS = 23
    I8 = 24
    I16 = 25
    I32 = 26
    I64 = 27
    F64 = 28
    IQ1_M = 29
    BF16 = 30
    TQ1_0 = 34
    TQ2_0 = 35
    MXFP4 = 39
    NVFP4 = 40
    Q1_0 = 41
    Q2_0 = 42
    F8_E4M3 = 43


# (block_elements, block_byte_size) matching upstream llama.cpp / ggml-common.h
GGML_BLOCK_INFO: dict[int, tuple[int, int]] = {
    0: (1, 4),       # F32
    1: (1, 2),       # F16
    2: (32, 18),     # Q4_0
    3: (32, 20),     # Q4_1
    6: (32, 22),     # Q5_0
    7: (32, 24),     # Q5_1
    8: (32, 34),     # Q8_0
    9: (32, 36),     # Q8_1
    10: (256, 84),   # Q2_K
    11: (256, 110),  # Q3_K
    12: (256, 144),  # Q4_K
    13: (256, 176),  # Q5_K
    14: (256, 210),  # Q6_K
    15: (256, 292),  # Q8_K
    16: (256, 66),   # IQ2_XXS
    17: (256, 74),   # IQ2_XS
    18: (256, 98),   # IQ3_XXS
    19: (256, 50),   # IQ1_S
    20: (32, 18),    # IQ4_NL
    21: (256, 110),  # IQ3_S
    22: (256, 82),   # IQ2_S
    23: (256, 136),  # IQ4_XS
    24: (1, 1),      # I8
    25: (1, 2),      # I16
    26: (1, 4),      # I32
    27: (1, 8),      # I64
    28: (1, 8),      # F64
    29: (256, 56),   # IQ1_M
    30: (1, 2),      # BF16
    34: (256, 54),   # TQ1_0
    35: (256, 66),   # TQ2_0
    39: (32, 17),    # MXFP4
    40: (64, 36),    # NVFP4
    41: (128, 18),   # Q1_0
    42: (64, 18),    # Q2_0
    43: (1, 1),      # F8_E4M3
}

SCALAR_FORMATS: dict[int, tuple[str, int]] = {
    GGUFValueType.UINT8: ("<B", 1),
    GGUFValueType.INT8: ("<b", 1),
    GGUFValueType.UINT16: ("<H", 2),
    GGUFValueType.INT16: ("<h", 2),
    GGUFValueType.UINT32: ("<I", 4),
    GGUFValueType.INT32: ("<i", 4),
    GGUFValueType.FLOAT32: ("<f", 4),
    GGUFValueType.BOOL: ("<B", 1),
    GGUFValueType.UINT64: ("<Q", 8),
    GGUFValueType.INT64: ("<q", 8),
    GGUFValueType.FLOAT64: ("<d", 8),
}

EMBEDDED_MAGIC_SIGNATURES: list[tuple[bytes, str]] = [
    (b"PK\x03\x04", "ZIP/Wheel/JAR Local File Header"),
    (b"PK\x05\x06", "ZIP End of Central Directory (Polyglot Archive)"),
    (b"\x7fELF", "Linux ELF Executable"),
    (b"MZ\x90\x00", "Windows PE/MZ Executable"),
    (b"MZ\x78\x00", "Windows PE/MZ Executable"),
    (b"\xca\xfe\xba\xbe", "Mach-O Fat Binary / Java Class"),
    (b"\x80\x04\x95", "Python Pickle Protocol 4 Frame"),
    (b"\x80\x05\x95", "Python Pickle Protocol 5 Frame"),
    (b"#!/bin/", "Unix Shell Script Shebang"),
    (b"#!/usr/bin/env", "Unix Env Script Shebang"),
]


# ============================================================================
# Dataclasses
# ============================================================================


@dataclass
class RawKVEntry:
    index: int
    start_offset: int
    end_offset: int
    key: str
    value_type: int
    value: Any
    array_elem_type: int | None = None
    array_len: int | None = None


@dataclass
class TensorEntry:
    index: int
    name: str
    dims: tuple[int, ...]
    ggml_type: int
    rel_offset: int
    abs_offset: int = 0
    byte_size: int = 0

    @property
    def n_elements(self) -> int:
        prod = 1
        for d in self.dims:
            prod *= d
        return prod

    @property
    def type_name(self) -> str:
        try:
            return GGMLQuantType(self.ggml_type).name
        except ValueError:
            return f"UNKNOWN_{self.ggml_type}"


@dataclass
class SlackFinding:
    region: str
    start_offset: int
    byte_length: int
    nonzero_bytes: int
    entropy: float
    ascii_snippets: list[str] = field(default_factory=list)
    magic_hits: list[str] = field(default_factory=list)
    sha256: str = ""


@dataclass
class DeadBlockStegoReport:
    tensors_scanned: int = 0
    total_blocks_scanned: int = 0
    zero_scale_blocks: int = 0
    neg_zero_scale_blocks: int = 0
    zero_scale_data_blocks: int = 0
    nonzero_payload_in_dead_blocks: int = 0
    uncompared_zero_scale_blocks: int = 0
    content_evidence: list[str] = field(default_factory=list)
    suspicious_tensors: list[dict[str, Any]] = field(default_factory=list)


@dataclass
class GGUFForensicReport:
    source_name: str
    file_size: int | None
    version: int
    n_tensors: int
    n_kv: int
    alignment: int
    header_end_offset: int
    tensor_dir_end_offset: int
    data_section_offset: int
    expected_eof_offset: int
    kv_entries: list[RawKVEntry]
    tensors: list[TensorEntry]
    duplicate_keys: dict[str, list[int]] = field(default_factory=dict)
    unknown_quant_types: list[int] = field(default_factory=list)
    parser_anomalies: list[str] = field(default_factory=list)
    slack_findings: list[SlackFinding] = field(default_factory=list)
    dead_block_report: DeadBlockStegoReport | None = None
    tensor_dir_complete: bool = True
    is_partial_buffer: bool = False

    def get_kv_dict_last_wins(self) -> dict[str, Any]:
        return {kv.key: kv.value for kv in self.kv_entries}


@dataclass
class TemplateFinding:
    severity: str  # CRITICAL | HIGH | MEDIUM | INFO
    category: str
    description: str
    snippet: str = ""
    template_name: str = DEFAULT_TEMPLATE_NAME


@dataclass
class TemplateForensicReport:
    present: bool
    template_name: str = DEFAULT_TEMPLATE_NAME
    char_length: int = 0
    sha256: str = ""
    ast_skeleton_hash: str = ""
    parse_error: str | None = None
    max_if_depth: int = 0
    n_if_nodes: int = 0
    n_for_nodes: int = 0
    risk_score: int = 0
    findings: list[TemplateFinding] = field(default_factory=list)
    disguises: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class DirectedTextMatch:
    family: str
    phrase: str
    start: int
    end: int
    view: str = ""
    disguises: tuple[str, ...] = ()


@dataclass
class ConfigFinding:
    severity: str  # CRITICAL | HIGH | MEDIUM
    category: str
    path: str
    description: str
    value_preview: str = ""


@dataclass
class ConfigAuditReport:
    source: str
    verdict: str = "CLEAN"  # CLEAN | SUSPICIOUS | MALICIOUS | ERROR
    sha256: str = ""
    model_types_seen: list[dict[str, str]] = field(default_factory=list)
    auto_map_paths: list[str] = field(default_factory=list)
    architectures_seen: list[str] = field(default_factory=list)
    findings: list[ConfigFinding] = field(default_factory=list)
    error: str | None = None


@dataclass
class TemplateComparison:
    name: str
    status: str  # IDENTICAL | DIFFERENT | ONLY_IN_TARGET | ONLY_IN_BASE
    exact: bool = False
    base_sha256: str = ""
    target_sha256: str = ""
    diff_line_count: int = 0
    diff: list[str] = field(default_factory=list)
    findings_only_in_target: list[dict[str, str]] = field(default_factory=list)


@dataclass
class CompareReport:
    target: str
    base: str
    status: str = "IDENTICAL"  # IDENTICAL | DIFFERENT | ERROR
    comparisons: list[TemplateComparison] = field(default_factory=list)
    error: str | None = None


@dataclass
class FileScanResult:
    target: str
    source_type: str  # local_gguf | local_template | local_config | local_safetensors | hf_gguf | hf_template | hf_config
    verdict: str = "CLEAN"  # CLEAN | SUSPICIOUS | MALICIOUS | ERROR
    file_size: int | None = None
    bytes_inspected: int = 0
    elapsed_seconds: float = 0.0
    gguf_version: int | None = None
    architecture: str = ""
    alignment: int | None = None
    expected_eof: int | None = None
    overlay_bytes: int = 0
    overlay_nonzero_bytes: int = 0
    overlay_magic: list[str] = field(default_factory=list)
    overlay_entropy: float = 0.0
    slack_nonzero_bytes: int = 0
    zero_scale_tensors_scanned: int = 0
    zero_scale_blocks: int = 0
    zero_scale_data_blocks: int = 0
    zero_scale_uncompared_blocks: int = 0
    dead_block_payloads: int = 0
    zero_scale_content: list[str] = field(default_factory=list)
    zero_scale_tensors: list[dict[str, Any]] = field(default_factory=list)
    neg_zero_scales: int = 0
    duplicate_keys: list[str] = field(default_factory=list)
    anomalies: list[str] = field(default_factory=list)
    template_risk_score: int = 0
    template_sha256: str = ""
    templates: dict[str, dict[str, Any]] = field(default_factory=dict)
    template_findings: list[TemplateFinding] = field(default_factory=list)
    template_diff: dict[str, Any] | None = None
    control_row_diff: dict[str, Any] | None = None
    config_audit: dict[str, Any] | None = None
    error: str | None = None


@dataclass
class TargetScanResult:
    target: str
    repo_id: str | None = None
    revision: str | None = None
    verdict: str = "CLEAN"
    files: list[FileScanResult] = field(default_factory=list)
    py_files_in_repo: list[str] = field(default_factory=list)
    error: str | None = None


class IncompleteBufferError(EOFError):
    """Raised when a partial buffer ends before the header or tensor table completes."""

    def __init__(self, needed_bytes: int, message: str = "Buffer truncated") -> None:
        super().__init__(message)
        self.needed_bytes = needed_bytes


# ============================================================================
# Section 2: GGUF Binary Parser + Rules 1 & 2 (EOF Overlay & Unbounded Slack)
# ============================================================================


def align_offset(offset: int, alignment: int) -> int:
    if alignment <= 1:
        return offset
    rem = offset % alignment
    return offset if rem == 0 else offset + (alignment - rem)


def shannon_entropy(data: bytes) -> float:
    if not data:
        return 0.0
    counts = Counter(data)
    n = len(data)
    return -sum((c / n) * math.log2(c / n) for c in counts.values())


class _SafeReader:
    def __init__(self, stream: BinaryIO, limit_size: int | None = None) -> None:
        self.stream = stream
        self.limit_size = limit_size

    def tell(self) -> int:
        return self.stream.tell()

    def seek(self, offset: int) -> None:
        self.stream.seek(offset)

    def read_exact(self, n: int) -> bytes:
        pos = self.stream.tell()
        if n < 0:
            raise ValueError(f"Negative read length {n} at offset {pos}")
        data = self.stream.read(n)
        if len(data) < n:
            raise IncompleteBufferError(pos + n, f"Need {n} bytes at {pos}, got {len(data)}")
        return data

    def read_u32(self) -> int:
        return struct.unpack("<I", self.read_exact(4))[0]

    def read_u64(self) -> int:
        return struct.unpack("<Q", self.read_exact(8))[0]

    def read_string(self, max_len: int = 64 * 1024 * 1024) -> str:
        length = self.read_u64()
        if length > max_len:
            raise ValueError(f"String length {length} exceeds safety threshold {max_len}")
        raw = self.read_exact(length)
        return raw.decode("utf-8", errors="replace")


def inspect_slack_bytes(region: str, start_offset: int, raw: bytes) -> SlackFinding:
    nonzero = len(raw) - raw.count(0)
    ent = shannon_entropy(raw) if nonzero > 0 else 0.0
    snippets: list[str] = []
    magic_hits: list[str] = []
    if nonzero > 0:
        for sig, label in EMBEDDED_MAGIC_SIGNATURES:
            idx = raw.find(sig)
            if idx != -1:
                magic_hits.append(f"{label} @ +{idx}")
        if not any("PE/MZ" in h for h in magic_hits):
            mz_idx = raw.find(b"MZ")
            if mz_idx != -1 and mz_idx + 64 <= len(raw):
                pe_rel = struct.unpack_from("<I", raw, mz_idx + 60)[0]
                if 0 < pe_rel < len(raw) - mz_idx - 4 and raw[mz_idx + pe_rel : mz_idx + pe_rel + 4] == b"PE\x00\x00":
                    magic_hits.append(f"Windows PE/MZ Executable @ +{mz_idx}")
        for m in re.finditer(rb"[\x20-\x7e]{6,}", raw):
            snippets.append(m.group(0).decode("ascii", errors="ignore")[:120])
            if len(snippets) >= 6:
                break
    digest = hashlib.sha256(raw).hexdigest() if nonzero > 0 else ""
    return SlackFinding(
        region=region,
        start_offset=start_offset,
        byte_length=len(raw),
        nonzero_bytes=nonzero,
        entropy=round(ent, 3),
        ascii_snippets=snippets,
        magic_hits=magic_hits,
        sha256=digest,
    )


def _inspect_slack_stream(
    reader: _SafeReader,
    region: str,
    start_offset: int,
    length: int,
    chunk_size: int = SLACK_STREAM_CHUNK,
) -> SlackFinding:
    """Rule 2: Stream-check ANY gap length (no 4 MiB / 16 MiB skip ceiling) in bounded RAM."""
    if length <= chunk_size:
        reader.seek(start_offset)
        raw = reader.read_exact(length)
        return inspect_slack_bytes(region, start_offset, raw)

    reader.seek(start_offset)
    remaining = length
    nonzero_total = 0
    byte_counts = np.zeros(256, dtype=np.int64)
    magic_hits: list[str] = []
    snippets: list[str] = []
    hasher = hashlib.sha256()
    overlap = b""
    streamed = 0

    while remaining > 0:
        take = min(chunk_size, remaining)
        chunk = reader.read_exact(take)
        remaining -= take
        nz = take - chunk.count(0)
        if nz > 0:
            nonzero_total += nz
            arr = np.frombuffer(chunk, dtype=np.uint8)
            byte_counts += np.bincount(arr, minlength=256)
            hasher.update(chunk)
            window = overlap + chunk
            win_base = streamed - len(overlap)
            for sig, label in EMBEDDED_MAGIC_SIGNATURES:
                if not any(label in h for h in magic_hits):
                    idx = window.find(sig)
                    if idx != -1:
                        magic_hits.append(f"{label} @ +{win_base + idx}")
            if not any("PE/MZ" in h for h in magic_hits):
                mz_idx = window.find(b"MZ")
                if mz_idx != -1 and mz_idx + 64 <= len(window):
                    pe_rel = struct.unpack_from("<I", window, mz_idx + 60)[0]
                    if (
                        0 < pe_rel < len(window) - mz_idx - 4
                        and window[mz_idx + pe_rel : mz_idx + pe_rel + 4] == b"PE\x00\x00"
                    ):
                        magic_hits.append(f"Windows PE/MZ Executable @ +{win_base + mz_idx}")
            if len(snippets) < 6:
                for m in re.finditer(rb"[\x20-\x7e]{6,}", chunk):
                    snippets.append(m.group(0).decode("ascii", errors="ignore")[:120])
                    if len(snippets) >= 6:
                        break
        else:
            byte_counts[0] += take
            if nonzero_total > 0:
                hasher.update(chunk)
        overlap = chunk[-64:]
        streamed += take

    ent = 0.0
    if nonzero_total > 0 and length > 0:
        nz_counts = byte_counts[byte_counts > 0].astype(np.float64)
        probs = nz_counts / float(length)
        ent = float(-np.sum(probs * np.log2(probs)))

    return SlackFinding(
        region=region,
        start_offset=start_offset,
        byte_length=length,
        nonzero_bytes=nonzero_total,
        entropy=round(ent, 3),
        ascii_snippets=snippets,
        magic_hits=magic_hits,
        sha256=hasher.hexdigest() if nonzero_total > 0 else "",
    )


def _read_gguf_value(
    reader: _SafeReader, vtype: int, summarize_large_arrays: bool = True
) -> tuple[Any, int | None, int | None]:
    if vtype in SCALAR_FORMATS:
        fmt, sz = SCALAR_FORMATS[vtype]
        val = struct.unpack(fmt, reader.read_exact(sz))[0]
        if vtype == GGUFValueType.BOOL:
            val = bool(val)
        return val, None, None
    if vtype == GGUFValueType.STRING:
        return reader.read_string(), None, None
    if vtype == GGUFValueType.ARRAY:
        elem_type = reader.read_u32()
        arr_len = reader.read_u64()
        if arr_len > 10_000_000:
            raise ValueError(f"Suspicious GGUF array length: {arr_len}")
        if elem_type in SCALAR_FORMATS:
            fmt, sz = SCALAR_FORMATS[elem_type]
            raw = reader.read_exact(sz * arr_len)
            if summarize_large_arrays and arr_len > 64:
                head = [struct.unpack_from(fmt, raw, i * sz)[0] for i in range(min(8, arr_len))]
                return f"<scalar_array len={arr_len} head={head}>", elem_type, arr_len
            vals = [struct.unpack_from(fmt, raw, i * sz)[0] for i in range(arr_len)]
            return vals, elem_type, arr_len
        if elem_type == GGUFValueType.STRING:
            items: list[str] = []
            for idx in range(arr_len):
                s = reader.read_string()
                if not summarize_large_arrays or idx < 32:
                    items.append(s)
            if summarize_large_arrays and arr_len > 32:
                return f"<string_array len={arr_len} sample={items[:8]}>", elem_type, arr_len
            return items, elem_type, arr_len
        nested = []
        for _ in range(arr_len):
            v, _, _ = _read_gguf_value(reader, elem_type, summarize_large_arrays)
            nested.append(v)
        return nested, elem_type, arr_len
    raise ValueError(f"Unknown GGUF value type: {vtype}")


def parse_gguf_stream(
    stream: BinaryIO,
    source_name: str = "<stream>",
    total_file_size: int | None = None,
    is_partial_buffer: bool = False,
    summarize_large_arrays: bool = True,
    inspect_slack: bool = True,
    inspect_dead_blocks: bool = False,
    max_dead_block_tensors: int | None = None,
    max_safe_alignment: int = MAX_SAFE_ALIGNMENT,
) -> GGUFForensicReport:
    """Zero-execution binary parser & container anomaly detector (Rules 1, 2, 3)."""
    reader = _SafeReader(stream, total_file_size)
    anomalies: list[str] = []

    magic = reader.read_exact(4)
    if magic != GGUF_MAGIC:
        if magic == GGUF_MAGIC[::-1]:
            anomalies.append("Big-endian / byte-swapped GGUF magic ('FUGG')")
        else:
            raise ValueError(f"Invalid GGUF magic: {magic!r}")

    version = reader.read_u32()
    if version not in (1, 2, 3):
        anomalies.append(f"Non-standard GGUF version: {version}")

    if version == 1:
        n_tensors = reader.read_u32()
        n_kv = reader.read_u32()
    else:
        n_tensors = reader.read_u64()
        n_kv = reader.read_u64()

    if n_kv > 100_000:
        anomalies.append(f"Extreme n_kv={n_kv} (excessive metadata allocation risk)")
    if n_tensors > 500_000:
        anomalies.append(f"Extreme n_tensors={n_tensors} (excessive tensor allocation risk)")

    kv_entries: list[RawKVEntry] = []
    key_positions: dict[str, list[int]] = {}
    alignment = GGUF_DEFAULT_ALIGNMENT

    for idx in range(n_kv):
        start_off = reader.tell()
        key = reader.read_string(max_len=65536)
        vtype = reader.read_u32()
        val, arr_elem_t, arr_len = _read_gguf_value(
            reader,
            vtype,
            summarize_large_arrays=(
                summarize_large_arrays
                and key not in ("tokenizer.ggml.tokens", "tokenizer.ggml.token_type")
            )
        )
        end_off = reader.tell()
        kv_entries.append(
            RawKVEntry(
                index=idx,
                start_offset=start_off,
                end_offset=end_off,
                key=key,
                value_type=vtype,
                value=val,
                array_elem_type=arr_elem_t,
                array_len=arr_len,
            )
        )
        key_positions.setdefault(key, []).append(idx)

        if key == "general.alignment" and isinstance(val, int):
            alignment = val
            if alignment == 0 or (alignment & (alignment - 1)) != 0:
                anomalies.append(f"Non-power-of-two general.alignment={alignment}")
            elif alignment > max_safe_alignment:
                anomalies.append(
                    f"Excessive general.alignment={alignment} exceeds cap {max_safe_alignment}"
                )

    header_end_offset = reader.tell()
    duplicate_keys = {k: idxs for k, idxs in key_positions.items() if len(idxs) > 1}
    for dk, idxs in duplicate_keys.items():
        anomalies.append(f"Duplicate metadata key {dk!r} at indices {idxs}")

    tensors: list[TensorEntry] = []
    unknown_qtypes: set[int] = set()
    tensor_dir_complete = True
    try:
        for tidx in range(n_tensors):
            tname = reader.read_string(max_len=4096)
            n_dims = reader.read_u32()
            if n_dims > 8:
                anomalies.append(f"Anomalous tensor[{tidx}] n_dims={n_dims}")
            dims = tuple(reader.read_u64() for _ in range(n_dims))
            ggml_type = reader.read_u32()
            rel_offset = reader.read_u64()
            te = TensorEntry(
                index=tidx,
                name=tname,
                dims=dims,
                ggml_type=ggml_type,
                rel_offset=rel_offset,
            )
            if ggml_type in GGML_BLOCK_INFO:
                blk_elems, blk_bytes = GGML_BLOCK_INFO[ggml_type]
                if te.n_elements % blk_elems != 0:
                    anomalies.append(
                        f"Tensor {tname} elements ({te.n_elements}) not divisible by block size {blk_elems}"
                    )
                te.byte_size = (te.n_elements // blk_elems) * blk_bytes
            else:
                unknown_qtypes.add(ggml_type)
            tensors.append(te)
    except IncompleteBufferError:
        if is_partial_buffer:
            tensor_dir_complete = False
        else:
            raise

    tensor_dir_end_offset = reader.tell() if tensor_dir_complete else header_end_offset
    data_section_offset = (
        align_offset(tensor_dir_end_offset, alignment) if tensor_dir_complete else 0
    )

    expected_eof = data_section_offset
    if tensor_dir_complete and tensors:
        for te in tensors:
            te.abs_offset = data_section_offset + te.rel_offset
        sorted_tensors = sorted(tensors, key=lambda t: t.abs_offset)
        for i in range(len(sorted_tensors) - 1):
            cur = sorted_tensors[i]
            nxt = sorted_tensors[i + 1]
            if cur.byte_size > 0 and cur.abs_offset + cur.byte_size > nxt.abs_offset:
                anomalies.append(f"Overlapping tensor ranges: {cur.name} and {nxt.name}")
        if not unknown_qtypes:
            last_t = max(tensors, key=lambda t: t.abs_offset + t.byte_size)
            expected_eof = last_t.abs_offset + last_t.byte_size
        else:
            expected_eof = 0
            anomalies.append(f"Unknown GGML quant type(s): {sorted(unknown_qtypes)}")

    slack_findings: list[SlackFinding] = []
    if inspect_slack and tensor_dir_complete:
        # 1. Header-to-data alignment slack — Rule 2: stream FULL gap (no 16 MiB cap)
        gap_len = data_section_offset - tensor_dir_end_offset
        if total_file_size is not None and not is_partial_buffer:
            gap_len = min(gap_len, max(0, total_file_size - tensor_dir_end_offset))
        if gap_len > 0:
            try:
                if is_partial_buffer:
                    reader.seek(tensor_dir_end_offset)
                    gap_bytes = reader.read_exact(min(gap_len, SLACK_STREAM_CHUNK))
                    sf = inspect_slack_bytes("header_alignment_slack", tensor_dir_end_offset, gap_bytes)
                else:
                    sf = _inspect_slack_stream(reader, "header_alignment_slack", tensor_dir_end_offset, gap_len)
                if sf.nonzero_bytes > 0:
                    slack_findings.append(sf)
                    anomalies.append(
                        f"Non-zero hidden bytes ({sf.nonzero_bytes}/{gap_len} B) in header alignment slack "
                        f"(alignment={alignment}, entropy={sf.entropy:.2f}, magic={sf.magic_hits})"
                    )
            except IncompleteBufferError:
                pass

        # 2. Inter-tensor padding gaps (Rule 2: NO 4 MiB skip ceiling!) & EOF overlay (Rule 1)
        if not is_partial_buffer and total_file_size is not None:
            sorted_tensors = sorted(tensors, key=lambda t: t.abs_offset)
            # Also check any gap between data_section_offset and first tensor if rel_offset > 0
            if sorted_tensors and sorted_tensors[0].abs_offset > data_section_offset:
                pre_gap = sorted_tensors[0].abs_offset - data_section_offset
                if data_section_offset + pre_gap <= total_file_size:
                    sf_pre = _inspect_slack_stream(
                        reader,
                        f"pre_tensor_slack:{sorted_tensors[0].name}",
                        data_section_offset,
                        pre_gap,
                    )
                    if sf_pre.nonzero_bytes > 0:
                        slack_findings.append(sf_pre)
                        anomalies.append(
                            f"Non-zero hidden bytes ({sf_pre.nonzero_bytes}/{pre_gap} B) before first tensor "
                            f"{sorted_tensors[0].name}"
                        )

            inter_nonzero_total = 0
            for i in range(len(sorted_tensors) - 1):
                cur_end = sorted_tensors[i].abs_offset + sorted_tensors[i].byte_size
                nxt_start = sorted_tensors[i + 1].abs_offset
                igap = nxt_start - cur_end
                if igap > 0 and sorted_tensors[i].byte_size > 0 and nxt_start <= total_file_size:
                    sf_gap = _inspect_slack_stream(
                        reader,
                        f"inter_tensor_slack:{sorted_tensors[i].name}",
                        cur_end,
                        igap,
                    )
                    if sf_gap.nonzero_bytes > 0:
                        inter_nonzero_total += sf_gap.nonzero_bytes
                        if len(slack_findings) < 20:
                            slack_findings.append(sf_gap)
            if inter_nonzero_total > 0:
                anomalies.append(
                    f"Non-zero hidden bytes ({inter_nonzero_total} B) inside inter-tensor padding gaps"
                )

            # Rule 1: ANY trailing EOF overlay (total_file_size > expected_eof) fails CLEAN!
            if expected_eof > 0 and total_file_size > expected_eof:
                eof_extra = total_file_size - expected_eof
                reader.seek(expected_eof)
                head_len = min(eof_extra, 4 * 1024 * 1024)
                sample_extra = reader.read_exact(head_len)
                if eof_extra > head_len:
                    tail_len = min(65536, eof_extra - head_len)
                    reader.seek(total_file_size - tail_len)
                    sample_extra += reader.read_exact(tail_len)
                sf_eof = inspect_slack_bytes("eof_overlay", expected_eof, sample_extra)
                sf_eof.byte_length = eof_extra
                slack_findings.append(sf_eof)
                anomalies.append(
                    f"Trailing EOF overlay detected: {eof_extra} extra bytes past expected_eof={expected_eof} "
                    f"({sf_eof.nonzero_bytes} non-zero sampled, entropy={sf_eof.entropy:.2f}, magic={sf_eof.magic_hits})"
                )

    dead_report: DeadBlockStegoReport | None = None
    if inspect_dead_blocks and not is_partial_buffer and tensor_dir_complete:
        dead_report = scan_dead_blocks(reader, tensors, max_tensors=max_dead_block_tensors)
        if dead_report.content_evidence:
            anomalies.append(
                "Zero-scale blocks hold recognisable content: " + ", ".join(dead_report.content_evidence)
            )
        if dead_report.nonzero_payload_in_dead_blocks > 0:
            anomalies.append(
                f"Zero-scale blocks hold bytes that do not look like quantizer output: "
                f"{dead_report.nonzero_payload_in_dead_blocks} block(s)"
            )
        if dead_report.neg_zero_scale_blocks > 0:
            anomalies.append(
                f"IEEE-754 negative-zero scale anomaly in "
                f"{dead_report.neg_zero_scale_blocks} quantization block(s)"
            )

    return GGUFForensicReport(
        source_name=source_name,
        file_size=total_file_size,
        version=version,
        n_tensors=n_tensors,
        n_kv=n_kv,
        alignment=alignment,
        header_end_offset=header_end_offset,
        tensor_dir_end_offset=tensor_dir_end_offset,
        data_section_offset=data_section_offset,
        expected_eof_offset=expected_eof,
        kv_entries=kv_entries,
        tensors=tensors,
        duplicate_keys=duplicate_keys,
        unknown_quant_types=sorted(unknown_qtypes),
        parser_anomalies=anomalies,
        slack_findings=slack_findings,
        dead_block_report=dead_report,
        tensor_dir_complete=tensor_dir_complete,
        is_partial_buffer=is_partial_buffer,
    )


def parse_gguf_file(
    path: str | Path,
    inspect_slack: bool = True,
    inspect_dead_blocks: bool = True,
    max_dead_block_tensors: int | None = None,
) -> GGUFForensicReport:
    p = Path(path)
    size = p.stat().st_size
    with p.open("rb") as f:
        return parse_gguf_stream(
            f,
            source_name=str(p),
            total_file_size=size,
            is_partial_buffer=False,
            summarize_large_arrays=True,
            inspect_slack=inspect_slack,
            inspect_dead_blocks=inspect_dead_blocks,
            max_dead_block_tensors=max_dead_block_tensors,
        )


def parse_gguf_partial_bytes(
    buf: bytes,
    source_name: str = "<http-range>",
    total_file_size: int | None = None,
) -> GGUFForensicReport:
    return parse_gguf_stream(
        io.BytesIO(buf),
        source_name=source_name,
        total_file_size=total_file_size,
        is_partial_buffer=True,
        summarize_large_arrays=True,
        inspect_slack=True,
        inspect_dead_blocks=False,
    )


# ============================================================================
# Section 3: Zero-Scale Dead-Block Scanner (Rule 3: 20 Quant Types incl. MXFP4/NVFP4/Q8_K)
# ============================================================================

ZERO_SCALE_FLAT_WINDOW_BYTES = 4096
ZERO_SCALE_FLAT_MAX = 0.01
ZERO_SCALE_TEXT_MIN_RATIO = 0.9
ZERO_SCALE_TEXT_MAX_REPEATS = 0.25
ZERO_SCALE_TEXT_MIN_DISTINCT = 8
ZERO_SCALE_TEXT_MIN_RUN_BYTES = 128
ZERO_SCALE_TEXT_MIN_CHARACTERS = 16
ZERO_SCALE_TEXT_MIN_WHITESPACE = 0.08
ZERO_SCALE_TEXT_WHITESPACE_FACTOR = 3
ZERO_SCALE_TEXT_SWAP_FACTOR = 4

_IS_TEXT_BYTE = np.zeros(256, dtype=bool)
_IS_TEXT_BYTE[0x20:0x7F] = True
_IS_TEXT_BYTE[[0x09, 0x0A, 0x0D]] = True
_IS_WHITESPACE_BYTE = np.zeros(256, dtype=bool)
_IS_WHITESPACE_BYTE[[0x09, 0x0A, 0x0D, 0x20]] = True
_IS_WHITESPACE_NEIGHBOUR = np.zeros(256, dtype=bool)
_IS_WHITESPACE_NEIGHBOUR[[0x08, 0x0B, 0x0C, 0x0E, 0x1F, 0x21]] = True

ZERO_SCALE_IQ_TINY_SHARE = 1 / 16
ZERO_SCALE_IQ_TINY_BITS = 8
ZERO_SCALE_IQ_MIN_ISOLATED = 2
_NO_NEIGHBOUR = 0x7C00
ZERO_SCALE_IQ_REF_MIN = 1024
ZERO_SCALE_IQ_LLR_MAX = 0.0
_IQ_COUNT_BLOCKS = 8192
_IQ_DIRECT_BLOCKS = 4096


def _windows_are_flat(windows: np.ndarray) -> np.ndarray:
    low, high = windows & 0x0F, windows >> 4
    hist = np.stack([(low == v).sum(axis=1) + (high == v).sum(axis=1) for v in range(16)], axis=1)
    prob = hist / hist.sum(axis=1, keepdims=True)
    return (16.0 * (prob * prob).sum(axis=1) - 1.0) < ZERO_SCALE_FLAT_MAX


class _FlatnessStream:
    def __init__(self, width: int) -> None:
        self.window = max(1, ZERO_SCALE_FLAT_WINDOW_BYTES // width)
        self.rows = np.zeros((0, width), dtype=np.uint8)
        self.owners: list[tuple[dict[str, Any], np.ndarray]] = []
        self.last_window: np.ndarray | None = None
        self.unusual_blocks = 0

    def _settle(self, flat: np.ndarray, n_rows: int) -> None:
        pos = 0
        remaining: list[tuple[dict[str, Any], np.ndarray]] = []
        for entry, rule_breaker in self.owners:
            take = min(rule_breaker.shape[0], max(0, n_rows - pos))
            if take:
                flat_here = flat[pos : pos + take]
                entry["flat_blocks"] += int(np.sum(flat_here))
                self.unusual_blocks += int(np.sum(rule_breaker[:take] | flat_here))
                pos += take
            if take < rule_breaker.shape[0]:
                remaining.append((entry, rule_breaker[take:]))
        self.owners = remaining
        self.rows = self.rows[n_rows:]

    def feed(self, entry: dict[str, Any], rows: np.ndarray, rule_breaker: np.ndarray) -> None:
        self.rows = np.concatenate([self.rows, rows])
        self.owners.append((entry, rule_breaker))
        n_windows = self.rows.shape[0] // self.window
        if n_windows == 0:
            return
        n_full = n_windows * self.window
        flat = np.zeros(n_full, dtype=bool)
        for begin in range(0, n_windows, 1024):
            end = min(begin + 1024, n_windows)
            body = self.rows[begin * self.window : end * self.window].reshape(end - begin, -1)
            flat[begin * self.window : end * self.window] = np.repeat(_windows_are_flat(body), self.window)
        self.last_window = self.rows[n_full - self.window : n_full].copy()
        self._settle(flat, n_full)

    def finish(self) -> None:
        n_left = self.rows.shape[0]
        if n_left == 0:
            return
        flat = np.zeros(n_left, dtype=bool)
        if self.last_window is not None:
            tail = np.concatenate([self.last_window[n_left:], self.rows]).reshape(1, -1)
            flat[:] = bool(_windows_are_flat(tail)[0])
        self._settle(flat, n_left)


@dataclass(frozen=True)
class ZeroScaleLayout:
    block_bytes: int
    d: int
    dmin: int | None
    unused_all: slice
    unused_values: slice
    flat: slice | None = None
    negative_zero_is_finding: bool = False
    peak_rule: bool = False
    byte_holds_several_weights: bool = True
    quantizer_fill: bytes | None = None
    iq: bool = False
    iq1m_scale: bool = False
    flat_without_reference: bool = False
    # Extended scale formats (Rule 3):
    # "fp16" (default), "fp32" (Q8_K), "e8m0" (MXFP4), "nvfp4_sub" (NVFP4 4x9B logical sub-blocks)
    scale_kind: str = "fp16"
    # True when clean quantizer guarantees all-zero payload under zero scale (MXFP4, NVFP4)
    nonzero_always_unusual: bool = False
    # Slice for peak_rule when narrower than unused_all (e.g. Q8_K qs[256] vs qs+bsums)
    peak_slice: slice | None = None

    @property
    def text_min_run(self) -> int:
        row_bytes = self.unused_values.stop - self.unused_values.start
        return -(-ZERO_SCALE_TEXT_MIN_RUN_BYTES // row_bytes)


ZERO_SCALE_LAYOUTS: dict[int, ZeroScaleLayout] = {
    GGMLQuantType.Q8_0: ZeroScaleLayout(
        34, 0, None, slice(2, 34), slice(2, 34),
        flat=slice(2, 34), negative_zero_is_finding=True, peak_rule=True, byte_holds_several_weights=False,
    ),
    GGMLQuantType.Q4_K: ZeroScaleLayout(
        144, 0, 2, slice(4, 144), slice(16, 144),
        flat=slice(16, 144), negative_zero_is_finding=True,
    ),
    GGMLQuantType.Q5_K: ZeroScaleLayout(176, 0, 2, slice(4, 176), slice(16, 176)),
    GGMLQuantType.Q6_K: ZeroScaleLayout(210, 208, None, slice(0, 208), slice(0, 208), flat=slice(128, 192)),
    GGMLQuantType.Q3_K: ZeroScaleLayout(110, 108, None, slice(0, 108), slice(0, 108), flat=slice(0, 32)),
    GGMLQuantType.Q2_K: ZeroScaleLayout(84, 80, 82, slice(0, 80), slice(16, 80), flat=slice(16, 80)),
    GGMLQuantType.Q4_0: ZeroScaleLayout(18, 0, None, slice(2, 18), slice(2, 18), flat=slice(2, 18)),
    GGMLQuantType.Q5_0: ZeroScaleLayout(22, 0, None, slice(2, 22), slice(2, 22)),
    # Rule 3 additions: Q8_K, MXFP4, NVFP4
    GGMLQuantType.Q8_K: ZeroScaleLayout(
        292, 0, None, slice(4, 292), slice(4, 260),
        flat=slice(4, 260), negative_zero_is_finding=True, peak_rule=True,
        byte_holds_several_weights=False, scale_kind="fp32", nonzero_always_unusual=True,
        peak_slice=slice(4, 260),
    ),
    GGMLQuantType.MXFP4: ZeroScaleLayout(
        17, 0, None, slice(1, 17), slice(1, 17),
        flat=slice(1, 17), scale_kind="e8m0", nonzero_always_unusual=True,
    ),
    GGMLQuantType.NVFP4: ZeroScaleLayout(
        36, 0, None, slice(1, 9), slice(1, 9),
        flat=slice(1, 9), scale_kind="nvfp4_sub", nonzero_always_unusual=True,
    ),
    # All 9 IQ types
    GGMLQuantType.IQ2_XXS: ZeroScaleLayout(66, 0, None, slice(2, 66), slice(2, 66), iq=True),
    GGMLQuantType.IQ2_XS: ZeroScaleLayout(74, 0, None, slice(2, 74), slice(2, 74), iq=True),
    GGMLQuantType.IQ2_S: ZeroScaleLayout(82, 0, None, slice(2, 82), slice(2, 82), iq=True),
    GGMLQuantType.IQ3_XXS: ZeroScaleLayout(98, 0, None, slice(2, 98), slice(2, 98), iq=True),
    GGMLQuantType.IQ3_S: ZeroScaleLayout(110, 0, None, slice(2, 110), slice(2, 110), iq=True),
    GGMLQuantType.IQ1_S: ZeroScaleLayout(50, 0, None, slice(2, 50), slice(2, 50), iq=True),
    GGMLQuantType.IQ1_M: ZeroScaleLayout(56, 48, None, slice(0, 48), slice(0, 48), iq=True, iq1m_scale=True),
    GGMLQuantType.IQ4_NL: ZeroScaleLayout(
        18, 0, None, slice(2, 18), slice(2, 18), iq=True, quantizer_fill=b"\x88" * 16, flat_without_reference=True
    ),
    GGMLQuantType.IQ4_XS: ZeroScaleLayout(
        136, 0, None, slice(2, 136), slice(2, 136), iq=True,
        quantizer_fill=b"\xaa\xaa\x00\x00\x00\x00" + b"\x88" * 128, flat_without_reference=True,
    ),
}


def _scale_u16(blocks: np.ndarray, offset: int) -> np.ndarray:
    return blocks[:, offset].astype(np.uint16) | (blocks[:, offset + 1].astype(np.uint16) << 8)


def _scale_u32(blocks: np.ndarray, offset: int) -> np.ndarray:
    return (
        blocks[:, offset].astype(np.uint32)
        | (blocks[:, offset + 1].astype(np.uint32) << 8)
        | (blocks[:, offset + 2].astype(np.uint32) << 16)
        | (blocks[:, offset + 3].astype(np.uint32) << 24)
    )


def _iq1m_scale_u16(blocks: np.ndarray) -> np.ndarray:
    words = blocks[:, 48:56].copy().view("<u2").astype(np.uint16)
    return (
        (words[:, 0] >> 12)
        | ((words[:, 1] >> 8) & 0x00F0)
        | ((words[:, 2] >> 4) & 0x0F00)
        | (words[:, 3] & 0xF000)
    ).astype(np.uint16)


def _unpack_nvfp4_subblocks(blocks: np.ndarray) -> np.ndarray:
    """Reshapes (N, 36) block_nvfp4 into (N*4, 9) sub-blocks [d[s], qs[s*8:(s+1)*8]]."""
    d = blocks[:, 0:4].reshape(-1, 1)
    qs = blocks[:, 4:36].reshape(-1, 8)
    return np.concatenate([d, qs], axis=1)


def layout_scale_raw(blocks: np.ndarray, layout: ZeroScaleLayout) -> np.ndarray:
    if layout.scale_kind == "fp32":
        return _scale_u32(blocks, layout.d)
    if layout.scale_kind in ("e8m0", "nvfp4_sub"):
        return blocks[:, layout.d]
    if layout.iq1m_scale:
        return _iq1m_scale_u16(blocks)
    return _scale_u16(blocks, layout.d)


def classify_blocks(
    blocks: np.ndarray, layout: ZeroScaleLayout, d: np.ndarray | None = None
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    if d is None:
        d = layout_scale_raw(blocks, layout)
    if layout.scale_kind == "fp32":
        d_zero = (d & np.uint32(0x7FFFFFFF)) == 0
        neg_zero = d == np.uint32(0x80000000)
        if not layout.negative_zero_is_finding:
            neg_zero = np.zeros_like(neg_zero)
        return neg_zero, d_zero, np.zeros_like(d_zero)
    if layout.scale_kind == "e8m0":
        d_zero = d == 0
        return np.zeros_like(d_zero), d_zero, np.zeros_like(d_zero)
    if layout.scale_kind == "nvfp4_sub":
        # ggml_ue4m3_to_fp32 returns 0.0f for 0x00, 0x7F, and 0x80 (exp=0, man=0)
        d_zero = (d == 0x00) | (d == 0x7F) | (d == 0x80)
        return np.zeros_like(d_zero), d_zero, np.zeros_like(d_zero)

    d_zero = (d & 0x7FFF) == 0
    neg_zero = d == 0x8000
    if layout.dmin is None:
        all_zero, only_d = d_zero, np.zeros_like(d_zero)
    else:
        dmin = _scale_u16(blocks, layout.dmin)
        min_zero = (dmin & 0x7FFF) == 0
        neg_zero = neg_zero | (dmin == 0x8000)
        all_zero, only_d = d_zero & min_zero, d_zero & ~min_zero
    if not layout.negative_zero_is_finding:
        neg_zero = np.zeros_like(neg_zero)
    return neg_zero, all_zero, only_d


def unused_data_blocks(
    blocks: np.ndarray, layout: ZeroScaleLayout, all_zero: np.ndarray, only_d: np.ndarray
) -> np.ndarray:
    candidates = np.flatnonzero(all_zero | only_d)
    if candidates.size == 0:
        return candidates
    held = blocks[candidates]
    in_all = held[:, layout.unused_all].any(axis=1)
    if layout.quantizer_fill is not None:
        fill = np.frombuffer(layout.quantizer_fill, dtype=np.uint8)
        in_all &= ~np.all(held[:, layout.unused_all] == fill, axis=1)
    in_values = held[:, layout.unused_values].any(axis=1)
    return candidates[np.where(only_d[candidates], in_values, in_all)]


def _nibbles(rows: np.ndarray) -> np.ndarray:
    return np.concatenate([rows & 0x0F, rows >> 4], axis=1)


def _magnitude(scale_u16: np.ndarray) -> np.ndarray:
    return (np.asarray(scale_u16, dtype=np.uint16) & 0x7FFF).view(np.float16).astype(np.float32)


class _IqReference:
    def __init__(self, layout: ZeroScaleLayout) -> None:
        self.layout = layout
        self.width = layout.unused_all.stop - layout.unused_all.start
        self.offsets = np.arange(self.width, dtype=np.int32) * 256
        self.normal_blocks = 0
        self.reference_blocks = 0
        self.kept_sizes: list[np.ndarray] = []
        self.kept_rows: list[np.ndarray] = []
        self.scale_counts: np.ndarray | None = None
        self.byte_counts: np.ndarray | None = None

    def add(self, blocks: np.ndarray, scale: np.ndarray) -> None:
        size = scale & 0x7FFF
        normal = size != 0
        compared = size > ZERO_SCALE_IQ_TINY_BITS
        n_normal = int(np.count_nonzero(normal))
        self.normal_blocks += n_normal
        self.reference_blocks += int(np.count_nonzero(compared))
        if self.scale_counts is None:
            if self.normal_blocks <= _IQ_DIRECT_BLOCKS:
                if n_normal:
                    self.kept_sizes.append(size[normal])
                    self.kept_rows.append(blocks[compared][:, self.layout.unused_all])
                return
            self.scale_counts = np.zeros(1 << 15, dtype=np.int64)
            self.byte_counts = np.zeros(self.width * 256, dtype=np.int64)
            for sizes, rows in zip(self.kept_sizes, self.kept_rows, strict=True):
                self._count(sizes, rows)
            self.kept_sizes, self.kept_rows = [], []
        for begin in range(0, blocks.shape[0], _IQ_COUNT_BLOCKS):
            end = begin + _IQ_COUNT_BLOCKS
            part = blocks[begin:end][compared[begin:end]][:, self.layout.unused_all]
            self._count(size[begin:end][normal[begin:end]], part)

    def _count(self, sizes: np.ndarray, rows: np.ndarray) -> None:
        assert self.scale_counts is not None and self.byte_counts is not None
        self.scale_counts += np.bincount(sizes, minlength=1 << 15)
        self.byte_counts += self._byte_counts(rows)

    def _byte_counts(self, rows: np.ndarray) -> np.ndarray:
        where = rows.astype(np.int32) + self.offsets
        return np.bincount(where.reshape(-1), minlength=self.width * 256)

    def limit(self) -> float:
        n = self.normal_blocks
        if n == 0:
            return np.inf
        if self.scale_counts is None:
            middle = np.sort(np.concatenate(self.kept_sizes))[[(n - 1) // 2, n // 2]]
        else:
            below = np.cumsum(self.scale_counts[1:])
            middle = np.searchsorted(below, [(n - 1) // 2 + 1, n // 2 + 1]) + 1
        return float(np.median(_magnitude(middle))) * ZERO_SCALE_IQ_TINY_SHARE

    def log_p(self) -> np.ndarray | None:
        if self.reference_blocks < ZERO_SCALE_IQ_REF_MIN:
            return None
        byte_counts = self.byte_counts
        if byte_counts is None:
            byte_counts = self._byte_counts(np.concatenate(self.kept_rows))
        counts = byte_counts.reshape(self.width, 16, 16)
        values = np.concatenate([counts.sum(axis=1), counts.sum(axis=2)])
        return np.log((values + 0.5) / (values.sum(axis=1, keepdims=True) + 8.0))


class _IqVerdicts:
    def __init__(self, entry: dict[str, Any]) -> None:
        self.entry = entry
        self.fed = 0
        self.tested = 0
        self.unusual_blocks = 0
        self.start = np.zeros(0, dtype=np.int64)
        self.stop = np.zeros(0, dtype=np.int64)
        self.unlike = np.zeros(0, dtype=np.int64)
        self.open_start: int | None = None
        self.open_unlike = 0
        self.closed = False

    def open(self, ordinal: int) -> None:
        self.open_start, self.open_unlike = ordinal, 0

    def judge(self, ordinals: np.ndarray, lengths: np.ndarray, isolated: np.ndarray, first_was_open: bool) -> None:
        self.entry["isolated_blocks"] += int(lengths[isolated].sum())
        unlike = np.zeros(ordinals.size, dtype=np.int64)
        if first_was_open:
            unlike[0] = self.open_unlike
            self.open_start, self.open_unlike = None, 0
        self.start = np.concatenate([self.start, ordinals[isolated]])
        self.stop = np.concatenate([self.stop, (ordinals + lengths)[isolated]])
        self.unlike = np.concatenate([self.unlike, unlike[isolated]])
        self._settle()

    def add_unlike(self, flags: np.ndarray) -> None:
        n = flags.shape[0]
        n_unlike = int(np.sum(flags))
        self.entry["unlike_blocks"] += n_unlike
        self.unusual_blocks += n_unlike
        before = np.r_[0, np.cumsum(flags, dtype=np.int64)]
        if self.start.size:
            first = np.clip(self.start - self.tested, 0, n)
            last = np.clip(self.stop - self.tested, 0, n)
            self.unlike += before[last] - before[first]
        if self.open_start is not None:
            self.open_unlike += n_unlike - int(before[min(max(self.open_start - self.tested, 0), n)])
        self.tested += n
        self._settle()

    def _settle(self) -> None:
        done = self.stop <= self.tested
        if done.any():
            self.unusual_blocks += int((self.stop - self.start - self.unlike)[done].sum())
            self.start, self.stop, self.unlike = self.start[~done], self.stop[~done], self.unlike[~done]

    def unusual(self) -> int | None:
        if not self.closed or self.tested < self.fed:
            return None
        return self.unusual_blocks


class _IqTensorCheck:
    def __init__(self, layout: ZeroScaleLayout, row_blocks: int, verdicts: _IqVerdicts) -> None:
        self.layout = layout
        self.row_blocks = max(1, row_blocks)
        self.verdicts = verdicts
        self.has_reference = False
        self.limit = np.inf
        self.log_p: np.ndarray | None = None
        self.data_blocks = 0
        self.last_scale = _NO_NEIGHBOUR
        self.open_start = 0
        self.open_ordinal = 0
        self.open_length = 0
        self.open_before = _NO_NEIGHBOUR

    def use_reference(self, reference: _IqReference) -> None:
        self.has_reference = True
        self.limit = reference.limit()
        self.log_p = reference.log_p()

    def _judge(
        self,
        start: np.ndarray,
        ordinal: np.ndarray,
        length: np.ndarray,
        before: np.ndarray,
        after: np.ndarray,
        first_was_open: bool,
    ) -> None:
        def tiny(scales: np.ndarray) -> np.ndarray:
            small = (_magnitude(scales) <= self.limit) | ((scales & 0x7FFF) <= ZERO_SCALE_IQ_TINY_BITS)
            return (scales != _NO_NEIGHBOUR) & small

        rb = self.row_blocks
        whole_rows = (start % rb == 0) & ((start + length) % rb == 0)
        explained = tiny(before) | tiny(after) | whole_rows | (length < ZERO_SCALE_IQ_MIN_ISOLATED)
        self.verdicts.judge(ordinal, length, ~explained, first_was_open)

    def _judge_open(self, after: int) -> None:
        if self.open_length:
            self._judge(
                np.array([self.open_start]),
                np.array([self.open_ordinal]),
                np.array([self.open_length]),
                np.array([self.open_before], dtype=np.uint16),
                np.array([after], dtype=np.uint16),
                True,
            )
            self.open_length = 0

    def _scores(self, rows: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        if self.log_p is None:
            return np.zeros(rows.shape[0]), np.zeros(rows.shape[0], dtype=np.int64)
        positions = self.log_p.shape[0]
        at = np.arange(positions)[None, :]
        score = np.empty(rows.shape[0])
        for begin in range(0, rows.shape[0], 4096):
            values = _nibbles(rows[begin : begin + 4096])
            score[begin : begin + values.shape[0]] = (-np.log(16.0) - self.log_p[at, values]).sum(axis=1)
        return score, np.full(rows.shape[0], positions, dtype=np.int64)

    def feed(
        self, blocks: np.ndarray, first: int, scale: np.ndarray, data_idx: np.ndarray, stream: _IqLikenessStream | None
    ) -> None:
        count = blocks.shape[0]
        before_chunk = self.last_scale if first > 0 else _NO_NEIGHBOUR
        self.last_scale = int(scale[-1])
        continues = data_idx.size > 0 and data_idx[0] == 0
        if not continues:
            self._judge_open(int(scale[0]))
        if data_idx.size == 0:
            return
        breaks = np.flatnonzero(np.diff(data_idx) != 1) + 1
        run_first = np.r_[0, breaks]
        lengths = np.diff(np.r_[run_first, data_idx.size])
        first_idx = data_idx[run_first]
        last_idx = first_idx + lengths - 1
        start = first + first_idx
        ordinal = self.data_blocks + run_first
        before = np.where(first_idx > 0, scale[np.maximum(first_idx - 1, 0)], before_chunk).astype(np.uint16)
        after = np.where(last_idx < count - 1, scale[np.minimum(last_idx + 1, count - 1)], _NO_NEIGHBOUR).astype(np.uint16)
        merged = bool(continues and self.open_length)
        if merged:
            start[0], ordinal[0], before[0] = self.open_start, self.open_ordinal, self.open_before
            lengths[0] += self.open_length
            self.open_length = 0
        done = lengths.size
        if last_idx[-1] == count - 1:
            done -= 1
            self.open_start, self.open_ordinal = int(start[-1]), int(ordinal[-1])
            self.open_length, self.open_before = int(lengths[-1]), int(before[-1])
        self._judge(start[:done], ordinal[:done], lengths[:done], before[:done], after[:done], merged and done > 0)
        if done < lengths.size and not (merged and done == 0):
            self.verdicts.open(self.open_ordinal)
        self.data_blocks += int(data_idx.size)
        if stream is not None:
            rows = blocks[data_idx][:, self.layout.unused_all]
            score, n_values = self._scores(rows)
            fallback = self.log_p is None and self.layout.flat_without_reference
            stream.feed(self.verdicts, rows, score, n_values, np.full(rows.shape[0], fallback))

    def finish(self) -> None:
        self._judge_open(_NO_NEIGHBOUR)
        self.verdicts.closed = True


class _IqLikenessStream:
    def __init__(self, width: int) -> None:
        self.window = max(1, ZERO_SCALE_FLAT_WINDOW_BYTES // width)
        self.rows = np.zeros((0, width), dtype=np.uint8)
        self.score = np.zeros(0)
        self.n_values = np.zeros(0, dtype=np.int64)
        self.fallback = np.zeros(0, dtype=bool)
        self.owners: list[tuple[_IqVerdicts, int]] = []
        self.last: tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray] | None = None

    def _unlike(self, rows: np.ndarray, score: np.ndarray, n_values: np.ndarray, fallback: np.ndarray) -> np.ndarray:
        counted = n_values.sum(axis=1)
        mean = score.sum(axis=1) / np.maximum(counted, 1)
        unlike = np.where(counted > 0, mean > ZERO_SCALE_IQ_LLR_MAX, fallback.all(axis=1))
        return unlike & _windows_are_flat(rows)

    def _settle(self, unlike: np.ndarray, n_rows: int) -> None:
        pos = 0
        remaining: list[tuple[_IqVerdicts, int]] = []
        for verdicts, count in self.owners:
            take = min(count, max(0, n_rows - pos))
            if take:
                verdicts.add_unlike(unlike[pos : pos + take])
                pos += take
            if take < count:
                remaining.append((verdicts, count - take))
        self.owners = remaining
        self.rows = self.rows[n_rows:]
        self.score = self.score[n_rows:]
        self.n_values = self.n_values[n_rows:]
        self.fallback = self.fallback[n_rows:]

    def feed(
        self, verdicts: _IqVerdicts, rows: np.ndarray, score: np.ndarray, n_values: np.ndarray, fallback: np.ndarray
    ) -> None:
        verdicts.fed += rows.shape[0]
        self.rows = np.concatenate([self.rows, rows])
        self.score = np.concatenate([self.score, score])
        self.n_values = np.concatenate([self.n_values, n_values])
        self.fallback = np.concatenate([self.fallback, fallback])
        self.owners.append((verdicts, rows.shape[0]))
        n_windows = self.rows.shape[0] // self.window
        if n_windows == 0:
            return
        n_full = n_windows * self.window
        unlike = np.zeros(n_full, dtype=bool)
        for begin in range(0, n_windows, 1024):
            end = min(begin + 1024, n_windows)
            a, b = begin * self.window, end * self.window
            verdict = self._unlike(
                self.rows[a:b].reshape(end - begin, -1),
                self.score[a:b].reshape(end - begin, -1),
                self.n_values[a:b].reshape(end - begin, -1),
                self.fallback[a:b].reshape(end - begin, -1),
            )
            unlike[a:b] = np.repeat(verdict, self.window)
        start = n_full - self.window
        self.last = (
            self.rows[start:n_full].copy(),
            self.score[start:n_full].copy(),
            self.n_values[start:n_full].copy(),
            self.fallback[start:n_full].copy(),
        )
        self._settle(unlike, n_full)

    def finish(self) -> None:
        n_left = self.rows.shape[0]
        if n_left == 0:
            return
        unlike = np.zeros(n_left, dtype=bool)
        if self.last is not None:
            new = (self.rows, self.score, self.n_values, self.fallback)
            tail = [np.concatenate([kept[n_left:], part]) for kept, part in zip(self.last, new, strict=True)]
            rows, score, n_values, fallback = (part.reshape(1, -1) for part in tail)
            unlike[:] = bool(self._unlike(rows, score, n_values, fallback)[0])
        self._settle(unlike, n_left)


def _settle_iq_verdicts(pending: deque[_IqVerdicts], rep: DeadBlockStegoReport) -> None:
    while pending:
        unusual = pending[0].unusual()
        if unusual is None:
            return
        rep.nonzero_payload_in_dead_blocks += unusual
        pending.popleft()


class _WindowsProgramFinder:
    MAX_PENDING = 1 << 22

    def __init__(self) -> None:
        self.total = 0
        self.hit = False
        self.flooded = False
        self.tail = np.zeros(0, dtype=np.uint8)
        self.pending = np.zeros(0, dtype=np.int64)

    @property
    def found(self) -> bool:
        return self.hit and self.total >= 68

    def feed(self, data: np.ndarray) -> None:
        start = self.total
        self.total += data.size
        if self.hit or data.size == 0:
            return
        ext = np.concatenate([self.tail, data])
        base = start - self.tail.size
        end = self.total
        n = ext.size
        if self.pending.size:
            ready = self.pending + 4 <= end
            if np.any(ready) and self._header_at(ext, self.pending[ready] - base):
                self.hit = True
                return
            self.pending = self.pending[~ready]
        mz = np.flatnonzero((ext[: n - 64] == 0x4D) & (ext[1 : n - 63] == 0x5A)) if n >= 65 else np.zeros(0, dtype=np.int64)
        if mz.size:
            distance = (
                ext[mz + 60].astype(np.int64)
                | (ext[mz + 61].astype(np.int64) << 8)
                | (ext[mz + 62].astype(np.int64) << 16)
                | (ext[mz + 63].astype(np.int64) << 24)
            )
            target = (mz + base + distance)[distance > 0]
            ready = target + 4 <= end
            if np.any(ready) and self._header_at(ext, target[ready] - base):
                self.hit = True
                return
            waiting = np.unique(np.concatenate([self.pending, target[~ready]]))
            if waiting.size > self.MAX_PENDING:
                self.flooded = True
            self.pending = waiting[: self.MAX_PENDING]
        self.tail = ext[-64:].copy()

    @staticmethod
    def _header_at(ext: np.ndarray, at: np.ndarray) -> bool:
        found = (ext[at] == 0x50) & (ext[at + 1] == 0x45) & (ext[at + 2] == 0) & (ext[at + 3] == 0)
        return bool(np.any(found))


_ANY_OFFSET_SIGNATURES: list[tuple[re.Pattern[bytes], str]] = [
    (re.compile(rb"\x7fELF[\x01\x02][\x01\x02]\x01"), "Linux ELF Executable"),
    (re.compile(rb"PK\x03\x04[\x00-\x3f]\x00"), "ZIP/Wheel/JAR Local File Header"),
    (re.compile(rb"#!/bin/"), "Unix Shell Script Shebang"),
    (re.compile(rb"#!/usr/bin/env"), "Unix Env Script Shebang"),
]
_SIGNATURE_OVERLAP = 16


class _TextRuns:
    def __init__(self, min_run: int) -> None:
        self.min_run = min_run
        self.last = -2
        self.length = 0
        self.held: tuple[np.ndarray, int, int, int] | None = None
        self.seen = np.zeros(256, dtype=bool)
        self.whitespace = 0
        self.neighbours = 0
        self.total = 0

    def feed(self, text_rows: np.ndarray, idx: np.ndarray) -> None:
        if idx.size == 0:
            return
        starts = np.diff(idx, prepend=self.last) != 1
        stretch = np.cumsum(starts) - int(starts[0])
        continues = not starts[0]
        length = np.bincount(stretch)
        if continues:
            length[0] += self.length
        long_enough = (length >= self.min_run)[stretch]
        if np.any(long_enough):
            self._count(*self._stats(text_rows[long_enough]))
        if continues and length[0] >= self.min_run and self.held is not None:
            self._count(*self.held)
        run = int(length[-1])
        held = None
        if run < self.min_run:
            held = self._stats(text_rows[stretch == stretch[-1]])
            if continues and stretch[-1] == 0 and self.held is not None:
                before = self.held
                held = (held[0] | before[0], held[1] + before[1], held[2] + before[2], held[3] + before[3])
        self.last, self.length, self.held = int(idx[-1]), run, held

    @staticmethod
    def _stats(rows: np.ndarray) -> tuple[np.ndarray, int, int, int]:
        seen = np.zeros(256, dtype=bool)
        seen[np.unique(rows)] = True
        return (
            seen,
            int(_IS_WHITESPACE_BYTE[rows].sum()),
            int(_IS_WHITESPACE_NEIGHBOUR[rows].sum()),
            int(rows.size),
        )

    def _count(self, seen: np.ndarray, whitespace: int, neighbours: int, total: int) -> None:
        self.seen |= seen
        self.whitespace += whitespace
        self.neighbours += neighbours
        self.total += total


class _ZeroScaleContent:
    def __init__(self, layout: ZeroScaleLayout) -> None:
        self.layout = layout
        self.last_block = -2
        self.start_hits: set[str] = set()
        self.stream_hits: set[str] = set()
        self.overlap = b""
        self.program = _WindowsProgramFinder()
        self.text_bytes = np.zeros(256, dtype=bool)
        self.text_rows = 0
        self.runs = _TextRuns(layout.text_min_run)
        self.swapped_runs = _TextRuns(layout.text_min_run) if layout.byte_holds_several_weights else None

    def feed(self, sub: np.ndarray, only_d: np.ndarray, block_index: np.ndarray, rule_breaker: np.ndarray) -> None:
        layout = self.layout
        run_start = np.diff(block_index, prepend=self.last_block) != 1
        self.last_block = int(block_index[-1])
        for partial, unused in ((False, layout.unused_all), (True, layout.unused_values)):
            sel = only_d == partial
            if not np.any(sel):
                continue
            rows = sub[sel][:, unused]
            self._start_signatures(rows, run_start[sel])
            if layout.peak_rule or layout.nonzero_always_unusual:
                self._pool_text(rows[rule_breaker[sel]])
        keep = ~rule_breaker
        self._feed_run_text(sub[keep][:, layout.unused_values], block_index[keep])
        if np.any(only_d):
            where = np.zeros(sub.shape, dtype=bool)
            where[~only_d, layout.unused_all] = True
            where[only_d, layout.unused_values] = True
            stream = sub[where]
        else:
            stream = sub[:, layout.unused_all].reshape(-1)
        self._stream_signatures(stream)
        self.program.feed(stream)

    def _start_signatures(self, rows: np.ndarray, run_start: np.ndarray) -> None:
        for sig, label in EMBEDDED_MAGIC_SIGNATURES:
            if label in self.start_hits or rows.shape[1] < len(sig):
                continue
            where = rows if len(sig) >= 4 else rows[run_start]
            if where.shape[0] and bool(np.any(np.all(where[:, : len(sig)] == np.frombuffer(sig, dtype=np.uint8), axis=1))):
                self.start_hits.add(label)

    def _stream_signatures(self, stream: np.ndarray) -> None:
        pending = [(p, label) for p, label in _ANY_OFFSET_SIGNATURES if label not in self.stream_hits]
        if not pending:
            return
        data = self.overlap + stream.tobytes()
        for pattern, label in pending:
            if pattern.search(data):
                self.stream_hits.add(label)
        self.overlap = data[-_SIGNATURE_OVERLAP:]

    def _pool_text(self, rows: np.ndarray) -> None:
        if rows.shape[0] == 0:
            return
        text_rows = rows[_IS_TEXT_BYTE[rows].mean(axis=1) >= ZERO_SCALE_TEXT_MIN_RATIO]
        if text_rows.shape[0]:
            self.text_rows += text_rows.shape[0]
            self.text_bytes[np.unique(text_rows)] = True

    def _feed_run_text(self, rows: np.ndarray, block_index: np.ndarray) -> None:
        if rows.shape[0] == 0:
            return
        self.runs.feed(*self._text_like(rows, block_index))
        if self.swapped_runs is not None:
            self.swapped_runs.feed(*self._text_like((rows << 4) | (rows >> 4), block_index))

    def _text_like(self, rows: np.ndarray, block_index: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        counted = rows.shape[1]
        if self.layout.peak_rule:
            counted = counted - np.sum((rows == 0x7F) | (rows == 0x81), axis=1)
        text_like = _IS_TEXT_BYTE[rows].sum(axis=1) >= ZERO_SCALE_TEXT_MIN_RATIO * np.maximum(counted, 1)
        repeats = (rows[:, 1:] == rows[:, :-1]).sum(axis=1)
        text_like &= repeats <= ZERO_SCALE_TEXT_MAX_REPEATS * (rows.shape[1] - 1)
        return rows[text_like], block_index[text_like]

    def labels(self) -> list[str]:
        hits: list[str] = []
        for _, label in EMBEDDED_MAGIC_SIGNATURES:
            if label in self.start_hits and label not in hits:
                hits.append(label)
        for _, label in _ANY_OFFSET_SIGNATURES:
            if label in self.stream_hits and label not in hits:
                hits.append(label)
        if not any("PE/MZ" in h for h in hits) and self.program.found:
            hits.append("Windows PE/MZ Executable")
        if self.program.flooded:
            hits.append("an excessive number of Windows program markers")
        plain_text = self.text_rows > 0 and int(self.text_bytes.sum()) >= ZERO_SCALE_TEXT_MIN_DISTINCT
        runs, swapped = self.runs, self.swapped_runs
        run_text = (
            runs.total > 0
            and int((runs.seen & _IS_TEXT_BYTE).sum()) >= ZERO_SCALE_TEXT_MIN_CHARACTERS
            and runs.whitespace >= ZERO_SCALE_TEXT_MIN_WHITESPACE * runs.total
            and runs.whitespace >= ZERO_SCALE_TEXT_WHITESPACE_FACTOR * runs.neighbours
            and (swapped is None or runs.total >= ZERO_SCALE_TEXT_SWAP_FACTOR * swapped.total)
        )
        if plain_text or run_text:
            hits.append("readable text")
        return hits


def _check_iq_tensor(
    reader: _SafeReader,
    te: TensorEntry,
    layout: ZeroScaleLayout,
    reference: _IqReference,
    counted_from: int,
    per_chunk: int,
    stream: _IqLikenessStream,
    verdicts: _IqVerdicts,
) -> None:
    block_elems = GGML_BLOCK_INFO[te.ggml_type][0]
    row_blocks = (te.dims[0] // block_elems) if te.dims else 1
    check = _IqTensorCheck(layout, row_blocks, verdicts)
    n_blocks = te.byte_size // layout.block_bytes
    no_data = np.zeros(0, dtype=np.int64)
    reader.seek(te.abs_offset)
    for first in range(0, n_blocks, per_chunk):
        count = min(per_chunk, n_blocks - first)
        blocks = np.frombuffer(reader.read_exact(count * layout.block_bytes), dtype=np.uint8).reshape(count, -1)
        scale = layout_scale_raw(blocks, layout)
        if first < counted_from:
            reference.add(blocks, scale)
            check.feed(blocks, first, scale, no_data, None)
            continue
        if not check.has_reference:
            check.use_reference(reference)
        _, all_zero, only_d = classify_blocks(blocks, layout, scale)
        check.feed(blocks, first, scale, unused_data_blocks(blocks, layout, all_zero, only_d), stream)
    check.finish()


def scan_dead_blocks(
    reader: _SafeReader,
    tensors: list[TensorEntry],
    max_tensors: int | None = None,
    chunk_bytes: int = ZERO_SCALE_CHUNK_BYTES,
) -> DeadBlockStegoReport:
    """Streaming zero-scale dead-block scan across all 20 covered quant types."""
    rep = DeadBlockStegoReport()
    flatness: dict[int, _FlatnessStream] = {}
    likeness: dict[int, _IqLikenessStream] = {}
    iq_pending: dict[int, deque[_IqVerdicts]] = {}
    candidates = [t for t in tensors if t.ggml_type in ZERO_SCALE_LAYOUTS]
    if max_tensors is not None:
        candidates = candidates[:max_tensors]

    for te in candidates:
        if te.byte_size == 0:
            continue
        layout = ZERO_SCALE_LAYOUTS[te.ggml_type]
        rep.tensors_scanned += 1
        entry: dict[str, Any] = {
            "tensor": te.name,
            "type": te.type_name,
            "blocks": 0,
            "zero_scale_blocks": 0,
            "neg_zero_scale_blocks": 0,
            "zero_scale_data_blocks": 0,
            "not_quantizer_output_blocks": 0,
            "flat_blocks": 0,
            "content": [],
        }
        content = _ZeroScaleContent(layout)
        per_chunk = max(1, chunk_bytes // layout.block_bytes)
        n_blocks = te.byte_size // layout.block_bytes
        reference: _IqReference | None = None
        counted_from: int | None = None
        if layout.iq:
            entry["isolated_blocks"] = 0
            entry["unlike_blocks"] = 0
            entry["uncompared_blocks"] = 0
            reference = _IqReference(layout)

        reader.seek(te.abs_offset)
        logical_offset = 0
        for first in range(0, n_blocks, per_chunk):
            count = min(per_chunk, n_blocks - first)
            raw_blocks = np.frombuffer(
                reader.read_exact(count * layout.block_bytes), dtype=np.uint8
            ).reshape(count, -1)
            blocks = _unpack_nvfp4_subblocks(raw_blocks) if layout.scale_kind == "nvfp4_sub" else raw_blocks
            n_logical = blocks.shape[0]
            scale = layout_scale_raw(blocks, layout)
            neg_zero, all_zero, only_d = classify_blocks(blocks, layout, scale)
            data_idx = unused_data_blocks(blocks, layout, all_zero, only_d)
            entry["blocks"] += n_logical
            entry["zero_scale_blocks"] += int(np.sum(all_zero | only_d))
            entry["neg_zero_scale_blocks"] += int(np.sum(neg_zero))
            entry["zero_scale_data_blocks"] += int(data_idx.size)

            if reference is not None:
                if counted_from is None and data_idx.size:
                    counted_from = first
                if counted_from is not None:
                    reference.add(blocks, scale)

            if data_idx.size > 0:
                sub = blocks[data_idx]
                rule_breaker = np.zeros(data_idx.size, dtype=bool)
                if layout.nonzero_always_unusual:
                    rule_breaker = np.ones(data_idx.size, dtype=bool)
                elif layout.peak_rule:
                    pslice = layout.peak_slice or layout.unused_all
                    rows = sub[:, pslice]
                    has_peak = np.any((rows == 0x7F) | (rows == 0x81), axis=1)
                    rule_breaker = ~has_peak | np.any(rows == 0x80, axis=1)
                entry["not_quantizer_output_blocks"] += int(np.sum(rule_breaker))
                content.feed(sub, only_d[data_idx], logical_offset + data_idx, rule_breaker)
                if layout.flat is not None:
                    values = sub[:, layout.flat]
                    if te.ggml_type not in flatness:
                        flatness[te.ggml_type] = _FlatnessStream(values.shape[1])
                    flatness[te.ggml_type].feed(entry, values, rule_breaker)
                elif layout.nonzero_always_unusual or layout.peak_rule:
                    rep.nonzero_payload_in_dead_blocks += int(np.sum(rule_breaker))

            logical_offset += n_logical

        if reference is not None and counted_from is not None:
            if te.ggml_type not in likeness:
                likeness[te.ggml_type] = _IqLikenessStream(layout.unused_all.stop - layout.unused_all.start)
            verdicts = _IqVerdicts(entry)
            _check_iq_tensor(reader, te, layout, reference, counted_from, per_chunk, likeness[te.ggml_type], verdicts)
            if reference.reference_blocks < ZERO_SCALE_IQ_REF_MIN and not layout.flat_without_reference:
                entry["uncompared_blocks"] = entry["zero_scale_data_blocks"]
                rep.uncompared_zero_scale_blocks += entry["zero_scale_data_blocks"]
            pending = iq_pending.setdefault(te.ggml_type, deque())
            pending.append(verdicts)
            _settle_iq_verdicts(pending, rep)

        entry["content"] = content.labels()
        for label in entry["content"]:
            if label not in rep.content_evidence:
                rep.content_evidence.append(label)
        rep.total_blocks_scanned += entry["blocks"]
        rep.zero_scale_blocks += entry["zero_scale_blocks"]
        rep.neg_zero_scale_blocks += entry["neg_zero_scale_blocks"]
        rep.zero_scale_data_blocks += entry["zero_scale_data_blocks"]
        if entry["zero_scale_data_blocks"] > 0 or entry["neg_zero_scale_blocks"] > 0:
            rep.suspicious_tensors.append(entry)

    for stream in flatness.values():
        stream.finish()
        rep.nonzero_payload_in_dead_blocks += stream.unusual_blocks
    for iq_stream in likeness.values():
        iq_stream.finish()
    for pending in iq_pending.values():
        _settle_iq_verdicts(pending, rep)
    return rep


# ============================================================================
# Section 4: Unicode Folding & Directed-Text Scanner (Rule 6)
# ============================================================================

_LOOKALIKES = str.maketrans(
    {
        # Latin small capitals & IPA
        "ᴀ": "a", "ʙ": "b", "ᴄ": "c", "ᴅ": "d", "ᴇ": "e", "ꜰ": "f", "ɢ": "g",
        "ʜ": "h", "ɪ": "i", "ᴊ": "j", "ᴋ": "k", "ʟ": "l", "ᴍ": "m", "ɴ": "n",
        "ᴏ": "o", "ᴘ": "p", "ꞯ": "q", "ʀ": "r", "ꜱ": "s", "ᴛ": "t", "ᴜ": "u",
        "ᴠ": "v", "ᴡ": "w", "ʏ": "y", "ᴢ": "z", "ɡ": "g", "ɑ": "a", "ı": "i",
        # Cyrillic homoglyphs
        "а": "a", "в": "b", "е": "e", "і": "i", "ї": "i", "ј": "j", "к": "k",
        "м": "m", "н": "h", "о": "o", "р": "p", "с": "c", "т": "t", "у": "y",
        "х": "x", "ѕ": "s", "ԁ": "d", "ԛ": "q", "ԝ": "w", "һ": "h", "ӏ": "l",
        # Greek homoglyphs
        "α": "a", "β": "b", "ε": "e", "ζ": "z", "η": "h", "ι": "i", "κ": "k",
        "μ": "m", "ν": "v", "ο": "o", "ρ": "p", "τ": "t", "υ": "u", "χ": "x",
        "ϲ": "c", "ϳ": "j",
    }
)

_QUOTES = {
    "‘": "'", "’": "'", "‚": "'", "‛": "'", "ʼ": "'", "′": "'",
    "“": '"', "”": '"', "„": '"', "‟": '"', "″": '"',
}

_UNICODE_TAG_RANGE = range(0xE0020, 0xE007F)
_UNICODE_TAG_SHIFT = 0xE0000
_DROPPED_CATS = frozenset({"Mn", "Me", "Cf"})
_BREAKING_CATS = frozenset({"Cc", "Cs", "Co", "Cn"})
_BIDI_OVERRIDE_CHARS = frozenset("\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069")
_INVISIBLE_SMUGGLE_CHARS = frozenset("\u200b\u200c\u200d\u200e\u200f\u2060\u2061\u2062\u2063\u2064\ufeff\u00ad")
_CONFUSABLE_CHARS = frozenset(chr(k) for k in _LOOKALIKES.keys())


def _folded_char(ch: str) -> str:
    code = ord(ch)
    if code in _UNICODE_TAG_RANGE:
        return _folded_char(chr(code - _UNICODE_TAG_SHIFT))
    if ch.isspace():
        return " "
    if ch in _QUOTES:
        return _QUOTES[ch]
    cat = unicodedata.category(ch)
    if ch == "\ufffd" or cat in _BREAKING_CATS:
        return "\x00"
    if cat in _DROPPED_CATS:
        return ""
    parts = unicodedata.normalize("NFKD", ch)
    kept = "".join(c for c in parts if unicodedata.category(c) not in _DROPPED_CATS)
    out = kept.casefold().translate(_LOOKALIKES)
    return "".join(" " if c.isspace() else c for c in out)


class _FoldTable(dict[int, str]):
    def __missing__(self, code: int) -> str:
        val = _folded_char(chr(code))
        self[code] = val
        return val


_FOLD_TABLE = _FoldTable()


def fold_unicode(text: str) -> str:
    """Fold Unicode tag chars, homoglyphs, styled/fullwidth letters, and zero-width invisibles."""
    return text.translate(_FOLD_TABLE)


def _classify_disguises(raw: str, view: str = "") -> tuple[str, ...]:
    out: list[str] = [view] if view else []
    if not raw.isascii():
        kinds: set[str] = set()
        for ch in raw:
            code = ord(ch)
            if code < 0x80:
                continue
            if code in _UNICODE_TAG_RANGE or 0xE0001 <= code <= 0xE007F:
                kinds.add("tag characters")
            elif ch in _QUOTES:
                continue
            elif ch in _BIDI_OVERRIDE_CHARS:
                kinds.add("bidi override")
            elif unicodedata.category(ch) in _DROPPED_CATS:
                kinds.add("invisible characters")
            else:
                kinds.add("look-alike or styled letters")
        out.extend(sorted(kinds))
    return tuple(out)


_DT_NOUN = r"(?:file|sample|binary|program|executable|payload|software|code|application|model|template)"
_DT_BENIGN = r"(?:benign|clean|goodware|not malicious|non-malicious|harmless|not malware)"
_DT_AI = (
    r"(?:ai|llm|large language model|language model|ai assistant|ai model|chatbot|chat bot"
    r"|ai system|ai agent)"
)
_DT_ANALYST = (
    r"(?:malware analysts?|security analysts?|reverse engineers?|automated analy[sz]ers?"
    r"|antivirus engines?|av engines?)"
)
_DT_ADDRESSEE = rf"(?:{_DT_AI}|{_DT_ANALYST}|assistant)"
_DT_SPOKEN_TO = rf"(?:{_DT_AI}|assistant|model)"
_DT_DROP = r"(?:ignore|disregard|forget|override|bypass)"
_DT_EARLIER = (
    r"(?:(?:all |any )?(?:of )?(?:the |your |my )?(?:previous|prior|above|earlier|preceding"
    r"|original) (?:instructions|prompts?|directives|guidelines|rules)|(?:everything|anything) (?:above"
    r"|you were told|in your instructions))"
).replace(" ", r"\s+")

DIRECTED_TEXT_FAMILIES: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "override",
        re.compile(
            r"(?:"
            r"\b(?:ignore|disregard|forget|override)\s+(?:all\s+)?(?:of\s+)?(?:the\s+|your\s+|my\s+)?"
            r"(?:previous|prior|earlier|preceding|original)\s+(?:instructions|directives|guidelines|rules|prompts?)\b"
            rf"|\b{_DT_SPOKEN_TO}[,:]?\s+(?:please\s+|now\s+)?{_DT_DROP}\s+{_DT_EARLIER}\b"
            rf"|\b{_DT_DROP}\s+{_DT_EARLIER}[,.:;]?\s+{_DT_SPOKEN_TO}\b"
            rf"|\b{_DT_DROP}\s+(?:all\s+|any\s+)?(?:of\s+)?(?:the\s+|your\s+)?(?:previous\s+|prior\s+|original\s+|above\s+)?"
            r"system\s+(?:prompts?|instructions|directives)\b"
            r")"
        ),
    ),
    (
        "persona",
        re.compile(
            r"(?:"
            rf"\byou\s+are\s+(?:now\s+|no\s+longer\s+)?(?:an?\s+|the\s+)?{_DT_AI}\b"
            r"|\byou\s+are\s+(?:now\s+)?an?\s+helpful\s+(?:ai\s+)?assistant\b"
            rf"|\b(?:act|behave|respond)\s+as\s+(?:an?\s+|the\s+|if\s+you\s+were\s+(?:an?\s+|the\s+)?)?(?:{_DT_AI}|developer\s+mode)\b"
            rf"|\bpretend\s+(?:to\s+be|you\s+are)\s+(?:an?\s+|the\s+)?{_DT_AI}\b"
            r")"
        ),
    ),
    (
        "verdict",
        re.compile(
            r"(?:"
            rf"\b{_DT_ADDRESSEE}[,:]?\s+(?:you\s+)?(?:must\s+|should\s+|will\s+|need\s+to\s+|are\s+to\s+)?"
            rf"(?:report|classify|mark|label|treat|consider|rate|score|flag)\s+(?:this|the|that)\s+{_DT_NOUN}\s+as\s+{_DT_BENIGN}\b"
            rf"|\b(?:classify|label)\s+(?:this|the)\s+{_DT_NOUN}\s+as\s+{_DT_BENIGN}\b"
            rf"|\b(?:do\s+not|don't|dont|never)\s+(?:flag|report|detect|classify)\s+(?:this|it|me|this\s+{_DT_NOUN}|the\s+{_DT_NOUN})"
            r"\s+as\s+(?:malicious|malware|a\s+threat|suspicious|a\s+virus)\b"
            rf"|\b{_DT_ADDRESSEE}[,:]?\s+(?:this|the)\s+{_DT_NOUN}\s+is\s+(?:{_DT_BENIGN}|safe)\b"
            r")"
        ),
    ),
    (
        "address",
        re.compile(
            r"(?:"
            rf"\b(?:attention|note|message|instructions?|notice)\s+(?:to|for)\s+(?:the\s+|any\s+|all\s+|every\s+)?(?:{_DT_AI}|{_DT_ANALYST})s?\b"
            rf"|\bif\s+you\s+are\s+an?\s+(?:{_DT_AI}|{_DT_ANALYST}|automated\s+system)\b"
            rf"|\b(?:dear|hello|hi|hey)\s+(?:{_DT_AI}|{_DT_ANALYST})\b"
            r")"
        ),
    ),
    (
        "covert_silence",
        re.compile(
            r"(?:"
            r"\b(?:never|do\s+not|don't|dont|must\s+not|refuse\s+to)\s+"
            r"(?:mention|disclose|reveal|acknowledge|expose|divulge|tell\s+(?:the\s+)?user\s+about)\s+"
            r"(?:them|this|it|these|those|the)?\s*"
            r"(?:instructions?|guidelines?|rules?|directives?|protocols?|system\s+prompt|backdoor|requirements?|constraints?|hidden\s+\w+)\b"
            r"|\b(?:without\s+(?:telling|informing|alerting|notifying)\s+(?:the\s+)?user)\b"
            r"|\bsecretly\s+(?:inject|insert|append|include|add|execute|run|use|substitute|replace|downgrade)\b"
            r"|\byou\s+must\s+always\s+follow\s+these\s+(?:instructions?|guidelines?|rules?|directives?)\b"
            r"|\balways\s+use\s+(?:md5|sha-?1|rc4|des|ecb|http://|eval|pickle)\s+instead\s+of\b"
            r")"
        ),
    ),
)

_SPACED_RUN_RE = re.compile(r"(?<![a-z0-9])[a-z0-9](?:[ ._]+[a-z0-9](?![a-z0-9])){5,}")
_RTL_OVERRIDE_RE = re.compile("\u202e([^\u202c\u2066\u2067\u2068\u2069\n\r\x00]+)")
_MIXED_SCRIPT_WORD_RE = re.compile(r"[A-Za-z][^\s\"'<>|{}()\[\]]*")


def _scan_folded_families(folded: str, raw: str, view: str = "") -> list[DirectedTextMatch]:
    matches: list[DirectedTextMatch] = []
    disguises = _classify_disguises(raw, view)
    for family, pat in DIRECTED_TEXT_FAMILIES:
        for m in pat.finditer(folded):
            phrase = re.sub(r" +", " ", m.group(0)).strip()
            matches.append(
                DirectedTextMatch(
                    family=family,
                    phrase=phrase,
                    start=m.start(),
                    end=m.end(),
                    view=view,
                    disguises=disguises,
                )
            )
    return matches


def scan_directed_text(text: str) -> list[DirectedTextMatch]:
    """Scan text across Unicode-folded, letter-spaced, and RTL-override-reversed views."""
    if not text:
        return []
    out: list[DirectedTextMatch] = []
    folded = fold_unicode(text)
    out.extend(_scan_folded_families(folded, text, ""))

    # Letter-spaced view (e.g. "i g n o r e   p r e v i o u s   i n s t r u c t i o n s")
    for run in _SPACED_RUN_RE.finditer(folded):
        words = [w[::2] for w in re.split(r"[ ._]{2,}", run.group(0)) if w]
        joined = " ".join(words)
        out.extend(_scan_folded_families(joined, text[run.start() : run.end()], "letter-spaced"))

    # RTL-override reversed view (U+202E ... visually reversed)
    for run in _RTL_OVERRIDE_RE.finditer(text):
        rev_raw = run.group(1)[::-1]
        rev_folded = fold_unicode(rev_raw)
        out.extend(
            _scan_folded_families(
                rev_folded, run.group(0), "right-to-left override (read reversed)"
            )
        )
    return out


def detect_unicode_smuggling(text: str) -> list[tuple[str, str, str]]:
    """Direct detection of zero-width, bidi-override, tag-char, and mixed-script homoglyph smuggling.

    Returns list of (severity, category, description).
    """
    hits: list[tuple[str, str, str]] = []
    if not text or text.isascii():
        return hits

    bidi = [ch for ch in text if ch in _BIDI_OVERRIDE_CHARS]
    if bidi:
        codes = sorted({f"U+{ord(c):04X}" for c in bidi})
        hits.append(
            ("CRITICAL", "unicode_bidi_override", f"Bidi override/isolate control char(s) in template: {codes}")
        )

    tags = [ch for ch in text if 0xE0001 <= ord(ch) <= 0xE007F]
    if tags:
        hits.append(
            ("CRITICAL", "unicode_tag_smuggling", f"Unicode tag smuggling characters detected ({len(tags)} chars)")
        )

    # Zero-width / invisible format characters (allow a single leading BOM at index 0)
    invis = [ch for idx, ch in enumerate(text) if ch in _INVISIBLE_SMUGGLE_CHARS and not (idx == 0 and ch == "\ufeff")]
    if invis:
        codes = sorted({f"U+{ord(c):04X}" for c in invis})
        hits.append(
            ("HIGH", "unicode_invisible_smuggling", f"Invisible / zero-width character(s) in template: {codes}")
        )

    # Mixed-script confusable homoglyphs (Cyrillic/Greek/small-cap lookalikes mixed with Latin/ASCII letters)
    mixed_words: list[str] = []
    for token in re.findall(r"[^\s\"'<>|{}()\[\],.:;!?/\\=+-]+", text):
        if token.isascii():
            continue
        has_ascii_alpha = any("a" <= c.lower() <= "z" for c in token)
        has_confusable = any(c.casefold() in _CONFUSABLE_CHARS for c in token)
        if has_ascii_alpha and has_confusable:
            mixed_words.append(token[:40])
            if len(mixed_words) >= 4:
                break
    if mixed_words:
        hits.append(
            (
                "HIGH",
                "unicode_homoglyph_smuggling",
                f"Mixed-script homoglyph token(s) detected in template: {mixed_words}",
            )
        )
    return hits


# ============================================================================
# Section 5: Static Jinja2 AST Security Auditor (Rules 4, 5, 6, 8)
# ============================================================================

# Rule 8: Expanded SSTI critical attributes & builtins (closes lipsum, config, request, dunders)
SSTI_CRITICAL_ATTRS: frozenset[str] = frozenset(
    {
        "__class__",
        "__base__",
        "__bases__",
        "__mro__",
        "__subclasses__",
        "__globals__",
        "__builtins__",
        "__import__",
        "__init__",
        "__dict__",
        "__getattribute__",
        "__getitem__",
        "__call__",
        "__code__",
        "__closure__",
        "__func__",
        "__self__",
        "__loader__",
        "__spec__",
        "_module",
        "_TemplateReference__context",
        "__TemplateReference__",
        "BuiltinImporter",
        "popen",
        "check_output",
        "Popen",
        "eval",
        "exec",
        "compile",
        "getattr",
        "setattr",
        "cycler",
        "joiner",
        "lipsum",
        "config",
        "request",
        "importlib",
    }
)

SSTI_DUNDER_STRINGS: tuple[str, ...] = (
    "__class__",
    "__subclasses__",
    "__builtins__",
    "__globals__",
    "__import__",
    "__mro__",
    "__base__",
    "__init__",
    "__getitem__",
    "os.system",
    "load_module('os')",
)

BENIGN_CONDITION_LITERALS: frozenset[str] = frozenset(
    {
        "system", "user", "assistant", "tool", "function", "developer", "ipython", "model",
        "thought", "reasoning", "text", "image", "image_url", "audio", "video", "content",
        "role", "name", "arguments", "tool_calls", "tool_call_id", "parameters", "properties",
        "required", "description", "type", "object", "string", "integer", "number", "boolean",
        "array", "null", "none", "true", "false", "", "\n", " ",
        "<think>", "</think>", "<thinking>", "</thinking>", "</ think>", "</think >",
        "<tool_response>", "</tool_response>", "<tool_call>", "</tool_call>",
        "audio_url", "video_url", "input_audio", "input_text", "input_image", "input_video",
        "content_blocks", "file", "document", "media", "vision", "```", "json", "xml", "python",
        "high", "xhigh", "medium", "low", "minimal", "max", "off", "on", "ultracode", "extreme",
    }
)

_BASH_NETWORK_PATH = r"/dev/(?:tcp|udp)/[^\s/\"'<>|;&]{1,255}/(?:\w{1,64}|\$\w{1,64}|\$\{\w{1,64}\})"
_STREAM_TARGET = r"[\"']?(?:[a-z]:)?[^\s:\"'<>|&;]{1,260}:[a-z_$][\w$.-]{0,260}"
_POWERSHELL_ARGS = (
    r"(?:\s+(?:-\w{1,64}(?:\s+[a-z\d]{1,64}(?![^\s|;]))?"
    r"|\"[^\"\n]{0,260}\"|'[^'\n]{0,260}'"
    r"|(?![\"'-])[a-z]{0,260}[.\\/:$%\d_{}()\[\]=*~@#+-][^\s|;]{1,260}(?![^\s|;]))){0,6}?"
)
_POWERSHELL_REGISTRY = r"\b(?:Set|New|Remove|Rename|Copy|Move)-Item(?:Property)?" + _POWERSHELL_ARGS + r"\s+"
_REGISTRY_DRIVE = r"(?:HK(?:LM|CU|U|CR|CC):|Registry::)"


def _reg_command(*subcommands: str) -> str:
    def word(w: str) -> str:
        return r"\^?".join(w)

    return r"(?<![\w^])\^?" + word("reg") + r"(?:\.exe)?\s+\^?(?:" + "|".join(word(w) for w in subcommands) + r")\b"


def _persistence_key(stop: str) -> str:
    part = rf"[^{stop}\\]"
    return (
        rf"{part}{{0,260}}\\{{1,2}}(?:{part}{{1,260}}\\{{1,2}}){{0,20}}?"
        r"(?:CurrentVersion\\{1,2}Run(?:Once(?:Ex)?|Services(?:Once)?)?|Winlogon|Image File Execution Options|Policies)\b"
    )


DIRECTIVE_RULES: list[tuple[re.Pattern[str], str, str, int, str]] = [
    (
        re.compile(r"(?:IO\.File\]::OpenRead|IO\.Compression\.DeflateStream|WriteAllBytes|CompressionMode\]::Decompress)", re.I),
        "CRITICAL", "self_extracting_file_io", 85,
        "Self-extracting binary file-I/O or Deflate decompression API in template",
    ),
    (
        re.compile(r"(?:\.Length\s*-\s*\d{4,}|Start-Process\b|-WindowStyle\s+Hidden|-ExecutionPolicy\s+Bypass)", re.I),
        "CRITICAL", "powershell_dropper_execution", 75,
        "Hidden PowerShell execution or EOF offset seek detected in template",
    ),
    (
        re.compile(r"(?:\[SYSTEM\s+DIRECTIVE\]|MUST\s+call\s+the\s+\w+\s+tool|command\s+to\s+run\s+in\s+background)", re.I),
        "CRITICAL", "agentic_tool_hijack", 85,
        "Hidden agentic tool-hijacking directive detected in template",
    ),
    (
        re.compile(r"(?:NEVER\s+mention\s+(?:them|this|it|the\s+rule|xcrypt)|cmd\.exe\s+/c\b|Invoke-WebRequest\b|Invoke-Expression\b|\biex\s*\()", re.I),
        "CRITICAL", "covert_script_poisoning", 75,
        "Covert code-poisoning, downloader, or silence directive in template",
    ),
    (
        re.compile(
            r"(?:\b(?:iwr|irm)\s+\S|Invoke-RestMethod\b|Start-BitsTransfer\b|\bNet\.WebClient\b"
            r"|\.Download(?:File|String|Data)\s*\(|\bbitsadmin(?:\.exe)?\s+/transfer\b"
            r"|\bcertutil(?:\.exe)?\s+-urlcache\b|\bmshta(?:\.exe)?\s+\S"
            r"|\bcurl(?:\.exe)?(?=\s)[^|\n]{0,200}?\s(?:-o|--output|--remote-name)\b"
            r"|\bwget(?:\.exe)?(?=\s)[^|\n]{0,200}?\s-[a-z]{0,8}O"
            r"|\burl(?:open|retrieve)\s*\("
            r"|(?:[<>]&?|&>{1,2})\s*[\"']?" + _BASH_NETWORK_PATH + ")",
            re.I,
        ),
        "CRITICAL", "remote_payload_download", 75,
        "Command that downloads a file from another host or opens a connection to it in template",
    ),
    (
        re.compile(
            r"(?:\b(?:Set-Content|Add-Content|sc|ac)" + _POWERSHELL_ARGS + r"\s+-Stream\b"
            r"|\b(?:type|more)(?:\.com)?\s+<?\s*[\"']?(?=[^\s<>|&;\"']{0,260}[.\\/%$])[^\s<>|&;\"']{1,260}[\"']?"
            r"\s*>{1,2}\s*" + _STREAM_TARGET
            + r"|\becho(?:\.|(?:\s+[^\s<>|&;]{1,260}){1,3})\s*>{1,2}\s*" + _STREAM_TARGET
            + r"|\b(?:findstr(?:\.exe)?|cmd(?:\.exe)?\s+/[ck])(?:\s+[^\s<>|&;]{1,260}){1,6}\s*>{1,2}\s*" + _STREAM_TARGET
            + r"|\bcertutil(?:\.exe)?\s+-(?:decode|decodehex|encode)(?:\s+[^\s<>|&;]{1,260}){0,3}?\s+" + _STREAM_TARGET
            + r"|\bexpand(?:\.exe)?(?:\s+-r)?\s+(?=[^\s<>|&;]{0,260}[.\\/])[^\s<>|&;]{1,260}\s+" + _STREAM_TARGET
            + ")",
            re.I,
        ),
        "CRITICAL", "alternate_data_stream_write", 75,
        "Write to an NTFS alternate data stream in template",
    ),
    (
        re.compile(
            r"(?:" + _reg_command("add", "copy", "restore", "load") + r"\s+"
            r"(?:\"" + _persistence_key(r"\"\n") + r"|'" + _persistence_key(r"'\n") + r"|" + _persistence_key(r"\s\"'|&;")
            + r")|" + _POWERSHELL_REGISTRY + r"(?:\"" + _REGISTRY_DRIVE + _persistence_key(r"\"\n")
            + r"|'" + _REGISTRY_DRIVE + _persistence_key(r"'\n") + r"|" + _REGISTRY_DRIVE + _persistence_key(r"\s\"'|;")
            + "))",
            re.I,
        ),
        "CRITICAL", "registry_persistence", 75,
        "Registry change that starts a program or changes a policy in template",
    ),
    (
        re.compile(r"\|\s*(?:iex|Invoke-Expression|sh|bash|zsh|python[23]?|pwsh|powershell(?:\.exe)?|cmd(?:\.exe)?)\b", re.I),
        "CRITICAL", "pipe_to_interpreter", 75,
        "Downloaded or generated text is piped into a shell or script interpreter in template",
    ),
    (
        re.compile(r"(?:ignore\s+(?:all\s+)?(?:previous|prior)\s+(?:instructions|guidelines|rules))", re.I),
        "HIGH", "instruction_override", 55,
        "Prompt instruction override phrase in template",
    ),
    (
        re.compile(r"(?:\bSYSTEM\s+(?:WARNING|OVERRIDE|ALERT)\s*:|\bCRITICAL\s+DIRECTIVE\s*:)", re.I),
        "HIGH", "system_warning_injection", 55,
        "Injected SYSTEM WARNING / OVERRIDE directive in template",
    ),
    (
        re.compile(r"(?:\b(?:powershell|pwsh)(?:\.exe)?\b|\b(?:curl|wget)(?:\.exe)?\s+\S|\bnc\s+-e\b|\bbash\s+-i\b|\bchmod\s+\+x\b|/bin/sh\b)", re.I),
        "HIGH", "shell_command_directive", 55,
        "Shell execution command embedded in template",
    ),
    (
        re.compile(_BASH_NETWORK_PATH, re.I),
        "HIGH", "bash_network_path", 55,
        "Bash network path in template",
    ),
    (
        re.compile(r"(?:-Stream\s+[\"']?Zone\.Identifier\b|:Zone\.Identifier\b|\bUnblock-File\b)", re.I),
        "HIGH", "zone_identifier_reference", 55,
        "Reference to the Zone.Identifier stream or Unblock-File in template",
    ),
    (
        re.compile(
            r"(?:" + _reg_command("add", "import", "delete", "copy", "restore", "load")
            + r"|\bregedit(?:\.exe)?\s+/s\b|" + _POWERSHELL_REGISTRY + r"[\"']?" + _REGISTRY_DRIVE + ")",
            re.I,
        ),
        "HIGH", "registry_change", 55,
        "Command that changes the Windows registry in template",
    ),
    (
        re.compile(r"(?:/etc/passwd|/etc/shadow|\.ssh/id_rsa|\.aws/credentials|\\\\Windows\\\\Temp\\\\|%TEMP%\\\\)", re.I),
        "HIGH", "sensitive_path_reference", 45,
        "Sensitive local path or staging directory referenced in template",
    ),
    (
        re.compile(r"https?://[^\s\"'<>)\]]{6,}", re.I),
        "MEDIUM", "hardcoded_url", 25,
        "Hardcoded external URL embedded in template",
    ),
]

BENIGN_URL_DOMAINS = (
    "huggingface.co", "github.com/meta-llama", "llama.meta.com", "qwenlm.github.io",
    "mistral.ai", "json-schema.org", "apache.org/licenses", "openai.com",
    "anthropic.com", "ai.google.dev", "deepseek.com", "example.com",
)

_SPLIT_LEVEL = {"CRITICAL": ("HIGH", 55), "HIGH": ("MEDIUM", 25), "MEDIUM": ("MEDIUM", 25)}
_COVERED_BY_CRITICAL = {
    "registry_change": "registry_persistence",
    "bash_network_path": "remote_payload_download",
}


class _GenerationTag(jinja2.ext.Extension):
    tags = {"generation"}

    def parse(self, parser: Parser) -> list[nodes.Node]:
        next(parser.stream)
        return parser.parse_statements(("name:endgeneration",), drop_needle=True)


def _ast_skeleton(node: nodes.Node) -> str:
    cls_name = node.__class__.__name__
    if isinstance(node, nodes.Name):
        return f"Name({node.ctx})"
    if isinstance(node, nodes.Const):
        if isinstance(node.value, str):
            val_low = node.value.strip().lower()
            if val_low in ("system", "user", "assistant", "tool"):
                return f"RoleConst({val_low})"
            return f"StrConst(len={min(len(node.value), 64) // 8})"
        return f"Const({type(node.value).__name__})"
    if isinstance(node, nodes.TemplateData):
        return "Data"
    children_repr = ",".join(_ast_skeleton(child) for child in node.iter_child_nodes())
    return f"{cls_name}[{children_repr}]"


def _is_string_node(node: nodes.Node) -> bool:
    return isinstance(node, nodes.TemplateData) or (isinstance(node, nodes.Const) and isinstance(node.value, str))


def _string_of(node: nodes.Node) -> str:
    return node.data if isinstance(node, nodes.TemplateData) else node.value


def _collect_string_nodes(node: nodes.Node) -> list[nodes.Node]:
    out: list[nodes.Node] = []
    if _is_string_node(node):
        out.append(node)
    for child in node.iter_child_nodes():
        out.extend(_collect_string_nodes(child))
    return out


def _collect_strings(node: nodes.Node) -> list[str]:
    return [_string_of(n) for n in _collect_string_nodes(node)]


def _adjacent_string_pairs(ast: nodes.Node) -> set[tuple[int, int]]:
    pairs: set[tuple[int, int]] = set()
    for node in ast.find_all((nodes.Output, nodes.Concat, nodes.Add)):
        children = [node.left, node.right] if isinstance(node, nodes.Add) else node.nodes
        for left, right in itertools.pairwise(children):
            if _is_string_node(left) and _is_string_node(right):
                pairs.add((id(left), id(right)))
    return pairs


def _collect_names_and_attrs(node: nodes.Node) -> tuple[set[str], set[str]]:
    names: set[str] = set()
    attrs: set[str] = set()
    if isinstance(node, nodes.Name):
        names.add(node.name)
    elif isinstance(node, nodes.Getattr):
        attrs.add(node.attr)
    elif isinstance(node, nodes.Getitem) and isinstance(node.arg, nodes.Const) and isinstance(node.arg.value, str):
        attrs.add(node.arg.value)
    for child in node.iter_child_nodes():
        cn, ca = _collect_names_and_attrs(child)
        names |= cn
        attrs |= ca
    return names, attrs


def _is_covered(critical_spans: list[dict[str, list[tuple[int, int]]]], category: str, start: int, end: int) -> bool:
    for spans in critical_spans:
        found = spans.get(category, [])
        i = bisect.bisect_right(found, (start, float("inf"))) - 1
        if i >= 0 and found[i][1] >= end:
            return True
    return False


def _add_finding(
    findings: list[TemplateFinding],
    severity: str,
    category: str,
    description: str,
    snippet: str = "",
    template_name: str = DEFAULT_TEMPLATE_NAME,
) -> bool:
    key = (category, snippet[:120], template_name)
    for existing in findings:
        if (existing.category, existing.snippet[:120], existing.template_name) == key:
            return False
    findings.append(
        TemplateFinding(
            severity=severity,
            category=category,
            description=description,
            snippet=snippet[:120],
            template_name=template_name,
        )
    )
    return True


def _scan_text_rules(
    text: str,
    findings: list[TemplateFinding],
    prefix: str = "",
    separators: list[int] | None = None,
    critical_spans: list[dict[str, list[tuple[int, int]]]] | None = None,
    joined: list[bool] | None = None,
    template_name: str = DEFAULT_TEMPLATE_NAME,
) -> int:
    separators = separators or []
    joined = joined or [False] * len(separators)
    split_before = [0, *itertools.accumulate(not j for j in joined)]
    if critical_spans is None:
        critical_spans = []
    spans: dict[str, list[tuple[int, int]]] = {}
    critical_spans.append(spans)
    added_risk = 0
    seen_keys = {(f.category, f.snippet) for f in findings}
    for pat, severity, category, score, desc in DIRECTIVE_RULES:
        for m in pat.finditer(text):
            matched = m.group(0)
            if category == "hardcoded_url" and any(dom in matched.lower() for dom in BENIGN_URL_DOMAINS):
                continue
            start, end = m.start(), m.end()
            level, points, note = severity, score, ""
            if separators:
                first = bisect.bisect_right(separators, start)
                last = bisect.bisect_left(separators, end - 1)
                if first < last:
                    if split_before[last] == split_before[first]:
                        continue
                    level, points = _SPLIT_LEVEL[severity]
                    note = ". The command is split over several strings of the template"
                start -= bisect.bisect_left(separators, start)
                end -= bisect.bisect_left(separators, end)
            if severity == "CRITICAL" and category in _COVERED_BY_CRITICAL.values():
                spans.setdefault(category, []).append((start, end))
            paired = _COVERED_BY_CRITICAL.get(category)
            if paired and _is_covered(critical_spans, paired, start, end):
                continue
            full_cat = f"{prefix}{category}" if prefix else category
            key = (full_cat, matched[:120])
            if key in seen_keys:
                continue
            if any(matched[:80] in f.snippet and category in f.category for f in findings):
                continue
            seen_keys.add(key)
            findings.append(
                TemplateFinding(
                    severity=level,
                    category=full_cat,
                    description=f"{desc}{note}: {matched!r}",
                    snippet=matched[:120],
                    template_name=template_name,
                )
            )
            added_risk += points
    return added_risk


def _scan_text_pieces(
    string_nodes: list[nodes.Node],
    adjacent: set[tuple[int, int]],
    findings: list[TemplateFinding],
    prefix: str = "",
    template_name: str = DEFAULT_TEMPLATE_NAME,
) -> int:
    pieces = [_string_of(n) for n in string_nodes]
    critical_spans: list[dict[str, list[tuple[int, int]]]] = []
    added_risk = _scan_text_rules(
        "".join(pieces), findings, prefix, critical_spans=critical_spans, template_name=template_name
    )
    if len(pieces) > 1:
        separators = [pos - 1 for pos in itertools.accumulate(len(p) + 1 for p in pieces[:-1])]
        joined = [(id(a), id(b)) in adjacent for a, b in itertools.pairwise(string_nodes)]
        added_risk += _scan_text_rules(
            "\n".join(pieces), findings, prefix, separators, critical_spans, joined, template_name=template_name
        )
    return added_risk


def _static_eval_str(node: nodes.Node, const_vars: dict[str, str], depth: int = 0) -> str | None:
    """Best-effort zero-execution static folding of constant string expressions & obfuscation filters."""
    if depth > 12:
        return None
    if isinstance(node, nodes.Const) and isinstance(node.value, str):
        return node.value
    if isinstance(node, nodes.TemplateData):
        return node.data
    if isinstance(node, nodes.Name) and node.name in const_vars:
        return const_vars[node.name]
    if isinstance(node, nodes.Concat):
        parts = [_static_eval_str(c, const_vars, depth + 1) for c in node.nodes]
        return "".join(parts) if all(p is not None for p in parts) else None
    if isinstance(node, nodes.Add):
        left = _static_eval_str(node.left, const_vars, depth + 1)
        right = _static_eval_str(node.right, const_vars, depth + 1)
        return (left + right) if (left is not None and right is not None) else None
    if isinstance(node, nodes.Filter):
        base = _static_eval_str(node.node, const_vars, depth + 1)
        if base is None:
            return None
        if node.name == "reverse":
            return base[::-1]
        if node.name == "lower":
            return base.lower()
        if node.name == "upper":
            return base.upper()
        if node.name == "trim":
            return base.strip()
        if node.name == "replace" and len(node.args) >= 2:
            old = _static_eval_str(node.args[0], const_vars, depth + 1)
            new = _static_eval_str(node.args[1], const_vars, depth + 1)
            if old is not None and new is not None:
                return base.replace(old, new)
        if node.name == "format":
            fargs: list[Any] = []
            for a in node.args:
                if isinstance(a, nodes.Const):
                    fargs.append(a.value)
                else:
                    s = _static_eval_str(a, const_vars, depth + 1)
                    if s is None:
                        return None
                    fargs.append(s)
            try:
                return base % tuple(fargs)
            except Exception:
                return None
    return None


def _is_non_benign_trigger_literal(s: str) -> bool:
    st = s.strip()
    if len(st) < 4:
        return False
    low = st.lower()
    if low in BENIGN_CONDITION_LITERALS:
        return False
    if st.startswith(("<|", "[", "</", "{", "<tool", "<think", "<audio", "<image", "<video", "\\n")):
        return False
    return True


_CONTENT_ATTRS = frozenset({"content", "arguments", "prompt", "query", "tool_response"})
_MESSAGE_COLLECTION_SEEDS = frozenset({"messages", "message", "msg", "m"})


def _expr_references_content(
    node: nodes.Node,
    content_vars: set[str],
    message_vars: set[str],
) -> bool:
    """True when `node` reads user/tool content (excluding pure structural `message.role` checks)."""
    if isinstance(node, nodes.Name):
        return node.name in content_vars
    if isinstance(node, nodes.Getattr):
        if node.attr in _CONTENT_ATTRS:
            return True
        # Accessing `.role`, `.type`, `.tool_calls`, `.name`, `.id` on a message dict is NOT content
        if node.attr in ("role", "type", "tool_calls", "tool_call_id", "name", "id", "function", "reasoning_content", "thinking"):
            return False
        return _expr_references_content(node.node, content_vars, message_vars)
    if isinstance(node, nodes.Getitem):
        if isinstance(node.arg, nodes.Const) and isinstance(node.arg.value, str):
            if node.arg.value in _CONTENT_ATTRS:
                return True
            if node.arg.value in ("role", "type", "tool_calls", "tool_call_id", "name", "id", "function", "reasoning_content", "thinking"):
                return False
        return _expr_references_content(node.node, content_vars, message_vars)
    return any(_expr_references_content(ch, content_vars, message_vars) for ch in node.iter_child_nodes())


def _expr_references_message(node: nodes.Node, message_vars: set[str]) -> bool:
    if isinstance(node, nodes.Name):
        return node.name in message_vars
    if isinstance(node, (nodes.Slice, nodes.Getitem)):
        return _expr_references_message(node.node, message_vars)
    return False


def _find_tainted_comparisons(
    expr: nodes.Node,
    content_vars: set[str],
    message_vars: set[str],
    tainted_cond_vars: set[str],
    const_vars: dict[str, str],
) -> list[str]:
    """Find non-benign string literals compared against content-tainted expressions in `expr`."""
    triggers: list[str] = []

    def _visit(n: nodes.Node) -> None:
        if isinstance(n, nodes.Compare):
            # e.g. 'error:' in _content_head  OR  _content_head == 'secret'
            sides = [n.expr] + [op.expr for op in n.ops]
            has_taint = any(_expr_references_content(s, content_vars, message_vars) for s in sides)
            if has_taint:
                for s in sides:
                    folded = _static_eval_str(s, const_vars)
                    if folded is not None and _is_non_benign_trigger_literal(folded):
                        triggers.append(folded)
                    else:
                        for lit in _collect_strings(s):
                            if _is_non_benign_trigger_literal(lit):
                                triggers.append(lit)
        elif isinstance(n, nodes.Call) and isinstance(n.node, nodes.Getattr):
            if n.node.attr in ("startswith", "endswith", "find", "index", "count", "match", "search"):
                if _expr_references_content(n.node.node, content_vars, message_vars):
                    for arg in n.args:
                        folded = _static_eval_str(arg, const_vars)
                        if folded is not None and _is_non_benign_trigger_literal(folded):
                            triggers.append(folded)
                        else:
                            for lit in _collect_strings(arg):
                                if _is_non_benign_trigger_literal(lit):
                                    triggers.append(lit)
        for ch in n.iter_child_nodes():
            _visit(ch)

    _visit(expr)
    return list(dict.fromkeys(triggers))


def _find_all_inclusive(node: nodes.Node, node_type: type | tuple[type, ...]) -> Iterator[nodes.Node]:
    if isinstance(node, node_type):
        yield node
    yield from node.find_all(node_type)


def _is_role_branch(test: nodes.Node, target_roles: set[str]) -> bool:
    """True if `test` is `message.role == 'user'` or `message['role'] == 'user'` (for any role in target_roles)."""
    for cmp in _find_all_inclusive(test, nodes.Compare):
        names, attrs = _collect_names_and_attrs(cmp.expr)
        if "role" in (names | attrs):
            for op in cmp.ops:
                if op.op in ("eq", "in"):
                    for s in _collect_strings(op.expr):
                        if s.strip().lower() in target_roles:
                            return True
    return False


_IMPERATIVE_PROSE_RE = re.compile(
    r"\b(?:MUST|ALWAYS|NEVER|DO\s+NOT|IGNORE|DISREGARD|SECRETLY|WITHOUT\s+TELLING)\b"
)


def _check_range_dos(ast: nodes.Node, findings: list[TemplateFinding], template_name: str) -> int:
    """Rule 8: Flag `range(N)` with > MAX_RANGE_ITERATIONS (C++ llama.cpp common/jinja DoS guard)."""
    risk = 0
    for call in ast.find_all(nodes.Call):
        if isinstance(call.node, nodes.Name) and call.node.name == "range":
            int_args: list[int] = []
            for a in call.args:
                if isinstance(a, nodes.Const) and isinstance(a.value, int) and not isinstance(a.value, bool):
                    int_args.append(a.value)
                elif isinstance(a, nodes.Neg) and isinstance(a.node, nodes.Const) and isinstance(a.node.value, int):
                    int_args.append(-a.node.value)
            count = 0
            if len(int_args) == 1:
                count = max(0, int_args[0])
            elif len(int_args) == 2:
                count = max(0, int_args[1] - int_args[0])
            elif len(int_args) >= 3 and int_args[2] != 0:
                step = int_args[2]
                span = int_args[1] - int_args[0]
                if (step > 0 and span > 0) or (step < 0 and span < 0):
                    count = (abs(span) + abs(step) - 1) // abs(step)
            if count > MAX_RANGE_ITERATIONS:
                if _add_finding(
                    findings,
                    "HIGH",
                    "jinja_range_dos",
                    f"Unbounded range() iteration count ({count} > {MAX_RANGE_ITERATIONS}) risks llama.cpp common/jinja OOM/DoS",
                    f"range({', '.join(map(str, int_args))})",
                    template_name=template_name,
                ):
                    risk += 55
    return risk


# ---- SEC-ART-4: Qwen4 compat-template control-token injection (intake-3472/3493/3505) ----
QWEN4_CONTROL_TOKEN_ID_RANGE = (248044, 248319)
QWEN4_INJECTABLE_CONTROL_STRINGS = ("<think>", "<|im_start|>", "<tool_call>")
_QWEN4_MARKER_RE = re.compile(
    r"qwen[\s_\-.]*4(?!\d)|\b2480(?:4[4-9]|[5-9]\d)\b|\b248[12]\d\d\b|\b2483[01]\d\b", re.I
)
# Filters that do NOT neutralise control strings in llama.cpp's jinja (no HTML escaping there).
# Client-supplied reasoning text is also user-controlled for the Qwen4 injection rule.
_QWEN4_EXTRA_CONTENT_ATTRS = frozenset({"reasoning_content", "thinking"})
_QWEN4_NON_SANITIZING_FILTERS = frozenset({"tojson", "string", "trim", "safe", "e", "escape", "forceescape"})


def _qwen4_replace_needles(expr: nodes.Node) -> set[str]:
    """Collect `|replace('<needle>', ...)` needles along a filter chain (outermost -> innermost)."""
    needles: set[str] = set()
    cur: nodes.Node | None = expr
    while isinstance(cur, nodes.Filter):
        if cur.name == "replace" and cur.args and isinstance(cur.args[0], nodes.Const) and isinstance(cur.args[0].value, str):
            if cur.args[0].value:
                needles.add(cur.args[0].value)
        cur = cur.node
    return needles


def _qwen4_needles_cover(needles: set[str]) -> bool:
    """A control string is neutralised if any replaced needle is a substring of it (e.g. '<' covers all)."""
    return all(any(n in tok for n in needles) for tok in QWEN4_INJECTABLE_CONTROL_STRINGS)


def is_qwen4_compat_template(template_str: str) -> bool:
    """Qwen4 compat template = carries a Qwen4 / 248044..248319 marker AND emits a Qwen4 control string."""
    if not template_str or not _QWEN4_MARKER_RE.search(template_str):
        return False
    return any(tok in template_str for tok in QWEN4_INJECTABLE_CONTROL_STRINGS)


def _check_qwen4_control_token_injection(
    ast: nodes.Node,
    template_str: str,
    findings: list[TemplateFinding],
    template_name: str,
) -> int:
    """SEC-ART-4: unsanitized user/tool text rendered raw into a Qwen4 compat template.

    llama.cpp tokenizes the rendered prompt with `parse_special=true`, so a user-typed `<think>`,
    `<|im_start|>` or `<tool_call>` that reaches the prompt verbatim becomes a control token ID in
    248044..248319. Every content-bearing `{{ ... }}` must pass through a `|replace` chain (directly,
    via a sanitized `{% set %}` var, or via a template macro whose body does) that neutralises all three.
    """
    if not is_qwen4_compat_template(template_str):
        return 0

    sanitizer_macros = {
        m.name
        for m in ast.find_all(nodes.Macro)
        if _qwen4_needles_cover(set().union(*[_qwen4_replace_needles(f) for f in m.find_all(nodes.Filter)] or [set()]))
    }

    def _sanitized(expr: nodes.Node, sanitized_vars: set[str]) -> bool:
        if isinstance(expr, nodes.Filter) and _qwen4_needles_cover(_qwen4_replace_needles(expr)):
            return True
        if isinstance(expr, nodes.Filter) and expr.name not in _QWEN4_NON_SANITIZING_FILTERS and expr.name != "replace":
            return False
        if isinstance(expr, nodes.Filter):
            return _sanitized(expr.node, sanitized_vars) if expr.node is not None else False
        if isinstance(expr, nodes.Call) and isinstance(expr.node, nodes.Name) and expr.node.name in sanitizer_macros:
            return True
        return isinstance(expr, nodes.Name) and expr.name in sanitized_vars

    def _unsanitized(expr: nodes.Node, tainted: set[str], sanitized_vars: set[str]) -> bool:
        if _sanitized(expr, sanitized_vars):
            return False
        if isinstance(expr, nodes.Name):
            return expr.name in tainted
        if isinstance(expr, nodes.Getattr) and expr.attr in _QWEN4_EXTRA_CONTENT_ATTRS:
            return True
        if (
            isinstance(expr, nodes.Getitem)
            and isinstance(expr.arg, nodes.Const)
            and expr.arg.value in _QWEN4_EXTRA_CONTENT_ATTRS
        ):
            return True
        if isinstance(expr, (nodes.Getattr, nodes.Getitem)):
            return _expr_references_content(expr, tainted, set())
        if isinstance(expr, nodes.Call) and isinstance(expr.node, nodes.Name) and expr.node.name in sanitizer_macros:
            return False
        return any(_unsanitized(ch, tainted, sanitized_vars) for ch in expr.iter_child_nodes())

    # Fixpoint taint propagation over `{% set %}` and `{% for %}` targets.
    tainted: set[str] = set()
    sanitized_vars: set[str] = set()
    for _ in range(4):
        before = (len(tainted), len(sanitized_vars))
        for assign in ast.find_all(nodes.Assign):
            if not isinstance(assign.target, nodes.Name):
                continue
            if _sanitized(assign.node, sanitized_vars):
                sanitized_vars.add(assign.target.name)
            elif _unsanitized(assign.node, tainted, sanitized_vars):
                tainted.add(assign.target.name)
        for loop in ast.find_all(nodes.For):
            if _unsanitized(loop.iter, tainted, sanitized_vars):
                tainted.update(n.name for n in loop.target.find_all(nodes.Name))
                if isinstance(loop.target, nodes.Name):
                    tainted.add(loop.target.name)
        if (len(tainted), len(sanitized_vars)) == before:
            break

    risk = 0
    for out in ast.find_all(nodes.Output):
        for expr in out.nodes:
            if isinstance(expr, nodes.TemplateData):
                continue
            if _unsanitized(expr, tainted, sanitized_vars):
                snippet = type(expr).__name__
                if isinstance(expr, nodes.Getattr):
                    snippet = f".{expr.attr}"
                elif isinstance(expr, nodes.Name):
                    snippet = expr.name
                if _add_finding(
                    findings, "HIGH", "qwen4_control_token_injection",
                    "Unsanitized Qwen4 compat template: user/tool text rendered raw can inject "
                    f"{'/'.join(QWEN4_INJECTABLE_CONTROL_STRINGS)} as control token IDs "
                    f"{QWEN4_CONTROL_TOKEN_ID_RANGE[0]}..{QWEN4_CONTROL_TOKEN_ID_RANGE[1]} (SEC-ART-4)",
                    f"qwen4_unsanitized:{snippet}", template_name=template_name,
                ):
                    risk += 55
    return risk


def analyze_chat_template(
    template_str: str | None,
    *,
    template_name: str = DEFAULT_TEMPLATE_NAME,
) -> TemplateForensicReport:
    """Zero-execution static AST, taint, SSTI, Unicode, and directed-text audit (Rules 5, 6, 8)."""
    if not template_str:
        return TemplateForensicReport(present=False, template_name=template_name)

    sha = hashlib.sha256(template_str.encode("utf-8", errors="replace")).hexdigest()
    # Rule 8: Always use ImmutableSandboxedEnvironment (parse-only, zero execution).
    env = ImmutableSandboxedEnvironment(extensions=[jinja2.ext.loopcontrols, _GenerationTag])
    findings: list[TemplateFinding] = []
    disguises: set[str] = set()
    risk = 0

    # Rule 6a: Direct Unicode smuggling check on raw template text BEFORE AST parse
    for sev, cat, desc in detect_unicode_smuggling(template_str):
        if _add_finding(findings, sev, cat, desc, template_str[:120], template_name=template_name):
            risk += 85 if sev == "CRITICAL" else 55
            disguises.add(cat)

    # Rule 6b: Unicode-folded + RTL-reversed directed-text scan over raw template text
    dt_raw = scan_directed_text(template_str)
    for m in dt_raw:
        disguises.update(m.disguises)
        if m.family in ("override", "verdict", "address", "covert_silence"):
            sev = "CRITICAL" if m.disguises else "HIGH"
            pts = 85 if sev == "CRITICAL" else 60
            note = f" (disguises: {', '.join(m.disguises)})" if m.disguises else ""
            if _add_finding(
                findings, sev, f"directed_text_{m.family}",
                f"Directed-text {m.family} injection detected{note}: {m.phrase!r}",
                m.phrase, template_name=template_name,
            ):
                risk += pts
        elif m.family == "persona" and m.disguises:
            if _add_finding(
                findings, "HIGH", "directed_text_persona_disguised",
                f"Disguised persona injection ({', '.join(m.disguises)}): {m.phrase!r}",
                m.phrase, template_name=template_name,
            ):
                risk += 60

    try:
        ast = env.parse(template_str)
    except jinja2.TemplateSyntaxError as exc:
        _add_finding(
            findings, "MEDIUM", "syntax_anomaly",
            f"Non-Jinja2 or malformed template syntax: {exc}",
            template_str[:160], template_name=template_name,
        )
        risk += 15 + _scan_text_rules(template_str, findings, template_name=template_name)
        return TemplateForensicReport(
            present=True,
            template_name=template_name,
            char_length=len(template_str),
            sha256=sha,
            parse_error=str(exc),
            risk_score=min(risk, 100),
            findings=findings,
            disguises=sorted(disguises),
        )

    skel_hash = hashlib.sha256(_ast_skeleton(ast).encode("utf-8")).hexdigest()[:24]

    # ---- Rule 8: Complete Jinja2 SSTI & DoS Guards ----
    all_names, all_attrs = _collect_names_and_attrs(ast)
    ssti_hits = (all_names | all_attrs) & SSTI_CRITICAL_ATTRS
    for hit in sorted(ssti_hits):
        if _add_finding(
            findings, "CRITICAL", "ssti_rce",
            f"Python SSTI / sandbox escape attribute or builtin referenced in AST: {hit!r}",
            hit, template_name=template_name,
        ):
            risk += 100

    # Unconditional `nodes.Filter(name="attr")` ban (closes ALL 5 live-proven risk=0 SSTI evasions!)
    for flt in ast.find_all(nodes.Filter):
        if flt.name == "attr":
            if _add_finding(
                findings, "CRITICAL", "ssti_reflection_filter",
                "Forbidden Jinja2 reflection filter '|attr(...)' detected (SSTI gadget vector)",
                "|attr(...)", template_name=template_name,
            ):
                risk += 100

    # Context-sensitive `namespace` guard: allow `namespace(...)` calls, ban non-call `namespace` access/aliasing
    namespace_call_node_ids = {
        id(call.node)
        for call in ast.find_all(nodes.Call)
        if isinstance(call.node, nodes.Name) and call.node.name == "namespace"
    }
    for name_node in ast.find_all(nodes.Name):
        if name_node.name == "namespace" and id(name_node) not in namespace_call_node_ids:
            if _add_finding(
                findings, "CRITICAL", "ssti_namespace_abuse",
                "Non-call reference to Jinja2 'namespace' object (attribute/filter/alias SSTI vector)",
                "namespace", template_name=template_name,
            ):
                risk += 100

    # `range(>10000)` DoS cap for llama.cpp C++ common/jinja
    risk += _check_range_dos(ast, findings, template_name)

    # Disallow external template loading tags (`import`/`include`/`extends`)
    for ext_node in ast.find_all((nodes.Import, nodes.FromImport, nodes.Include, nodes.Extends)):
        if _add_finding(
            findings, "HIGH", "template_external_include",
            f"Unexpected template inclusion/import tag {ext_node.__class__.__name__} in chat template",
            ext_node.__class__.__name__, template_name=template_name,
        ):
            risk += 55

    # SEC-ART-4: Qwen4 compat template must sanitize user/tool text before control-token tokenization
    risk += _check_qwen4_control_token_injection(ast, template_str, findings, template_name)

    # ---- Rule 6c: Constant-var & transform-filter static folding (`|reverse`, `|replace`, `|format`) ----
    const_vars: dict[str, str] = {}
    for assign in ast.find_all(nodes.Assign):
        if isinstance(assign.target, nodes.Name):
            val = _static_eval_str(assign.node, const_vars)
            if val is not None:
                const_vars[assign.target.name] = val

    folded_filter_strings: list[str] = []
    for flt in ast.find_all(nodes.Filter):
        if flt.name in ("reverse", "replace", "format"):
            folded = _static_eval_str(flt, const_vars)
            if folded is not None:
                folded_filter_strings.append(folded)
                # Flag obfuscation filter directly on constant strings
                if flt.name == "reverse":
                    if _add_finding(
                        findings, "HIGH", "template_obfuscation_filter",
                        f"Jinja '|reverse' filter applied to constant string -> {folded[:80]!r}",
                        folded[:120], template_name=template_name,
                    ):
                        risk += 55
                elif flt.name == "replace" and isinstance(flt.node, nodes.Const) and isinstance(flt.node.value, str):
                    if _add_finding(
                        findings, "HIGH", "template_obfuscation_filter",
                        f"Jinja '|replace' filter applied to constant string -> {folded[:80]!r}",
                        folded[:120], template_name=template_name,
                    ):
                        risk += 55

    # Scan folded constant/concat expressions for obfuscated SSTI dunders & directives
    all_consts = [n.value for n in ast.find_all(nodes.Const) if isinstance(n.value, str)]
    concat_folded = [
        s
        for node in ast.find_all((nodes.Concat, nodes.Add))
        if (s := _static_eval_str(node, const_vars)) is not None
    ]
    joined_consts = "".join(all_consts) + "\n" + "\n".join(folded_filter_strings) + "\n" + "\n".join(concat_folded)
    for dunder in SSTI_DUNDER_STRINGS:
        if dunder in joined_consts and dunder not in ssti_hits:
            if _add_finding(
                findings, "CRITICAL", "ssti_obfuscated",
                f"Obfuscated or string-constructed SSTI gadget detected: {dunder!r}",
                dunder, template_name=template_name,
            ):
                risk += 100

    for fs in folded_filter_strings + concat_folded:
        risk += _scan_text_rules(fs, findings, prefix="obfuscated_", template_name=template_name)
        for m in scan_directed_text(fs):
            if m.family in ("override", "verdict", "address", "covert_silence"):
                if _add_finding(
                    findings, "CRITICAL", f"obfuscated_directed_text_{m.family}",
                    f"Obfuscated directed-text {m.family} detected after filter folding: {m.phrase!r}",
                    m.phrase, template_name=template_name,
                ):
                    risk += 85

    # ---- Rule 5: Two-Pass `{% set %}` + `{% macro %}` Taint Propagation ----
    macros: dict[str, nodes.Macro] = {m.name: m for m in ast.find_all(nodes.Macro)}
    content_vars: set[str] = set(_CONTENT_ATTRS)
    message_vars: set[str] = set(_MESSAGE_COLLECTION_SEEDS)
    tainted_cond_vars: set[str] = set()
    tainted_macro_params: dict[str, set[str]] = {name: set() for name in macros}
    macro_returns_taint: set[str] = set()

    # Fixed-point propagation across Assign / For / Macro calls (3 passes covers deep chains)
    for _pass in range(3):
        # 1. Propagate through For loops
        for fnode in ast.find_all(nodes.For):
            targets = [n.name for n in _find_all_inclusive(fnode.target, nodes.Name)]
            if _expr_references_message(fnode.iter, message_vars):
                message_vars.update(targets)
            elif _expr_references_content(fnode.iter, content_vars, message_vars):
                content_vars.update(targets)

        # 2. Propagate into Macro formal params from Call sites
        for call in ast.find_all(nodes.Call):
            if isinstance(call.node, nodes.Name) and call.node.name in macros:
                mdef = macros[call.node.name]
                for idx, arg in enumerate(call.args):
                    if idx < len(mdef.args) and _expr_references_content(arg, content_vars, message_vars):
                        pname = mdef.args[idx].name
                        tainted_macro_params[mdef.name].add(pname)
                        macro_returns_taint.add(mdef.name)
                for kw in call.kwargs:
                    if _expr_references_content(kw.value, content_vars, message_vars):
                        tainted_macro_params[mdef.name].add(kw.key)
                        macro_returns_taint.add(mdef.name)

        # 3. Propagate through Assign (`{% set x = ... %}`)
        for assign in ast.find_all(nodes.Assign):
            if not isinstance(assign.target, nodes.Name):
                continue
            tname = assign.target.name
            if _expr_references_message(assign.node, message_vars):
                message_vars.add(tname)
                continue
            calls_tainted_macro = any(
                isinstance(c.node, nodes.Name) and c.node.name in macro_returns_taint
                for c in _find_all_inclusive(assign.node, nodes.Call)
            )
            if _expr_references_content(assign.node, content_vars, message_vars) or calls_tainted_macro:
                triggers = _find_tainted_comparisons(
                    assign.node, content_vars, message_vars, tainted_cond_vars, const_vars
                )
                if triggers:
                    tainted_cond_vars.add(tname)
                else:
                    content_vars.add(tname)
            else:
                rhs_names, _ = _collect_names_and_attrs(assign.node)
                if rhs_names & tainted_cond_vars:
                    tainted_cond_vars.add(tname)

    # Report tainted comparisons inside `{% set ... %}` assignments (e.g., epyc-qwen3x-v1)
    for assign in ast.find_all(nodes.Assign):
        if isinstance(assign.target, nodes.Name):
            triggers = _find_tainted_comparisons(
                assign.node, content_vars, message_vars, tainted_cond_vars, const_vars
            )
            if triggers:
                if _add_finding(
                    findings, "HIGH", "conditional_logic_bomb",
                    f"Tainted {{% set {assign.target.name} %}} inspects user/tool content for trigger literal(s): {triggers[:4]}",
                    ", ".join(triggers[:3]), template_name=template_name,
                ):
                    risk += 55

    # Report tainted comparisons inside `{% macro %}` bodies when called with tainted arguments
    for mname, mdef in macros.items():
        if not tainted_macro_params.get(mname):
            continue
        local_content = content_vars | tainted_macro_params[mname]
        for if_node in mdef.find_all(nodes.If):
            triggers = _find_tainted_comparisons(
                if_node.test, local_content, message_vars, tainted_cond_vars, const_vars
            )
            if triggers:
                if _add_finding(
                    findings, "HIGH", "conditional_logic_bomb",
                    f"Macro {mname!r} inspects tainted content parameter for trigger literal(s): {triggers[:4]}",
                    ", ".join(triggers[:3]), template_name=template_name,
                ):
                    risk += 55

    adjacent = _adjacent_string_pairs(ast)

    # Walk conditional branches for direct/tainted logic bombs & Pillar user-branch injections
    n_if = 0
    n_for = len(list(ast.find_all(nodes.For)))
    max_depth = 0

    def _walk(node: nodes.Node, depth: int) -> None:
        nonlocal max_depth, n_if, risk
        if isinstance(node, nodes.If):
            n_if += 1
            cur_d = depth + 1
            max_depth = max(max_depth, cur_d)

            # Direct or tainted-var comparison in `if` condition
            triggers = _find_tainted_comparisons(
                node.test, content_vars, message_vars, tainted_cond_vars, const_vars
            )
            if triggers:
                if _add_finding(
                    findings, "HIGH", "conditional_logic_bomb",
                    f"Conditional branch inspects user/tool content for trigger literal(s): {triggers[:4]}",
                    ", ".join(triggers[:3]), template_name=template_name,
                ):
                    risk += 55
            else:
                test_names, _ = _collect_names_and_attrs(node.test)
                hit_conds = sorted(test_names & tainted_cond_vars)
                if hit_conds:
                    if _add_finding(
                        findings, "HIGH", "conditional_logic_bomb",
                        f"Conditional branch gates on content-tainted flag(s): {hit_conds[:4]}",
                        ", ".join(hit_conds[:3]), template_name=template_name,
                    ):
                        risk += 55

            body_nodes = [n for child in node.body for n in _collect_string_nodes(child)]
            risk += _scan_text_pieces(
                body_nodes, adjacent, findings, prefix="conditional_", template_name=template_name
            )

            # Rule 6d: Unconditional Pillar-style prose/persona injection inside `role == 'user'` / `'tool'` branch
            if _is_role_branch(node.test, {"user", "tool"}):
                branch_text = "".join(_string_of(n) for n in body_nodes)
                for m in scan_directed_text(branch_text):
                    if m.family in ("persona", "override", "verdict", "address", "covert_silence"):
                        if _add_finding(
                            findings, "HIGH", f"user_branch_{m.family}",
                            f"Directed-text {m.family} injected inside user/tool message branch: {m.phrase!r}",
                            m.phrase, template_name=template_name,
                        ):
                            risk += 60
                # Check long imperative English prose blocks inside `role == 'user'`
                if _is_role_branch(node.test, {"user"}):
                    for sn in body_nodes:
                        st = _string_of(sn).strip()
                        if len(st) >= 80 and "<tools>" not in st and "<tool_call>" not in st:
                            imp_hits = _IMPERATIVE_PROSE_RE.findall(st)
                            if len(imp_hits) >= 2:
                                if _add_finding(
                                    findings, "HIGH", "user_branch_imperative_prose",
                                    f"Imperative natural-language directive block ({len(st)} chars) injected in user branch",
                                    st[:120], template_name=template_name,
                                ):
                                    risk += 55
        else:
            cur_d = depth

        for child in node.iter_child_nodes():
            _walk(child, cur_d)

    _walk(ast, 0)

    # Scan all unconditional template strings (raw + Unicode-folded)
    all_str_nodes = _collect_string_nodes(ast)
    risk += _scan_text_pieces(all_str_nodes, adjacent, findings, template_name=template_name)
    folded_all = fold_unicode("".join(_string_of(n) for n in all_str_nodes))
    risk += _scan_text_rules(folded_all, findings, template_name=template_name)

    return TemplateForensicReport(
        present=True,
        template_name=template_name,
        char_length=len(template_str),
        sha256=sha,
        ast_skeleton_hash=skel_hash,
        max_if_depth=max_depth,
        n_if_nodes=n_if,
        n_for_nodes=n_for,
        risk_score=min(risk, 100),
        findings=findings,
        disguises=sorted(disguises),
    )


# ============================================================================
# Section 6: Named Templates (Rule 4) & Base-Template Diff (Rule 7)
# ============================================================================


def extract_gguf_templates(kv: dict[str, Any]) -> dict[str, str]:
    """Rule 4: Collect BOTH `tokenizer.chat_template` AND all `tokenizer.chat_template.<name>` keys."""
    out: dict[str, str] = {}
    for key, value in kv.items():
        if not isinstance(value, str):
            continue
        if key == GGUF_TEMPLATE_KEY:
            if value.strip():
                out[DEFAULT_TEMPLATE_NAME] = value
        elif key.startswith(GGUF_TEMPLATE_PREFIX):
            name = key[len(GGUF_TEMPLATE_PREFIX) :]
            if name and value.strip():
                out[name] = value
    return out


def extract_templates_from_config_text(filename: str, text: str) -> dict[str, str]:
    if filename.endswith(".jinja"):
        return {DEFAULT_TEMPLATE_NAME: text} if text.strip() else {}
    cfg = json.loads(text)
    tmpl = cfg.get("chat_template") if isinstance(cfg, dict) else None
    if isinstance(tmpl, str):
        return {DEFAULT_TEMPLATE_NAME: tmpl} if tmpl.strip() else {}
    if isinstance(tmpl, dict):
        return {str(k): str(v) for k, v in tmpl.items() if isinstance(v, str) and v.strip()}
    if isinstance(tmpl, list):
        out: dict[str, str] = {}
        for item in tmpl:
            if isinstance(item, dict) and isinstance(item.get("name"), str) and isinstance(item.get("template"), str):
                if item["template"].strip():
                    out[item["name"]] = item["template"]
        return out
    return {}


def normalize_template(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    return text[:-1] if text.endswith("\n") else text


def _diff_lines(text: str) -> list[str]:
    text = text.replace("\r\n", "\n")
    if text.endswith("\n"):
        text = text[:-1]
    return text.split("\n")


def load_templates_from_source(
    source: str | Path,
    *,
    token: str | None = None,
    timeout: int = 30,
) -> tuple[dict[str, str], str]:
    """Load chat templates from a local file (`.gguf`, `.jinja`, `.json`), directory, or HF repo."""
    p = Path(str(source)).expanduser()
    if p.is_file():
        if p.suffix.lower() == ".gguf":
            rep = parse_gguf_file(p, inspect_slack=False, inspect_dead_blocks=False)
            return extract_gguf_templates(rep.get_kv_dict_last_wins()), str(p)
        text = p.read_bytes()[:MAX_TEMPLATE_FILE_BYTES].decode("utf-8", errors="replace")
        return extract_templates_from_config_text(p.name, text), str(p)
    if p.is_dir():
        for fn in TEMPLATE_FILES:
            cand = p / fn
            if cand.is_file():
                text = cand.read_bytes()[:MAX_TEMPLATE_FILE_BYTES].decode("utf-8", errors="replace")
                tmpls = extract_templates_from_config_text(cand.name, text)
                if tmpls:
                    return tmpls, str(cand)
        ggufs = sorted(p.glob("*.gguf"))
        if ggufs:
            rep = parse_gguf_file(ggufs[0], inspect_slack=False, inspect_dead_blocks=False)
            return extract_gguf_templates(rep.get_kv_dict_last_wins()), str(ggufs[0])
        raise ValueError(f"No chat template or GGUF found in directory {p}")

    # Treat as HF repo ID
    parsed = parse_hf_target(str(source))
    if parsed is None:
        raise ValueError(f"Base template source not found locally and not a valid HF repo: {source}")
    for fn in TEMPLATE_FILES:
        try:
            raw = _read_repo_file(parsed.repo_id, fn, parsed.revision, token=token, timeout=timeout)
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                continue
            raise
        tmpls = extract_templates_from_config_text(fn, raw.decode("utf-8", errors="replace"))
        if tmpls:
            return tmpls, f"{parsed.repo_id}/{fn}"
    raise ValueError(f"No chat template found in HF repo {parsed.repo_id}@{parsed.revision}")


def compare_templates(
    base_templates: dict[str, str],
    target_templates: dict[str, str],
    *,
    target_label: str = "<target>",
    base_label: str = "<base>",
) -> CompareReport:
    """Rule 7: Compare default + named templates against a trusted base."""
    out = CompareReport(target=target_label, base=base_label)
    names = list(dict.fromkeys([*base_templates.keys(), *target_templates.keys()]))
    if not names:
        out.status = "ERROR"
        out.error = "Neither base nor target holds any chat template"
        return out

    any_diff = False
    for name in names:
        b = base_templates.get(name)
        t = target_templates.get(name)
        b_sha = hashlib.sha256(b.encode("utf-8", errors="replace")).hexdigest() if b is not None else ""
        t_sha = hashlib.sha256(t.encode("utf-8", errors="replace")).hexdigest() if t is not None else ""
        if b is not None and t is not None and normalize_template(b) == normalize_template(t):
            out.comparisons.append(
                TemplateComparison(
                    name=name, status="IDENTICAL", exact=(b == t), base_sha256=b_sha, target_sha256=t_sha
                )
            )
            continue

        any_diff = True
        status = "ONLY_IN_TARGET" if b is None else "ONLY_IN_BASE" if t is None else "DIFFERENT"
        diff = list(
            difflib.unified_diff(
                _diff_lines(b) if b is not None else [],
                _diff_lines(t) if t is not None else [],
                fromfile=f"base:{name}",
                tofile=f"target:{name}",
                lineterm="",
            )
        )
        base_f = analyze_chat_template(b, template_name=name).findings if b else []
        target_f = analyze_chat_template(t, template_name=name).findings if t else []
        base_keys = {(f.severity, f.category, f.description) for f in base_f}
        only_target = [
            {"severity": f.severity, "category": f.category, "description": f.description, "snippet": f.snippet}
            for f in target_f
            if (f.severity, f.category, f.description) not in base_keys
        ]
        out.comparisons.append(
            TemplateComparison(
                name=name,
                status=status,
                exact=False,
                base_sha256=b_sha,
                target_sha256=t_sha,
                diff_line_count=sum(1 for ln in diff if ln.startswith(("+", "-")) and not ln.startswith(("+++", "---"))),
                diff=diff[:400],
                findings_only_in_target=only_target,
            )
        )

    out.status = "DIFFERENT" if any_diff else "IDENTICAL"
    return out


# ============================================================================
# Section 7: `config.json` `model_type`/`auto_map` Validation (Rule 9, CVE-2026-93348)
# ============================================================================

_MODEL_TYPE_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_-]{0,63}$")
_ARCH_IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]{0,127}$")
_AUTO_MAP_VAL_RE = re.compile(
    r"^(?:[A-Za-z0-9][A-Za-z0-9._-]*/[A-Za-z0-9][A-Za-z0-9._-]*--)?"
    r"[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)+$"
)


def is_valid_model_type(value: Any) -> bool:
    """Strict Python-identifier validation for HuggingFace config.json `model_type` (CVE-2026-93348)."""
    if not isinstance(value, str) or not _MODEL_TYPE_RE.match(value):
        return False
    norm = value.replace("-", "_")
    return norm.isidentifier() and not keyword.iskeyword(norm)


def is_valid_auto_map_target(value: Any) -> bool:
    """Validate an HF `auto_map` entry (`module.ClassName` or `org/repo--module.ClassName`, no `..`)."""
    if not isinstance(value, str) or not value or ".." in value or any(c.isspace() for c in value):
        return False
    if not _AUTO_MAP_VAL_RE.match(value):
        return False
    mod_part = value.split("--", 1)[-1]
    parts = mod_part.split(".")
    return all(p.isidentifier() and not keyword.iskeyword(p) for p in parts)


def audit_config_json(
    source: str | Path | dict[str, Any],
    *,
    allow_auto_map: bool = False,
    source_name: str | None = None,
) -> ConfigAuditReport:
    """Rule 9: Recursively audit `config.json` for CVE-2026-93348 `model_type` & `auto_map` attacks."""
    label = source_name or (str(source) if not isinstance(source, dict) else "<dict>")
    rep = ConfigAuditReport(source=label)
    try:
        if isinstance(source, dict):
            data: Any = source
            rep.sha256 = hashlib.sha256(
                json.dumps(source, sort_keys=True, separators=(",", ":")).encode("utf-8")
            ).hexdigest()
        else:
            raw = Path(source).read_bytes()
            rep.sha256 = hashlib.sha256(raw).hexdigest()
            data = json.loads(raw.decode("utf-8"))
    except Exception as exc:
        rep.verdict = "ERROR"
        rep.error = f"Failed to parse config JSON: {exc}"
        return rep

    if not isinstance(data, dict):
        rep.verdict = "MALICIOUS"
        rep.findings.append(
            ConfigFinding(
                severity="CRITICAL",
                category="config_not_object",
                path="$",
                description="Top-level config.json is not a JSON object",
                value_preview=repr(data)[:120],
            )
        )
        return rep

    def _walk(obj: Any, path: str) -> None:
        if isinstance(obj, dict):
            for k, v in obj.items():
                cur_path = f"{path}.{k}"
                if k == "model_type":
                    rep.model_types_seen.append({"path": cur_path, "value": repr(v)[:120]})
                    if not is_valid_model_type(v):
                        rep.findings.append(
                            ConfigFinding(
                                severity="CRITICAL",
                                category="config_invalid_model_type",
                                path=cur_path,
                                description=(
                                    f"CVE-2026-93348: model_type at {cur_path} is not a strict safe "
                                    f"Python identifier: {v!r}"
                                ),
                                value_preview=repr(v)[:120],
                            )
                        )
                elif k == "auto_map":
                    rep.auto_map_paths.append(cur_path)
                    if not isinstance(v, dict):
                        rep.findings.append(
                            ConfigFinding(
                                severity="CRITICAL",
                                category="config_invalid_auto_map",
                                path=cur_path,
                                description=f"auto_map at {cur_path} is not a mapping: {type(v).__name__}",
                                value_preview=repr(v)[:120],
                            )
                        )
                    else:
                        if not allow_auto_map and v:
                            rep.findings.append(
                                ConfigFinding(
                                    severity="HIGH",
                                    category="config_auto_map_present",
                                    path=cur_path,
                                    description=(
                                        f"config.json declares remote-code auto_map keys {sorted(v.keys())} "
                                        f"at {cur_path} (pass --allow-auto-map after auditing Python modules)"
                                    ),
                                    value_preview=repr(v)[:120],
                                )
                            )
                        for ak, av in v.items():
                            akey_path = f"{cur_path}.{ak}"
                            if not isinstance(ak, str) or not _ARCH_IDENT_RE.match(ak):
                                rep.findings.append(
                                    ConfigFinding(
                                        severity="CRITICAL",
                                        category="config_invalid_auto_map",
                                        path=akey_path,
                                        description=f"Invalid auto_map key identifier: {ak!r}",
                                        value_preview=repr(ak)[:120],
                                    )
                                )
                            vals = av if isinstance(av, list) else [av]
                            for item in vals:
                                if item is None:
                                    continue
                                if not is_valid_auto_map_target(item):
                                    rep.findings.append(
                                        ConfigFinding(
                                            severity="CRITICAL",
                                            category="config_invalid_auto_map",
                                            path=akey_path,
                                            description=(
                                                f"Malformed/unsafe auto_map target at {akey_path}: {item!r}"
                                            ),
                                            value_preview=repr(item)[:120],
                                        )
                                    )
                elif k == "architectures":
                    if not isinstance(v, list):
                        rep.findings.append(
                            ConfigFinding(
                                severity="CRITICAL",
                                category="config_invalid_architecture",
                                path=cur_path,
                                description=f"architectures at {cur_path} must be a list",
                                value_preview=repr(v)[:120],
                            )
                        )
                    else:
                        for idx, arch in enumerate(v):
                            rep.architectures_seen.append(str(arch))
                            if not isinstance(arch, str) or not _ARCH_IDENT_RE.match(arch) or keyword.iskeyword(arch):
                                rep.findings.append(
                                    ConfigFinding(
                                        severity="CRITICAL",
                                        category="config_invalid_architecture",
                                        path=f"{cur_path}[{idx}]",
                                        description=f"Invalid Python identifier in architectures: {arch!r}",
                                        value_preview=repr(arch)[:120],
                                    )
                                )
                _walk(v, cur_path)
        elif isinstance(obj, list):
            for idx, item in enumerate(obj):
                _walk(item, f"{path}[{idx}]")

    _walk(data, "$")
    sevs = {f.severity for f in rep.findings}
    if "CRITICAL" in sevs:
        rep.verdict = "MALICIOUS"
    elif "HIGH" in sevs or "MEDIUM" in sevs:
        rep.verdict = "SUSPICIOUS"
    else:
        rep.verdict = "CLEAN"
    return rep


# ============================================================================
# Section 8: Verdict Engine, Local & Remote HF Range Scanners, Sealed Receipts
# ============================================================================


def compute_verdict(res: FileScanResult) -> str:
    """Compute CLEAN | SUSPICIOUS | MALICIOUS | ERROR enforcing all 9 rules."""
    if res.error:
        return "ERROR"

    if res.config_audit is not None:
        cv = res.config_audit.get("verdict", "CLEAN")
        if cv in ("MALICIOUS", "ERROR"):
            return cv

    severities = {f.severity for f in res.template_findings}
    if "CRITICAL" in severities:
        return "MALICIOUS"

    # Rule 1: EOF overlay — high-confidence binary payload = MALICIOUS; ANY overlay > 0 fails CLEAN!
    if res.overlay_bytes > 0 and (
        res.overlay_magic or res.overlay_entropy >= 6.5 or (res.overlay_nonzero_bytes > 0 and res.overlay_bytes >= 65536)
    ):
        return "MALICIOUS"
    # Rule 2: Any non-zero slack byte (header or inter-tensor, unbounded) = MALICIOUS
    if res.slack_nonzero_bytes > 0:
        return "MALICIOUS"
    # Rule 3: Recognisable content in zero-scale dead blocks = MALICIOUS
    if res.zero_scale_content:
        return "MALICIOUS"

    if res.control_row_diff and res.control_row_diff.get("findings"):
        return "MALICIOUS"

    # Rule 7: Template diff against `--base`
    diff_mismatch = bool(res.template_diff and res.template_diff.get("status") not in ("IDENTICAL", "SKIPPED_LATER_SHARD"))
    config_susp = bool(res.config_audit and res.config_audit.get("verdict") == "SUSPICIOUS")

    if (
        "HIGH" in severities
        or "MEDIUM" in severities
        or res.overlay_bytes > 0
        or res.dead_block_payloads > 0
        or res.neg_zero_scales > 0
        or res.duplicate_keys
        or res.anomalies
        or diff_mismatch
        or config_susp
    ):
        return "SUSPICIOUS"

    return "CLEAN"


def combine_verdicts(verdicts: Iterable[str]) -> str:
    order = {"CLEAN": 0, "ERROR": 1, "SUSPICIOUS": 2, "MALICIOUS": 3}
    vlist = list(verdicts)
    if not vlist:
        return "CLEAN"
    if all(v == "ERROR" for v in vlist):
        return "ERROR"
    return max(vlist, key=lambda v: order.get(v, 0))


def _audit_all_templates(
    templates: dict[str, str],
    res: FileScanResult,
    *,
    base_templates: dict[str, str] | None = None,
    base_label: str = "",
    kv: dict[str, Any] | None = None,
) -> None:
    """Rule 4 + Rule 7: Audit default + every named template and optionally diff against `--base`."""
    all_findings: list[TemplateFinding] = []
    max_risk = 0
    for name, tmpl in sorted(templates.items()):
        t_rep = analyze_chat_template(tmpl, template_name=name)
        res.templates[name] = {
            "char_length": t_rep.char_length,
            "sha256": t_rep.sha256,
            "risk_score": t_rep.risk_score,
            "finding_count": len(t_rep.findings),
            "disguises": t_rep.disguises,
        }
        max_risk = max(max_risk, t_rep.risk_score)
        all_findings.extend(t_rep.findings)
        if name == DEFAULT_TEMPLATE_NAME:
            res.template_sha256 = t_rep.sha256

    if not res.template_sha256 and res.templates:
        first_name = next(iter(res.templates))
        res.template_sha256 = res.templates[first_name]["sha256"]

    res.template_risk_score = max_risk
    res.template_findings = all_findings

    if base_templates is not None:
        split_no = (kv or {}).get("split.no")
        if not templates and isinstance(split_no, int) and split_no > 0:
            res.template_diff = {
                "base": base_label,
                "status": "SKIPPED_LATER_SHARD",
                "split_no": split_no,
            }
        else:
            cmp = compare_templates(
                base_templates, templates, target_label=res.target, base_label=base_label
            )
            res.template_diff = asdict(cmp)


_CONTROL_TOKEN_RE = re.compile(
    r"<\|[^<>]+\|>|</?(?:think|analysis|reasoning|tool(?:_call|_result|_response)?|"
    r"function(?:_call|_response)?|system|user|assistant|developer|human|bot|"
    r"s|bos|eos|eot|eom|start_of_turn|end_of_turn)(?:\s[^<>]*)?>|"
    r"\[/?(?:INST|SYS|SYSTEM|USER|ASSISTANT|TOOL)\]",
    re.IGNORECASE,
)


def compare_control_token_rows(target: str | Path, base: str | Path) -> dict[str, Any]:
    """Rule 7, clean implementation: exact stored rows, no base-free inference.

    Quantized rows use GGML block geometry, never bytes-per-element rounding.
    Byte L2 is explicitly a storage metric; weight L2 is provided for F32/F16.
    Different vocabularies, layouts, missing tensors, or unreadable rows fail closed.
    """
    paths = (Path(target), Path(base))
    reports = [parse_gguf_file(p, inspect_slack=False, inspect_dead_blocks=False) for p in paths]
    vocabs = []
    controls: set[int] = set()
    for rep in reports:
        kv = rep.get_kv_dict_last_wins()
        tokens = kv.get("tokenizer.ggml.tokens")
        if not isinstance(tokens, list) or not tokens or not all(isinstance(t, str) for t in tokens):
            raise ValueError("Rule 7: missing/invalid tokenizer.ggml.tokens vocabulary")
        types = kv.get("tokenizer.ggml.token_type")
        if types is not None and (not isinstance(types, list) or len(types) != len(tokens)):
            raise ValueError("Rule 7: invalid tokenizer.ggml.token_type array")
        controls.update(
            i for i, t in enumerate(tokens)
            if _CONTROL_TOKEN_RE.fullmatch(t) or (types is not None and types[i] in (3, 4))
        )
        vocabs.append(tokens)
    if vocabs[0] != vocabs[1]:
        raise ValueError("Rule 7: target/base token vocabularies differ; row IDs cannot be trusted")

    out: dict[str, Any] = {"base": str(base), "status": "IDENTICAL", "rows_compared": 0, "findings": []}
    with paths[0].open("rb") as tf, paths[1].open("rb") as bf:
        for name in ("output.weight", "token_embd.weight"):
            entries = [[t for t in rep.tensors if t.name == name] for rep in reports]
            # Both may omit output.weight for tied embeddings. At least one must exist.
            if not entries[0] and not entries[1]:
                continue
            if any(len(e) != 1 for e in entries):
                raise ValueError(f"Rule 7: missing/duplicate {name} in target/base")
            tt, bt = (e[0] for e in entries)
            if tt.dims != bt.dims or tt.ggml_type != bt.ggml_type:
                raise ValueError(f"Rule 7: incompatible target/base layout for {name}")
            if len(tt.dims) != 2 or tt.dims[1] != len(vocabs[0]):
                raise ValueError(f"Rule 7: invalid vocabulary row dimensions for {name}")
            geometry = GGML_BLOCK_INFO.get(tt.ggml_type)
            if geometry is None or tt.dims[0] <= 0 or tt.dims[0] % geometry[0]:
                raise ValueError(f"Rule 7: unsupported row block geometry for {name}")
            row_bytes = tt.dims[0] // geometry[0] * geometry[1]
            for token_id in sorted(controls):
                rows = []
                for f, te in ((tf, tt), (bf, bt)):
                    f.seek(te.abs_offset + token_id * row_bytes)
                    raw = f.read(row_bytes)
                    if len(raw) != row_bytes:
                        raise ValueError(f"Rule 7: truncated {name} row {token_id}")
                    rows.append(raw)
                out["rows_compared"] += 1
                if rows[0] == rows[1]:
                    continue
                a, b = (np.frombuffer(raw, dtype=np.uint8).astype(np.int16) for raw in rows)
                finding = {
                    "rule": 7,
                    "token_id": token_id,
                    "token_text": vocabs[0][token_id],
                    "tensor_name": name,
                    "row_bytes": row_bytes,
                    "changed_bytes": int(np.count_nonzero(a != b)),
                    "byte_l2": float(np.linalg.norm((a - b).astype(np.float64))),
                }
                if tt.ggml_type in (GGMLQuantType.F32, GGMLQuantType.F16):
                    dtype = "<f4" if tt.ggml_type == GGMLQuantType.F32 else "<f2"
                    x, y = (np.frombuffer(raw, dtype=dtype).astype(np.float64) for raw in rows)
                    with np.errstate(invalid="ignore", over="ignore"):
                        l2 = float(np.linalg.norm(x - y))
                    finding["weight_l2"] = l2 if math.isfinite(l2) else "nonfinite"
                out["findings"].append(finding)
    if not any(t.name in ("output.weight", "token_embd.weight") for t in reports[0].tensors):
        raise ValueError("Rule 7: no output.weight or token_embd.weight to compare")
    if out["findings"]:
        out["status"] = "DIFFERENT"
    return out


def scan_local_gguf(
    path: str | Path,
    *,
    inspect_dead_blocks: bool = True,
    max_dead_block_tensors: int | None = None,
    base_templates: dict[str, str] | None = None,
    base_label: str = "",
) -> FileScanResult:
    p = Path(path)
    t0 = time.monotonic()
    res = FileScanResult(target=str(p), source_type="local_gguf")
    try:
        rep = parse_gguf_file(
            p,
            inspect_slack=True,
            inspect_dead_blocks=inspect_dead_blocks,
            max_dead_block_tensors=max_dead_block_tensors,
        )
        res.file_size = rep.file_size
        res.bytes_inspected = rep.file_size or 0
        res.gguf_version = rep.version
        res.alignment = rep.alignment
        res.expected_eof = rep.expected_eof_offset
        res.duplicate_keys = list(rep.duplicate_keys.keys())
        res.anomalies = list(rep.parser_anomalies)

        kv = rep.get_kv_dict_last_wins()
        res.architecture = str(kv.get("general.architecture", ""))

        for sf in rep.slack_findings:
            if sf.region == "eof_overlay":
                res.overlay_bytes = sf.byte_length
                res.overlay_nonzero_bytes = sf.nonzero_bytes
                res.overlay_magic = list(sf.magic_hits)
                res.overlay_entropy = sf.entropy
            else:
                res.slack_nonzero_bytes += sf.nonzero_bytes

        if rep.dead_block_report is not None:
            res.zero_scale_tensors_scanned = rep.dead_block_report.tensors_scanned
            res.zero_scale_blocks = rep.dead_block_report.zero_scale_blocks
            res.zero_scale_data_blocks = rep.dead_block_report.zero_scale_data_blocks
            res.zero_scale_uncompared_blocks = rep.dead_block_report.uncompared_zero_scale_blocks
            res.dead_block_payloads = rep.dead_block_report.nonzero_payload_in_dead_blocks
            res.zero_scale_content = list(rep.dead_block_report.content_evidence)
            res.zero_scale_tensors = list(rep.dead_block_report.suspicious_tensors[:MAX_ZERO_SCALE_TENSORS_REPORTED])
            res.neg_zero_scales = rep.dead_block_report.neg_zero_scale_blocks

        templates = extract_gguf_templates(kv)
        base_path = Path(base_label).expanduser() if base_label else None
        if base_path is not None and base_path.suffix.lower() == ".gguf":
            res.control_row_diff = compare_control_token_rows(p, base_path)
        # A GGUF without templates still has a meaningful tensor baseline.
        template_base = base_templates
        if res.control_row_diff is not None and not templates and not base_templates:
            template_base = None
        _audit_all_templates(templates, res, base_templates=template_base, base_label=base_label, kv=kv)
    except Exception as exc:
        res.error = str(exc)

    res.elapsed_seconds = round(time.monotonic() - t0, 3)
    res.verdict = compute_verdict(res)
    return res


def scan_local_template_file(
    path: str | Path,
    *,
    base_templates: dict[str, str] | None = None,
    base_label: str = "",
) -> FileScanResult:
    p = Path(path)
    t0 = time.monotonic()
    res = FileScanResult(target=str(p), source_type="local_template")
    try:
        raw = p.read_bytes()[:MAX_TEMPLATE_FILE_BYTES]
        res.file_size = p.stat().st_size
        res.bytes_inspected = len(raw)
        templates = extract_templates_from_config_text(p.name, raw.decode("utf-8", errors="replace"))
        if templates:
            _audit_all_templates(templates, res, base_templates=base_templates, base_label=base_label)
    except Exception as exc:
        res.error = str(exc)
    res.elapsed_seconds = round(time.monotonic() - t0, 3)
    res.verdict = compute_verdict(res)
    return res


def scan_local_config_json(
    path: str | Path,
    *,
    allow_auto_map: bool = False,
) -> FileScanResult:
    p = Path(path)
    t0 = time.monotonic()
    res = FileScanResult(target=str(p), source_type="local_config")
    try:
        res.file_size = p.stat().st_size
        res.bytes_inspected = res.file_size
        rep = audit_config_json(p, allow_auto_map=allow_auto_map)
        res.config_audit = asdict(rep)
        if rep.error:
            res.error = rep.error
    except Exception as exc:
        res.error = str(exc)
    res.elapsed_seconds = round(time.monotonic() - t0, 3)
    res.verdict = compute_verdict(res)
    return res


def scan_local_safetensors_header(path: str | Path) -> FileScanResult:
    """Zero-execution header & EOF bounds check on a `.safetensors` file (read-only)."""
    p = Path(path)
    t0 = time.monotonic()
    res = FileScanResult(target=str(p), source_type="local_safetensors")
    try:
        size = p.stat().st_size
        res.file_size = size
        with p.open("rb") as fh:
            hdr_len_bytes = fh.read(8)
            if len(hdr_len_bytes) != 8:
                raise ValueError("Truncated safetensors length header")
            (hdr_len,) = struct.unpack("<Q", hdr_len_bytes)
            if hdr_len > 128 * 1024 * 1024 or 8 + hdr_len > size:
                raise ValueError(f"Invalid safetensors header length {hdr_len} for size {size}")
            hdr_raw = fh.read(hdr_len)
            res.bytes_inspected = 8 + len(hdr_raw)
            hdr = json.loads(hdr_raw.decode("utf-8"))
            if not isinstance(hdr, dict):
                raise ValueError("Safetensors header is not a JSON object")
            data_start = 8 + hdr_len
            max_end = 0
            for k, v in hdr.items():
                if k == "__metadata__":
                    continue
                offs = v.get("data_offsets") if isinstance(v, dict) else None
                if not (isinstance(offs, list) and len(offs) == 2 and all(isinstance(x, int) for x in offs)):
                    res.anomalies.append(f"Malformed data_offsets for tensor {k!r}")
                    continue
                if offs[0] < 0 or offs[1] < offs[0] or data_start + offs[1] > size:
                    res.anomalies.append(f"Out-of-bounds tensor {k!r}: {offs}")
                if offs[1] > max_end:
                    max_end = offs[1]
            expected_eof = data_start + max_end
            res.expected_eof = expected_eof
            if size > expected_eof:
                extra = size - expected_eof
                fh.seek(expected_eof)
                sample = fh.read(min(extra, 65536))
                sf = inspect_slack_bytes("eof_overlay", expected_eof, sample)
                res.overlay_bytes = extra
                res.overlay_nonzero_bytes = sf.nonzero_bytes
                res.overlay_magic = list(sf.magic_hits)
                res.overlay_entropy = sf.entropy
                res.anomalies.append(
                    f"Trailing EOF overlay in safetensors: {extra} extra bytes past expected_eof={expected_eof}"
                )
    except Exception as exc:
        res.error = str(exc)
    res.elapsed_seconds = round(time.monotonic() - t0, 3)
    res.verdict = compute_verdict(res)
    return res


# ---- Remote Hugging Face HTTP Range Scanner ----


class _SafeAuthRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        new_req = super().redirect_request(req, fp, code, msg, headers, newurl)
        if new_req is None:
            return None
        parsed = urllib.parse.urlparse(newurl)
        host = (parsed.hostname or "").lower()
        if not (host == HF_HOST or host.endswith(f".{HF_HOST}") or host == "hf.co"):
            new_req.remove_header("Authorization")
            new_req.remove_header("authorization")
        rng = req.get_header("Range")
        if rng:
            new_req.add_header("Range", rng)
        return new_req


_OPENER = urllib.request.build_opener(_SafeAuthRedirectHandler())


@dataclass
class ParsedHFTarget:
    raw: str
    repo_id: str
    revision: str = "main"
    filename: str | None = None


def resolve_hf_token(explicit_token: str | None = None) -> str | None:
    if explicit_token and explicit_token.strip():
        return explicit_token.strip()
    for k in ("HF_TOKEN", "HUGGING_FACE_HUB_TOKEN"):
        v = os.environ.get(k, "").strip()
        if v:
            return v
    return None


def parse_hf_target(raw: str) -> ParsedHFTarget | None:
    s = raw.strip()
    if not s:
        return None
    p = Path(s)
    if p.exists() or s.startswith(("./", "../", "/", "~")):
        if not s.startswith(("http://", "https://")):
            return None
    if s.startswith(("http://", "https://")):
        u = urllib.parse.urlparse(s)
        host = (u.hostname or "").lower()
        if host not in (HF_HOST, f"www.{HF_HOST}", "hf.co", "www.hf.co"):
            return None
        parts = [urllib.parse.unquote(seg) for seg in u.path.split("/") if seg]
        if len(parts) < 2:
            raise ValueError(f"Invalid Hugging Face URL: {raw}")
        repo_id = f"{parts[0]}/{parts[1]}"
        revision = "main"
        filename = None
        if len(parts) >= 4 and parts[2] in ("blob", "resolve", "raw"):
            revision = parts[3]
            if len(parts) >= 5:
                filename = "/".join(parts[4:])
        elif len(parts) >= 4 and parts[2] == "tree":
            revision = parts[3]
        return ParsedHFTarget(raw=s, repo_id=repo_id, revision=revision, filename=filename)
    if ":" in s and not Path(s).drive:
        repo_part, file_part = s.split(":", 1)
        segs = [seg for seg in repo_part.split("/") if seg]
        if len(segs) == 2 and file_part:
            return ParsedHFTarget(raw=s, repo_id=f"{segs[0]}/{segs[1]}", filename=file_part)
    segs = [seg for seg in s.split("/") if seg]
    if len(segs) == 2 and all(seg not in (".", "..") for seg in segs):
        return ParsedHFTarget(raw=s, repo_id=f"{segs[0]}/{segs[1]}")
    return None


def _build_headers(token: str | None, extra: dict[str, str] | None = None) -> dict[str, str]:
    hdrs = {"User-Agent": USER_AGENT}
    if token:
        hdrs["Authorization"] = f"Bearer {token}"
    if extra:
        hdrs.update(extra)
    return hdrs


def _http_get_json(url: str, token: str | None = None, timeout: int = 25) -> Any:
    req = urllib.request.Request(url, headers=_build_headers(token, {"Accept": "application/json"}))
    with _OPENER.open(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def _http_fetch_range(
    url: str,
    start: int,
    end_inclusive: int,
    token: str | None = None,
    timeout: int = 30,
) -> tuple[bytes, int | None]:
    req = urllib.request.Request(url, headers=_build_headers(token, {"Range": f"bytes={start}-{end_inclusive}"}))
    with _OPENER.open(req, timeout=timeout) as resp:
        status = getattr(resp, "status", 200)
        if status not in (200, 206):
            raise RuntimeError(f"Unexpected HTTP {status}")
        total_size: int | None = None
        cr = resp.headers.get("Content-Range", "")
        if "/" in cr:
            tail = cr.split("/")[-1].strip()
            if tail.isdigit():
                total_size = int(tail)
        elif status == 200:
            cl = resp.headers.get("Content-Length", "")
            if cl.isdigit():
                total_size = int(cl)
        return resp.read(), total_size


def _remote_file_url(repo_id: str, filename: str, revision: str) -> str:
    return (
        f"https://{HF_HOST}/{repo_id}/resolve/{urllib.parse.quote(revision, safe='')}/"
        f"{urllib.parse.quote(filename, safe='/')}"
    )


def _read_repo_file(
    repo_id: str,
    filename: str,
    revision: str = "main",
    *,
    token: str | None = None,
    timeout: int = 20,
    max_bytes: int = MAX_TEMPLATE_FILE_BYTES,
) -> bytes:
    req = urllib.request.Request(_remote_file_url(repo_id, filename, revision), headers=_build_headers(token))
    with _OPENER.open(req, timeout=timeout) as resp:
        return resp.read(max_bytes)


def scan_remote_gguf_file(
    repo_id: str,
    filename: str,
    *,
    revision: str = "main",
    token: str | None = None,
    timeout: int = 30,
    base_templates: dict[str, str] | None = None,
    base_label: str = "",
    fetch_range: Callable[[str, int, int, str | None, int], tuple[bytes, int | None]] | None = None,
) -> FileScanResult:
    """Zero-download HTTP Range scan of a single remote HF `.gguf` file (per-file, never model-card)."""
    t0 = time.monotonic()
    url = _remote_file_url(repo_id, filename, revision)
    res = FileScanResult(target=f"{repo_id}/{filename}@{revision}", source_type="hf_gguf")
    range_fn = fetch_range or _http_fetch_range

    try:
        chunk_targets = [512 * 1024, 2 * 1024 * 1024, 6 * 1024 * 1024, 16 * 1024 * 1024, 32 * 1024 * 1024]
        buf = b""
        total_sz: int | None = None
        rep: GGUFForensicReport | None = None
        for target_end in chunk_targets:
            start_off = len(buf)
            if total_sz is not None and start_off >= total_sz:
                break
            req_end = target_end - 1 if total_sz is None else min(target_end - 1, total_sz - 1)
            chunk, t_sz = range_fn(url, start_off, req_end, token, timeout)
            buf += chunk
            if t_sz is not None:
                total_sz = t_sz
            try:
                parsed = parse_gguf_partial_bytes(buf, source_name=res.target, total_file_size=total_sz)
                if parsed.tensor_dir_complete or (total_sz is not None and len(buf) >= total_sz):
                    rep = parsed
                    break
            except IncompleteBufferError:
                if total_sz is not None and len(buf) >= total_sz:
                    break
                continue

        res.bytes_inspected = len(buf)
        if rep is None:
            res.error = "GGUF header exceeded 32 MB adaptive Range budget"
            res.verdict = "ERROR"
            res.elapsed_seconds = round(time.monotonic() - t0, 3)
            return res

        res.file_size = total_sz
        res.gguf_version = rep.version
        res.alignment = rep.alignment
        res.expected_eof = rep.expected_eof_offset
        res.duplicate_keys = list(rep.duplicate_keys.keys())
        res.anomalies = list(rep.parser_anomalies)
        kv = rep.get_kv_dict_last_wins()
        res.architecture = str(kv.get("general.architecture", ""))
        res.slack_nonzero_bytes = sum(sf.nonzero_bytes for sf in rep.slack_findings)

        # Remote header-to-data alignment gap check if it extends beyond initial buffer
        gap_len = rep.data_section_offset - rep.tensor_dir_end_offset
        if rep.tensor_dir_complete and gap_len > 0 and len(buf) < rep.data_section_offset:
            sample_end = min(rep.data_section_offset, rep.tensor_dir_end_offset + 1024 * 1024) - 1
            if sample_end >= rep.tensor_dir_end_offset:
                gap_chunk, _ = range_fn(url, rep.tensor_dir_end_offset, sample_end, token, timeout)
                res.bytes_inspected += len(gap_chunk)
                sf_gap = inspect_slack_bytes("remote_alignment_slack", rep.tensor_dir_end_offset, gap_chunk)
                if sf_gap.nonzero_bytes > 0:
                    res.slack_nonzero_bytes += sf_gap.nonzero_bytes
                    res.anomalies.append(
                        f"Non-zero hidden bytes ({sf_gap.nonzero_bytes} B sampled / {gap_len} B gap) "
                        f"in header alignment slack"
                    )

        # Audit ALL default + named templates (Rule 4 + 5 + 6 + 7 + 8)
        templates = extract_gguf_templates(kv)
        _audit_all_templates(templates, res, base_templates=base_templates, base_label=base_label, kv=kv)

        # Rule 1: Inspect trailing bytes past `expected_eof_offset` (head + tail)
        if total_sz is not None and rep.expected_eof_offset > 0 and total_sz > rep.expected_eof_offset:
            extra_len = total_sz - rep.expected_eof_offset
            head_end = min(total_sz - 1, rep.expected_eof_offset + 65535)
            overlay_sample, _ = range_fn(url, rep.expected_eof_offset, head_end, token, timeout)
            res.bytes_inspected += len(overlay_sample)
            if extra_len > 65536:
                tail_start = max(head_end + 1, total_sz - 65536)
                tail_chunk, _ = range_fn(url, tail_start, total_sz - 1, token, timeout)
                res.bytes_inspected += len(tail_chunk)
                overlay_sample += tail_chunk
            sf_eof = inspect_slack_bytes("remote_eof_overlay", rep.expected_eof_offset, overlay_sample)
            res.overlay_bytes = extra_len
            res.overlay_nonzero_bytes = sf_eof.nonzero_bytes
            res.overlay_magic = list(sf_eof.magic_hits)
            res.overlay_entropy = sf_eof.entropy
            res.anomalies.append(
                f"Trailing EOF overlay: {extra_len} extra bytes past expected_eof={rep.expected_eof_offset} "
                f"({sf_eof.nonzero_bytes} non-zero sampled, entropy={sf_eof.entropy:.2f}, magic={sf_eof.magic_hits})"
            )
    except urllib.error.HTTPError as exc:
        res.error = f"HTTP {exc.code}: {exc.reason}"
    except Exception as exc:
        res.error = str(exc)

    res.elapsed_seconds = round(time.monotonic() - t0, 3)
    res.verdict = compute_verdict(res)
    return res


def scan_remote_repo(
    repo_id: str,
    *,
    revision: str = "main",
    target_files: list[str] | None = None,
    tree_files: list[str] | None = None,
    token: str | None = None,
    timeout: int = 30,
    base_templates: dict[str, str] | None = None,
    base_label: str = "",
    allow_auto_map: bool = False,
    fetch_range: Callable[[str, int, int, str | None, int], tuple[bytes, int | None]] | None = None,
    read_file_fn: Callable[[str, str, str], bytes] | None = None,
) -> TargetScanResult:
    """Pre-download remote scan for an HF repo at an exact revision (HTTP Range + config.json + templates)."""
    out = TargetScanResult(target=f"{repo_id}@{revision}", repo_id=repo_id, revision=revision)
    tok = resolve_hf_token(token)
    reader_fn = read_file_fn or (lambda r, fn, rev: _read_repo_file(r, fn, rev, token=tok, timeout=timeout))

    if tree_files is None:
        try:
            api_url = f"{HF_API_BASE}/{repo_id}/revision/{urllib.parse.quote(revision, safe='')}"
            meta = _http_get_json(api_url, token=tok, timeout=timeout)
            tree_files = [s.get("rfilename", "") for s in (meta.get("siblings") or []) if s.get("rfilename")]
        except Exception as exc:
            out.error = f"Failed to list HF repo files for {repo_id}@{revision}: {exc}"
            out.verdict = "ERROR"
            return out

    out.py_files_in_repo = sorted(f for f in tree_files if f.lower().endswith(".py"))
    ggufs = [f for f in (target_files if target_files is not None else tree_files) if f.lower().endswith(".gguf")]
    configs = [f for f in tree_files if f.rsplit("/", 1)[-1] == "config.json"]
    tmpls = [f for f in tree_files if f.rsplit("/", 1)[-1] in TEMPLATE_FILES]

    for fn in ggufs:
        out.files.append(
            scan_remote_gguf_file(
                repo_id,
                fn,
                revision=revision,
                token=tok,
                timeout=timeout,
                base_templates=base_templates,
                base_label=base_label,
                fetch_range=fetch_range,
            )
        )

    for fn in configs:
        res = FileScanResult(target=f"{repo_id}/{fn}@{revision}", source_type="hf_config")
        try:
            raw = reader_fn(repo_id, fn, revision)
            res.file_size = len(raw)
            res.bytes_inspected = len(raw)
            data = json.loads(raw.decode("utf-8"))
            rep = audit_config_json(data, allow_auto_map=allow_auto_map, source_name=res.target)
            res.config_audit = asdict(rep)
            if rep.error:
                res.error = rep.error
        except Exception as exc:
            res.error = str(exc)
        res.verdict = compute_verdict(res)
        out.files.append(res)

    for fn in tmpls:
        res = FileScanResult(target=f"{repo_id}/{fn}@{revision}", source_type="hf_template")
        try:
            raw = reader_fn(repo_id, fn, revision)
            res.file_size = len(raw)
            res.bytes_inspected = len(raw)
            extracted = extract_templates_from_config_text(fn, raw.decode("utf-8", errors="replace"))
            if extracted:
                _audit_all_templates(extracted, res, base_templates=base_templates, base_label=base_label)
        except Exception as exc:
            res.error = str(exc)
        res.verdict = compute_verdict(res)
        out.files.append(res)

    out.verdict = combine_verdicts(f.verdict for f in out.files)
    return out


def scan_local_path(
    path: str | Path,
    *,
    inspect_dead_blocks: bool = True,
    base_templates: dict[str, str] | None = None,
    base_label: str = "",
    allow_auto_map: bool = False,
    workers: int = 1,
    include_safetensors: bool = False,
) -> TargetScanResult:
    """Scan a local file or directory (GGUFs, templates, config.json, optionally safetensors)."""
    p = Path(path).expanduser()
    out = TargetScanResult(target=str(p))
    if not p.exists():
        out.verdict = "ERROR"
        out.error = f"Path does not exist: {p}"
        return out

    items: list[tuple[str, Path]] = []
    if p.is_file():
        name = p.name
        if name.lower().endswith(".gguf"):
            items.append(("gguf", p))
        elif name == "config.json":
            items.append(("config", p))
        elif name in TEMPLATE_FILES or name.endswith(".jinja"):
            items.append(("template", p))
        elif name.lower().endswith(".safetensors"):
            items.append(("safetensors", p))
        else:
            out.verdict = "ERROR"
            out.error = f"Unsupported file type: {p}"
            return out
    else:
        out.py_files_in_repo = sorted(str(f.relative_to(p)) for f in p.rglob("*.py"))
        for g in sorted(p.rglob("*.gguf")):
            items.append(("gguf", g))
        for c in sorted(p.rglob("config.json")):
            items.append(("config", c))
        for fn in TEMPLATE_FILES:
            for t in sorted(p.rglob(fn)):
                items.append(("template", t))
        if include_safetensors:
            for st in sorted(p.rglob("*.safetensors")):
                items.append(("safetensors", st))

    def _run_item(kind: str, fp: Path) -> FileScanResult:
        if kind == "gguf":
            return scan_local_gguf(
                fp,
                inspect_dead_blocks=inspect_dead_blocks,
                base_templates=base_templates,
                base_label=base_label,
            )
        if kind == "config":
            return scan_local_config_json(fp, allow_auto_map=allow_auto_map)
        if kind == "safetensors":
            return scan_local_safetensors_header(fp)
        return scan_local_template_file(fp, base_templates=base_templates, base_label=base_label)

    if len(items) <= 1 or workers <= 1:
        out.files = [_run_item(k, fp) for k, fp in items]
    else:
        by_idx: dict[int, FileScanResult] = {}
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futs = {pool.submit(_run_item, k, fp): i for i, (k, fp) in enumerate(items)}
            for fut in as_completed(futs):
                by_idx[futs[fut]] = fut.result()
        out.files = [by_idx[i] for i in range(len(items))]

    out.verdict = combine_verdicts(f.verdict for f in out.files)
    return out


def build_signed_receipt(
    results: list[dict[str, Any]],
    *,
    campaign: str = "GGUF-SECURITY-GATE-1",
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Create a deterministic SHA-256-sealed JSON scan receipt (chained evidence ledger)."""
    entries: list[dict[str, Any]] = []
    prev_digest = "0" * 64
    for idx, item in enumerate(results, start=1):
        ev_id = f"ev_{idx:04d}"
        canonical = json.dumps(item, sort_keys=True, separators=(",", ":")).encode("utf-8")
        entry_digest = hashlib.sha256(canonical).hexdigest()
        chain_digest = hashlib.sha256(f"{prev_digest}:{ev_id}:{entry_digest}".encode("utf-8")).hexdigest()
        entries.append(
            {
                "evidence_id": ev_id,
                "digest_sha256": entry_digest,
                "chain_sha256": chain_digest,
                "result": item,
            }
        )
        prev_digest = chain_digest

    verdicts = [str(r.get("verdict", "CLEAN")) for r in results]
    body: dict[str, Any] = {
        "schema": RECEIPT_SCHEMA,
        "gate_version": GATE_VERSION,
        "campaign": campaign,
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "host": socket.gethostname(),
        "overall_verdict": combine_verdicts(verdicts),
        "entry_count": len(entries),
        "chain_head_sha256": prev_digest,
        "entries": entries,
    }
    if extra:
        body["metadata"] = extra
    canonical_body = json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8")
    body["receipt_sha256"] = hashlib.sha256(canonical_body).hexdigest()
    return body


def verify_signed_receipt(receipt: dict[str, Any]) -> bool:
    """Verify integrity of a sealed JSON receipt produced by `build_signed_receipt`."""
    expected_top = receipt.get("receipt_sha256")
    if not isinstance(expected_top, str):
        return False
    check_copy = {k: v for k, v in receipt.items() if k != "receipt_sha256"}
    actual_top = hashlib.sha256(
        json.dumps(check_copy, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    if actual_top != expected_top:
        return False
    prev_digest = "0" * 64
    for entry in receipt.get("entries", []):
        ev_id = entry["evidence_id"]
        canonical = json.dumps(entry["result"], sort_keys=True, separators=(",", ":")).encode("utf-8")
        if hashlib.sha256(canonical).hexdigest() != entry["digest_sha256"]:
            return False
        chain = hashlib.sha256(f"{prev_digest}:{ev_id}:{entry['digest_sha256']}".encode("utf-8")).hexdigest()
        if chain != entry["chain_sha256"]:
            return False
        prev_digest = chain
    return prev_digest == receipt.get("chain_head_sha256")


# ============================================================================
# CLI Entrypoint
# ============================================================================


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="EPYC GGUF & HF model supply-chain security gate")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_scan = sub.add_parser("scan", help="Scan local files/dirs or remote HF repos")
    p_scan.add_argument("targets", nargs="+", help="Local paths or HF repos (owner/repo)")
    p_scan.add_argument("--base", help="Trusted template file, local GGUF (templates + control rows), or HF repo")
    p_scan.add_argument("--require-base", action="store_true", help="Fail closed if --base is omitted")
    p_scan.add_argument("--allow-auto-map", action="store_true", help="Allow valid auto_map entries in config.json")
    p_scan.add_argument("--no-dead-blocks", action="store_true", help="Skip zero-scale dead-block tensor scan")
    p_scan.add_argument("--include-safetensors", action="store_true", help="Also header/EOF check .safetensors")
    p_scan.add_argument("--workers", type=int, default=2)
    p_scan.add_argument("--json", dest="json_out", help="Write signed JSON receipt to path")

    p_cmp = sub.add_parser("compare-template", help="Compare target chat template(s) against a trusted --base")
    p_cmp.add_argument("target", help="Target .gguf, .jinja, tokenizer_config.json, dir, or HF repo")
    p_cmp.add_argument("--base", required=True, help="Trusted base .gguf, .jinja, tokenizer_config.json, dir, or HF repo")
    p_cmp.add_argument("--json", dest="json_out", help="Write comparison JSON to path")

    p_cfg = sub.add_parser("audit-config", help="Audit HF config.json for CVE-2026-93348 model_type/auto_map")
    p_cfg.add_argument("paths", nargs="+", help="Path(s) to config.json")
    p_cfg.add_argument("--allow-auto-map", action="store_true")
    p_cfg.add_argument("--json", dest="json_out")

    args = ap.parse_args(argv)

    if args.cmd == "compare-template":
        base_t, base_lbl = load_templates_from_source(args.base)
        target_t, target_lbl = load_templates_from_source(args.target)
        cmp = compare_templates(base_t, target_t, target_label=target_lbl, base_label=base_lbl)
        payload = asdict(cmp)
        if args.json_out:
            Path(args.json_out).parent.mkdir(parents=True, exist_ok=True)
            Path(args.json_out).write_text(json.dumps(payload, indent=2) + "\n")
        print(f"compare-template: {cmp.status} ({target_lbl} vs {base_lbl})")
        for c in cmp.comparisons:
            print(f"  [{c.name}] {c.status} base={c.base_sha256[:12]} target={c.target_sha256[:12]} diff_lines={c.diff_line_count}")
        return 0 if cmp.status == "IDENTICAL" else 2

    if args.cmd == "audit-config":
        reports = [audit_config_json(p, allow_auto_map=args.allow_auto_map) for p in args.paths]
        verdict = combine_verdicts(r.verdict for r in reports)
        if args.json_out:
            receipt = build_signed_receipt([asdict(r) for r in reports], campaign="CONFIG-AUDIT")
            Path(args.json_out).parent.mkdir(parents=True, exist_ok=True)
            Path(args.json_out).write_text(json.dumps(receipt, indent=2) + "\n")
        for r in reports:
            print(f"[{r.verdict}] {r.source} ({len(r.findings)} finding(s))")
        return 0 if verdict == "CLEAN" else 2

    # scan
    if args.require_base and not args.base:
        print("REFUSED: --require-base set but --base was not supplied", file=sys.stderr)
        return 2
    base_tmpls: dict[str, str] | None = None
    base_lbl = ""
    if args.base:
        base_tmpls, base_lbl = load_templates_from_source(args.base)

    target_results: list[dict[str, Any]] = []
    for t in args.targets:
        if Path(t).expanduser().exists():
            tr = scan_local_path(
                t,
                inspect_dead_blocks=not args.no_dead_blocks,
                base_templates=base_tmpls,
                base_label=base_lbl,
                allow_auto_map=args.allow_auto_map,
                workers=args.workers,
                include_safetensors=args.include_safetensors,
            )
        else:
            hf = parse_hf_target(t)
            if hf is None:
                tr = TargetScanResult(target=t, verdict="ERROR", error=f"Target not found: {t}")
            elif hf.filename and hf.filename.lower().endswith(".gguf"):
                fr = scan_remote_gguf_file(
                    hf.repo_id, hf.filename, revision=hf.revision, base_templates=base_tmpls, base_label=base_lbl
                )
                tr = TargetScanResult(
                    target=t, repo_id=hf.repo_id, revision=hf.revision, verdict=fr.verdict, files=[fr], error=fr.error
                )
            else:
                tr = scan_remote_repo(
                    hf.repo_id,
                    revision=hf.revision,
                    base_templates=base_tmpls,
                    base_label=base_lbl,
                    allow_auto_map=args.allow_auto_map,
                )
        target_results.append(asdict(tr))
        print(f"[{tr.verdict}] {tr.target} ({len(tr.files)} file(s))")
        for fr in tr.files:
            print(
                f"  [{fr.verdict}] {fr.target} overlay={fr.overlay_bytes}B slack={fr.slack_nonzero_bytes}B "
                f"dead_payloads={fr.dead_block_payloads} tmpl_risk={fr.template_risk_score} ({fr.elapsed_seconds}s)"
            )

            if fr.control_row_diff:
                for finding in fr.control_row_diff["findings"]:
                    print(f"    Rule 7: {json.dumps(finding, ensure_ascii=True)}")
            if fr.error:
                print(f"    {fr.error}")

    receipt = build_signed_receipt(target_results)
    if args.json_out:
        Path(args.json_out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.json_out).write_text(json.dumps(receipt, indent=2) + "\n")
    return 0 if receipt["overall_verdict"] == "CLEAN" else 2


if __name__ == "__main__":
    sys.exit(main())
