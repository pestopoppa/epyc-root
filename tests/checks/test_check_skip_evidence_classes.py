"""Positive, negative, meta-exclusion, receipt, and CLI tests for UFH-TE-3 skip evidence linter."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
CHECKS_DIR = REPO_ROOT / "scripts" / "checks"
if str(CHECKS_DIR) not in sys.path:
    sys.path.insert(0, str(CHECKS_DIR))

import check_skip_evidence_classes as linter

# ---------------------------------------------------------------------------
# Positive controls — compliant markdown prose
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "prose",
    [
        "Prefill call was safely skipped via exact prompt and build digest [skip-class: identity-receipt].",
        "The worker call was reused from bound execution output (identity-receipt).",
        "Cache-skipped 200 decode calls with 0 divergences [skip-class: rate-tau-audited (n=20/200)].",
        "Prefill calls were reused at 99.5% agreement under rate-tau-audited (20/200 recomputed).",
        "Skipped calls showed zero regressions under rate-tau-audited with audited_n=25, total_n=250.",
        "Reused calls matched baseline (rate-tau-audited, tau=0.10, denominator=500).",
        "Prefill step was skipped without recomputation [skip-class: none].",
        "The redundant evaluation call was reused without re-running (class: none).",
        "Normal prose without any skip or reuse claim passes cleanly.",
        "Regression suite completed: 909 passed, 0 failed, 8 skipped.",
        "Paired benchmark uses 30 pairs per arm reused from CODEMODE-AB-V2.",
    ],
)
def test_markdown_positive_controls(prose: str) -> None:
    findings = linter.lint_markdown_text(prose)
    assert findings == []


def test_contract_document_has_zero_findings() -> None:
    contract_path = REPO_ROOT / "docs" / "design" / "skipped-call-evidence-contract.md"
    assert contract_path.is_file()
    findings = linter.lint_files([contract_path])
    assert findings == []


# ---------------------------------------------------------------------------
# Negative controls — missing class, conflicting classes, missing denominator, none abuse
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "prose",
    [
        "The prefill step was safely skipped after the first turn.",
        "All duplicate turns were skipped safely across the batch.",
        "The model call was a reused call from yesterday's cache.",
        "We observed a call reused across two prompts.",
        "Every skipped call saved 40 ms of latency.",
        "Responses were reused without recomputing logits.",
        "Prompts were cache-skipped during the overnight sweep.",
        "The evaluation was reused across both arms.",
        "Prefill was skipped to speed up the benchmark.",
        "Prefill calls were safely skipped; none of the outputs differed.",
    ],
)
def test_missing_evidence_class_flagged(prose: str) -> None:
    findings = linter.lint_markdown_text(prose)
    codes = [f.code for f in findings]
    assert linter.CODE_MISSING_CLASS in codes


@pytest.mark.parametrize(
    "prose",
    [
        "Calls were reused [skip-class: identity-receipt, rate-tau-audited (n=10/100)].",
        "Prefill was skipped using identity-receipt and rate-tau-audited (n=20/200).",
        "Calls were cache-skipped under rate-tau-audited (n=10/100) [skip-class: none].",
        "Call reused with identity-receipt and class: none.",
    ],
)
def test_multiple_evidence_classes_flagged(prose: str) -> None:
    findings = linter.lint_markdown_text(prose)
    assert len(findings) == 1
    assert findings[0].code == linter.CODE_MULTIPLE_CLASSES


@pytest.mark.parametrize(
    "prose",
    [
        "Calls were cache-skipped [skip-class: rate-tau-audited].",
        "Calls were reused with tau=0.10 under rate-tau-audited.",
        "Calls were safely skipped with 99.5% agreement [skip-class: rate-tau-audited].",
        "Skipped calls achieved p < 0.01 equivalence [skip-class: rate-tau-audited].",
        "Calls were reused on 2026/11/07 under rate-tau-audited without a count.",
        "Calls were reused in scripts/checks under rate-tau-audited.",
        "Prefill calls were reused with 99% parity [skip-class: identity-receipt].",
        "Skipped calls showed CI [0.98, 1.00] under identity-receipt.",
    ],
)
def test_statistical_without_denominator_flagged(prose: str) -> None:
    findings = linter.lint_markdown_text(prose)
    codes = [f.code for f in findings]
    assert linter.CODE_STAT_NO_DENOM in codes


def test_unclassified_with_statistical_claim_flags_both() -> None:
    prose = "99% of prefill calls were safely skipped with zero regressions."
    findings = linter.lint_markdown_text(prose)
    codes = {f.code for f in findings}
    assert codes == {linter.CODE_MISSING_CLASS, linter.CODE_STAT_NO_DENOM}


@pytest.mark.parametrize(
    "prose",
    [
        "Prefill calls were safely skipped [skip-class: none].",
        "Duplicate calls were reused and are safe to skip [skip-class: none].",
        "Skipped calls achieved 99.9% equivalence (class: none).",
        "Reused calls showed zero regressions and p < 0.05 [skip-class: none].",
        "Prefill was cache-skipped with 100% parity under `none` class.",
    ],
)
def test_statistical_or_safety_under_none_flagged(prose: str) -> None:
    findings = linter.lint_markdown_text(prose)
    assert len(findings) == 1
    assert findings[0].code == linter.CODE_STAT_UNDER_NONE


# ---------------------------------------------------------------------------
# Exclusion controls — code blocks, table headers, frontmatter, UFH-TE-3 meta prose
# ---------------------------------------------------------------------------


def test_ignores_fenced_code_blocks_and_table_headers_and_frontmatter() -> None:
    doc = """---
