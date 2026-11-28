"""Test the explicit summary format independently of factual review."""
import re
from pathlib import Path

from prepare import ARCHIVE, digest, json_read, json_write


HEADINGS = (
    "## Objective", "## Requirements", "## Decisions", "## Work State",
    "### Completed", "### Active", "### Blocked", "## Next Move",
    "## Relevant Files", "## Important Context",
)
WRAPPER = re.compile(r"</?\s*template\b[^>]*>", flags=re.IGNORECASE)


def strict_format(content, *, tools=0):
    findings = []
    if tools:
        findings.append("generated tool action")
    if WRAPPER.search(content):
        findings.append("literal template wrapper")
    sections = {}
    current = None
    for line in content.strip().splitlines():
        if not line.strip():
            continue
        if line in HEADINGS:
            if line in sections:
                findings.append(f"duplicate heading {line}")
            sections[line] = []
            current = line
        elif line.startswith("#") or current is None:
            findings.append("unexpected heading or content outside summary")
        else:
            sections[current].append(line)
    headings = tuple(sections)
    if not headings or tuple(heading for heading in HEADINGS if heading in sections) != headings:
        findings.append("absent or out-of-order headings")
    if "## Work State" not in sections and any(heading.startswith("### ") for heading in headings):
        findings.append("Work State subsection has no parent heading")
    for heading, content_lines in sections.items():
        if heading == "## Work State":
            if content_lines:
                findings.append("prose under Work State")
        elif heading in ("## Next Move", "## Relevant Files") and content_lines == ["(none)"]:
            continue
        elif heading == "## Next Move":
            expected = [rf"{number}\. \S.*" for number in range(1, len(content_lines) + 1)]
            if not content_lines or any(not re.fullmatch(pattern, line)
                                        for pattern, line in zip(expected, content_lines, strict=True)):
                findings.append("Next Move requires consecutively numbered single lines")
        elif not content_lines or any(not re.fullmatch(r"- \S.*", line) for line in content_lines):
            findings.append(f"expected nonempty single-line bullets under {heading}")
    if len(sections.get("## Relevant Files", [])) > 15:
        findings.append("more than 15 relevant paths")
    return {"strict_format_pass": not findings, "format_errors": findings, "tools": tools,
            "omitted_sections": [heading for heading in HEADINGS if heading not in sections]}


def archived_controls(output):
    records = []
    custody = ARCHIVE / "quality/output-custody.json"
    for entry in json_read(custody):
        if entry["label"] != "OFF56":
            continue
        path = ARCHIVE / "r2/out/run/private" / f"{entry['name']}.message.json"
        sha = digest(path)
        assert sha == entry["parsed_message_sha256"]
        data = json_read(path)["message"]
        verdict = strict_format(data["content"], tools=len(data["tool_calls"]))
        assert not verdict["strict_format_pass"]
        assert "literal template wrapper" in verdict["format_errors"]
        records.append({"artifact": str(path), "sha256": sha, **verdict})
    assert len(records) == 6
    json_write(output, {"archive_custody_sha256": digest(custody), "records": records})
    return records


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    archived_controls(root / "wrapper-controls.json")
    artifact = root / "pfxc-summary-positive.md"
    text = artifact.read_text()
    good = strict_format(text)
    wrapped = strict_format(f"<template>\n{text}</template>")
    tool = strict_format(text, tools=1)
    assert good["strict_format_pass"]
    assert not wrapped["strict_format_pass"] and wrapped["format_errors"] == [
        "literal template wrapper", "unexpected heading or content outside summary",
        "expected nonempty single-line bullets under ## Important Context",
    ]
    assert not tool["strict_format_pass"] and tool["format_errors"] == ["generated tool action"]
    optional = strict_format("## Objective\n- Record what changed.\n\n## Next Move\n(none)\n\n"
                             "## Relevant Files\n(none)\n")
    reversed_headings = strict_format("## Relevant Files\n(none)\n\n## Objective\n- Record state.")
    assert optional["strict_format_pass"] and "### Active" in optional["omitted_sections"]
    assert reversed_headings["format_errors"] == ["absent or out-of-order headings"]
    json_write(root / "summary-format-controls.json", {
        "omitted_inapplicable_positive": optional, "reversed_order_negative": reversed_headings,
        "positive_sha256": digest(artifact), "positive": good, "wrapper_negative": wrapped,
        "tool_negative": tool, "historical_wrapper_negatives": 6,
    })
