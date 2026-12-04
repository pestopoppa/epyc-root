"""qwen4_token_parser_gate.py — SEC-ART-4 Qwen4 token/parser conformance fixtures + template pin.

Deterministic, zero-network, zero-model helpers (grounded in intake-3472 / intake-3493 / intake-3505):

  (a) user-typed `<think>` / `<|im_start|>` / `<tool_call>` must encode as plain text
      (zero IDs in the Qwen4 control range 248044..248319);
  (b) `</parameter>` / `</function>` inside tool-call argument values round-trip escaped;
  (c) schema-typed argument parsing keeps a `"string"`-typed `"75001"` as `str`
      (no schema-less `json.loads` coercion to `int`);
  (d) free text between tool calls is retained, never silently dropped;
  (e) `encode()` defaults to `allow_special=False`;
  (f) the SEC-ART-4 `served_template_sha256` pin refuses any byte-modified template.

The reference tokenizer is a byte-level fixture model (bytes -> IDs 0..255, specials -> fixed IDs
inside 248044..248319); the `check_*` helpers accept any `encode` callable so the same fixtures can
be pointed at a real tokenizer binding.
"""
from __future__ import annotations

import hashlib
import hmac
import inspect
import json
import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Any

QWEN4_CONTROL_TOKEN_ID_MIN = 248044
QWEN4_CONTROL_TOKEN_ID_MAX = 248319
INJECTABLE_CONTROL_STRINGS = ("<think>", "<|im_start|>", "<tool_call>")

# Fixture special-token table (IDs chosen inside the Qwen4 control range; byte-level fixture only).
QWEN4_SPECIAL_TOKENS: dict[str, int] = {
    "<|endoftext|>": 248044,
    "<|im_start|>": 248045,
    "<|im_end|>": 248046,
    "<tool_call>": 248058,
    "</tool_call>": 248059,
    "<think>": 248068,
    "</think>": 248069,
}
_SPECIAL_RE = re.compile("|".join(re.escape(t) for t in sorted(QWEN4_SPECIAL_TOKENS, key=len, reverse=True)))


def is_control_id(token_id: int) -> bool:
    return QWEN4_CONTROL_TOKEN_ID_MIN <= token_id <= QWEN4_CONTROL_TOKEN_ID_MAX


def encode(text: str, allow_special: bool = False) -> list[int]:
    """Byte-level fixture encoder. Specials are only recognised when `allow_special=True`."""
    if not allow_special:
        return list(text.encode("utf-8"))
    ids: list[int] = []
    pos = 0
    for m in _SPECIAL_RE.finditer(text):
        ids.extend(text[pos:m.start()].encode("utf-8"))
        ids.append(QWEN4_SPECIAL_TOKENS[m.group(0)])
        pos = m.end()
    ids.extend(text[pos:].encode("utf-8"))
    return ids


# ---------------------------------------------------------------------------
# (a) + (e): encoder conformance checks against any `encode` callable
# ---------------------------------------------------------------------------


def control_ids_in_user_text(encode_fn: Callable[..., list[int]], text: str) -> list[int]:
    """(a) IDs in 248044..248319 produced when encoding `text` with the encoder's DEFAULT arguments."""
    return [i for i in encode_fn(text) if is_control_id(i)]


def check_user_text_is_plain(encode_fn: Callable[..., list[int]]) -> list[str]:
    """(a) Returns failures: each injectable control string typed by a user must yield zero control IDs."""
    failures = []
    for tok in INJECTABLE_CONTROL_STRINGS:
        bad = control_ids_in_user_text(encode_fn, f"user says {tok} hello")
        if bad:
            failures.append(f"{tok!r} encoded to control id(s) {bad}")
    return failures


def check_encode_default_disallows_special(encode_fn: Callable[..., Any]) -> list[str]:
    """(e) `encode()` must expose `allow_special` with a default of exactly `False`."""
    try:
        param = inspect.signature(encode_fn).parameters.get("allow_special")
    except (TypeError, ValueError):
        return ["encode signature not introspectable"]
    if param is None:
        return ["encode() has no allow_special parameter"]
    if param.default is inspect.Parameter.empty or param.default is not False:
        return [f"encode() allow_special default is {param.default!r}, expected False"]
    return []


# ---------------------------------------------------------------------------
# (b) + (c) + (d): tool-call render / parse
# ---------------------------------------------------------------------------

_ESCAPE_RE = re.compile(r"&(amp|lt|gt);")
_UNESCAPE = {"amp": "&", "lt": "<", "gt": ">"}


def escape_tool_value(value: str) -> str:
    return value.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def unescape_tool_value(value: str) -> str:
    return _ESCAPE_RE.sub(lambda m: _UNESCAPE[m.group(1)], value)


@dataclass
class ToolCall:
    name: str
    arguments: dict[str, Any] = field(default_factory=dict)


def _raw_arg(value: Any) -> str:
    return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)


def render_tool_call(call: ToolCall) -> str:
    """(b) Qwen XML tool-call body; every argument value and the name are escaped."""
    parts = ["<tool_call>\n", f"<function={escape_tool_value(call.name)}>\n"]
    for key, value in call.arguments.items():
        parts.append(f"<parameter={escape_tool_value(key)}>\n{escape_tool_value(_raw_arg(value))}\n</parameter>\n")
    parts.append("</function>\n</tool_call>")
    return "".join(parts)


def coerce_argument(raw: str, schema: Mapping[str, Any] | None) -> Any:
    """(c) Schema-typed coercion. `string` (or unknown/no schema) keeps text verbatim — never json.loads."""
    typ = (schema or {}).get("type")
    if isinstance(typ, list):
        typ = next((t for t in typ if t != "null"), None)
    if typ == "integer":
        return int(raw.strip())
    if typ == "number":
        return float(raw.strip())
    if typ == "boolean":
        lowered = raw.strip().lower()
        if lowered not in ("true", "false"):
            raise ValueError(f"not a boolean: {raw!r}")
        return lowered == "true"
    if typ in ("object", "array"):
        return json.loads(raw)
    return raw