title: skipped call demo
summary: safely skipped without class
---

| skipped call | safely skipped | reused call |
| --- | --- | --- |
| clean row | normal value | ok |

```markdown
Prefill call was safely skipped without any class.
```

~~~text
Calls were reused without recomputing (99% equivalent).
~~~
"""
    assert linter.lint_markdown_text(doc) == []


def test_ignores_ufh_te_3_meta_policy_sentences() -> None:
    meta_block = (
        "- [ ] **UFH-TE-3 — Declare admissible evidence classes for any skipped or reused call.** "
        "Write the rule that a 'safely skipped' or 'reused' claim names one of: identity receipt "
        "(the call was executed with a bound receipt), rate-tau audited population (a fraction of skips "
        "are recomputed and scored), or none. Forbid statistical language without an audited denominator. "
        "Rule written 2026-11-07: a skipped/reused claim names exactly one class, `identity-receipt`, "
        "`rate-tau-audited` (with audited denominator) or `none`; statistical language without an "
        "audited denominator is forbidden."
    )
    assert linter.lint_markdown_text(meta_block) == []


def test_strict_mode_flags_standalone_was_skipped() -> None:
    prose = "The A/A pair was skipped; dispersion is not established."
    assert linter.lint_markdown_text(prose, strict=False) == []
    strict_findings = linter.lint_markdown_text(prose, strict=True)
    assert len(strict_findings) == 1
    assert strict_findings[0].code == linter.CODE_MISSING_CLASS


# ---------------------------------------------------------------------------
# JSON receipt validation (`epyc.skipped_call_evidence.v1`)
# ---------------------------------------------------------------------------


def test_validate_receipt_record_valid_cases() -> None:
    rec_id = {
        "schema": linter.SCHEMA_VERSION,
        "evidence_class": "identity-receipt",
        "claim_summary": "Exact prompt/build digest hit for prefill",
        "receipt_sha256": "a" * 64,
        "input_digest": "sha256:" + ("b" * 64),
        "artifact_path": "artifacts/receipts/prefill_01.json",
    }
    rec_tau = {
        "schema": linter.SCHEMA_VERSION,
        "evidence_class": "rate-tau-audited",
        "claim_summary": "Audited 10% sample of skipped decode calls",
        "audited_n": 50,
        "total_skips": 500,
        "tau": 0.1,
        "divergence_count": 0,
    }
    rec_none = {
        "schema": linter.SCHEMA_VERSION,
        "evidence_class": "none",
        "claim_summary": "Unverified heuristic skip noted for exploratory trace",
        "authoritative_claim": False,
    }
    assert linter.validate_receipt_record(rec_id) == []
    assert linter.validate_receipt_record(rec_tau) == []
    assert linter.validate_receipt_record(rec_none) == []


@pytest.mark.parametrize(
    "bad_record",
    [
        "not-a-dict",
        {},
        {"schema": "wrong.v1", "evidence_class": "none", "claim_summary": "x"},
        {"schema": linter.SCHEMA_VERSION, "evidence_class": "unknown", "claim_summary": "x"},
        {"schema": linter.SCHEMA_VERSION, "evidence_class": "none", "claim_summary": "   "},
        {
            "schema": linter.SCHEMA_VERSION,
            "evidence_class": "identity-receipt",
            "claim_summary": "bad sha",
            "receipt_sha256": "not-hex",
            "input_digest": "sha256:" + ("b" * 64),
            "artifact_path": "a.json",
        },
        {
            "schema": linter.SCHEMA_VERSION,
            "evidence_class": "identity-receipt",
            "claim_summary": "cross class field",
            "receipt_sha256": "a" * 64,
            "input_digest": "sha256:" + ("b" * 64),
            "artifact_path": "a.json",
            "tau": 0.1,
        },
        {
            "schema": linter.SCHEMA_VERSION,
            "evidence_class": "rate-tau-audited",
            "claim_summary": "bool audited_n rejected",
            "audited_n": True,
            "total_skips": 100,
            "tau": 0.01,
            "divergence_count": 0,
        },
        {
            "schema": linter.SCHEMA_VERSION,
            "evidence_class": "rate-tau-audited",
            "claim_summary": "tau mismatch",
            "audited_n": 10,
            "total_skips": 100,
            "tau": 0.5,
            "divergence_count": 0,
        },
        {
            "schema": linter.SCHEMA_VERSION,
            "evidence_class": "rate-tau-audited",
            "claim_summary": "audited exceeds total",
            "audited_n": 120,
            "total_skips": 100,
            "tau": 1.0,
            "divergence_count": 0,
        },
        {
            "schema": linter.SCHEMA_VERSION,
            "evidence_class": "rate-tau-audited",
            "claim_summary": "NaN tau",
            "audited_n": 10,
            "total_skips": 100,
            "tau": float("nan"),
            "divergence_count": 0,
        },
        {
            "schema": linter.SCHEMA_VERSION,
            "evidence_class": "none",
            "claim_summary": "Safely skipped 99% of calls",
            "authoritative_claim": False,
        },
        {
            "schema": linter.SCHEMA_VERSION,
            "evidence_class": "none",
            "claim_summary": "Unverified skip",
            "authoritative_claim": True,
        },
        {
            "schema": linter.SCHEMA_VERSION,
            "evidence_class": "none",
            "claim_summary": "Unverified skip",
            "verdict": "PASS",
        },
    ],
)
def test_validate_receipt_record_rejects_malformed(bad_record: object) -> None:
    errors = linter.validate_receipt_record(bad_record)
    assert errors, f"Expected validation failure for {bad_record!r}"


# ---------------------------------------------------------------------------
# CLI & file scanning integration tests
# ---------------------------------------------------------------------------


def test_cli_json_and_exit_codes(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    clean_md = tmp_path / "clean.md"
    clean_md.write_text("Prefill call reused [skip-class: identity-receipt].\n", encoding="utf-8")

    rc_clean = linter.main(["--paths", str(clean_md), "--json"])
    assert rc_clean == 0
    payload_clean = json.loads(capsys.readouterr().out)
    assert payload_clean["clean"] is True
    assert payload_clean["findings_count"] == 0
    assert payload_clean["files_scanned"] == 1

    bad_md = tmp_path / "bad.md"
    bad_md.write_text("Prefill call was safely skipped without an audit.\n", encoding="utf-8")

    rc_bad = linter.main(["--paths", str(tmp_path), "--json"])
    assert rc_bad == 1
    payload_bad = json.loads(capsys.readouterr().out)
    assert payload_bad["clean"] is False
    assert payload_bad["files_scanned"] == 2
    assert payload_bad["findings_count"] == 1
    assert payload_bad["findings"][0]["code"] == linter.CODE_MISSING_CLASS

    rc_missing = linter.main(["--paths", str(tmp_path / "does_not_exist.md")])
    assert rc_missing == 2
