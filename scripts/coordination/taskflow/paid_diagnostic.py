"""Owner-approved export of a categorical local check result and its paid usage."""

from __future__ import annotations

import json
import tempfile
import time
import uuid
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from . import schema


RECEIPT_NAME = "paid-diagnostic.json"
SCOPE = "check-failure-category-v1"
USAGE_KEYS = ("input_tokens", "cached_input_tokens", "uncached_input_tokens", "output_tokens")


@dataclass(frozen=True)
class ApprovedCheck:
    task_key: str
    repo: str
    text_sha: str
    base: str
    command: str
    # A trusted owner supplies the exact text cleared for this check.
    public_invariant: str = ""

    def __post_init__(self):
        if len(self.public_invariant.encode("utf-8")) > 256 or any(
                not character.isprintable() for character in self.public_invariant):
            raise ValueError("approved invariant must be one printable line of at most 256 UTF-8 bytes")


@dataclass(frozen=True)
class PaidDiagnostics:
    approved_checks: tuple[ApprovedCheck, ...]
    # A trusted controller transport takes the outbound JSON bytes and its remaining timeout.
    request: Callable[[bytes, float], dict]


def no_request() -> dict:
    return {"state": "not-requested", "attempts": 0, "packet_bytes": 0, "exported_fields": [],
            "usage": dict.fromkeys(USAGE_KEYS, 0)}


def _usage(response: dict) -> dict:
    usage = response.get("usage")
    if not isinstance(usage, dict):
        return dict.fromkeys(USAGE_KEYS)
    tokens = {key: usage.get(key) for key in USAGE_KEYS}
    for key, value in tokens.items():
        if type(value) is not int or value < 0:
            tokens[key] = None
    total, cached, uncached, _ = tokens.values()
    if cached is not None and uncached is not None:
        if total is None:
            tokens["input_tokens"] = cached + uncached
        elif total != cached + uncached:
            tokens.update(input_tokens=None, cached_input_tokens=None, uncached_input_tokens=None)
    elif total is not None:
        if cached is not None and cached <= total:
            tokens["uncached_input_tokens"] = total - cached
        elif uncached is not None and uncached <= total:
            tokens["cached_input_tokens"] = total - uncached
        elif cached is not None or uncached is not None:
            tokens.update(input_tokens=None, cached_input_tokens=None, uncached_input_tokens=None)
    return tokens


def _save(path: Path, data: dict) -> None:
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as stream:
        pending = Path(stream.name)
        try:
            stream.write(json.dumps(data) + "\n")
            stream.close()
            pending.replace(path)
        finally:
            pending.unlink(missing_ok=True)


def diagnose(config: PaidDiagnostics, task: dict, base: str, verdict: dict, run_dir: Path,
             deadline: float) -> dict | None:
    """Try one approved check-category request, using only trusted verifier results."""
    first_line = task["goal"].partition("\n")[0]
    if verdict["reason"] != "tests-fail" or schema.text_sha(first_line) != task.get("text_sha"):
        return None
    failed = [r for r in verdict.get("evidence", {}).get("commands", []) if r["rc"] != 0]
    if not failed or any(r["rc"] != 1 for r in failed):
        return None
    failed_commands = {row["cmd"] for row in failed}
    approval = next((check for check in config.approved_checks if
                     (check.task_key, check.repo, check.text_sha, check.base) ==
                     (task["key"], task["repo"], task["text_sha"], base)
                     and check.command in failed_commands), None)
    if approval is None or deadline <= time.monotonic():
        return None

    packet = {"schema": "epyc.taskflow.paid-diagnostic.v1", "packet_id": uuid.uuid4().hex,
              "outcome": "local-check-failed-after-correction"}
    if approval.public_invariant:
        packet["expected_invariant"] = approval.public_invariant
    wire = json.dumps(packet, separators=(",", ":")).encode()
    path = run_dir / RECEIPT_NAME
    accounting = {"state": "request-started", "attempts": 1, "packet_bytes": len(wire),
                  "exported_fields": list(packet), "usage": dict.fromkeys(USAGE_KEYS), "receipt": str(path)}
    binding = {"task_key": approval.task_key, "repo": approval.repo, "text_sha": approval.text_sha,
               "base": approval.base, "command": approval.command, "scope": SCOPE}
    receipt = {"schema": "epyc.taskflow.paid-diagnostic-receipt.v1", "binding": binding, "packet": packet}
    try:
        _save(path, dict(receipt, accounting=accounting))
    except OSError:
        return dict(no_request(), state="receipt-error")
    timeout = deadline - time.monotonic()
    if timeout <= 0:
        accounting = no_request()
        try:
            path.unlink()
        except OSError:
            accounting["receipt_update"] = "failed"
        return accounting
    try:
        response = config.request(wire, timeout)
    except TimeoutError:
        accounting["state"] = "timeout"
    except Exception:  # A provider exception can carry private transport data.
        accounting["state"] = "request-error"
    else:
        if isinstance(response, dict):
            accounting.update(state="completed", usage=_usage(response))
            if isinstance(response.get("guidance"), str):
                receipt["guidance"] = response["guidance"][:2400]
        else:
            accounting["state"] = "invalid-response"
    try:
        _save(path, dict(receipt, accounting=accounting))
    except OSError:
        accounting["receipt_update"] = "failed"
    return accounting
