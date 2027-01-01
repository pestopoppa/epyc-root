#!/usr/bin/env python3
"""Stage-2 quality gate for research-intake (policy ``stage2-quality/v1``).

Single source of truth for Stage-2/2b worker tier, batching, read-depth, depth-budget,
negative-claim, disposition, expansion-closure and waiver policy. Read-only except for
the requested report output (and ``--read-batch`` receipts, which are appended by design).

Exit codes (precedence 2 > 3 > 1 > 0; the JSON report lists every finding regardless):
  0  PASS, or WARN_WITH_WAIVER (every warning carries a validated issue-bound waiver)
  1  quality FAIL (including any unwaived warning)
  2  malformed input/schema/config/args, missing manifest/inventory/sidecar, unresolved
     parser/version input, unreadable or hash-mismatched retained artifact, unknown counts
  3  worker execution failure: nonzero rc, incomplete attempt, missing provider metadata,
     budget exhaustion, output digest drift

Thresholds are conservative review floors, not proofs of understanding: a read receipt
proves delivery, not cognition, and passing this gate is never an entailment proof.
There is deliberately no --force / --ignore-quality bypass.
"""
from __future__ import annotations

import argparse
import dataclasses
import hashlib
import importlib.util
import json
import math
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

POLICY_VERSION = "stage2-quality/v1"

MAX_FULL_PAPERS = 3
MAX_FULL_SOURCE_UNITS = 3
MAX_LIGHT_REENCOUNTERS = 3
MAX_STAGE2B_WAVES = 4
OPUS_MAX_TURNS = 70
SIZE_TIER_BYTE_CUTOFFS = (100_000, 500_000, 1_000_000)
MAX_READ_CHUNK_CHARS = 24_000

ALLOWED_MODELS = {"gpt-6.1-sol", "gpt-6.2-sol", "gpt-6.3-astra", "opus"}
ALLOWED_EFFORTS = {"medium", "high", "xhigh", "max"}
_EFFORT_RANK = {"medium": 1, "high": 2, "xhigh": 3, "max": 4}
_REJECTED_MODEL_TOKENS = ("sonnet", "haiku", "terra", "flash", "flash_lite", "mini", "nano")

VALID_SKIP_REASONS = {
    "already_expanded", "baseline_or_dependency", "duplicate_alias", "unavailable",
    "outside_authorized_scope", "wave_cap_reached", "concrete_technical_nontransfer",
}
FORBIDDEN_SOLE_DECLINE_REASONS = {
    "no_port", "wrong_vendor", "no_native_fp4", "cuda_only", "fp4_only", "no_code", "no_weights",
    "hold", "unsafe_installer", "needs_kernel", "build_cost", "already_exists_unmapped",
}
LEXICAL_RESOLUTIONS = {"scope_mismatch", "baseline_only", "not_yet_released", "unrelated_license"}
MECHANISM_OUTCOMES = {"adopt", "monitor", "covered", "decline"}
CLAIM_REVIEW_STATUSES = {"CONFIRMED", "OVERTURNED", "PARTIAL", "NOT-FOUND"}
EXPANSION_ELIGIBLE_VERDICTS = {"worth_investigating", "adopt_patterns", "adopt_component"}
BAD_STOP_REASONS = {"max_turns", "budget_exhausted", "error", "timeout", "incomplete"}

# Waivable rule -> allowed reason codes. Every other rule is a hard failure.
WAIVABLE_REASONS: dict[str, set[str]] = {
    "DEPTH_CLAIMS_BELOW_MIN": {"short_complete_source"},
    "FIGURE_REVIEW_MISSING": {"inaccessible_figure"},
    "PARTIAL_ASSIGNED_FULL": {"approved_narrow_partial"},
    "EXPANSION_WAVE_CAP": {"wave_cap_reached"},
    "VERSION_UNRESOLVED": {"evidence_unavailable"},
    "NEG_ARTIFACT_CONTRADICTION": {"scope_mismatch", "baseline_only", "not_yet_released"},
    "NEG_NOT_YET_PROMISE": {"not_yet_released"},
    "NEG_METRIC_CONTRADICTION": {"scope_mismatch", "baseline_only"},
    "NEG_LICENSE_CONTRADICTION": {"unrelated_license", "scope_mismatch"},
    "NEG_CAPABILITY_CONTRADICTION": {"scope_mismatch"},
}
HARD_FAIL_RULES = frozenset({
    "META_HASH_MISMATCH", "PARSER_IDENTITY_MISMATCH", "OUTPUT_DIGEST_MISMATCH", "OUTPUT_MISSING",
    "OUTPUT_ENTRY_MISSING", "MODEL_DISALLOWED", "EFFORT_DISALLOWED", "MAX_TURNS_TOO_LOW",
    "BATCH_OVERFULL_PAPERS", "BATCH_OVERFULL_UNITS", "BATCH_OVERFULL_LIGHT", "READ_RECEIPT_FORGED",
    "READ_RECEIPT_STALE", "REREAD_MANDATORY_SKIPPED", "EXPANSION_UNRESOLVED", "EXPANSION_SKIP_INVALID",
    "EXPANSION_DECISION_INVALID", "FALSE_FULL_WRAPPER", "FALSE_FULL_SKIPPED", "FALSE_FULL_UNREAD",
    "ANCHOR_UNVERIFIED", "ANCHOR_MISSING", "UNVERIFIED_PROMOTION", "DEPTH_BYTES_BELOW_MIN",
    "DEPTH_WORDS_BELOW_MIN", "REPORT_TOTAL_BELOW_SUM", "TABLE_REVIEW_MISSING", "CLAIM_REVIEW_MISSING",
    "ABSTRACT_ONLY_ANCHORS", "AUTHORS_PLACEHOLDER", "BUILD_COST_NOT_CONSTRAINT",
    "DISPOSITION_COVERAGE_MISSING", "UNSUPPORTED_NOISE_CLAIM", "REENCOUNTER_NOTE_MISSING",
    "VERSION_DOWNGRADE", "WORKER_NONZERO_EXIT", "WORKER_INCOMPLETE", "PROVIDER_METADATA_MISSING",
    "WORKER_BUDGET_EXHAUSTED", "WAIVER_INVALID", "WAIVER_UNWAIVABLE", "READ_DEPTH_DIGEST",
})

_HERE = Path(__file__).resolve()
REPO_ROOT = _HERE.parents[4]
VIDYA_DIR = REPO_ROOT / "scripts" / "vidya"
DEFAULT_INVENTORY = _HERE.parents[1] / "references" / "stack_capabilities.yaml"
HEX64 = re.compile(r"^[0-9a-f]{64}$")
INVENTORY_SNAPSHOT_NAME = "stack_capabilities.snapshot.yaml"


class Stage2QualityError(RuntimeError):
    """Raised by require_stage2_quality() for any nonzero result."""

    def __init__(self, report: dict):
        self.report = report
        self.exit_code = int(report.get("exit_code", 2))
        bad = [f for f in report.get("findings", []) if not f.get("waived") and f.get("severity") != "INFO"]
        head = "; ".join(f"{f['rule_id']}[{f.get('entry_id') or f.get('worker_id') or '-'}]" for f in bad[:8])
        super().__init__(f"stage2 quality exit {self.exit_code}: {head}")


@dataclasses.dataclass
class Finding:
    issue_id: str
    rule_id: str
    severity: str  # FAIL | WARN | INFO
    exit_class: int  # 0 | 1 | 2 | 3
    entry_id: str = ""
    worker_id: str = ""
    message: str = ""
    detail: dict = dataclasses.field(default_factory=dict)
    waived: bool = False
    waiver_issue: str = ""

    def to_dict(self) -> dict:
        return dataclasses.asdict(self)


def _finding(rule: str, message: str, *, entry_id: str = "", worker_id: str = "", severity: str = "FAIL",
             exit_class: int | None = None, key: str = "", **detail: Any) -> Finding:
    if exit_class is None:
        exit_class = 0 if severity == "INFO" else 1
    issue = f"{rule}:{entry_id or worker_id or 'run'}" + (f":{key}" if key else "")
    return Finding(issue, rule, severity, exit_class, entry_id, worker_id, message, detail)


# ----------------------------------------------------------------------------- helpers

def _sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha_file(path: Path) -> str:
    return _sha_bytes(Path(path).read_bytes())


def _sha_text(text: str) -> str:
    return _sha_bytes(text.encode("utf-8"))


def _strict_json(path: Path) -> Any:
    def hook(pairs):
        out = {}
        for k, v in pairs:
            if k in out:
                raise ValueError(f"duplicate JSON key {k!r}")
            out[k] = v
        return out
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=hook)


def _load_yaml(path: Path) -> Any:
    import yaml
    return yaml.safe_load(Path(path).read_text(encoding="utf-8"))


def _norm(text: Any) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", str(text or "").lower()))


def _as_list(value: Any) -> list:
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def _texts(value: Any) -> list[str]:
    """Flatten strings out of nested lists/dicts."""
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return [t for v in value.values() for t in _texts(v)]
    if isinstance(value, list):
        return [t for v in value for t in _texts(v)]
    return []


def _arxiv_version(value: Any) -> int | None:
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    m = re.search(r"v(\d+)\s*$", str(value))
    if m:
        return int(m.group(1))
    return int(value) if str(value).isdigit() else None


def _url_arxiv(url: str) -> tuple[str | None, int | None]:
    m = re.search(r"(\d{4}\.\d{4,5})(?:v(\d+))?", str(url or "")) if "arxiv" in str(url or "") else None
    if not m:
        return None, None
    return m.group(1), int(m.group(2)) if m.group(2) else None


def normalize_candidate(url: str) -> str:
    """Normalized artifact identity; prefers the sidecar's normalizer when present."""
    sidecar = _load_html_sidecar()
    if sidecar is not None and hasattr(sidecar, "normalize_link_identity"):
        try:
            return sidecar.normalize_link_identity(url)[0]
        except Exception:  # noqa: BLE001 - fall back to the local normalizer
            pass
    p = urlsplit(str(url or "").strip())
    host = (p.hostname or "").lower().removeprefix("www.")
    bits = [b for b in p.path.strip("/").split("/") if b]
    if host == "github.com" and len(bits) >= 2:
        bits[1] = bits[1].removesuffix(".git")
        return "github:" + "/".join([bits[0].lower(), bits[1].lower(), *bits[2:]])
    if host == "huggingface.co" and bits:
        kind = {"datasets": "dataset", "spaces": "space"}.get(bits[0], "model")
        if kind != "model":
            bits = bits[1:]
        return f"hf:{kind}:" + "/".join(bits[:2])
    return f"{host}/{'/'.join(bits)}".rstrip("/")


def _is_gh_hf(link: dict) -> bool:
    host = (urlsplit(str(link.get("url") or link.get("href") or "")).hostname or "").lower()
    nid = str(link.get("normalized_id") or "")
    return host.endswith("github.com") or host.endswith("huggingface.co") or nid.startswith(("github:", "hf:"))


def _is_org_link(link: dict) -> bool:
    nid = str(link.get("normalized_id") or "")
    return nid.startswith(("github_org:", "hf:org:")) or link.get("relationship") == "organization"


_HTML_SIDECAR: Any = None


def _load_html_sidecar():
    """Lazily import scripts/vidya/html_sidecar.py (owned by a sibling lane)."""
    global _HTML_SIDECAR
    if _HTML_SIDECAR is None:
        path = VIDYA_DIR / "html_sidecar.py"
        if not path.exists():
            _HTML_SIDECAR = False
        else:
            if str(VIDYA_DIR) not in sys.path:
                sys.path.insert(0, str(VIDYA_DIR))
            try:
                spec = importlib.util.spec_from_file_location("html_sidecar", path)
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                _HTML_SIDECAR = mod
            except Exception:  # noqa: BLE001 - absence is reported by the parser check
                _HTML_SIDECAR = False
    return _HTML_SIDECAR or None


def current_parser_identity() -> tuple[str, str] | None:
    mod = _load_html_sidecar()
    if mod is None or not hasattr(mod, "parser_sha256"):
        return None
    return str(getattr(mod, "PARSER_ID", "")), str(mod.parser_sha256())


# ----------------------------------------------------------------------------- prose metrics

