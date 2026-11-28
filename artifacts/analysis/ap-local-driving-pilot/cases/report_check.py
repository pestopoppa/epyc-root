"""Check inference-batch Markdown cell boundaries through the normal report CLI."""

from __future__ import annotations

import html
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

REPORT = "scripts/coordination/batch_status_report.py"
ESCAPED = re.compile(r"\\([\\|])")


def cells(row):
    assert row.startswith("|") and row.endswith("|"), f"truncated Markdown row: {row!r}"
    parts = []
    separators = []
    slashes = 0
    for index, char in enumerate(row):
        if char == "|" and slashes % 2 == 0:
            separators.append(index)
        slashes = slashes + 1 if char == "\\" else 0
    for start, end in zip(separators, separators[1:]):
        parts.append(html.unescape(ESCAPED.sub(r"\1", row[start + 1 : end].strip())))
    return parts


def entry(task_id, driver, *, execution_mode="serial_noninference", gates=(), priority="P1"):
    return {
        "task_id": task_id, "phase": 0, "priority": priority,
        "execution": {"driver": driver, "concurrency_mode": execution_mode},
        "preconditions": {"operator_gates": list(gates)},
    }


def find_row(markdown, first, expected):
    rows = [line for line in markdown.splitlines() if line.startswith(first)]
    assert len(rows) == 1, f"expected one complete table line with prefix {first!r}, found {rows!r}"
    assert cells(rows[0]) == expected, f"bad table cells for {first!r}: {rows[0]!r}"


def run_fixture(path, *, full):
    manifest = path / "manifest.json"
    ledger = path / "ledger.jsonl"
    load = path / "load.json"
    entries = [
        entry("plain", "shell"),
        entry("waiting", "plain", execution_mode="serial_inference"),
        entry("gated", "plain", gates=("OP|REVIEW",) if full else ("OP-REVIEW",)),
    ]
    reason = "node A | waiting for slot\ntry again"
    if full:
        entries.extend([
            entry("tagged", "run\\tool|inspect\r\nthen review", priority="P1|P2"),
            entry("odd|id", "shell"),
        ])
        reason = "node A \\| waiting\r\ntry again\rdiagnose\nfinish"
    manifest.write_text(json.dumps({"entries": entries}), encoding="utf-8")
    ledger.write_text("", encoding="utf-8")
    load.write_text(json.dumps({"state": "busy", "quiet": False, "quiet_blockers": [reason]}))
    args = [sys.executable, REPORT, "--manifest", str(manifest), "--ledger", str(ledger)]
    markdown = subprocess.check_output(args + ["--load-report", str(load)], text=True)
    find_row(markdown, "| plain ", ["plain", "0", "P1", "shell", "UNSTARTED"])
    find_row(markdown, "| waiting ", ["waiting", "0", "P1", " ".join(reason.splitlines())])
    report = json.loads(subprocess.check_output(args + ["--load-report", str(load), "--json"], text=True))
    assert report["load_blocked"][0]["load_blockers"] == [reason], "JSON diagnostic text changed"
    assert report["summary"]["runnable_now"] == (3 if full else 1), "runnable eligibility changed"
    if full:
        find_row(markdown, "| tagged ", ["tagged", "0", "P1|P2", "run\\tool|inspect then review", "UNSTARTED"])
        gate = report["operator_gate_blocked"][0]["operator_gate_blockers"][0]
        assert gate["gate"] == "OP|REVIEW"
        find_row(markdown, "| gated ", ["gated", "0", "P1", f"OP|REVIEW ({gate['reason']})"])
        unloaded = subprocess.check_output(args, text=True)
        find_row(unloaded, "| tagged ", ["tagged", "0", "P1|P2", "run\\tool|inspect then review", "UNSTARTED"])
        assert any(cells(line)[0] == "odd|id" for line in unloaded.splitlines() if line.startswith("| odd"))


def main():
    with tempfile.TemporaryDirectory() as directory:
        run_fixture(Path(directory), full=False)
        if "--full" in sys.argv:
            run_fixture(Path(directory), full=True)
    print("batch status Markdown table contract passed")


if __name__ == "__main__":
    main()
