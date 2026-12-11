"""Rule 7 tensor baselines: synthetic GGUF v3 only; no model execution."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import struct
import sys

import numpy as np
import pytest

SPEC = importlib.util.spec_from_file_location(
    "gguf_control_gate", Path(__file__).resolve().parents[1] / "scripts/utils/gguf_security_gate.py"
)
assert SPEC and SPEC.loader
gate = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = gate
SPEC.loader.exec_module(gate)

# Beyond both metadata-summary thresholds (32 strings / 64 scalars).
TOKENS = [f"word{i}" for i in range(70)] + [
    "<think>", "</think>", "<|im_start|>", "<|im_end|>", "<tool_call>",
    "opaque-control", "opaque-user-defined", "[INST]", "</s>", "<|tool_response|>",
]
TYPES = [1] * len(TOKENS)
TYPES[75:77] = [3, 4]


def string(value: str) -> bytes:
    raw = value.encode()
    return struct.pack("<Q", len(raw)) + raw


def array(key, kind, values):
    payload = b"".join(string(v) if kind == 8 else struct.pack("<i", v) for v in values)
    return string(key) + struct.pack("<IIQ", 9, kind, len(values)) + payload


def fixture(path, qtype=0, *, tokens=TOKENS, types=TYPES, template=True, omit=(), width=None):
    """Independent v3 writer; offsets are relative to the aligned data section."""
    block, size = gate.GGML_BLOCK_INFO[qtype]
    width = width if width is not None else (4 if block == 1 else block * 2)
    row_size = width // block * size
    kvs = [array("tokenizer.ggml.tokens", 8, tokens)]
    if types is not None:
        kvs.append(array("tokenizer.ggml.token_type", 5, types))
    if template:
        kvs.append(string("tokenizer.chat_template") + struct.pack("<I", 8) + string("{{ messages }}"))
    directory = bytearray()
    data = bytearray()
    offsets = {}
    for name in ("token_embd.weight", "output.weight"):
        if name in omit:
            continue
        data.extend(b"\0" * (-len(data) % 32))
        offsets[name] = len(data)
        directory.extend(string(name) + struct.pack("<IQQIQ", 2, width, len(tokens), qtype, len(data)))
        if qtype in (0, 1):
            row = np.arange(1, width + 1, dtype="<f4" if qtype == 0 else "<f2").tobytes()
        else:
            row = bytes([0x21]) * row_size
        data.extend(row * len(tokens))
    header = b"GGUF" + struct.pack("<IQQ", 3, len(offsets), len(kvs)) + b"".join(kvs) + directory
    start = (len(header) + 31) // 32 * 32
    path.write_bytes(header + b"\0" * (start - len(header)) + data)
    return {name: start + off for name, off in offsets.items()}, row_size


def scan(target, base):
    templates, label = gate.load_templates_from_source(base)
    return gate.scan_local_gguf(target, base_templates=templates, base_label=label, inspect_dead_blocks=False)


@pytest.mark.parametrize("qtype", [0, 1, 2, 8, 10, 11, 12, 13, 14, 15, 23, 30])
@pytest.mark.parametrize("template", [True, False])
def test_identical_copy_is_clean(tmp_path, qtype, template):
    base, target = tmp_path / "base.gguf", tmp_path / "target.gguf"
    fixture(base, qtype, template=template)
    target.write_bytes(base.read_bytes())
    result = scan(target, base)
    assert result.verdict == "CLEAN", result
    assert result.control_row_diff["status"] == "IDENTICAL"
    assert result.control_row_diff["rows_compared"] == 20
    assert not result.control_row_diff["findings"]


@pytest.mark.parametrize("qtype", [0, 1, 8, 12, 14])
@pytest.mark.parametrize("tensor", ["output.weight", "token_embd.weight"])
@pytest.mark.parametrize("token_id", range(70, 80))
def test_two_byte_control_tamper_fails_exact_row(tmp_path, qtype, tensor, token_id):
    base, target = tmp_path / "base.gguf", tmp_path / "target.gguf"
    offsets, row_size = fixture(base, qtype)
    target.write_bytes(base.read_bytes())
    # Last two bytes of a row exercise both a second quant block and the boundary.
    offset = offsets[tensor] + (token_id + 1) * row_size - 2
    with target.open("r+b") as f:
        f.seek(offset)
        old = f.read(2)
        f.seek(offset)
        f.write(bytes(v ^ 1 for v in old))
    result = scan(target, base)
    assert result.verdict == "MALICIOUS", result
    finding, = result.control_row_diff["findings"]
    assert finding["rule"] == 7
    assert finding["token_id"] == token_id
    assert finding["token_text"] == TOKENS[token_id]
    assert finding["tensor_name"] == tensor
    assert finding["changed_bytes"] == 2
    assert finding["byte_l2"] == pytest.approx(2 ** 0.5)
    assert finding["row_bytes"] == row_size
    if qtype in (0, 1):
        assert finding["weight_l2"] > 0


@pytest.mark.parametrize("token_id", [0, 69])
def test_ordinary_row_changes_are_not_control_findings(tmp_path, token_id):
    base, target = tmp_path / "base.gguf", tmp_path / "target.gguf"
    offsets, row_size = fixture(base, 14)
    raw = bytearray(base.read_bytes())
    raw[offsets["output.weight"] + token_id * row_size] ^= 1
    target.write_bytes(raw)
    assert scan(target, base).verdict == "CLEAN"


def test_patterns_without_token_types_and_tied_embeddings(tmp_path):
    base, target = tmp_path / "base.gguf", tmp_path / "target.gguf"
    fixture(base, types=None, omit=("output.weight",))
    target.write_bytes(base.read_bytes())
    result = scan(target, base)
    assert result.verdict == "CLEAN"
    assert result.control_row_diff["rows_compared"] == 8


@pytest.mark.parametrize("change, message", [
    ({"tokens": list(reversed(TOKENS))}, "vocabularies differ"),
    ({"omit": ("output.weight",)}, "missing/duplicate"),
    ({"omit": ("output.weight", "token_embd.weight")}, "missing/duplicate"),
    ({"types": [1]}, "token_type"),
    ({"width": 8}, "incompatible"),
    ({"qtype": 1}, "incompatible"),
    ({"tokens": [], "types": []}, "vocabulary"),
])
def test_incompatible_baseline_fails_closed(tmp_path, change, message):
    base, target = tmp_path / "base.gguf", tmp_path / "target.gguf"
    fixture(base)
    fixture(target, **change)
    result = scan(target, base)
    assert result.verdict == "ERROR"
    assert "Rule 7:" in result.error
    assert message in result.error


def test_truncated_row_fails_closed(tmp_path):
    base, target = tmp_path / "base.gguf", tmp_path / "target.gguf"
    fixture(base, 14)
    target.write_bytes(base.read_bytes()[:-2])
    with pytest.raises(ValueError, match="truncated"):
        gate.compare_control_token_rows(target, base)


def test_cli_receipt_and_diagnostic(tmp_path, capsys):
    base, target, receipt = tmp_path / "base.gguf", tmp_path / "target.gguf", tmp_path / "scan.json"
    offsets, row_size = fixture(base, 14)
    target.write_bytes(base.read_bytes())
    args = ["scan", str(target), "--base", str(base), "--no-dead-blocks", "--json", str(receipt)]
    assert gate.main(args) == 0
    raw = bytearray(target.read_bytes())
    offset = offsets["output.weight"] + 70 * row_size
    raw[offset:offset + 2] = b"\x22\x22"
    target.write_bytes(raw)
    assert gate.main(args) == 2
    output = capsys.readouterr().out
    assert "Rule 7:" in output and "<think>" in output and "output.weight" in output
    result = json.loads(receipt.read_text())
    assert result["overall_verdict"] == "MALICIOUS"
    assert gate.verify_signed_receipt(result)


def test_template_only_base_still_works(tmp_path):
    base, target = tmp_path / "base.jinja", tmp_path / "target.gguf"
    base.write_text("{{ messages }}")
    fixture(target)
    result = scan(target, base)
    assert result.verdict == "CLEAN"
    assert result.control_row_diff is None