_FENCE = re.compile(r"```.*?```|~~~.*?~~~", re.S)
_LONG_QUOTE = re.compile(r"\"[^\"\n]{40,}\"|“[^”\n]{40,}”")
_BOILERPLATE = re.compile(r"(?i)^\s*(?:[-*]\s*)?(?:\*\*)?[a-z _/-]{1,40}(?:\*\*)?\s*:\s*(?:\*\*)?\s*"
                          r"(?:n/?a|tbd|todo|none|-|\.\.\.|<[^>]*>)?\s*$|^\s*(?:[-*]\s*)?(?:todo|tbd|n/a)\.?\s*$")
_ENTRY_MARK = re.compile(r"<!--\s*ENTRY:\s*([A-Za-z0-9._:-]+)\s*-->")


def _prose_paragraphs(text: str) -> list[str]:
    text = _FENCE.sub("\n", text or "")
    text = re.sub(r"<!--.*?-->", "\n", text, flags=re.S)
    paras: list[str] = []
    for block in re.split(r"\n\s*\n", text):
        kept = []
        for line in block.splitlines():
            s = line.strip()
            if not s or s.startswith((">", "|", "#")) or re.fullmatch(r"[-=*_|: ]+", s):
                continue
            if s.startswith(("{", "}")) or re.fullmatch(r"\]\s*,?|\[\s*", s) or re.fullmatch(r'"[^"]*"\s*:.*', s):
                continue  # JSON dump line
            if _BOILERPLATE.match(s):
                continue
            kept.append(_LONG_QUOTE.sub(" ", s))
        para = " ".join(" ".join(kept).split())
        if para:
            paras.append(para)
    return paras


def prose_stats(text: str, seen: set[str] | None = None) -> tuple[int, int]:
    """(bytes, words) of reviewer prose after stripping quotes/code/tables/JSON/templates/repeats."""
    seen = set() if seen is None else seen
    nbytes = nwords = 0
    for para in _prose_paragraphs(text):
        key = _norm(para)
        if not key or key in seen:
            continue
        seen.add(key)
        nbytes += len(para.encode("utf-8"))
        nwords += len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'._/-]*", para))
    return nbytes, nwords


def split_report_sections(md: str, entry_ids: list[str]) -> dict[str, str]:
    """Split by ``<!-- ENTRY: id -->`` markers, else by headings naming an assigned id."""
    marks: list[tuple[int, str]] = [(m.start(), m.group(1)) for m in _ENTRY_MARK.finditer(md or "")]
    if not marks:
        for m in re.finditer(r"(?m)^#{1,6}[^\n]*$", md or ""):
            ids = [i for i in entry_ids if re.search(rf"(?<![\w-]){re.escape(i)}(?![\w-])", m.group(0))]
            if len(ids) == 1:
                marks.append((m.start(), ids[0]))
            elif ids or re.match(r"#{1,2}\s", m.group(0)):
                marks.append((m.start(), ""))  # boundary that belongs to no single entry
    out: dict[str, str] = {}
    for i, (pos, eid) in enumerate(marks):
        end = marks[i + 1][0] if i + 1 < len(marks) else len(md)
        if eid:
            out[eid] = out.get(eid, "") + md[pos:end]
    return out


# ----------------------------------------------------------------------------- read receipts

def read_sources_batch(source_path, receipt_path, *, worker_id: str, entry_id: str, start_char: int = 0,
                       chunk_chars: int = MAX_READ_CHUNK_CHARS, all_chunks: bool = False) -> list[dict]:
    """Return bounded (<=24000-char) chunks of a source and append their hashes to a receipt.

    Chunk rows: {source_path, source_sha256, chunk_index, start_char, end_char, total_chars,
    chunk_sha256, entry_id, worker_id}. Receipts prove delivery, not comprehension.
    """
    source_path, receipt_path = Path(source_path), Path(receipt_path)
    raw = source_path.read_bytes()
    text = raw.decode("utf-8", errors="replace")
    size = max(1, min(int(chunk_chars), MAX_READ_CHUNK_CHARS))
    start = max(0, int(start_char))
    if start >= len(text) and text:
        raise ValueError(f"start_char {start} beyond end of source ({len(text)} chars)")
    starts = list(range(start, max(len(text), 1), size)) if all_chunks else [start]
    chunks = []
    for s in starts:
        e = min(len(text), s + size)
        chunks.append({
            "source_path": str(source_path.resolve()), "source_sha256": _sha_bytes(raw),
            "chunk_index": s // size, "start_char": s, "end_char": e, "total_chars": len(text),
            "chunk_sha256": _sha_text(text[s:e]), "entry_id": entry_id, "worker_id": worker_id,
            "text": text[s:e],
        })
    receipt = {"schema_version": 1, "policy_version": POLICY_VERSION, "worker_id": worker_id, "chunks": []}
    if receipt_path.exists():
        receipt = _strict_json(receipt_path)
        if not isinstance(receipt, dict) or not isinstance(receipt.get("chunks"), list):
            raise ValueError(f"malformed read receipt {receipt_path}")
    receipt["chunks"].extend({k: v for k, v in c.items() if k != "text"} for c in chunks)
    receipt_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = receipt_path.with_suffix(receipt_path.suffix + ".tmp")
    tmp.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, receipt_path)
    return chunks


def receipt_coverage(reads: dict | None, entry_id: str, source_path: Path) -> tuple[float, list[Finding]]:
    """Fraction of current source chars covered by receipt chunks; flags stale/forged rows."""
    findings: list[Finding] = []
    if not source_path or not Path(source_path).exists():
        return 0.0, findings
    raw = Path(source_path).read_bytes()
    text = raw.decode("utf-8", errors="replace")
    cur_sha = _sha_bytes(raw)
    spans = []
    for row in (reads or {}).get("chunks", []):
        if not isinstance(row, dict) or row.get("entry_id") != entry_id:
            continue
        try:
            same = Path(row.get("source_path", "")).resolve() == Path(source_path).resolve()
        except OSError:
            same = False
        if not same and row.get("source_sha256") != cur_sha:
            continue
        if row.get("source_sha256") != cur_sha:
            findings.append(_finding("READ_RECEIPT_STALE", "read receipt hashes an older version of the source",
                                     entry_id=entry_id, key=str(row.get("chunk_index"))))
            continue
        s, e = int(row.get("start_char", -1)), int(row.get("end_char", -1))
        if not (0 <= s < e <= len(text)) or e - s > MAX_READ_CHUNK_CHARS or row.get("chunk_sha256") != _sha_text(text[s:e]):
            findings.append(_finding("READ_RECEIPT_FORGED", "read receipt chunk does not match source bytes",
                                     entry_id=entry_id, key=str(row.get("chunk_index")), start=s, end=e))
            continue
        spans.append((s, e))
    covered, cur = 0, 0
    for s, e in sorted(spans):
        if e > cur:
            covered += e - max(s, cur)
            cur = e
    return (covered / len(text) if text else 1.0), findings


# ----------------------------------------------------------------------------- inputs

@dataclasses.dataclass
class Stage2Inputs:
    run_dir: Path
    manifest: list[dict]
    metas: dict[str, dict]
    texts: dict[str, Path]
    capabilities: dict
    dispatch: dict[str, dict]
    reads: dict[str, dict]
    outputs: dict[str, dict]
    reports: dict[str, str]
    expansion_decisions: list[dict]
    waivers: list[dict]
    session: dict
    prior_index: dict[str, dict]
    input_digests: dict[str, str]
    inventory_path: str = ""
    prior_index_path: str = ""
    run_decisions: list = dataclasses.field(default_factory=list)


def _entry_worker(entry: dict) -> str:
    return str(entry.get("worker") or entry.get("dive") or "")


def _assigned_depth(entry: dict) -> str:
    return str(entry.get("assigned_depth") or "FULL").upper()


def _category(entry: dict, meta: dict | None) -> str:
    cat = (meta or {}).get("source_category") or entry.get("source_category") or entry.get("source_type") or "other"
    return "paper" if cat == "paper" else str(cat)


_META_REQUIRED = {
    "schema_version": int, "entry_id": str, "source_kind": str, "source_category": str, "raw_sha256": str,
    "content_bytes": (int, type(None)), "data_table_count": (int, type(None)), "parse_complete": bool,
    "is_abstract_or_error_wrapper": bool, "links": list, "tables": list, "figures": list, "article": dict,
    "version_resolution": str,
}


def _meta_schema_errors(meta: Any) -> list[str]:
    if not isinstance(meta, dict):
        return ["sidecar is not an object"]
    errs = [f"{k} missing or not {t}" for k, t in _META_REQUIRED.items() if not isinstance(meta.get(k), t)]
    if meta.get("schema_version") != 1:
        errs.append("unsupported schema_version")
    if meta.get("source_kind") not in {"html", "markdown", "text", "pdf"}:
        errs.append(f"unknown source_kind {meta.get('source_kind')!r}")
    if meta.get("version_resolution") not in {"resolved", "unresolved", "not_applicable"}:
        errs.append("bad version_resolution")
    return errs


def _resolve_inventory(run_dir: Path, inventory_path=None) -> tuple[list[Path], Path | None]:
    cands = [Path(inventory_path)] if inventory_path else [run_dir / "stack_capabilities.yaml", DEFAULT_INVENTORY]
    return cands, next((p for p in cands if p.exists()), None)


def _capability_roots(repo_roots: dict[str, Path] | None = None) -> dict[str, Path]:
    """Canonical read-only views first; stale checkouts only as fallback."""
    orch_view = Path("/mnt/raid0/llm/views/epyc-orchestrator-main")
    orch_root = orch_view if orch_view.exists() else Path("/mnt/raid0/llm/epyc-orchestrator")
    eir_view = Path("/mnt/raid0/llm/views/epyc-inference-research-main")
    eir_root = eir_view if eir_view.exists() else Path("/mnt/raid0/llm/epyc-inference-research")
    return {"epyc_root": REPO_ROOT, "epyc-root": REPO_ROOT, "epyc_orchestrator": orch_root,
            "epyc-orchestrator": orch_root, "epyc_inference_research": eir_root,
            "epyc-inference-research": eir_root, **(repo_roots or {})}


def verify_capabilities(caps: list, *, strict: bool = False,
                        repo_roots: dict[str, Path] | None = None) -> list[Finding]:
    """Symbol mode (default): the file exists and still contains ``symbol_or_config``.
    Whole-file ``source_sha256`` equality is asserted only with ``strict`` or ``check_mode: hash``."""
    roots = _capability_roots(repo_roots)
    out: list[Finding] = []
    for cap in caps:
        root = roots.get(str(cap.get("repo") or ""))
        if not (root and cap.get("path") and Path(root).exists()):
            continue
        fp = Path(root) / cap["path"]
        cid = str(cap.get("id"))
        if not fp.is_file():
            out.append(_finding("CAPABILITY_SYMBOL_MISSING", f"capability {cid} source file missing: {fp}",
                                exit_class=2, key=cid, path=str(fp)))
            continue
        mode = str(cap.get("check_mode") or "symbol").lower()
        sym = str(cap.get("symbol_or_config") or "")
        if sym and sym not in fp.read_text("utf-8", errors="replace"):
            out.append(_finding("CAPABILITY_SYMBOL_MISSING", f"capability {cid}: {sym!r} no longer in {cap['path']}",
                                exit_class=2, key=cid, symbol=sym, path=str(fp)))
        if (strict or mode == "hash") and cap.get("source_sha256"):
            got = _sha_file(fp)
            if got != cap["source_sha256"]:
                out.append(_finding("CAPABILITY_HASH_DRIFT", f"capability {cid} source drifted", exit_class=2,
                                    key=cid, recorded=cap["source_sha256"], current=got, mode=mode))
    return out


