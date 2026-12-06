"""PR1b: locate cited claims in their sources by machine, and record what was found honestly.

Measured motivation (2026-08-10): 667 entries are cited by active handoffs and design docs and
**5** are anchored, so a conjunctive `Verified/Anchored` policy is satisfied by almost nothing. Hand
-anchoring 2,994 claims was never going to happen; the operator ratified `T2 MachineLocated` to
receive the machine-found ones instead.

WHAT THIS IS NOT. It does not read the paper and decide the passage supports the claim — that is
the act `T3 Anchored` records, and no amount of string matching performs it. It finds a span whose
wording overlaps the claim's distinctive terms, pins it with `quote_sha256`, and stamps
`located_by: machine` so the grade caps below a human anchor no matter how complete the record is.

The matcher is deliberately conservative in one direction: it would rather return nothing than
return a plausible wrong span. A missing anchor costs recall and is recoverable on a later run; a
confident wrong anchor is a fabricated citation with a hash on it, which is the exact failure this
whole program was created over.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))

from canonical import normalized_quote  # noqa: E402
from raw_anchor_store import (  # noqa: E402
    ArtifactUnavailable,
    read_raw_bytes,
    store_raw_bytes,
    validate_artifact_metadata,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
INDEX = REPO_ROOT / "research" / "intake_index.yaml"

# A span must clear ALL of these to be recorded. They are tuned to refuse, not to reach.
MIN_DISTINCTIVE_TERMS = 3      # shared rare terms between claim and span
MIN_COVERAGE = 0.45            # fraction of the claim's distinctive terms present in the span
MIN_MARGIN = 1.30              # best span must beat the runner-up by this factor
# A claim carrying magnitudes must find at least one of them in the span. Added after the
# first real run anchored a WER figure to a sentence that only NAMED the metric, and a
# token-reduction claim to a sentence whose numbers contradicted it.
MAX_SPAN_CHARS = 600
EXTRACTOR_ID = "vidya/machine_anchor-html-text/v1"
SUPPORTED_MEDIA_TYPES = frozenset({"text/html", "application/xhtml+xml", "text/plain"})

_STOP = frozenset("""
a an the and or but of to in on for with by from as at is are was were be been being it its this
that these those we they our their can could may might will would should must not no than then
we present our results show paper method approach using used use new novel propose proposed
""".split())

_TOKEN = re.compile(r"[a-z0-9][a-z0-9._+-]*")
_SENT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9])")


def terms(text: str) -> set[str]:
    return {t for t in _TOKEN.findall(text.lower()) if t not in _STOP and len(t) > 2}


def _extract_text(raw: bytes, media_type: str) -> str:
    """Decode one supported response using the versioned anchor extractor."""
    if media_type not in SUPPORTED_MEDIA_TYPES:
        raise ArtifactUnavailable(f"unsupported source media type: {media_type}")
    source = raw.decode("utf-8", errors="strict")
    if media_type in {"text/html", "application/xhtml+xml"}:
        source = re.sub(r"(?is)<(script|style).*?</\1>", " ", source)
        source = re.sub(r"(?s)<[^>]+>", " ", source)
        source = (source.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
                        .replace("&quot;", '"').replace("&#39;", "'").replace("&nbsp;", " "))
    return re.sub(r"\s+", " ", source).strip()


_EXTRACT_CACHE: dict[tuple[str, str], str] = {}
_EXTRACT_CACHE_MAX = 512


def _extract_text_cached(raw: bytes, media_type: str) -> str:
    """Memoise `_extract_text` by (raw digest, media type).

    Many anchors share one retained artifact, and a full-index anchor check re-extracted the same
    page once per anchor. The cache wraps the extractor instead of decorating it, because the
    extractor's own source text is part of `_extractor_sha256()`; decorating it would change every
    retained artifact's extractor identity.
    """
    key = (hashlib.sha256(raw).hexdigest(), media_type)
    hit = _EXTRACT_CACHE.get(key)
    if hit is None:
        hit = _extract_text(raw, media_type)
        if len(_EXTRACT_CACHE) >= _EXTRACT_CACHE_MAX:
            _EXTRACT_CACHE.clear()
        _EXTRACT_CACHE[key] = hit
    return hit


def _extractor_sha256() -> str:
    import inspect
    identity = "\0".join((
        EXTRACTOR_ID,
        inspect.getsource(_extract_text),
        "\n".join(sorted(SUPPORTED_MEDIA_TYPES)),
    ))
    return hashlib.sha256(identity.encode("utf-8")).hexdigest()


def _arxiv_locator(url: str) -> tuple[bool, str | None]:
    """Return exact arXiv host/path identity without matching query or host substrings."""
    try:
        parsed = urlsplit(url)
    except ValueError:
        return False, None
    if parsed.hostname not in {"arxiv.org", "www.arxiv.org"}:
        return False, None
    match = re.fullmatch(r"/(?:abs|pdf|html)/([A-Za-z0-9.-]+(?:/[A-Za-z0-9.-]+)?)(?:\.pdf)?", parsed.path, re.I)
    if not match:
        return True, None
    identifier = re.sub(r"\.pdf$", "", match.group(1), flags=re.I)
    return True, identifier if re.search(r"v\d+$", identifier, re.I) else None


def _versioned_arxiv_id(url: str) -> str | None:
    return _arxiv_locator(url)[1]


def fetch_document(url: str, *, timeout: int = 45) -> tuple[str | None, dict | None]:
    """Fetch once, hash and extract the same bytes, and retain them when configured.

    `None` artifact metadata means the text may be useful for discovery but cannot
    support a source-verification warrant.
    """
    is_arxiv, entry_version = _arxiv_locator(url)
    if is_arxiv and entry_version is None:
        # An unversioned alias may resolve to a different revision between reads.
        return None, None
    fetch_url = (f"https://arxiv.org/html/{entry_version}" if entry_version else url)
    try:
        req = urllib.request.Request(fetch_url, headers={"User-Agent": "epyc-vidya-anchor/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as response:
            raw = response.read(20 * 1024 * 1024 + 1)
            if len(raw) > 20 * 1024 * 1024:
                return None, None
            effective_url = response.geturl()
            if not response.headers.get("Content-Type"):
                return None, None
            media_type = str(response.headers.get_content_type()).lower()
    except (urllib.error.URLError, TimeoutError, OSError):
        return None, None
    try:
        text = _extract_text(raw, media_type)
    except (ArtifactUnavailable, UnicodeError):
        return None, None
    if len(text) <= 400:
        return None, None

    artifact = None
    if media_type in SUPPORTED_MEDIA_TYPES:
        effective_version = _versioned_arxiv_id(effective_url)
        if is_arxiv and effective_version != entry_version:
            return text, None
        raw_digest = hashlib.sha256(raw).hexdigest()
        try:
            artifact = store_raw_bytes(
                raw,
                {
                    "entry_url": url,
                    "requested_url": fetch_url,
                    "effective_url": effective_url,
                    "retrieved_at_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
                    "media_type": media_type,
                    "extractor_id": EXTRACTOR_ID,
                    "extractor_sha256": _extractor_sha256(),
                },
            )
        except ArtifactUnavailable:
            artifact = None
        if artifact and artifact["raw_sha256"] != raw_digest:
            return text, None
    return text, artifact


def fetch_text(url: str, *, timeout: int = 45) -> str | None:
    """Compatibility wrapper; source verification requires `fetch_document` metadata."""
    text, _artifact = fetch_document(url, timeout=timeout)
    return text


def verify_source_anchor(
    anchor: dict,
    *,
    entry_url: str | None = None,
    claim: str | None = None,
) -> tuple[bool, str]:
    """Re-find a quote from retained bytes and, when supplied, check claim magnitudes.

    This reuses `numeric_agreement`: a claim with numbers passes if any one claim magnitude
    appears in the quote. That is only a mismatch refusal, not full numeric or semantic entailment.
    """
    artifact = anchor.get("source_artifact") if isinstance(anchor, dict) else None
    if not isinstance(artifact, dict):
        return False, "unknown: original artifact metadata absent"
    try:
        validate_artifact_metadata(artifact)
        if entry_url is not None and artifact.get("entry_url") != entry_url:
            raise ArtifactUnavailable("entry URL does not match retained source metadata")
        arxiv_locators = [
            _arxiv_locator(artifact.get(key, ""))
            for key in ("entry_url", "requested_url", "effective_url")
        ]
        if any(is_arxiv for is_arxiv, _identifier in arxiv_locators) and (
            not all(is_arxiv for is_arxiv, _identifier in arxiv_locators)
            or any(identifier is None for _is_arxiv, identifier in arxiv_locators)
            or len({identifier for _is_arxiv, identifier in arxiv_locators}) != 1
        ):
            raise ArtifactUnavailable("arXiv source revision is not consistently version-pinned")
        if artifact.get("extractor_id") != EXTRACTOR_ID or artifact.get("extractor_sha256") != _extractor_sha256():
            raise ArtifactUnavailable("extractor identity does not match this verifier")
        if anchor.get("source_revision") != artifact.get("effective_url"):
            raise ArtifactUnavailable("anchor source revision disagrees with effective URL")
        raw = read_raw_bytes(artifact)
        document = _extract_text_cached(raw, artifact["media_type"])
        quote = anchor.get("quote")
        if not isinstance(quote, str) or not quote or quote not in document:
            raise ArtifactUnavailable("quoted span is absent from the extracted original")
        if hashlib.sha256(normalized_quote(quote).encode("utf-8")).hexdigest() != anchor.get("quote_sha256"):
            raise ArtifactUnavailable("normalized quote digest does not match")
        if claim is not None:
            if not isinstance(claim, str) or not numeric_agreement(claim, quote):
                raise ArtifactUnavailable("claim magnitudes are not supported by the verified quote")
    except (ArtifactUnavailable, OSError, UnicodeError, TypeError, ValueError) as exc:
        return False, f"unknown: {exc}"
    return True, "verified"


# Bare years are dates, not magnitudes, and matching on "2024" would anchor half the corpus to a
# citation line.
# `(?<![A-Za-z]-)` keeps benchmark and model names out: MATH-500, Qwen3-14B and GPT-4 carry digits
# that are IDENTIFIERS, not measurements. Without it the guard passed a contradicting span because
# claim and span both said "MATH-500" — a shared name reading as a shared number, which is exactly
# the kind of near-miss the guard exists to catch.
_NUM = re.compile(r"(?<![\w.])(?<![A-Za-z]-)(\d+(?:\.\d+)?)\s*(%|x\b|k\b|b\b|pp\b|points?\b)?", re.I)
_YEARISH = re.compile(r"^(19|20|21|22|23|24|25|26)\d\d$")


def magnitudes(text: str) -> set[str]:
    """Numbers that carry meaning in a claim, normalized so 8.0 and 8 agree."""
    out = set()
    for val, _unit in _NUM.findall(text):
        if _YEARISH.match(val):
            continue
        norm = val.rstrip("0").rstrip(".") if "." in val else val
        out.add(norm)
    return out


def numeric_agreement(claim: str, span: str) -> bool:
    """True unless the claim's magnitudes are absent from, or contradicted by, the span.

    A claim with no magnitudes is unaffected. A claim WITH magnitudes needs at least one of them
    present verbatim: a span carrying only different numbers is not a weaker match, it is evidence
    the claim is somewhere else — or wrong.
    """
    want = magnitudes(claim)
    if not want:
        return True
    return bool(want & magnitudes(span))


def best_span(claim: str, document: str) -> dict | None:
    """The single best-matching sentence-span, or None when nothing clears the bars."""
    claim_terms = terms(claim)
    if len(claim_terms) < MIN_DISTINCTIVE_TERMS:
        return None                       # the claim itself is too generic to anchor safely

    sentences = [s.strip() for s in _SENT.split(document) if 40 <= len(s.strip()) <= MAX_SPAN_CHARS]
    if not sentences:
        return None

    scored = []
    for sent in sentences:
        shared = claim_terms & terms(sent)
        if len(shared) < MIN_DISTINCTIVE_TERMS:
            continue
        if not numeric_agreement(claim, sent):
            continue          # the span lacks the claim's numbers, or carries different ones
        coverage = len(shared) / len(claim_terms)
        scored.append((coverage, len(shared), sent))
    if not scored:
        return None

    scored.sort(key=lambda x: (-x[0], -x[1]))
    coverage, n_shared, sent = scored[0]
    if coverage < MIN_COVERAGE:
        return None
    # Margin: an ambiguous best match is not a match. Two sentences that fit equally well mean the
    # claim is paraphrased across the paper, and picking one would assert a location nobody chose.
    if len(scored) > 1 and scored[1][0] > 0 and coverage / scored[1][0] < MIN_MARGIN:
        return None

    return {
        "quote": sent,
        "coverage": round(coverage, 3),
        "shared_terms": n_shared,
        "quote_sha256": hashlib.sha256(normalized_quote(sent).encode("utf-8")).hexdigest(),
    }


def anchor_entry(
    entry: dict,
    *,
    document: str | None = None,
    source_artifact: dict | None = None,
) -> list[dict]:
    """Machine anchors for one entry's claims. Never anchors a claim that already has one."""
    url = entry.get("url")
    if not isinstance(url, str) or not url.strip():
        return []
    have = {a.get("claim_index") for a in entry.get("claim_anchors") or []}
    # Enumerate the ORIGINAL list and skip non-strings in place. Filtering first and enumerating
    # the filtered list shifts every index after a non-string claim, which silently pins a quote
    # hash to the WRONG claim -- measured on the 2026-08-10 bulk run as 1 anchor in 352, on
    # intake-218. Seven entries in the index carry a non-string key_claim.
    claims = [(i, c) for i, c in enumerate(entry.get("key_claims") or []) if isinstance(c, str)]
    if not claims or all(i in have for i, _ in claims):
        return []

    doc = document if document is not None else fetch_text(url)
    if not doc:
        return []

    out = []
    for i, claim in claims:
        if i in have:
            continue
        hit = best_span(claim, doc)
        if not hit:
            continue
        out.append({
            "claim_index": i,
            "kind": "page-and-quote",
            "locator": f"matched span in {url}",
            "quote": hit["quote"],
            "quote_sha256": hit["quote_sha256"],
            "located_by": "machine",
            "match_coverage": str(hit["coverage"]),
            "verified_by": "vidya/machine_anchor",
            **({
                "source_artifact": source_artifact,
                "source_revision": source_artifact.get("effective_url"),
            } if source_artifact else {}),
        })
    return out


