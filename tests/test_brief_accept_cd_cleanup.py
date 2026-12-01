"""Tests for TF-ACCEPT-CD-CLEANUP: deterministic `cd X &&` acceptance cleanup in box briefs."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts" / "coordination"))
sys.path.insert(0, str(REPO_ROOT / "scripts" / "handoffs"))

import cleanup_brief_accept_cd as cleaner
from taskflow import brief as _brief

SAMPLE_BRIEF = """---
schema: epyc.brief.v1
id: SAMPLE-1
box_text_sha: t:0123456789abcdef
author: backfill
written: '2026-11-20'
accepted: pending
where:
- epyc-orchestrator:src/voice/contracts.py
approach: >-
  Keep the multiline folded block style intact when surgically rewriting acceptance.
acceptance: cd /workspace/repos/epyc-orchestrator && ! grep -rEn 'import pyaudio' src/voice && python3
  -m pytest -q tests/unit/test_voice_transport.py
non_goals:
- no inference
tier: luna
grounded:
  at: '2026-11-20'
  blobs:
    epyc-orchestrator:src/voice/contracts.py: deadbeef
---
"""


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        (
            "cd /workspace/repos/epyc-orchestrator && python3 -m pytest -q tests/unit/test_x.py",
            "python3 -m pytest -q tests/unit/test_x.py",
        ),
        (
            "cd /workspace/repos/epyc-inference-research && python3 -m pytest -q scripts/benchmark/test_y.py",
            "python3 -m pytest -q scripts/benchmark/test_y.py",
        ),
        (
            "cd /mnt/raid0/llm/llama.cpp-experimental && g++ -std=c++17 -Itools/perplexity tests/test-kld-mask.cpp -o /tmp/t && /tmp/t",
            "g++ -std=c++17 -Itools/perplexity tests/test-kld-mask.cpp -o /tmp/t && /tmp/t",
        ),
        (
            "cd /mnt/raid0/llm/harness/opencode && node --experimental-strip-types --test packages/core/test/session/role-label.test.ts",
            "node --experimental-strip-types --test /mnt/raid0/llm/harness/opencode/packages/core/test/session/role-label.test.ts",
        ),
        (
            "python3 -m pytest -q tests/unit/already_clean.py",
            "python3 -m pytest -q tests/unit/already_clean.py",
        ),
    ],
)
def test_rewrite_acceptance_cases(raw: str, expected: str):
    out = cleaner.rewrite_acceptance(raw)
    assert out == expected
    assert _brief._CWD_CHANGE.search(out) is None
    # Idempotency
    assert cleaner.rewrite_acceptance(out) == expected


def test_surgical_rewrite_preserves_yaml_style_and_quotes_bang(tmp_path: Path):
    brief_file = tmp_path / "SAMPLE-1.md"
    brief_file.write_text(SAMPLE_BRIEF, encoding="utf-8")

    dry = cleaner.process_brief_dir(tmp_path, apply=False)
    assert dry["rewritten_count"] == 1
    assert dry["remaining_rule_f"] == 1
    assert brief_file.read_text(encoding="utf-8") == SAMPLE_BRIEF

    applied = cleaner.process_brief_dir(tmp_path, apply=True)
    assert applied["rewritten_count"] == 1
    assert applied["remaining_rule_f"] == 0

    updated_raw = brief_file.read_text(encoding="utf-8")
    assert "approach: >-\n" in updated_raw
    doc = _brief.parse_text(updated_raw)
    assert _brief.schema_errors(doc) == []
    assert doc["acceptance"] == "! grep -rEn 'import pyaudio' src/voice && python3 -m pytest -q tests/unit/test_voice_transport.py"
    assert _brief._CWD_CHANGE.search(doc["acceptance"]) is None

    # Second pass is a strict no-op.
    second = cleaner.process_brief_dir(tmp_path, apply=True)
    assert second["rewritten_count"] == 0
    assert second["remaining_rule_f"] == 0
    assert brief_file.read_text(encoding="utf-8") == updated_raw


def test_all_eligible_committed_briefs_pass_rule_f():
    brief_dir = REPO_ROOT / "handoffs" / "active" / "briefs"
    summary = cleaner.process_brief_dir(brief_dir, apply=False, skip_orphaned=True, repo_root=REPO_ROOT)
    assert summary["total_briefs"] >= 400
    assert summary["remaining_rule_f"] == 0, f"Eligible briefs still failing rule (f): {summary['items'][:5]}"
    assert summary["skipped_orphaned_count"] == 7
    # Every skipped brief must be a genuine pre-existing DIFF-GATE k-mismatch.
    for entry in summary["skipped_orphaned"]:
        assert cleaner._is_diff_gate_k_mismatch(REPO_ROOT, brief_dir / entry["file"])