def refresh_capabilities(inventory_path, *, repo_roots: dict[str, Path] | None = None) -> tuple[list[dict], list[str]]:
    """Opt-in (--refresh-capabilities): rewrite consumer_revisions (SHA-7) and source_sha256 in place.

    Line-level substitution keeps comments/ordering. Never called by a normal audit.
    """
    import subprocess
    inv = Path(inventory_path)
    text = inv.read_text(encoding="utf-8")
    data = _load_yaml(inv) or {}
    roots = _capability_roots(repo_roots)
    changed: list[dict] = []
    missing: list[str] = []
    lines = text.splitlines(keepends=True)
    for repo in list((data.get("consumer_revisions") or {}).keys()):
        root = roots.get(str(repo))
        rev = ""
        if root and Path(root).exists():
            r = subprocess.run(["git", "-C", str(root), "rev-parse", "--short=7", "HEAD"],
                               capture_output=True, text=True, check=False)
            rev = r.stdout.strip() if r.returncode == 0 else ""
        if not rev:
            missing.append(f"consumer_revisions.{repo}: repo root unavailable")
            continue
        old = str(data["consumer_revisions"][repo])
        if old != rev:
            # Rewrite by key inside the consumer_revisions block only (values like 0000000 parse as int).
            pat = re.compile(rf"^(\s+{re.escape(str(repo))}:\s*)\S.*?(\r?\n)?$")
            block = False
            for i, ln in enumerate(lines):
                if re.match(r"^\S", ln):
                    block = ln.startswith("consumer_revisions:")
                elif block and pat.match(ln):
                    lines[i] = pat.sub(lambda m: f"{m.group(1)}'{rev}'{m.group(2) or ''}", ln)
            changed.append({"consumer_revision": repo, "old": old, "new": rev})
    for cap in data.get("capabilities") or []:
        if not isinstance(cap, dict) or not cap.get("source_sha256"):
            continue
        root = roots.get(str(cap.get("repo") or ""))
        fp = Path(root) / str(cap.get("path") or "") if root else None
        if not (fp and cap.get("path") and fp.is_file()):
            missing.append(f"{cap.get('id')}: {fp or cap.get('repo')} missing")
            continue
        got = _sha_file(fp)
        if got != cap["source_sha256"]:
            lines = [ln.replace(str(cap["source_sha256"]), got) for ln in lines]
            changed.append({"id": cap.get("id"), "path": cap["path"], "old": cap["source_sha256"], "new": got})
    if changed:
        tmp = inv.with_suffix(inv.suffix + ".tmp")
        tmp.write_text("".join(lines), encoding="utf-8")
        os.replace(tmp, inv)
    return changed, missing


def load_and_verify_inputs(run_dir, *, worker_id: str | None = None, inventory_path=None,
                           prior_index_path=None, verify_capability_hashes: bool = False,
                           repo_roots: dict[str, Path] | None = None,
                           strict_capability_hashes: bool = False) -> tuple[Stage2Inputs | None, list[Finding]]:
    run_dir = Path(run_dir)
    findings: list[Finding] = []
    digests: dict[str, str] = {}

    def rel(p: Path) -> str:
        try:
            return str(Path(p).resolve().relative_to(run_dir.resolve()))
        except ValueError:
            return str(Path(p).resolve())

    def load_json(path: Path, rule: str, *, required: bool, entry_id: str = "", worker: str = "", default=None):
        if not path.exists():
            if required:
                findings.append(_finding(rule, f"missing required input {rel(path)}", entry_id=entry_id,
                                         worker_id=worker, exit_class=2, key=rel(path)))
            return default
        try:
            digests[rel(path)] = _sha_file(path)
            return _strict_json(path)
        except (OSError, UnicodeError, ValueError) as exc:
            findings.append(_finding("INPUT_MALFORMED", f"{rel(path)}: {exc}", entry_id=entry_id,
                                     worker_id=worker, exit_class=2, key=rel(path)))
            return default

    manifest_path = run_dir / "manifest.json"
    raw_manifest = load_json(manifest_path, "MANIFEST_MISSING", required=True)
    if raw_manifest is None:
        return None, findings
    entries = raw_manifest.get("entries") if isinstance(raw_manifest, dict) else raw_manifest
    if not isinstance(entries, list) or not all(isinstance(e, dict) and e.get("id") for e in entries):
        findings.append(_finding("INPUT_MALFORMED", "manifest must be a list (or {entries: [...]}) of objects with id",
                                 exit_class=2, key="manifest"))
        return None, findings
    workers = sorted({_entry_worker(e) for e in entries if _entry_worker(e)})
    if worker_id is not None:
        if worker_id not in workers:
            findings.append(_finding("INPUT_MALFORMED", f"worker {worker_id!r} has no manifest entries",
                                     worker_id=worker_id, exit_class=2))
        workers = [worker_id]
        scoped = [e for e in entries if _entry_worker(e) == worker_id]
    else:
        scoped = entries

    metas: dict[str, dict] = {}
    texts: dict[str, Path] = {}
    ident = current_parser_identity()
    for e in scoped:
        eid = str(e["id"])
        tp = Path(e.get("text_path") or run_dir / "text" / f"{eid}.txt")
        tp = tp if tp.is_absolute() else run_dir / tp
        if tp.exists():
            texts[eid] = tp
            digests[rel(tp)] = _sha_file(tp)
        mp = Path(e.get("meta_path") or run_dir / "meta" / f"{eid}.json")
        mp = mp if mp.is_absolute() else run_dir / mp
        if not mp.exists() and str(e.get("url", "")).startswith("inline:") and tp.exists():
            data = tp.read_bytes()
            metas[eid] = {"schema_version": 1, "entry_id": eid, "source_kind": "text", "source_category": "other",
                          "raw_sha256": _sha_bytes(data), "content_bytes": len(data), "data_table_count": 0,
                          "result_figure_count": 0, "parse_complete": True, "is_abstract_or_error_wrapper": False,
                          "links": [], "tables": [], "figures": [], "article": {"authors": [], "license_signals": []},
                          "version_resolution": "not_applicable", "synthesized_inline": True}
            continue
        meta = load_json(mp, "SIDECAR_MISSING", required=True, entry_id=eid)
        if meta is None:
            continue
        errs = _meta_schema_errors(meta)
        if errs:
            findings.append(_finding("SIDECAR_SCHEMA", "; ".join(errs), entry_id=eid, exit_class=2))
            continue
        if ident is not None and meta.get("parser_id") == ident[0] and meta.get("parser_sha256") != ident[1]:
            findings.append(_finding("PARSER_IDENTITY_MISMATCH", "sidecar parser digest differs from current parser",
                                     entry_id=eid, exit_class=2, recorded=meta.get("parser_sha256"), current=ident[1]))
        want = e.get("raw_sha256")
        if want and want != meta["raw_sha256"]:
            findings.append(_finding("META_HASH_MISMATCH", "manifest raw_sha256 differs from sidecar raw_sha256",
                                     entry_id=eid, exit_class=2, manifest=want, sidecar=meta["raw_sha256"]))
        raw_path = e.get("raw_path") or meta.get("raw_path")
        if raw_path and meta.get("parse_complete") is True:
            rp = Path(raw_path) if Path(raw_path).is_absolute() else run_dir / raw_path
            try:
                got = _sha_file(rp)
                digests[rel(rp)] = got
                if got != meta["raw_sha256"]:
                    findings.append(_finding("META_HASH_MISMATCH", "retained raw artifact hash differs from sidecar",
                                             entry_id=eid, exit_class=2, raw=got, sidecar=meta["raw_sha256"]))
            except OSError as exc:
                findings.append(_finding("RAW_UNREADABLE", f"retained raw artifact unreadable: {exc}",
                                         entry_id=eid, exit_class=2))
        metas[eid] = meta

    # Inventory
    inv_candidates, inv_path = _resolve_inventory(run_dir, inventory_path)
    capabilities: dict = {}
    if inv_path is None:
        findings.append(_finding("INVENTORY_MISSING", f"stack_capabilities.yaml not found ({inv_candidates[0]})",
                                 exit_class=2))
    else:
        try:
            # An archived snapshot is keyed by role, not location, so receipts survive a move.
            inv_key = "inventory" if inv_path.name == INVENTORY_SNAPSHOT_NAME else rel(inv_path)
            digests[inv_key] = _sha_file(inv_path)
            capabilities = _load_yaml(inv_path) or {}
            caps = capabilities.get("capabilities") if isinstance(capabilities, dict) else None
            if (not isinstance(capabilities, dict) or capabilities.get("schema_version") != 1
                    or not isinstance(caps, list)
                    or not all(isinstance(c, dict) and c.get("id") and c.get("modality") and c.get("state") for c in caps)
                    or not capabilities.get("consumer_revisions")):
                raise ValueError("inventory needs schema_version 1, consumer_revisions and capabilities[{id,modality,state}]")
            if verify_capability_hashes:
                findings += verify_capabilities(caps, strict=strict_capability_hashes, repo_roots=repo_roots)
        except (OSError, ValueError, ImportError) as exc:
            findings.append(_finding("INVENTORY_MALFORMED", f"{inv_path}: {exc}", exit_class=2))
            capabilities = {}
        except Exception as exc:  # noqa: BLE001 - yaml errors
            findings.append(_finding("INVENTORY_MALFORMED", f"{inv_path}: {exc}", exit_class=2))
            capabilities = {}

    dispatch, reads, outputs, reports = {}, {}, {}, {}
    for w in workers:
        rec = load_json(run_dir / "receipts" / f"{w}_dispatch.json", "DISPATCH_MISSING", required=True, worker=w)
        if isinstance(rec, dict):
            dispatch[w] = rec
        elif rec is not None:
            findings.append(_finding("INPUT_MALFORMED", "dispatch receipt must be an object", worker_id=w, exit_class=2))
        rd = load_json(run_dir / "receipts" / f"{w}_reads.json", "READS_MISSING", required=False, worker=w,
                       default={"chunks": []})
        if not isinstance(rd, dict) or not isinstance(rd.get("chunks"), list):
            findings.append(_finding("INPUT_MALFORMED", "read receipt must be {chunks: [...]}", worker_id=w, exit_class=2))
            rd = {"chunks": []}
        reads[w] = rd
        out = load_json(run_dir / "stage2" / f"{w}.json", "OUTPUT_MISSING", required=True, worker=w)
        if out is not None:
            if not isinstance(out, dict) or not isinstance(out.get("entries"), list):
                findings.append(_finding("INPUT_MALFORMED", "stage2 output must be {entries: [...]}", worker_id=w,
                                         exit_class=2))
            else:
                outputs[w] = out
        mdp = run_dir / "stage2" / f"{w}.md"
        if mdp.exists():
            digests[rel(mdp)] = _sha_file(mdp)
            reports[w] = mdp.read_text(encoding="utf-8", errors="replace")
        else:
            findings.append(_finding("OUTPUT_MISSING", f"missing worker report {rel(mdp)}", worker_id=w, exit_class=2))

    exp = load_json(run_dir / "expansion_decisions.json", "INPUT_MALFORMED", required=False, default=[])
    exp = exp.get("decisions", []) if isinstance(exp, dict) else exp
    if not isinstance(exp, list):
        findings.append(_finding("INPUT_MALFORMED", "expansion_decisions must be a list", exit_class=2))
        exp = []
    run_decisions = [d for d in exp if isinstance(d, dict)]
    exp = run_decisions + [d for out in outputs.values() for d in _as_list(out.get("expansion_decisions"))
                           if isinstance(d, dict)]
    waivers = load_json(run_dir / "waivers.json", "INPUT_MALFORMED", required=False, default=[])
    waivers = waivers.get("waivers", []) if isinstance(waivers, dict) else waivers
    if not isinstance(waivers, list):
        findings.append(_finding("INPUT_MALFORMED", "waivers must be a list", exit_class=2))
        waivers = []
    session = load_json(run_dir / "session.json", "INPUT_MALFORMED", required=False, default={})
    if not isinstance(session, dict):
        findings.append(_finding("INPUT_MALFORMED", "session.json must be an object", exit_class=2))
        session = {}

    prior: dict[str, dict] = {}
    if prior_index_path:
        try:
            pi = Path(prior_index_path)
            if pi.is_file():
                digests[rel(pi)] = _sha_file(pi)
                data = _load_yaml(pi)
            else:  # research/intake_index/ shard dir (or a removed monolithic path beside it)
                sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "scripts" / "research"))
                import intake_index_io as iio
                digests[rel(pi)] = hashlib.sha256(iio.read_index_bytes(pi)).hexdigest()
                data = iio.load_intake_index(pi)
            rows = data if isinstance(data, list) else (data or {}).get("entries", [])
            prior = {str(r.get("id")): r for r in rows if isinstance(r, dict)}
        except Exception as exc:  # noqa: BLE001
            findings.append(_finding("INPUT_MALFORMED", f"prior index unreadable: {exc}", exit_class=2))

    inputs = Stage2Inputs(run_dir, entries, metas, texts, capabilities, dispatch, reads, outputs, reports, exp,
                          waivers, session, prior, digests, str(inv_path or ""), str(prior_index_path or ""),
                          run_decisions)
    return inputs, findings