def main() -> int:
    import yaml

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--limit", type=int, default=10, help="entries to attempt")
    ap.add_argument("--only-cited", action="store_true",
                    help="restrict to entries cited by handoffs/design docs")
    ap.add_argument("--out", help="write proposed anchors to this JSON file")
    ap.add_argument("--delay", type=float, default=3.0, help="seconds between fetches")
    args = ap.parse_args()

    entries = yaml.safe_load(INDEX.read_text()) or []
    cited: set[str] = set()
    if args.only_cited:
        import subprocess
        out = subprocess.run(
            ["git", "grep", "-oh", "-E", r"intake-[0-9]{1,4}", "--",
             "handoffs/active", "docs/design", "research/deep-dives"],
            capture_output=True, text=True, cwd=REPO_ROOT).stdout.split()
        cited = set(out)

    todo = [e for e in entries
            if (not args.only_cited or e["id"] in cited)
            and e.get("key_claims")
            and len(e.get("claim_anchors") or []) < len(e.get("key_claims") or [])
            and isinstance(e.get("url"), str) and e["url"].strip()]
    todo = todo[:args.limit]

    proposed, attempted, no_doc = {}, 0, 0
    for e in todo:
        attempted += 1
        doc, source_artifact = fetch_document(e["url"])
        if not doc:
            no_doc += 1
            print(f"  {e['id']}: source not retrievable")
            time.sleep(args.delay)
            continue
        anchors = anchor_entry(e, document=doc, source_artifact=source_artifact)
        if anchors:
            proposed[e["id"]] = anchors
        print(f"  {e['id']}: {len(anchors)} of {len(e.get('key_claims') or [])} claims anchored")
        time.sleep(args.delay)

    total = sum(len(v) for v in proposed.values())
    print(f"\nattempted {attempted} entries; {no_doc} sources unreachable; "
          f"{total} machine anchors proposed across {len(proposed)} entries")
    if args.out:
        Path(args.out).write_text(json.dumps(proposed, indent=1, sort_keys=True))
        print(f"written to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