_TOOL_CALL_RE = re.compile(r"<tool_call>(.*?)</tool_call>", re.S)
_FUNCTION_RE = re.compile(r"\s*<function=([^>\n]*)>(.*)</function>\s*\Z", re.S)
_PARAM_RE = re.compile(r"<parameter=([^>\n]*)>\n?(.*?)\n?</parameter>", re.S)


def parse_assistant_output(
    text: str,
    tool_schemas: Mapping[str, Mapping[str, Any]] | None = None,
) -> list[str | ToolCall]:
    """Parse assistant output into ordered segments; (d) inter-call text is kept as `str` segments.

    `tool_schemas` maps tool name -> JSON schema (`{"properties": {arg: {"type": ...}}}`).
    """
    segments: list[str | ToolCall] = []
    pos = 0
    for m in _TOOL_CALL_RE.finditer(text):
        if m.start() > pos:
            segments.append(text[pos:m.start()])
        fm = _FUNCTION_RE.match(m.group(1))
        if fm is None:
            raise ValueError(f"malformed tool call body: {m.group(1)[:80]!r}")
        name = unescape_tool_value(fm.group(1))
        props = ((tool_schemas or {}).get(name) or {}).get("properties") or {}
        args: dict[str, Any] = {}
        for pm in _PARAM_RE.finditer(fm.group(2)):
            key = unescape_tool_value(pm.group(1))
            args[key] = coerce_argument(unescape_tool_value(pm.group(2)), props.get(key))
        segments.append(ToolCall(name=name, arguments=args))
        pos = m.end()
    if pos < len(text):
        segments.append(text[pos:])
    return segments


# ---------------------------------------------------------------------------
# Templates + (f) SEC-ART-4 served_template_sha256 pin
# ---------------------------------------------------------------------------

_QWEN4_TEMPLATE_HEAD = "{#- Qwen4 compat chat template (control ids 248044..248319) -#}\n"

UNSANITIZED_QWEN4_COMPAT_TEMPLATE = (
    _QWEN4_TEMPLATE_HEAD
    + "{%- for message in messages -%}"
    "<|im_start|>{{ message.role }}\n"
    "{%- if message.role == 'assistant' and message.reasoning_content -%}"
    "<think>\n{{ message.reasoning_content }}\n</think>\n"
    "{%- endif -%}"
    "{{ message.content }}"
    "{%- if message.tool_calls -%}{%- for tc in message.tool_calls -%}"
    "<tool_call>\n<function={{ tc.function.name }}>\n"
    "{%- for k, v in tc.function.arguments|items -%}<parameter={{ k }}>\n{{ v }}\n</parameter>\n{%- endfor -%}"
    "</function>\n</tool_call>"
    "{%- endfor -%}{%- endif -%}"
    "<|im_end|>\n"
    "{%- endfor -%}"
    "{%- if add_generation_prompt -%}<|im_start|>assistant\n<think>\n{%- endif -%}"
)

SANITIZED_QWEN4_TEMPLATE = (
    _QWEN4_TEMPLATE_HEAD
    + "{%- macro qwen4_sanitize(text) -%}"
    "{{ text|string|replace('&', '&amp;')|replace('<', '&lt;')|replace('>', '&gt;') }}"
    "{%- endmacro -%}"
    "{%- for message in messages -%}"
    "<|im_start|>{{ message.role }}\n"
    "{%- if message.role == 'assistant' and message.reasoning_content -%}"
    "<think>\n{{ qwen4_sanitize(message.reasoning_content) }}\n</think>\n"
    "{%- endif -%}"
    "{{ qwen4_sanitize(message.content) }}"
    "{%- if message.tool_calls -%}{%- for tc in message.tool_calls -%}"
    "<tool_call>\n<function={{ qwen4_sanitize(tc.function.name) }}>\n"
    "{%- for k, v in tc.function.arguments|items -%}"
    "<parameter={{ qwen4_sanitize(k) }}>\n{{ qwen4_sanitize(v) }}\n</parameter>\n"
    "{%- endfor -%}"
    "</function>\n</tool_call>"
    "{%- endfor -%}{%- endif -%}"
    "<|im_end|>\n"
    "{%- endfor -%}"
    "{%- if add_generation_prompt -%}<|im_start|>assistant\n<think>\n{%- endif -%}"
)

# SEC-ART-4 pin: literal, reviewed constant — NOT recomputed from the template at import time.
SANITIZED_QWEN4_TEMPLATE_SHA256 = "1b41296dc7fc7dc38450cbc57af8cdc44198233884f61a6e96edeb8f6af982fb"


class TemplatePinError(ValueError):
    """Raised when a served template does not match its SEC-ART-4 served_template_sha256 pin."""


def served_template_sha256(template: str | bytes) -> str:
    data = template if isinstance(template, bytes) else template.encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def verify_served_template_pin(template: str | bytes, pinned_sha256: str = SANITIZED_QWEN4_TEMPLATE_SHA256) -> str:
    """(f) Refuse (raise) unless sha256(template bytes) equals the pin exactly. Returns the digest."""
    if not re.fullmatch(r"[0-9a-f]{64}", pinned_sha256 or ""):
        raise TemplatePinError(f"invalid served_template_sha256 pin: {pinned_sha256!r}")
    actual = served_template_sha256(template)
    if not hmac.compare_digest(actual, pinned_sha256):
        raise TemplatePinError(f"served_template_sha256 mismatch: got {actual}, pinned {pinned_sha256}")
    return actual