# ----------------------------------------------------------------------------- worker contract

def normalize_model(model: Any) -> str:
    m = str(model or "").strip().lower()
    if not m:
        return ""
    if any(tok in m for tok in _REJECTED_MODEL_TOKENS):
        return m
    if m == "opus" or re.fullmatch(r"(?:claude-)?opus(?:-[\w.]+)*|claude-[\d.-]*opus[\w.-]*", m):
        return "opus"
    if m.startswith("gpt-6.1-sol"):
        return "gpt-6.1-sol"
    return m


def _assigned_entries(dispatch_record: dict, manifest: list[dict]) -> list[dict]:
    w = str(dispatch_record.get("worker_id") or dispatch_record.get("worker") or "")
    ids = dispatch_record.get("assigned_ids")
    if ids:
        by = {str(e.get("id")): e for e in manifest}
        return [by.get(str(i), {"id": str(i)}) for i in ids]
    return [e for e in manifest if _entry_worker(e) == w]


def check_worker_contract(dispatch_record: dict, manifest, *, phase: str = "post", run_dir=None,
                          metas: dict | None = None) -> list[Finding]:
    if isinstance(manifest, dict):
        manifest = manifest.get("entries", [])
    w = str(dispatch_record.get("worker_id") or dispatch_record.get("worker") or "")
    out: list[Finding] = []
    assigned = _assigned_entries(dispatch_record, manifest)
    metas = metas or {}
    full = [e for e in assigned if _assigned_depth(e) == "FULL" or e.get("reread_required")]
    light = [e for e in assigned if e not in full and _assigned_depth(e) == "LIGHT"]
    papers = [e for e in full if _category(e, metas.get(str(e.get("id")))) == "paper"]

    def check_model(model, effort, label):
        nm = normalize_model(model)
        eff = str(effort or "").strip().lower()
        if nm not in ALLOWED_MODELS:
            out.append(_finding("MODEL_DISALLOWED", f"{label} model {model!r} not allowed for Stage-2 depth workers",
                                worker_id=w, key=label, model=model))
        if eff not in ALLOWED_EFFORTS:
            out.append(_finding("EFFORT_DISALLOWED", f"{label} effort {effort!r} not allowed", worker_id=w, key=label))
        elif nm == "opus" and _EFFORT_RANK[eff] < _EFFORT_RANK["high"]:
            bounded = (str(dispatch_record.get("task_kind", "technical")).lower() in {"nontechnical", "non_technical",
                                                                                     "bounded_nontechnical"}
                       and len(papers) <= 1)
            if not bounded:
                out.append(_finding("EFFORT_DISALLOWED", "opus technical/multi-paper dives require effort>=high",
                                    worker_id=w, key=label))
        return nm

    nm = check_model(dispatch_record.get("requested_model") or dispatch_record.get("model"),
                     dispatch_record.get("requested_effort") or dispatch_record.get("effort"), "requested")
    provider = str(dispatch_record.get("provider") or "").lower()
    if nm == "opus" or provider == "claude":
        mt = dispatch_record.get("max_turns")
        if not isinstance(mt, int) or mt < OPUS_MAX_TURNS:
            out.append(_finding("MAX_TURNS_TOO_LOW", f"opus workers need max_turns>={OPUS_MAX_TURNS} (got {mt!r})",
                                worker_id=w))
    if len(papers) > MAX_FULL_PAPERS:
        out.append(_finding("BATCH_OVERFULL_PAPERS", f"{len(papers)} full papers > {MAX_FULL_PAPERS}", worker_id=w))
    if len(full) > MAX_FULL_SOURCE_UNITS:
        out.append(_finding("BATCH_OVERFULL_UNITS", f"{len(full)} full source units > {MAX_FULL_SOURCE_UNITS}",
                            worker_id=w))
    if len(light) > MAX_LIGHT_REENCOUNTERS:
        out.append(_finding("BATCH_OVERFULL_LIGHT", f"{len(light)} light re-encounters > {MAX_LIGHT_REENCOUNTERS}",
                            worker_id=w))
    if phase != "post":
        return out

    rc = dispatch_record.get("exit_code")
    if rc is None or isinstance(rc, bool) or not isinstance(rc, int):
        out.append(_finding("WORKER_INCOMPLETE", "coordinator receipt has no integer exit_code", worker_id=w,
                            exit_class=3))
    elif rc != 0:
        out.append(_finding("WORKER_NONZERO_EXIT", f"worker exited rc={rc}", worker_id=w, exit_class=3))
    if not dispatch_record.get("finished_at"):
        out.append(_finding("WORKER_INCOMPLETE", "coordinator receipt has no finished_at", worker_id=w,
                            exit_class=3, key="finished_at"))
    rm, re_ = dispatch_record.get("resolved_model"), dispatch_record.get("resolved_effort")
    if not rm or not re_:
        out.append(_finding("PROVIDER_METADATA_MISSING", "resolved model/effort absent from execution receipt",
                            worker_id=w, exit_class=3))
    else:
        check_model(rm, re_, "resolved")
    stop = str(dispatch_record.get("stop_reason") or "").lower()
    if stop in BAD_STOP_REASONS:
        out.append(_finding("WORKER_BUDGET_EXHAUSTED", f"worker stopped with {stop}", worker_id=w, exit_class=3))
    if run_dir is not None:
        for suffix, key in ((".json", "output_json_sha256"), (".md", "output_md_sha256")):
            p = Path(run_dir) / "stage2" / f"{w}{suffix}"
            want = dispatch_record.get(key)
            if not p.exists():
                out.append(_finding("OUTPUT_MISSING", f"missing worker output {p.name}", worker_id=w,
                                    exit_class=3, key=suffix))
            elif not want or _sha_file(p) != want:
                out.append(_finding("OUTPUT_DIGEST_MISMATCH", f"{p.name} digest differs from execution receipt",
                                    worker_id=w, exit_class=3, key=suffix, recorded=want))
    return out


# ----------------------------------------------------------------------------- re-encounters

def _prior_facts(entry: dict, prior: dict | None) -> dict:
    prior = prior or {}
    anchors = [a for a in _as_list(prior.get("claim_anchors")) if isinstance(a, dict)]
    arts = [a.get("source_artifact") for a in anchors if isinstance(a.get("source_artifact"), dict)]
    pv = _arxiv_version(entry.get("prior_arxiv_version"))
    if pv is None:
        pv = _url_arxiv(prior.get("url", ""))[1]
    if pv is None:
        for art in arts:
            pv = _url_arxiv(art.get("effective_url", ""))[1] or pv
    count = entry.get("prior_anchor_count")
    if count is None:
        count = len({_norm(a.get("quote")) for a in anchors if a.get("quote")} | {
            a.get("quote_sha256") for a in anchors if not a.get("quote") and a.get("quote_sha256")})
    raw_bytes = entry.get("prior_raw_bytes")
    if raw_bytes is None:
        raw_bytes = max([int(a.get("byte_length") or 0) for a in arts] or [0])
    return {"prior_version": pv, "prior_anchor_count": int(count), "prior_raw_bytes": int(raw_bytes or 0),
            "prior_read_depth": str(entry.get("prior_read_depth") or prior.get("read_depth") or "").upper(),
            "prior_receipt": entry.get("prior_read_receipt_sha256") or prior.get("stage2_quality_sha256"),
            "prior_source_sha256": entry.get("prior_source_sha256") or next(
                (a.get("raw_sha256") for a in arts if a.get("raw_sha256")), None),
            "prior_skipped": bool(re.search(r"did not read|skipped|not re-read|abstract only",
                                            " ".join(_texts(prior.get("notes"))), re.I))}


_NOT_REREAD = re.compile(r"not\s+re-?read|no\s+re-?read|without\s+re-?reading|already\s+integrated|light\s+(?:skip|note)",
                         re.I)


def _is_arxiv(entry: dict, meta: dict | None) -> bool:
    return bool((meta or {}).get("arxiv_base") or entry.get("arxiv_base") or _url_arxiv(entry.get("url", ""))[0])


def check_reencounters(current_manifest, prior_index, retained_meta, worker_outputs, *, reads=None,
                       texts=None) -> tuple[list[Finding], set[str]]:
    """Returns (findings, ids whose re-encounter requires a mandatory FULL reread)."""
    if isinstance(current_manifest, dict):
        current_manifest = current_manifest.get("entries", [])
    out: list[Finding] = []
    mandatory: set[str] = set()
    prior_index = prior_index or {}
    entries_by = {str(e.get("id")): (w, e) for w, o in (worker_outputs or {}).items() for e in o.get("entries", [])}
    notes_by = {str(n.get("id")): (w, n) for w, o in (worker_outputs or {}).items()
                for n in _as_list(o.get("reencounter_notes")) if isinstance(n, dict)}
    for entry in current_manifest:
        eid = str(entry.get("id"))
        meta = (retained_meta or {}).get(eid)
        if meta is None and eid not in (retained_meta or {}):
            continue  # out of scope for this run/worker
        arxiv = _is_arxiv(entry, meta)
        res = (meta or {}).get("version_resolution") or entry.get("version_resolution")
        if arxiv and res == "unresolved":
            wo = entries_by.get(eid, (None, {}))[1]
            out.append(_finding("VERSION_UNRESOLVED", "arXiv version unresolved; cannot assume v1", entry_id=eid,
                                exit_class=2, no_claim_promotion=not wo.get("claim_anchors")
                                and wo.get("verification") != "dive-verified"))
        if not (entry.get("reencounter") or entry.get("prior_id")):
            continue
        facts = _prior_facts(entry, prior_index.get(str(entry.get("prior_id") or eid)))
        cur_v = _arxiv_version((meta or {}).get("arxiv_version") or entry.get("arxiv_version"))
        reasons = []
        if arxiv:
            if facts["prior_version"] is None:
                out.append(_finding("PRIOR_VERSION_UNKNOWN", "prior arXiv version unknown; resolve before closure",
                                    entry_id=eid, exit_class=2))
            elif cur_v is not None and cur_v < facts["prior_version"]:
                out.append(_finding("VERSION_DOWNGRADE", f"current v{cur_v} < prior v{facts['prior_version']}",
                                    entry_id=eid))
            elif cur_v is not None and cur_v > facts["prior_version"]:
                reasons.append(f"version v{facts['prior_version']}->v{cur_v}")
        if facts["prior_anchor_count"] <= 2 and facts["prior_raw_bytes"] > 100_000:
            reasons.append(f"shallow prior ({facts['prior_anchor_count']} anchors on {facts['prior_raw_bytes']} B)")
        if facts["prior_read_depth"] == "FULL" and (not facts["prior_receipt"] or facts["prior_skipped"]):
            reasons.append("prior FULL lacks a valid quality/read receipt")
        cur_sha = (meta or {}).get("raw_sha256")
        if (facts["prior_source_sha256"] and cur_sha and facts["prior_source_sha256"] != cur_sha
                and not reasons and entry.get("reread_required") is not False):
            reasons.append("source digest changed since prior read")
        w_note = notes_by.get(eid)
        if not w_note:
            out.append(_finding("REENCOUNTER_NOTE_MISSING", "re-encounter has no reencounter_notes row", entry_id=eid))
        if not reasons:
            continue
        mandatory.add(eid)
        w, wo = entries_by.get(eid, (w_note[0] if w_note else "", {}))
        note_text = " ".join(_texts(w_note[1] if w_note else {})) + " " + " ".join(_texts(wo.get("notes")))
        problems = []
        if str(wo.get("read_depth", "")).upper() != "FULL":
            problems.append("entry not re-read at FULL depth")
        if _NOT_REREAD.search(note_text):
            problems.append("note admits light skip / not re-read")
        if w_note and w_note[1].get("reread_required") is False:
            problems.append("note records reread_required=false")
        tp = (texts or {}).get(eid)
        if tp is not None and str(wo.get("read_depth", "")).upper() == "FULL":
            cov, _ = receipt_coverage((reads or {}).get(w), eid, tp)
            if cov < 1.0:
                problems.append(f"read receipt covers {cov:.1%}")
        if problems:
            out.append(_finding("REREAD_MANDATORY_SKIPPED", "; ".join(problems), entry_id=eid, worker_id=w or "",
                                reasons=reasons, **facts))
    return out, mandatory


