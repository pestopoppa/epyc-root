"""Check the counts table and ordinary rendering for the exact report candidate."""

import sys
from pathlib import Path

from report_check import find_row

sys.path.insert(0, str(Path("scripts/coordination").resolve()))
from batch_status_report import build_report, render_markdown


def main():
    manifest = {"entries": [{"task_id": "ordinary"}, {"task_id": "custom"}]}
    raw_status = "legacy\\|status\r\nimported"
    ledger = [
        {"task_id": "ordinary", "status": "READY"},
        {"task_id": "custom", "status": raw_status},
    ]
    report = build_report(manifest, ledger, generated_at="2026-11-28T00:00:00+00:00")
    markdown = render_markdown(report)
    assert report["summary"]["by_status"] == {"READY": 1, raw_status: 1}
    assert "| READY | 1 |" in markdown.splitlines()
    find_row(markdown, "| legacy", ["legacy\\|status imported", "1"])
    print("batch status count table contract passed")


if __name__ == "__main__":
    main()
