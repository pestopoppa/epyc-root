#!/usr/bin/env python3
"""Enforce UFH-TE-3 admissible evidence classes on skipped/reused call claims.

Validates:
1. Markdown handoff/report prose sentences claiming a call, prefill, step, or
   evaluation was skipped or reused must name exactly one admissible evidence
   class (`identity-receipt`, `rate-tau-audited`, or `none`) and must not use
   statistical or safety claims without an explicit audited denominator (nor at
   all under `none`).
2. Structured JSON receipts against schema `epyc.skipped_call_evidence.v1`.

Stdlib only.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "epyc.skipped_call_evidence.v1"
LINT_REPORT_SCHEMA = "epyc.skip_evidence_lint.v1"
ADMISSIBLE_CLASSES = ("identity-receipt", "rate-tau-audited", "none")

CODE_MISSING_CLASS = "MISSING_EVIDENCE_CLASS"
CODE_MULTIPLE_CLASSES = "MULTIPLE_EVIDENCE_CLASSES"
CODE_STAT_NO_DENOM = "STATISTICAL_WITHOUT_DENOMINATOR"
CODE_STAT_UNDER_NONE = "STATISTICAL_UNDER_NONE"

_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
_DIGEST_RE = re.compile(r"^(?:sha256:)?[0-9a-fA-F]{16,128}$|^[A-Za-z0-9_.:-]{8,128}$")

# Skip/reuse claim triggers in prose sentences.
_SKIP_CLAIM_RE = re.compile(
    r"(?:"
    r"\bsafely\s+skip(?:ped|ping)?\b"
    r"|\bskip(?:ped|ping)?\s+safely\b"
    r"|\bsafe\s+to\s+skip\b"
    r"|\bsafely\s+reus(?:e|ed|ing)\b"
    r"|\breus(?:e|ed|ing)\s+safely\b"
    r"|\bsafe\s+to\s+reuse\b"
    r"|\bcache[- ]skip(?:ped|ping)?\b"
    r"|\bskip[- ]cached\b"
    r"|\breused\s+calls?\b"
    r"|\bcalls?\s+reused\b"
    r"|\bskipped\s+calls?\b"
    r"|\bcalls?\s+skipped\b"
    r"|\b(?:reused|skipped)\s+without\s+recomput(?:ing|ation)\b"
    r"|\b(?:reused|skipped)\s+without\s+re-?(?:eval(?:uating)?|running|executing)\b"
    r"|\bserved\s+from\s+cache\s+without\s+recomput(?:ing|ation)\b"
    r"|\b(?:skipped|reused)\s+(?:the\s+)?(?:prefill|eval(?:uation)?|step|call|inference|turn|prompt|computation)s?\b"
    r"|\b(?:prefill|eval(?:uation)?|step|call|inference|turn|prompt|computation)s?\s+"
    r"(?:was|were|is|are|got|been)\s+(?:skipped|reused)\b"
    r"|\breused\s+(?:cached\s+)?(?:output|result|response|kv|prefix)s?\s+(?:instead\s+of|without)\b"
    r")",
    re.IGNORECASE,
)

_STRICT_SKIP_CLAIM_RE = re.compile(
    r"\b(?:was|were)\s+(?:skipped|reused)\b",
    re.IGNORECASE,
)

_PYTEST_SUMMARY_RE = re.compile(
    r"\b\d+\s+passed\b.*\b\d+\s+skipped\b|\b\d+\s+skipped\b.*\b\d+\s+passed\b",
    re.IGNORECASE,
)

# Class citation detection.
_TAG_RE = re.compile(r"\[\s*skip-class\s*:\s*([^\]]+)\]", re.IGNORECASE)
_INLINE_IDENTITY_RE = re.compile(r"(?<![A-Za-z0-9_-])identity-receipt(?![A-Za-z0-9_-])", re.IGNORECASE)
_INLINE_RATE_TAU_RE = re.compile(r"(?<![A-Za-z0-9_-])rate-tau-audited(?![A-Za-z0-9_-])", re.IGNORECASE)
_INLINE_NONE_RE = re.compile(
    r"(?:"
    r"(?:evidence[- ]?class|skip[- ]?class|class)\s*[:=]\s*`?none`?"
    r"|`none`\s*(?:evidence\s+)?class"
    r"|\bclass\s+`?none`?\b"
    r")",
    re.IGNORECASE,
)

# Explicit audited denominator patterns (e.g. n=20/200, 20/200, audited_n=20, total_n=200, denominator=200).
_RATIO_DENOM_RE = re.compile(
    r"(?<![A-Za-z0-9_./-])(?:n\s*=\s*)?([1-9]\d*)\s*/\s*([1-9]\d*)(?![A-Za-z0-9_./-])"
)
_AUDITED_N_RE = re.compile(r"\baudited_n\s*[:=]\s*([1-9]\d*)\b", re.IGNORECASE)
_TOTAL_N_RE = re.compile(r"\b(?:total_n|total_skips|total|N)\s*[:=]\s*([1-9]\d*)\b")
_DENOM_KV_RE = re.compile(r"\bdenominator\s*[:=]\s*([1-9]\d*)\b", re.IGNORECASE)
_N_KV_RE = re.compile(r"\bn\s*[:=]\s*([1-9]\d*)\b")

# Statistical & equivalence / safety language.
_STAT_POPULATION_RE = re.compile(
    r"(?:"
    r"\b\d+(?:\.\d+)?\s*%"
    r"|\bpercent(?:age)?\b"
    r"|\bCI\b"
    r"|\bconfidence\s+interval\b"
    r"|\bp-?value\b"
    r"|\bp\s*[<≤=]\s*0?\.\d+"
    r"|\b(?:median|mean|stddev|std\s*dev|variance|iqr)\b"
    r"|\b(?:pass|error|failure|divergence|match|agreement|regression|skip)\s+rate\b"
    r"|\brate\s+of\b"
    r"|\b(?:statistically\s+)?equivalent\b"
    r"|\bequivalence\b"
    r"|\bzero\s+(?:regressions?|errors?|failures?|divergences?|mismatches?)\b"
    r"|\bno\s+(?:regressions?|errors?|divergences?)\b"
    r")",
    re.IGNORECASE,
)

_SAFETY_CLAIM_RE = re.compile(
    r"(?:"
    r"\bsafely\b"
    r"|\bsafe\s+to\s+(?:skip|reuse)\b"
    r"|\bsafe\s+(?:skip|reuse)\b"
    r"|\b(?:is|are|was|were|guaranteed|proven|verified)\s+safe\b"
    r"|\bparity\b"
    r")",
    re.IGNORECASE,
)

# Meta-policy / contract definition exclusion patterns (UFH-TE-3 itself).
_META_ANCHOR_RE = re.compile(
    r"(?:"
    r"\bUFH-TE-3\b"
    r"|skipped-call-evidence-contract"
    r"|check_skip_evidence_classes"
    r"|epyc\.skipped_call_evidence\.v1"
    r"|epyc\.skip_evidence_lint\.v1"
    r"|\b(?:MISSING_EVIDENCE_CLASS|MULTIPLE_EVIDENCE_CLASSES|STATISTICAL_WITHOUT_DENOMINATOR|STATISTICAL_UNDER_NONE)\b"
    r")",
)

_META_SUBJECT_RE = re.compile(
    r"(?:"
    r"\breceipt\s+contract\b"
    r"|\badmissible\s+(?:evidence\s+)?class(?:es)?\b"
    r"|\bevidence[- ]?class(?:es)?\b"
    r"|\bevidence_class\b"
    r"|\blint\s+check\b"
    r"|\blinter\b"
    r"|\bfinding\s+codes?\b"
    r"|\bthis\s+contract\b"
    r"|\bcitation\s+grammar\b"
    r"|\brule\s+written\b"
    r"|\bacceptance\s*:"
    r"|\bhandoff\s+sentences?\b"
    r"|\bclaims?\s+(?:using|tagged|claiming)\b"
    r"|\bclaim_summary\b"
    r"|\baudited\s+denominator\b"
    r"|\bskipped\s+or\s+reused\s+calls?\b"
    r"|\bpopulation-level\s+rate\b"
    r")",
    re.IGNORECASE,
)

_META_NORM_RE = re.compile(
    r"(?:"
    r"\bmust(?:\s+not)?\b"
    r"|\bforbid(?:s|den)?\b"
    r"|\bprohibit(?:s|ed|ion)?\b"
    r"|\brequire(?:s|d)?\b"
    r"|\bflag(?:s|ged)?\b"
    r"|\bnames?\s+(?:exactly\s+)?one\b"
    r"|\bdeclares?\s+(?:exactly\s+)?one\b"
    r"|\bone\s+of\b"
    r"|\bgoverns?\b"
    r"|\benforces?\b"
    r"|\bmutually\s+exclusive\b"
    r"|\btrigger\b"
    r"|\b(?:is|are)\s+code\b"
    r"|\bbox\s+left\s+unticked\b"
    r"|\bindependently\s+recomputed\s+and\s+scored\b"
    r"|\bproves\s+exact\s+per-call\b"
    r")",
    re.IGNORECASE,
)

_LABEL_ONLY_RE = re.compile(
    r"^\s*[-*+]\s+\*\*`?(?:identity-receipt|rate-tau-audited|none)`?\*\*\s*:\s*$",
    re.IGNORECASE,
)

_ABBREV_PATTERNS = (
    re.compile(r"\b(?:e\.g|i\.e|vs|etc|fig|no|approx)\.", re.IGNORECASE),
    re.compile(r"\bet\s+al\.", re.IGNORECASE),
)

_TABLE_SEP_RE = re.compile(r"^\s*\|?(?:\s*:?-{3,}:?\s*\|)+\s*(?:\s*:?-{3,}:?\s*)?\|?\s*$")
_FENCE_OPEN_RE = re.compile(r"^\s*(`{3,}|~{3,})")
_HEADING_RE = re.compile(r"^\s*#{1,6}\s+")
_LIST_START_RE = re.compile(r"^\s*(?:[-*+]|\d+\.)\s+")


@dataclass(frozen=True)
class SkipEvidenceFinding:
    """Single lint violation on a markdown prose sentence."""

    path: str
    line: int
    code: str
    sentence: str
    message: str

    def to_dict(self) -> dict[str, Any]:
        """Serialize finding to a JSON-compatible dict."""
        return asdict(self)


def _strip_ignored_blocks(lines: list[str]) -> list[tuple[int, str]]:
    """Return 1-based (line_no, text) pairs excluding frontmatter, fences, comments, and table headers."""
    n = len(lines)
    idx = 0

    # Strip leading YAML frontmatter if present on line 1.
    if n > 0 and lines[0].strip() == "---":
        end_fm = None
        for j in range(1, n):
            if lines[j].strip() in ("---", "..."):
                end_fm = j
                break
        if end_fm is not None:
            idx = end_fm + 1

    kept: list[tuple[int, str]] = []
    fence_char: str | None = None
    fence_len = 0
    in_html_comment = False

    while idx < n:
        raw = lines[idx]
        line_no = idx + 1

        if fence_char is not None:
            stripped = raw.lstrip()
            if stripped.startswith(fence_char * fence_len) and stripped.strip(fence_char).strip() == "":
                fence_char = None
                fence_len = 0
            idx += 1
            continue

        m_fence = _FENCE_OPEN_RE.match(raw)
        if m_fence:
            marker = m_fence.group(1)
            fence_char = marker[0]
            fence_len = len(marker)
            idx += 1
            continue

        if in_html_comment:
            if "-->" in raw:
                in_html_comment = False
            idx += 1
            continue

        if "<!--" in raw:
            if "-->" not in raw.split("<!--", 1)[1]:
                in_html_comment = True
            idx += 1
            continue

        # Ignore markdown table header + separator row pairs.
        if idx + 1 < n and "|" in raw and _TABLE_SEP_RE.match(lines[idx + 1]):
            idx += 2
            continue
        if _TABLE_SEP_RE.match(raw):
            idx += 1
            continue

        kept.append((line_no, raw))
        idx += 1

    return kept


def _extract_prose_blocks(kept_lines: list[tuple[int, str]]) -> list[tuple[int, str]]:
    """Group non-empty prose lines into logical blocks with starting line numbers."""
    blocks: list[tuple[int, str]] = []
    cur_lines: list[str] = []
    cur_start = 0

    def flush() -> None:
        nonlocal cur_lines, cur_start
        if cur_lines:
            blocks.append((cur_start, " ".join(cur_lines)))
            cur_lines = []
            cur_start = 0

    for line_no, raw in kept_lines:
        stripped = raw.strip()
        if not stripped:
            flush()
            continue
        if _HEADING_RE.match(stripped):
            flush()
            # Keep headings separate and skip short structural titles unless they assert a skip claim.
            if _SKIP_CLAIM_RE.search(stripped):
                blocks.append((line_no, stripped))
            continue
        if stripped.startswith("|") or _LIST_START_RE.match(raw):
            flush()
            cur_start = line_no
            cur_lines = [stripped]
            continue
        if not cur_lines:
            cur_start = line_no
        cur_lines.append(stripped)

    flush()
    return blocks


def _mask_non_splitting_dots(text: str) -> str:
    """Replace periods inside inline code, numbers, abbreviations, and dotted names with spaces."""
    chars = list(text)

    # Mask inline code spans (`...`).
    i = 0
    while i < len(chars):
        if chars[i] == "`":
            j = text.find("`", i + 1)
            if j != -1:
                for k in range(i + 1, j):
                    if chars[k] in ".!?":
                        chars[k] = "_"
                i = j + 1
                continue
        i += 1

    masked = "".join(chars)

    # Mask abbreviations.
    for abbr_re in _ABBREV_PATTERNS:
        for m in abbr_re.finditer(masked):
            chars[m.end() - 1] = "_"

    # Mask dots flanked by alphanumerics/underscores/hyphens (filenames, numbers, versions, IDs).
    for m in re.finditer(r"(?<=[A-Za-z0-9_-])\.(?=[A-Za-z0-9_/-])", masked):
        chars[m.start()] = "_"

    # Mask ellipsis.
    for m in re.finditer(r"\.\.\.", masked):
        for k in range(m.start(), m.end()):
            chars[k] = "_"

    return "".join(chars)


def _split_sentences(block: str) -> list[str]:
    """Split a prose block into trimmed sentences."""
    masked = _mask_non_splitting_dots(block)
    sentences: list[str] = []
    start = 0
    for m in re.finditer(r"[.!?]+(?:\s+|$)", masked):
        end = m.end()
        piece = block[start:end].strip()
        if piece:
            sentences.append(piece)
        start = end
    tail = block[start:].strip()
    if tail:
        sentences.append(tail)
    return sentences


def _is_meta_policy_sentence(sentence: str, block_context: str) -> bool:
    """Return True if sentence defines or documents the UFH-TE-3 rule or linter itself."""
    if _LABEL_ONLY_RE.match(sentence):
        return True
    if _META_ANCHOR_RE.search(block_context) or _META_ANCHOR_RE.search(sentence):
        return True
    has_all_three = (
        bool(_INLINE_IDENTITY_RE.search(sentence))
        and bool(_INLINE_RATE_TAU_RE.search(sentence))
        and bool(re.search(r"(?<![A-Za-z0-9_-])none(?![A-Za-z0-9_-])", sentence, re.IGNORECASE))
    )
    if has_all_three and _META_NORM_RE.search(sentence):
        return True
    return bool(_META_SUBJECT_RE.search(sentence) and _META_NORM_RE.search(sentence))


def _extract_classes(sentence: str) -> list[str]:
    """Extract ordered unique admissible evidence classes named in a sentence."""
    found: list[str] = []

    def add(cls_name: str) -> None:
        if cls_name not in found:
            found.append(cls_name)

    for m in _TAG_RE.finditer(sentence):
        body = m.group(1)
        if _INLINE_IDENTITY_RE.search(body):
            add("identity-receipt")
        if _INLINE_RATE_TAU_RE.search(body):
            add("rate-tau-audited")
        if re.search(r"\bnone\b", body, re.IGNORECASE):
            add("none")

    if _INLINE_IDENTITY_RE.search(sentence):
        add("identity-receipt")
    if _INLINE_RATE_TAU_RE.search(sentence):
        add("rate-tau-audited")
    if _INLINE_NONE_RE.search(sentence):
        add("none")

    return found


def _has_audited_denominator(sentence: str) -> bool:
    """Return True iff sentence supplies an explicit audited denominator n/N."""
    for m in _RATIO_DENOM_RE.finditer(sentence):
        num = int(m.group(1))
        denom = int(m.group(2))
        if 1 <= num <= denom and denom >= 2:
            return True
        if 1 <= num <= denom and "n=" in m.group(0).lower().replace(" ", ""):
            return True

    if _DENOM_KV_RE.search(sentence):
        return True

    if _AUDITED_N_RE.search(sentence) and _TOTAL_N_RE.search(sentence):
        return True

    return bool(_N_KV_RE.search(sentence) and _TOTAL_N_RE.search(sentence))


def lint_markdown_text_with_stats(
    text: str,
    path: str = "<string>",
    *,
    strict: bool = False,
) -> tuple[list[SkipEvidenceFinding], int]:
    """Lint markdown prose text and return (findings, sentences_scanned)."""
    lines = text.splitlines()
    kept = _strip_ignored_blocks(lines)
    blocks = _extract_prose_blocks(kept)

    findings: list[SkipEvidenceFinding] = []
    sentences_scanned = 0

    for block_line, block_text in blocks:
        for sentence in _split_sentences(block_text):
            sentences_scanned += 1
            if _is_meta_policy_sentence(sentence, block_text):
                continue
            if _PYTEST_SUMMARY_RE.search(sentence):
                continue

            classes = _extract_classes(sentence)
            has_skip_claim = bool(_SKIP_CLAIM_RE.search(sentence))
            if strict and not has_skip_claim:
                has_skip_claim = bool(_STRICT_SKIP_CLAIM_RE.search(sentence))

            if not has_skip_claim and not classes:
                continue

            has_stat = bool(_STAT_POPULATION_RE.search(sentence))
            has_safety = bool(_SAFETY_CLAIM_RE.search(sentence))
            has_denom = _has_audited_denominator(sentence)

            if len(classes) == 0:
                findings.append(
                    SkipEvidenceFinding(
                        path=path,
                        line=block_line,
                        code=CODE_MISSING_CLASS,
                        sentence=sentence,
                        message=(
                            "Skipped/reused call claim must declare exactly one admissible evidence class: "
                            "`identity-receipt`, `rate-tau-audited` (with audited denominator), or `none`."
                        ),
                    )
                )
                if has_stat and not has_denom:
                    findings.append(
                        SkipEvidenceFinding(
                            path=path,
                            line=block_line,
                            code=CODE_STAT_NO_DENOM,
                            sentence=sentence,
                            message=(
                                "Statistical or equivalence language on a skipped/reused claim requires an "
                                "explicit audited denominator (e.g. `n=20/200` or `denominator=200`)."
                            ),
                        )
                    )
                continue

            if len(classes) > 1:
                findings.append(
                    SkipEvidenceFinding(
                        path=path,
                        line=block_line,
                        code=CODE_MULTIPLE_CLASSES,
                        sentence=sentence,
                        message=(
                            f"Skipped/reused claim cites multiple conflicting classes ({', '.join(classes)}); "
                            "declare exactly one."
                        ),
                    )
                )
                continue

            cls_name = classes[0]
            if cls_name == "none":
                if has_stat or has_safety:
                    findings.append(
                        SkipEvidenceFinding(
                            path=path,
                            line=block_line,
                            code=CODE_STAT_UNDER_NONE,
                            sentence=sentence,
                            message=(
                                "Evidence class `none` forbids safety claims (`safely skipped`, `safe`) "
                                "and statistical equivalence or percentage assertions."
                            ),
                        )
                    )
            elif cls_name == "rate-tau-audited":
                if not has_denom:
                    findings.append(
                        SkipEvidenceFinding(
                            path=path,
                            line=block_line,
                            code=CODE_STAT_NO_DENOM,
                            sentence=sentence,
                            message=(
                                "Class `rate-tau-audited` requires an explicit audited denominator "
                                "(e.g. `n=20/200`, `20/200`, `audited_n=20, total_n=200`, or `denominator=200`)."
                            ),
                        )
                    )
            elif cls_name == "identity-receipt" and has_stat and not has_denom:
                findings.append(
                    SkipEvidenceFinding(
                        path=path,
                        line=block_line,
                        code=CODE_STAT_NO_DENOM,
                        sentence=sentence,
                        message=(
                            "Population statistical language under `identity-receipt` requires an "
                            "explicit audited denominator (use `rate-tau-audited` with `n/N`)."
                        ),
                    )
                )

    return findings, sentences_scanned


def lint_markdown_text(
    text: str,
    path: str = "<string>",
    *,
    strict: bool = False,
) -> list[SkipEvidenceFinding]:
    """Lint markdown prose text for UFH-TE-3 evidence class compliance."""
    findings, _ = lint_markdown_text_with_stats(text, path=path, strict=strict)
    return findings


def _resolve_markdown_files(paths: Sequence[str | Path]) -> list[Path]:
    """Expand file and directory paths into a deterministic sorted list of markdown files."""
    resolved: list[Path] = []
    seen: set[Path] = set()
    for raw in paths:
        p = Path(raw)
        if p.is_file():
            rp = p.resolve()
            if rp not in seen:
                seen.add(rp)
                resolved.append(p)
        elif p.is_dir():
            for child in sorted(p.rglob("*.md")):
                rc = child.resolve()
                if rc not in seen:
                    seen.add(rc)
                    resolved.append(child)
        else:
            raise FileNotFoundError(f"Path does not exist: {p}")
    return resolved


def scan_files(paths: Sequence[str | Path], *, strict: bool = False) -> dict[str, Any]:
    """Scan markdown files and return structured counts plus findings."""
    files = _resolve_markdown_files(paths)
    all_findings: list[SkipEvidenceFinding] = []
    total_sentences = 0

    for file_path in files:
        content = file_path.read_text(encoding="utf-8", errors="replace")
        file_findings, sent_count = lint_markdown_text_with_stats(
            content,
            path=str(file_path),
            strict=strict,
        )
        total_sentences += sent_count
        all_findings.extend(file_findings)

    return {
        "schema": LINT_REPORT_SCHEMA,
        "files_scanned": len(files),
        "sentences_scanned": total_sentences,
        "findings_count": len(all_findings),
        "clean": len(all_findings) == 0,
        "findings": [f.to_dict() for f in all_findings],
    }


def lint_files(paths: Sequence[str | Path], *, strict: bool = False) -> list[SkipEvidenceFinding]:
    """Lint markdown files or directories and return all findings."""
    files = _resolve_markdown_files(paths)
    all_findings: list[SkipEvidenceFinding] = []
    for file_path in files:
        content = file_path.read_text(encoding="utf-8", errors="replace")
        all_findings.extend(lint_markdown_text(content, path=str(file_path), strict=strict))
    return all_findings


def _is_int(value: Any) -> bool:
    """Return True for non-boolean integers."""
    return isinstance(value, int) and not isinstance(value, bool)


def _is_number(value: Any) -> bool:
    """Return True for finite non-boolean int or float."""
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))


def validate_receipt_record(record: Any) -> list[str]:
    """Fail-closed validator for `epyc.skipped_call_evidence.v1` receipt records.

    Returns a list of error strings (empty list indicates a valid record).
    """
    errors: list[str] = []
    if not isinstance(record, dict):
        return ["Receipt record must be a JSON object (dict)."]

    if record.get("schema") != SCHEMA_VERSION:
        errors.append(f"schema must equal {SCHEMA_VERSION!r}, got {record.get('schema')!r}.")

    evidence_class = record.get("evidence_class")
    if not isinstance(evidence_class, str) or evidence_class not in ADMISSIBLE_CLASSES:
        errors.append(
            f"evidence_class must be one of {ADMISSIBLE_CLASSES}, got {evidence_class!r}."
        )
        return errors

    claim_summary = record.get("claim_summary")
    if not isinstance(claim_summary, str) or not claim_summary.strip():
        errors.append("claim_summary must be a non-empty string.")

    if evidence_class == "identity-receipt":
        receipt_sha = record.get("receipt_sha256")
        if not isinstance(receipt_sha, str) or not _SHA256_RE.match(receipt_sha):
            errors.append("identity-receipt requires 64-char lowercase hex receipt_sha256.")

        input_digest = record.get("input_digest")
        if not isinstance(input_digest, str) or not _DIGEST_RE.match(input_digest.strip()):
            errors.append("identity-receipt requires non-empty input_digest without whitespace.")

        artifact_path = record.get("artifact_path")
        if not isinstance(artifact_path, str) or not artifact_path.strip():
            errors.append("identity-receipt requires non-empty artifact_path.")

        for cross_key in ("tau", "audited_n", "total_skips"):
            if record.get(cross_key) is not None:
                errors.append(f"identity-receipt must not define rate-tau field {cross_key!r}.")

    elif evidence_class == "rate-tau-audited":
        audited_n = record.get("audited_n")
        total_skips = record.get("total_skips")
        tau = record.get("tau")
        divergence_count = record.get("divergence_count")

        if not _is_int(audited_n) or audited_n < 1:
            errors.append("rate-tau-audited requires integer audited_n >= 1.")
        if not _is_int(total_skips) or total_skips < 1:
            errors.append("rate-tau-audited requires integer total_skips >= 1.")
        if _is_int(audited_n) and _is_int(total_skips) and audited_n > total_skips:
            errors.append("rate-tau-audited requires audited_n <= total_skips.")

        if not _is_number(tau) or not (0.0 < float(tau) <= 1.0):
            errors.append("rate-tau-audited requires finite tau in (0.0, 1.0].")
        elif _is_int(audited_n) and _is_int(total_skips) and total_skips >= 1:
            expected_tau = audited_n / total_skips
            if abs(float(tau) - expected_tau) > 1e-4:
                errors.append(
                    f"rate-tau-audited tau ({tau}) does not match audited_n/total_skips ({expected_tau:.6f})."
                )

        if not _is_int(divergence_count) or divergence_count < 0:
            errors.append("rate-tau-audited requires integer divergence_count >= 0.")
        elif _is_int(audited_n) and divergence_count > audited_n:
            errors.append("rate-tau-audited requires divergence_count <= audited_n.")

    elif evidence_class == "none":
        auth = record.get("authoritative_claim")
        if auth is not None and auth is not False:
            errors.append("evidence_class 'none' forbids authoritative_claim=True.")

        for cross_key in ("receipt_sha256", "tau", "audited_n", "total_skips"):
            if record.get(cross_key) is not None:
                errors.append(f"evidence_class 'none' must not define {cross_key!r}.")

        for text_key in ("claim_summary", "notes", "verdict", "status"):
            val = record.get(text_key)
            if isinstance(val, str):
                if _STAT_POPULATION_RE.search(val) or _SAFETY_CLAIM_RE.search(val):
                    errors.append(
                        f"evidence_class 'none' forbids statistical or safety claims in {text_key!r}."
                    )
                if text_key in ("verdict", "status") and re.search(r"\b(?:pass|safe|equivalent)\b", val, re.IGNORECASE):
                    errors.append(
                        f"evidence_class 'none' forbids pass/safe/equivalent status in {text_key!r}."
                    )

        stat_claims = record.get("statistical_claims")
        if stat_claims:
            errors.append("evidence_class 'none' forbids non-empty statistical_claims.")

    return errors


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Lint markdown prose for UFH-TE-3 skipped/reused call evidence classes.",
    )
    parser.add_argument(
        "--paths",
        nargs="+",
        default=["handoffs/active"],
        help="Markdown files or directories to scan (default: handoffs/active).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON summary.",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Also flag standalone 'was/were skipped|reused' claims outside pytest counts.",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entrypoint."""
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        report = scan_files(args.paths, strict=args.strict)
    except FileNotFoundError as exc:
        if args.json:
            print(json.dumps({"error": str(exc)}, indent=2))
        else:
            print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for f in report["findings"]:
            print(f"{f['path']}:{f['line']}: [{f['code']}] {f['message']}")
            print(f"    sentence: {f['sentence']}")
        print(
            f"Scanned {report['files_scanned']} files, {report['sentences_scanned']} sentences: "
            f"{report['findings_count']} finding(s)."
        )

    return 0 if report["clean"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