# ----------------------------------------------------------------------------- depth budget

def size_tier(content_bytes: int) -> int:
    a, b, c = SIZE_TIER_BYTE_CUTOFFS
    return 0 if content_bytes <= a else 1 if content_bytes <= b else 2 if content_bytes <= c else 3


def depth_budget(meta: dict, *, category: str, light: bool = False) -> dict:
    if light:
        return {"tier": None, "claims_min": 0, "bytes_min": 300, "words_min": 45}
    B = meta.get("content_bytes")
    if category == "paper":
        T = meta.get("data_table_count")
        F = meta.get("result_figure_count") or 0
        tier = size_tier(B)
        return {"tier": tier,
                "claims_min": min(16, 3 + 2 * tier + math.ceil(T / 5) + math.ceil(F / 8)),
                "bytes_min": 1200 + 500 * tier + 80 * min(T, 30) + 60 * min(F, 20),
                "words_min": 180 + 75 * tier + 12 * min(T, 30) + 9 * min(F, 20)}
    if B <= 20_000:
        return {"tier": 0, "claims_min": 2, "bytes_min": 800, "words_min": 120}
    if B <= 100_000:
        return {"tier": 1, "claims_min": 3, "bytes_min": 1200, "words_min": 180}
    return {"tier": 2, "claims_min": 5, "bytes_min": 1800, "words_min": 270}


_SKIP_ADMISSION = re.compile(r"did\s+not\s+read|didn't\s+read|skipped\s+(?:the\s+)?(?:section|table|appendix|results?)|"
                             r"did\s+not\s+verify|didn't\s+verify|abstract[\s-]only|only\s+read|not\s+re-?read|"
                             r"unchecked\s+results?|did\s+not\s+check", re.I)


def _distinct_claims(entry: dict) -> int:
    claims = {_norm(c) for c in _texts(entry.get("key_claims")) + _texts(entry.get("additional_claims")) if _norm(c)}
    return len(claims)


def check_depth_budget(entry: dict, meta: dict | None, receipt: dict | None, report_section: str, *,
                       manifest_entry: dict | None = None, text_path: Path | None = None,
                       mandatory_reread: bool = False, worker_id: str = "", seen: set | None = None) -> tuple[list[Finding], dict]:
    """Returns (findings, budget-with-measured-prose)."""
    m_entry = manifest_entry or {}
    eid = str(entry.get("id") or m_entry.get("id") or "")
    out: list[Finding] = []
    if meta is None:
        return [_finding("SIDECAR_MISSING", "no sidecar for depth budget", entry_id=eid, exit_class=2)], {}
    cat = _category(m_entry or entry, meta)
    light = _assigned_depth(m_entry) == "LIGHT" and not mandatory_reread
    if not light and (meta.get("content_bytes") is None or (cat == "paper" and meta.get("data_table_count") is None)):
        return [_finding("TABLE_COUNT_UNKNOWN", "content bytes / table count unknown; never zero-filled",
                         entry_id=eid, exit_class=2)], {}
    budget = depth_budget(meta, category=cat, light=light)
    pb, pw = prose_stats(report_section, seen)
    budget.update(prose_bytes=pb, prose_words=pw, entry_id=eid, light=light)
    if pb < budget["bytes_min"]:
        out.append(_finding("DEPTH_BYTES_BELOW_MIN", f"prose {pb} B < {budget['bytes_min']} B", entry_id=eid,
                            worker_id=worker_id, **{k: budget[k] for k in ("bytes_min", "tier")}))
    if pw < budget["words_min"]:
        out.append(_finding("DEPTH_WORDS_BELOW_MIN", f"prose {pw} words < {budget['words_min']}", entry_id=eid,
                            worker_id=worker_id, words_min=budget["words_min"]))
    if light:
        return out, budget

    depth = str(entry.get("read_depth") or "").upper()
    coverage = 0.0
    if text_path is not None:
        coverage, rf = receipt_coverage(receipt, eid, text_path)
        out.extend(rf)
    budget["coverage"] = coverage
    n_claims = _distinct_claims(entry)
    if n_claims < budget["claims_min"]:
        out.append(_finding("DEPTH_CLAIMS_BELOW_MIN", f"{n_claims} distinct claims < C_min {budget['claims_min']}",
                            entry_id=eid, worker_id=worker_id, tier=budget["tier"], coverage_complete=coverage >= 1.0,
                            category=cat))
    note_text = " ".join(_texts(entry.get("notes"))) + "\n" + (report_section or "")
    if depth == "FULL":
        if meta.get("is_abstract_or_error_wrapper"):
            out.append(_finding("FALSE_FULL_WRAPPER", f"FULL on wrapper source ({meta.get('wrapper_reason')})",
                                entry_id=eid, worker_id=worker_id))
        m = _SKIP_ADMISSION.search(note_text)
        if m:
            out.append(_finding("FALSE_FULL_SKIPPED", f"FULL but report admits {m.group(0)!r}", entry_id=eid,
                                worker_id=worker_id))
        if coverage < 1.0:
            out.append(_finding("FALSE_FULL_UNREAD", f"FULL but read receipt covers {coverage:.1%}", entry_id=eid,
                                worker_id=worker_id))
    elif depth == "PARTIAL":
        out.append(_finding("PARTIAL_ASSIGNED_FULL", "assigned full unit closed as PARTIAL", entry_id=eid,
                            worker_id=worker_id, severity="WARN"))
    else:
        out.append(_finding("READ_DEPTH_DIGEST", f"read_depth {depth or 'missing'} cannot close an assigned dive",
                            entry_id=eid, worker_id=worker_id))

    authors = [a for a in _as_list(entry.get("authors")) if str(a).strip()]
    if (meta.get("article") or {}).get("authors") and (not authors or [str(a).strip().lower() for a in authors] == ["unknown"]):
        out.append(_finding("AUTHORS_PLACEHOLDER", "authors missing/Unknown while sidecar lists authors",
                            entry_id=eid, worker_id=worker_id))

    anchors = [a for a in _as_list(entry.get("claim_anchors")) if isinstance(a, dict)]
    if budget["tier"] is not None and budget["tier"] >= 2 and cat == "paper" and anchors:
        total = meta.get("extracted_text_bytes") or meta.get("content_bytes") or 0
        offs = [a.get("char_offset", a.get("byte_offset")) for a in anchors]
        if all(isinstance(o, int) for o in offs) and total and all(o < 0.1 * total for o in offs):
            out.append(_finding("ABSTRACT_ONLY_ANCHORS", "all anchors land in the first 10% of a tier>=2 paper",
                                entry_id=eid, worker_id=worker_id))
        elif all(re.search(r"abstract", str(a.get("locator", "")), re.I) for a in anchors):
            out.append(_finding("ABSTRACT_ONLY_ANCHORS", "all anchors cite the abstract on a tier>=2 paper",
                                entry_id=eid, worker_id=worker_id))

    if entry.get("verification") == "dive-verified":
        if not meta.get("raw_sha256") or meta.get("synthesized_inline") or m_entry.get("anchored") is False:
            out.append(_finding("UNVERIFIED_PROMOTION", "unanchored custody cannot be dive-verified", entry_id=eid,
                                worker_id=worker_id))
        anchored_idx = {a.get("claim_index") for a in anchors}
        for rv in _as_list(entry.get("claim_reviews")):
            if isinstance(rv, dict) and rv.get("status") in ("CONFIRMED", "PARTIAL") and rv.get("claim_index") not in anchored_idx:
                out.append(_finding("ANCHOR_MISSING", "affirmative claim lacks an anchor", entry_id=eid,
                                    worker_id=worker_id, key=str(rv.get("claim_index"))))

    originals = m_entry.get("original_key_claims")
    if originals:
        reviewed = {r.get("claim_index") for r in _as_list(entry.get("claim_reviews"))
                    if isinstance(r, dict) and r.get("status") in CLAIM_REVIEW_STATUSES}
        missing = [i for i in range(len(originals)) if i not in reviewed]
        if missing:
            out.append(_finding("CLAIM_REVIEW_MISSING", f"original key_claims {missing} lack review rows",
                                entry_id=eid, worker_id=worker_id))

    if (meta.get("data_table_count") or 0) > 0:
        reviewed = {str(r.get("table_id")) for r in _as_list(entry.get("table_reviews"))
                    if isinstance(r, dict) and (r.get("conclusion") or r.get("excluded_scope"))}
        for t in meta.get("tables", []):
            if t.get("has_numeric_metrics") and str(t.get("id")) not in reviewed:
                out.append(_finding("TABLE_REVIEW_MISSING", f"quantitative table {t.get('id')} not reviewed",
                                    entry_id=eid, worker_id=worker_id, key=str(t.get("id"))))
    if (meta.get("result_figure_count") or 0) > 0:
        reviewed = {str(r.get("figure_id")) for r in _as_list(entry.get("figure_reviews"))
                    if isinstance(r, dict) and (r.get("conclusion") or r.get("excluded_scope"))}
        for f in meta.get("figures", []):
            if f.get("is_result_figure") and str(f.get("id")) not in reviewed:
                out.append(_finding("FIGURE_REVIEW_MISSING", f"result figure {f.get('id')} not reviewed",
                                    entry_id=eid, worker_id=worker_id, key=str(f.get("id"))))
    return out, budget


def check_worker_report_totals(worker_id: str, report_md: str, budgets: list[dict]) -> list[Finding]:
    need_b = sum(b.get("bytes_min", 0) for b in budgets)
    need_w = sum(b.get("words_min", 0) for b in budgets)
    got_b, got_w = prose_stats(report_md)
    if got_b < need_b or got_w < need_w:
        return [_finding("REPORT_TOTAL_BELOW_SUM", f"report prose {got_b} B/{got_w} w < summed minima "
                         f"{need_b} B/{need_w} w", worker_id=worker_id, need_bytes=need_b, need_words=need_w)]
    return []


# ----------------------------------------------------------------------------- negative claims

_NEG = r"(?:\bno\b|\bnot\b|\bwithout\b|\black(?:s|ing)?\b|\bmissing\b|\bnone\b|\babsent\b|\bunavailable\b|n/a|\bnever\b)"
_GAP = r"[^.;\n]{0,40}?"
_NEG_ARTIFACT = r"(?:\bno\b|\bwithout\b|\black(?:s|ing)?\b|\bmissing\b|\babsent\b|\bunavailable\b|\bunreleased\b|\bnever\b)"
_ARTIFACT_AFTER = (r"\s+(?:is|are|was|were|has|have)\s+(?:not|never)\s+(?:yet\s+)?(?:been\s+)?"
                   r"(?:released|available|public|provided|open-?sourced)")
_SUBJECTS = {
    "artifact": r"\b(?:code|repo(?:sitory|sitories|s)?|weights|checkpoints?|implementation)\b",
    "license": r"\blicen[cs]e[sd]?\b",
    "capability": r"\b(?:non-text|multi-?modal|vision|image|audio|speech|voice|stt|tts|asr|layer[- ]split|tensor[- ]split)\b",
    "metric": r"\b(?:(?:gpu|g4)[- ]?hours?|latency|throughput|tok(?:ens)?/s|memory|vram|hardware|benchmarks?|numbers|"
              r"measurements?|speed-?ups?|timings?)\b",
}
_NOT_YET = re.compile(r"not\s+yet|coming\s+soon|will\s+be\s+released|to\s+be\s+released|upon\s+(?:publication|acceptance)",
                      re.I)
_UNITS = {
    "time": re.compile(r"\b\d+(?:\.\d+)?\s?(?:ms|us|µs|μs|ns|sec|seconds)\b|\blatency\b[^.\n]{0,40}\d", re.I),
    "throughput": re.compile(r"\b\d+(?:\.\d+)?\s?(?:tok(?:ens)?/s|tokens per second)\b|\bthroughput\b[^.\n]{0,40}\d",
                             re.I),
    "memory": re.compile(r"\b\d+(?:\.\d+)?\s?(?:GB|GiB|MB|MiB)\b"),
    "gpu_hours": re.compile(r"\b(?:gpu|g4)[- ]?hours?\b|\b\d+(?:\.\d+)?\s?gpu-?h\b", re.I),
}
_HARDWARE = re.compile(r"\b(?:A100|H100|H200|B200|GB200|MI\d{3}X?|V100|L40S?|RTX\s?\d{4}|TPU(?:v\d+)?|GPUs?|EPYC|Xeon)\b")
_CAP_CLASSES = {
    "speech": {"speech", "audio", "voice", "stt", "tts", "asr", "whisper"},
    "vision": {"vision", "image", "multimodal_vision"},
    "layer_split": {"layer_split", "layer-split", "tensor_split", "tensor-split", "split"},
}


def negative_assertions(text: str, field: str = "") -> list[dict]:
    rows = []
    for sent in re.split(r"(?<=[.!?;])\s+|\n+", text or ""):
        for kind, subj in _SUBJECTS.items():
            pats = [(_NEG_ARTIFACT if kind == "artifact" else _NEG) + _GAP + "(" + subj + ")"]
            if kind == "artifact":
                pats.append("(" + subj + ")" + _ARTIFACT_AFTER)
            for m in (m for pat in pats for m in re.finditer(pat, sent, re.I)):
                span = m.group(0)
                scope = [s for s in ("own", "baseline", "public", "local", "evaluated", "measured", "snapshot")
                         if re.search(rf"\b{s}\b", sent, re.I)]
                rows.append({"kind": kind, "subject": m.group(1).lower(), "span": span, "sentence": sent.strip(),
                             "field": field, "scope": scope, "not_yet": bool(_NOT_YET.search(sent))})
    return rows


def _entry_text_fields(entry: dict) -> list[tuple[str, str]]:
    fields = []
    for key in ("key_claims", "claim_corrections", "corrections", "dive_corrections", "notes", "conclusion",
                "disposition_evidence", "decline_reasons", "mechanism_outcomes"):
        for t in _texts(entry.get(key)):
            fields.append((key, t))
    return fields


def _metric_class(subject: str) -> str:
    s = subject.lower()
    if "hour" in s:
        return "gpu_hours"
    if s.startswith("latency") or s.startswith("timing"):
        return "time"
    if s.startswith("throughput") or "/s" in s:
        return "throughput"
    if s in ("memory", "vram"):
        return "memory"
    return "general"


def check_negative_claims(entry: dict, report_text: str, meta: dict | None, capabilities: dict | None, *,
                          entry_id: str = "", source_text: str = "", expansion_rows: list | None = None,
                          worker_id: str = "") -> list[Finding]:
    eid = entry_id or str(entry.get("id") or "")
    meta = meta or {}
    out: list[Finding] = []
    fields = _entry_text_fields(entry) + [("report", report_text or "")]
    fields += [("expansion_decisions", t) for r in (expansion_rows or []) for t in _texts(r)]
    asserts = [a for f, t in fields for a in negative_assertions(t, f)]
    links = [lk for lk in meta.get("links", []) if isinstance(lk, dict)]
    gh = [lk for lk in links if _is_gh_hf(lk)]
    own = [lk for lk in gh if lk.get("relationship") in ("own", "unknown") and not _is_org_link(lk)]
    tables_text = " ".join(_texts([{k: t.get(k) for k in ("caption", "heading", "headers", "text_preview", "units_seen")}
                                   for t in meta.get("tables", [])]))
    fig_text = " ".join(_texts([{k: f.get(k) for k in ("caption", "alt")} for f in meta.get("figures", [])]))
    corpus = "\n".join([source_text or "", tables_text, fig_text])
    reviewed_t = {str(r.get("table_id")) for r in _as_list(entry.get("table_reviews")) if isinstance(r, dict)}
    reviewed_f = {str(r.get("figure_id")) for r in _as_list(entry.get("figure_reviews")) if isinstance(r, dict)}
    unreviewed_results = ([t.get("id") for t in meta.get("tables", []) if t.get("has_numeric_metrics")
                           and str(t.get("id")) not in reviewed_t]
                          + [f.get("id") for f in meta.get("figures", []) if f.get("is_result_figure")
                             and str(f.get("id")) not in reviewed_f])
    signals = [s for s in _as_list((meta.get("article") or {}).get("license_signals")) if isinstance(s, dict)]
    caps = [c for c in _as_list((capabilities or {}).get("capabilities")) if isinstance(c, dict)
            and str(c.get("state", "")).lower() in ("supported", "experimental", "planned")]
    seen_keys = set()

    def emit(rule, a, msg, severity="FAIL", **detail):
        key = f"{a['kind']}:{_norm(a['subject'])}:{_sha_text(a['sentence'])[:8]}"
        if (rule, key) in seen_keys:
            return
        seen_keys.add((rule, key))
        out.append(_finding(rule, msg, entry_id=eid, worker_id=worker_id, severity=severity, key=key,
                            assertion=a, **detail))

    for a in asserts:
        sent = a["sentence"]
        if a["kind"] == "artifact":
            anywhere = bool(re.search(r"\bany(?:where)?\b|\bno\s+(?:repo(?:sitory)?\s+)?(?:url|link|href)", sent, re.I))
            hits = gh if anywhere else own
            if not hits:
                continue
            if a["not_yet"]:
                emit("NEG_NOT_YET_PROMISE", a, "artifact promised 'not yet' while a candidate link exists",
                     severity="WARN", links=[lk.get("url") for lk in hits][:5])
            else:
                emit("NEG_ARTIFACT_CONTRADICTION", a, f"negative artifact claim contradicts {len(hits)} own/unknown "
                     "GH/HF link(s)", links=[lk.get("url") or lk.get("href") for lk in hits][:5])
        elif a["kind"] == "metric":
            cls = _metric_class(a["subject"])
            strong = []
            if cls == "general":
                strong = [str(x) for x in unreviewed_results]
                strong += [u for u, rx in _UNITS.items() if u != "gpu_hours" and rx.search(corpus)]
            elif _UNITS[cls].search(corpus):
                strong = [cls]
            if strong:
                emit("NEG_METRIC_CONTRADICTION", a, f"negative metric claim ({a['subject']}) contradicted by {strong[:4]}",
                     evidence=strong[:8])
            elif _HARDWARE.search(corpus) or unreviewed_results:
                emit("NEG_METRIC_CONTRADICTION", a, f"ambiguous: '{a['subject']}' absence vs hardware/result tokens; "
                     "needs a typed scope resolution", severity="WARN",
                     hardware=sorted(set(_HARDWARE.findall(corpus)))[:6])
        elif a["kind"] == "license":
            if re.search(r"unresolved|unknown|could\s+not\s+(?:be\s+)?(?:inspect|fetch|verif|determin)", sent, re.I):
                continue
            if not signals:
                continue
            code_scope = re.search(r"\b(?:code|software|repo(?:sitory)?|weights|model)\b", sent, re.I)
            paper_only = all(re.search(r"arxiv|paper|cc[- ]by|creative\s+commons", f"{s.get('channel')} {s.get('text')}",
                                       re.I) and not re.search(r"license_file|spdx|badge|LICENSE|COPYING|NOTICE",
                                                               str(s.get("channel")) + str(s.get("url")))
                             for s in signals)
            if code_scope and paper_only:
                continue
            emit("NEG_LICENSE_CONTRADICTION", a, f"negative license claim vs {len(signals)} license signal(s)",
                 signals=signals[:4])
        elif a["kind"] == "capability":
            subj = a["subject"].replace(" ", "-")
            if subj in ("non-text", "multimodal", "multi-modal"):
                wanted = {m for v in _CAP_CLASSES.values() for m in v} | {"multimodal", "non_text"}
            else:
                wanted = next((v for v in _CAP_CLASSES.values() if subj in v or subj.replace("-", "_") in v),
                              {subj, subj.replace("-", "_")})
            hits = [c["id"] for c in caps
                    if str(c.get("modality", "")).lower() in wanted
                    or wanted & {str(k).lower() for k in _as_list(c.get("keywords"))}]
            if hits:
                emit("NEG_CAPABILITY_CONTRADICTION", a, f"negative workload claim contradicts inventory {hits[:4]}",
                     capabilities=hits[:8])
    return out


# ----------------------------------------------------------------------------- disposition

_LEX_FORBIDDEN = [
    (re.compile(r"cuda[- ]only|nvidia[- ]only|ptx[- ]only", re.I), "cuda_only"),
    (re.compile(r"fp4[- ]only", re.I), "fp4_only"),
    (re.compile(r"no\s+native\s+fp4", re.I), "no_native_fp4"),
    (re.compile(r"wrong\s+(?:gpu|vendor|hardware)", re.I), "wrong_vendor"),
    (re.compile(r"\bno\s+(?:public\s+)?code\b", re.I), "no_code"),
    (re.compile(r"\bno\s+(?:\w+\s+)?port\b|needs?\s+(?:a\s+)?port", re.I), "no_port"),
    (re.compile(r"\bno\s+(?:open\s+)?weights\b", re.I), "no_weights"),
    (re.compile(r"\bon\s+hold\b|\bheld\s+(?:by|until|pending)\b", re.I), "hold"),
    (re.compile(r"unsafe\s+installer", re.I), "unsafe_installer"),
    (re.compile(r"needs?\s+(?:a\s+)?(?:new\s+)?kernel", re.I), "needs_kernel"),
    (re.compile(r"build\s+cost", re.I), "build_cost"),
    (re.compile(r"already\s+exists|already\s+(?:have|implemented)", re.I), "already_exists_unmapped"),
]
_NOISE = re.compile(r"below\s+(?:the\s+)?noise|port\s+negates\s+(?:the\s+)?benefit|within\s+noise", re.I)


def _is_terminal_decline(entry: dict) -> bool:
    disp = str(entry.get("terminal_disposition") or entry.get("disposition") or "").lower()
    return disp in ("decline", "declined") or str(entry.get("verdict", "")).lower() in ("not_applicable", "decline")


def _mapped_evidence(ev: Any) -> bool:
    return isinstance(ev, dict) and all(ev.get(k) for k in ("symbol", "revision")) and any(
        ev.get(k) for k in ("path", "test", "evidence_path", "evidence"))


def check_disposition_coverage(entry: dict, report_text: str, entry_id: str = "", *, worker_id: str = "") -> list[Finding]:
    eid = entry_id or str(entry.get("id") or "")
    out: list[Finding] = []
    rel = {str(entry.get("relevance", "")).lower(), str(entry.get("pre_downgrade_relevance", "")).lower()}
    important = bool(rel & {"high", "medium"}) or entry.get("verdict") == "adopt_patterns"
    outcomes = [o for o in _as_list(entry.get("mechanism_outcomes")) if isinstance(o, dict)]
    decline = _is_terminal_decline(entry)
    if important and decline:
        bad = [i for i, o in enumerate(outcomes) if o.get("outcome") not in MECHANISM_OUTCOMES
               or not o.get("target_consumer") or not o.get("evidence")]
        if not outcomes or bad:
            out.append(_finding("DISPOSITION_COVERAGE_MISSING", "high/medium decline needs mechanism_outcomes "
                                "{outcome, target_consumer, evidence} per mechanism", entry_id=eid,
                                worker_id=worker_id, bad_rows=bad))
    reasons = [str(r) for r in _as_list(entry.get("decline_reasons"))]
    for o in outcomes:
        if o.get("outcome") == "decline":
            rs = [str(r) for r in _as_list(o.get("reason_codes") or o.get("reason_code"))]
            if rs and set(rs) <= FORBIDDEN_SOLE_DECLINE_REASONS:
                out.append(_finding("BUILD_COST_NOT_CONSTRAINT", f"mechanism {o.get('mechanism')!r} declined only for "
                                    f"{rs}", entry_id=eid, worker_id=worker_id, key=_norm(o.get("mechanism"))[:40]))
        if o.get("outcome") == "covered" and not _mapped_evidence(o.get("evidence")):
            out.append(_finding("BUILD_COST_NOT_CONSTRAINT", f"'covered' {o.get('mechanism')!r} lacks "
                                "symbol+revision+evidence mapping (already_exists_unmapped)", entry_id=eid,
                                worker_id=worker_id, key="covered:" + _norm(o.get("mechanism"))[:40]))
    if decline and not reasons and not outcomes:
        text = " ".join(_texts(entry.get("notes")) + _texts(entry.get("conclusion")) + _texts(entry.get("disposition_evidence")))
        reasons = sorted({code for rx, code in _LEX_FORBIDDEN if rx.search(text)})
    if decline and reasons and set(reasons) <= FORBIDDEN_SOLE_DECLINE_REASONS:
        out.append(_finding("BUILD_COST_NOT_CONSTRAINT", f"terminal decline rests only on {reasons}", entry_id=eid,
                            worker_id=worker_id, key="entry"))
    text = " ".join(t for _, t in _entry_text_fields(entry)) + "\n" + (report_text or "")
    if _NOISE.search(text):
        evid = entry.get("noise_evidence") or entry.get("cost_evidence") or any(
            isinstance(o.get("evidence"), dict) and (o["evidence"].get("noise_evidence") or o["evidence"].get("cost_evidence"))
            for o in outcomes)
        if not evid:
            out.append(_finding("UNSUPPORTED_NOISE_CLAIM", "'below noise'/'port negates benefit' lacks matched "
                                "noise/cost evidence; restate as hypothesis", entry_id=eid, worker_id=worker_id))
    return out


# ----------------------------------------------------------------------------- expansion closure

def check_expansion_closure(manifest, sidecars, worker_outputs, session, *, decisions: list | None = None) -> list[Finding]:
    if isinstance(manifest, dict):
        manifest = manifest.get("entries", [])
    session = session or {}
    max_w = int(session.get("stage2b_max_waves", MAX_STAGE2B_WAVES))
    k = int(session.get("current_wave", session.get("wave", 0)))
    out: list[Finding] = []
    in_run = {normalize_candidate(e.get("url", "")) for e in manifest if e.get("url")}
    rows = list(decisions or []) + [d for o in (worker_outputs or {}).values()
                                    for d in _as_list(o.get("expansion_decisions")) if isinstance(d, dict)]
    by_cand: dict[str, dict] = {}
    for r in rows:
        c = r.get("normalized_id") or (normalize_candidate(r.get("candidate") or r.get("url") or ""))
        by_cand.setdefault(str(c), r)
    for w, o in (worker_outputs or {}).items():
        for e in o.get("entries", []):
            eid = str(e.get("id"))
            rel = {str(e.get("relevance", "")).lower(), str(e.get("pre_downgrade_relevance", "")).lower()}
            if not (e.get("verdict") in EXPANSION_ELIGIBLE_VERDICTS or rel & {"high", "medium"}):
                continue
            for lk in (sidecars or {}).get(eid, {}).get("links", []):
                if not isinstance(lk, dict) or not _is_gh_hf(lk) or _is_org_link(lk):
                    continue
                if lk.get("relationship") not in ("own", "unknown"):
                    continue
                cand = str(lk.get("normalized_id") or normalize_candidate(lk.get("url") or lk.get("href") or ""))
                if cand in in_run:
                    continue
                row = by_cand.get(cand)
                if row is None:
                    out.append(_finding("EXPANSION_UNRESOLVED", f"eligible {lk.get('relationship')} candidate {cand} has "
                                        f"no expansion decision (wave {k}/{max_w})", entry_id=eid, worker_id=w, key=cand))
                    continue
                miss = [f for f in ("from_entry", "relationship", "decision") if not row.get(f)]
                if not isinstance(row.get("discovered_wave"), int):
                    miss.append("discovered_wave")
                dec = row.get("decision")
                if dec == "expand":
                    tw = row.get("target_wave")
                    if not row.get("target_entry") and not isinstance(tw, int):
                        miss.append("target_entry|target_wave")
                    if isinstance(tw, int) and tw > max_w:
                        miss.append(f"target_wave {tw} > stage2b_max_waves {max_w}")
                elif dec == "skip":
                    if row.get("skip_reason") not in VALID_SKIP_REASONS:
                        miss.append(f"skip_reason {row.get('skip_reason')!r}")
                    miss += [f for f in ("predicate", "expected", "recheck_condition", "evidence_locator") if not row.get(f)]
                else:
                    miss.append("decision must be expand|skip")
                if miss:
                    out.append(_finding("EXPANSION_DECISION_INVALID", f"{cand}: {miss}", entry_id=eid, worker_id=w,
                                        key=cand))
                elif dec == "skip" and row["skip_reason"] == "wave_cap_reached":
                    if k < max_w:
                        out.append(_finding("EXPANSION_SKIP_INVALID", f"{cand}: wave_cap_reached at wave {k} < {max_w}",
                                            entry_id=eid, worker_id=w, key=cand))
                    else:
                        out.append(_finding("EXPANSION_WAVE_CAP", f"{cand}: bounded closure at wave cap {max_w}; "
                                            "unexpanded artifact excluded from proof", entry_id=eid, worker_id=w,
                                            key=cand, severity="WARN"))
    return out


# ----------------------------------------------------------------------------- waivers

_WAIVER_FIELDS = ("issue_id", "rule_id", "entry_id", "source_sha256", "scope", "reason_code", "evidence",
                  "excluded_claim_indices", "resolution_predicate", "recheck_condition")


def check_waivers(findings: list[Finding], waivers: list, *, run_dir=None, metas: dict | None = None) -> list[Finding]:
    """Apply validated waivers in place; return new WAIVER_* findings."""
    out: list[Finding] = []
    by_issue = {f.issue_id: f for f in findings}
    base = Path(run_dir) if run_dir else Path(".")
    for i, w in enumerate(waivers or []):
        wid = str(w.get("issue_id")) if isinstance(w, dict) else f"#{i}"
        if not isinstance(w, dict) or any(k not in w for k in _WAIVER_FIELDS):
            out.append(_finding("WAIVER_INVALID", f"waiver {wid} missing fields", key=wid))
            continue
        f = by_issue.get(w["issue_id"])
        if f is None or f.rule_id != w["rule_id"] or (f.entry_id or "") != (w.get("entry_id") or ""):
            out.append(_finding("WAIVER_INVALID", f"waiver {wid} not bound to a current finding", key=wid))
            continue
        if f.rule_id in HARD_FAIL_RULES or f.rule_id not in WAIVABLE_REASONS:
            out.append(_finding("WAIVER_UNWAIVABLE", f"{f.rule_id} is a hard failure; repair and rerun",
                                entry_id=f.entry_id, key=wid))
            continue
        problems = []
        if w["reason_code"] not in WAIVABLE_REASONS[f.rule_id]:
            problems.append(f"reason_code {w['reason_code']!r} not valid for {f.rule_id}")
        meta_sha = (metas or {}).get(f.entry_id, {}).get("raw_sha256")
        if not HEX64.match(str(w["source_sha256"])) or (meta_sha and w["source_sha256"] != meta_sha):
            problems.append("source_sha256 does not bind the current source")
        if not str(w["scope"]).strip() or not str(w["resolution_predicate"]).strip() or not str(w["recheck_condition"]).strip():
            problems.append("scope/resolution_predicate/recheck_condition must be non-empty")
        if not isinstance(w["excluded_claim_indices"], list):
            problems.append("excluded_claim_indices must be a list")
        evs = w["evidence"] if isinstance(w["evidence"], list) else []
        if not evs:
            problems.append("evidence[] required")
        for ev in evs:
            try:
                p = Path(ev["path"])
                p = p if p.is_absolute() else base / p
                data = p.read_bytes()
                if _sha_bytes(data) != ev["sha256"]:
                    problems.append(f"evidence {ev['path']} sha256 mismatch")
                elif not ev.get("locator") or str(ev.get("expected", "")) not in data.decode("utf-8", "replace") \
                        or not str(ev.get("expected", "")).strip():
                    problems.append(f"evidence {ev['path']} expected text not found at locator")
            except (KeyError, TypeError, OSError) as exc:
                problems.append(f"evidence unreadable: {exc}")
        if f.rule_id == "DEPTH_CLAIMS_BELOW_MIN" and not (f.detail.get("tier") == 0 and f.detail.get("coverage_complete")):
            problems.append("short-source waiver needs a tier-0 source with a 100% read receipt")
        if f.rule_id == "VERSION_UNRESOLVED" and not f.detail.get("no_claim_promotion"):
            problems.append("unresolved-version waiver requires no claim promotion")
        if problems:
            out.append(_finding("WAIVER_INVALID", "; ".join(problems), entry_id=f.entry_id, key=wid))
            continue
        f.waived, f.waiver_issue = True, wid
    return out


# ----------------------------------------------------------------------------- anchors

def check_anchors_for_entries(entries: list[dict]) -> list[Finding]:
    """Call validate_intake.check_anchors and reject unknown/unavailable custody for affirmative claims."""
    spec = importlib.util.spec_from_file_location("validate_intake", _HERE.parent / "validate_intake.py")
    vi = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(vi)
    findings, _ = vi.check_anchors(entries)
    out = []
    for fd in findings:
        if fd.get("verdict") != "verified":
            out.append(_finding("ANCHOR_UNVERIFIED", f"anchor {fd['index']}: {fd['verdict']} {fd.get('detail', '')}",
                                entry_id=str(fd["entry"]), key=str(fd["index"])))
    return out


# ----------------------------------------------------------------------------- orchestration

def _exit_code(findings: list[Finding]) -> int:
    classes = {f.exit_class if f.severity == "FAIL" else max(f.exit_class, 1)
               for f in findings if not f.waived and f.severity in ("FAIL", "WARN")}
    for c in (2, 3, 1):
        if c in classes:
            return c
    return 0


def policy_digest() -> str:
    policy = {k: sorted(v) if isinstance(v, (set, frozenset)) else v for k, v in {
        "POLICY_VERSION": POLICY_VERSION, "MAX_FULL_PAPERS": MAX_FULL_PAPERS,
        "MAX_FULL_SOURCE_UNITS": MAX_FULL_SOURCE_UNITS, "MAX_LIGHT_REENCOUNTERS": MAX_LIGHT_REENCOUNTERS,
        "MAX_STAGE2B_WAVES": MAX_STAGE2B_WAVES, "OPUS_MAX_TURNS": OPUS_MAX_TURNS,
        "SIZE_TIER_BYTE_CUTOFFS": list(SIZE_TIER_BYTE_CUTOFFS), "ALLOWED_MODELS": ALLOWED_MODELS,
        "ALLOWED_EFFORTS": ALLOWED_EFFORTS, "VALID_SKIP_REASONS": VALID_SKIP_REASONS,
        "FORBIDDEN_SOLE_DECLINE_REASONS": FORBIDDEN_SOLE_DECLINE_REASONS, "HARD_FAIL_RULES": HARD_FAIL_RULES,
    }.items()}
    policy["WAIVABLE_REASONS"] = {k: sorted(v) for k, v in WAIVABLE_REASONS.items()}
    policy["module_sha256"] = _sha_file(_HERE)
    return _sha_text(json.dumps(policy, sort_keys=True))


def run_audit(run_dir, *, worker_id: str | None = None, inventory_path=None, prior_index_path=None,
              verify_anchors: bool = False, verify_capability_hashes: bool = False,
              strict_capability_hashes: bool = False) -> dict:
    run_dir = Path(run_dir)
    # 1. inputs
    inputs, findings = load_and_verify_inputs(run_dir, worker_id=worker_id, inventory_path=inventory_path,
                                              prior_index_path=prior_index_path,
                                              verify_capability_hashes=verify_capability_hashes,
                                              strict_capability_hashes=strict_capability_hashes)
    budgets: dict[str, list[dict]] = {}
    if inputs is not None:
        # 2. worker contract
        for w, rec in inputs.dispatch.items():
            rec = {**rec, "worker_id": rec.get("worker_id") or w}
            findings += check_worker_contract(rec, inputs.manifest, phase="post", run_dir=run_dir, metas=inputs.metas)
        # 3. re-encounters
        rf, mandatory = check_reencounters(inputs.manifest, inputs.prior_index, inputs.metas, inputs.outputs,
                                           reads=inputs.reads, texts=inputs.texts)
        findings += rf
        sections = {w: split_report_sections(inputs.reports.get(w, ""),
                                             [str(e.get("id")) for e in inputs.manifest if _entry_worker(e) == w])
                    for w in inputs.outputs}
        out_by = {w: {str(e.get("id")): e for e in o.get("entries", []) if isinstance(e, dict)}
                  for w, o in inputs.outputs.items()}
        # 4. depth budget (manifest-driven: every assigned id must be present)
        for w, o in inputs.outputs.items():
            seen: set[str] = set()
            notes_ids = {str(n.get("id")) for n in _as_list(o.get("reencounter_notes")) if isinstance(n, dict)}
            for me in [e for e in inputs.manifest if _entry_worker(e) == w]:
                eid = str(me["id"])
                light = _assigned_depth(me) == "LIGHT" and eid not in mandatory
                entry = out_by[w].get(eid)
                if entry is None and not (light and eid in notes_ids):
                    findings.append(_finding("OUTPUT_ENTRY_MISSING", "assigned id absent from worker output",
                                             entry_id=eid, worker_id=w))
                    continue
                if light and eid not in notes_ids:
                    findings.append(_finding("REENCOUNTER_NOTE_MISSING", "light re-encounter has no note row",
                                             entry_id=eid, worker_id=w))
                if eid not in inputs.metas:
                    continue  # SIDECAR_* already reported
                ff, budget = check_depth_budget(entry or {"id": eid}, inputs.metas[eid], inputs.reads.get(w),
                                                sections[w].get(eid, ""), manifest_entry=me,
                                                text_path=inputs.texts.get(eid), mandatory_reread=eid in mandatory,
                                                worker_id=w, seen=seen)
                findings += ff
                if budget:
                    budgets.setdefault(w, []).append(budget)
            findings += check_worker_report_totals(w, inputs.reports.get(w, ""), budgets.get(w, []))
        # 5/6. negative claims and disposition
        for w, o in inputs.outputs.items():
            for e in o.get("entries", []):
                if not isinstance(e, dict):
                    continue
                eid = str(e.get("id"))
                tp = inputs.texts.get(eid)
                src = tp.read_text(encoding="utf-8", errors="replace") if tp else ""
                exp_rows = [r for r in inputs.expansion_decisions if str(r.get("from_entry")) == eid]
                findings += check_negative_claims(e, sections[w].get(eid, ""), inputs.metas.get(eid),
                                                  inputs.capabilities, entry_id=eid, source_text=src,
                                                  expansion_rows=exp_rows, worker_id=w)
                findings += check_disposition_coverage(e, sections[w].get(eid, ""), eid, worker_id=w)
        # 7. expansion closure
        findings += check_expansion_closure(inputs.manifest, inputs.metas, inputs.outputs, inputs.session,
                                            decisions=inputs.run_decisions)
        if verify_anchors:
            ents = [e for o in inputs.outputs.values() for e in o.get("entries", []) if e.get("claim_anchors")]
            findings += check_anchors_for_entries(ents)
        # 8. waivers
        findings += check_waivers(findings, inputs.waivers, run_dir=run_dir, metas=inputs.metas)
    code = _exit_code(findings)
    waived = any(f.waived for f in findings)
    status = {0: "WARN_WITH_WAIVER" if waived else "PASS", 1: "FAIL", 2: "INPUT_ERROR", 3: "EXECUTION_FAILURE"}[code]
    report = {
        "policy_version": POLICY_VERSION, "policy_digest": policy_digest(), "status": status, "exit_code": code,
        "run_dir": str(run_dir.resolve()), "worker_id": worker_id,
        "inputs": {"inventory_path": inputs.inventory_path if inputs else "",
                   "prior_index_path": inputs.prior_index_path if inputs else ""},
        "input_digests": dict(sorted((inputs.input_digests if inputs else {}).items())),
        "budgets": budgets, "findings": [f.to_dict() for f in findings],
        "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
    }
    report["report_sha256"] = _sha_text(json.dumps(report, sort_keys=True))
    return report


def _write_report(report: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def require_stage2_quality(run_dir, *, out_report=None, inventory_path=None, prior_index_path=None,
                           verify_anchors: bool = False, write: bool = True,
                           verify_capability_hashes: bool = False, strict_capability_hashes: bool = False) -> dict:
    """Re-run every check from current inputs (never trusts a stale green file).

    Writes ``quality-report.json`` (unless write=False) and returns the report when exit 0;
    otherwise raises Stage2QualityError carrying ``.exit_code`` and ``.report``.
    With write=True the resolved inventory is first copied byte-exact to a sibling
    ``stack_capabilities.snapshot.yaml`` and the audit runs against that snapshot, so the
    receipt stays verifiable after the live inventory moves on.
    """
    out = Path(out_report) if out_report else Path(run_dir) / "quality-report.json"
    snap_meta: dict = {}
    if write:
        _, src = _resolve_inventory(Path(run_dir), inventory_path)
        if src is not None:
            data = src.read_bytes()
            snap = out.parent / INVENTORY_SNAPSHOT_NAME
            snap.parent.mkdir(parents=True, exist_ok=True)
            tmp = snap.with_suffix(snap.suffix + ".tmp")
            tmp.write_bytes(data)
            os.replace(tmp, snap)
            inventory_path = snap
            snap_meta = {"inventory_snapshot": INVENTORY_SNAPSHOT_NAME, "inventory_sha256": _sha_bytes(data),
                         "inventory_source": str(src.resolve())}
    report = run_audit(run_dir, inventory_path=inventory_path, prior_index_path=prior_index_path,
                       verify_anchors=verify_anchors, verify_capability_hashes=verify_capability_hashes,
                       strict_capability_hashes=strict_capability_hashes)
    if snap_meta:
        report["inputs"].update(snap_meta)
        report["input_digests"]["inventory"] = snap_meta["inventory_sha256"]
        report["report_sha256"] = _sha_text(json.dumps({k: v for k, v in report.items() if k != "report_sha256"},
                                                       sort_keys=True))
    if write:
        _write_report(report, out)
    if report["exit_code"] != 0:
        raise Stage2QualityError(report)
    return report


def verify_quality_receipt(report_path, expected_sha256: str | None = None, *, run_dir=None) -> list[str]:
    """For plan/session binding: check the receipt digest and that current inputs still pass identically."""
    errs: list[str] = []
    p = Path(report_path)
    try:
        data = p.read_bytes()
        old = json.loads(data)
    except (OSError, ValueError) as exc:
        return [f"stage2 quality report unreadable: {exc}"]
    if expected_sha256 and _sha_bytes(data) != expected_sha256:
        errs.append("stage2_quality_sha256 does not match the quality report on disk")
    if old.get("exit_code") != 0 or old.get("policy_version") != POLICY_VERSION:
        errs.append(f"stage2 quality report is not green under {POLICY_VERSION}")
    inp = old.get("inputs") or {}
    inv = inp.get("inventory_path") or None  # legacy receipts: re-audit against the recorded path
    if inp.get("inventory_snapshot"):
        snap = p.parent / str(inp["inventory_snapshot"])
        if not snap.is_file():
            return errs + ["stage2 quality inventory snapshot missing"]
        want = inp.get("inventory_sha256") or (old.get("input_digests") or {}).get("inventory")
        if _sha_file(snap) != want:
            return errs + ["stage2 quality inventory snapshot tampered"]
        inv = snap
    rd = run_dir or old.get("run_dir")
    if rd and Path(rd).exists():
        try:
            new = require_stage2_quality(rd, inventory_path=inv,
                                         prior_index_path=inp.get("prior_index_path") or None, write=False)
            if new["input_digests"] != old.get("input_digests") or new["policy_digest"] != old.get("policy_digest"):
                errs.append("stage2 inputs or policy changed since the quality receipt; rerun the gate")
        except Stage2QualityError as exc:
            errs.append(f"stage2 quality revalidation failed (exit {exc.exit_code}): {exc}")
    return errs


# ----------------------------------------------------------------------------- CLI

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check-dispatch", type=Path, help="pre-launch gate on a dispatch receipt")
    ap.add_argument("--manifest", type=Path)
    ap.add_argument("--worker")
    ap.add_argument("--run-dir", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--prior-index", type=Path)
    ap.add_argument("--inventory", type=Path)
    ap.add_argument("--verify-anchors", action="store_true")
    ap.add_argument("--verify-capabilities", action="store_true",
                    help="check capability files contain symbol_or_config (hash only for check_mode: hash)")
    ap.add_argument("--strict-capability-hashes", action="store_true",
                    help="with --verify-capabilities: also require whole-file source_sha256 equality")
    ap.add_argument("--refresh-capabilities", action="store_true",
                    help="opt-in: rewrite consumer_revisions/source_sha256 in --inventory (default live yaml)")
    ap.add_argument("--read-batch", type=Path)
    ap.add_argument("--receipt", type=Path)
    ap.add_argument("--entry")
    ap.add_argument("--chunk-chars", type=int, default=MAX_READ_CHUNK_CHARS)
    ap.add_argument("--start-char", type=int, default=0)
    ap.add_argument("--all", action="store_true")
    try:
        args = ap.parse_args(argv)
    except SystemExit as exc:
        return 2 if exc.code else 0
    try:
        if args.refresh_capabilities:
            changed, missing = refresh_capabilities(args.inventory or DEFAULT_INVENTORY)
            print(json.dumps({"updated": changed, "missing": missing}, indent=2))
            return 2 if missing else 0
        if args.read_batch:
            if not (args.receipt and args.worker and args.entry):
                print("--read-batch needs --receipt --worker --entry", file=sys.stderr)
                return 2
            chunks = read_sources_batch(args.read_batch, args.receipt, worker_id=args.worker, entry_id=args.entry,
                                        start_char=args.start_char, chunk_chars=args.chunk_chars, all_chunks=args.all)
            for c in chunks:
                print(f"=== CHUNK {c['chunk_index']} chars {c['start_char']}-{c['end_char']}/{c['total_chars']} "
                      f"sha256={c['chunk_sha256'][:16]} ===")
                print(c["text"])
            last = chunks[-1]
            print(f"=== {'COMPLETE' if last['end_char'] >= last['total_chars'] else 'NEXT --start-char ' + str(last['end_char'])} ===")
            return 0
        if args.check_dispatch:
            if not args.manifest:
                print("--check-dispatch needs --manifest", file=sys.stderr)
                return 2
            rec = _strict_json(args.check_dispatch)
            man = _strict_json(args.manifest)
            if not isinstance(rec, dict) or not isinstance(man.get("entries") if isinstance(man, dict) else man, list):
                print("malformed dispatch/manifest", file=sys.stderr)
                return 2
            ff = check_worker_contract(rec, man, phase="pre")
            code = _exit_code(ff)
            print(json.dumps({"policy_version": POLICY_VERSION, "phase": "pre", "exit_code": code,
                              "findings": [f.to_dict() for f in ff]}, indent=2))
            return code
        if not args.run_dir:
            ap.print_usage(sys.stderr)
            return 2
        if args.worker:
            report = run_audit(args.run_dir, worker_id=args.worker, inventory_path=args.inventory,
                               prior_index_path=args.prior_index, verify_anchors=args.verify_anchors,
                               verify_capability_hashes=args.verify_capabilities,
                               strict_capability_hashes=args.strict_capability_hashes)
            _write_report(report, args.out or args.run_dir / "receipts" / f"{args.worker}_quality.json")
        else:
            try:  # full-run receipts carry the archived inventory snapshot
                report = require_stage2_quality(args.run_dir, out_report=args.out, inventory_path=args.inventory,
                                                prior_index_path=args.prior_index, verify_anchors=args.verify_anchors,
                                                verify_capability_hashes=args.verify_capabilities,
                                                strict_capability_hashes=args.strict_capability_hashes)
            except Stage2QualityError as exc:
                report = exc.report
    except (OSError, ValueError) as exc:
        print(f"INPUT ERROR: {exc}", file=sys.stderr)
        return 2
    for f in report["findings"]:
        if f["severity"] != "INFO":
            tag = "WAIVED" if f["waived"] else f["severity"]
            print(f"{tag} [{f['exit_class']}] {f['rule_id']} {f['entry_id'] or f['worker_id'] or '-'}: {f['message']}")
    print(f"{report['status']} exit={report['exit_code']} policy={POLICY_VERSION} report_sha256={report['report_sha256'][:16]}")
    return report["exit_code"]


if __name__ == "__main__":
    raise SystemExit(main())
