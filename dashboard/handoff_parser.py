"""Parse EPYC handoff markdown files into structured board/card data.

Pure standard-library module (``re``, ``pathlib``, ``datetime``). No third-party
imports, so it is importable both by the stdlib dashboard server and by the
timeline generator, and is unit-testable in isolation.

Ground rules (see handoffs/README.md):

* **State is the parent directory** (``active`` / ``blocked`` / ``completed`` /
  ``archived``) — authoritative over the free-text ``**Status**:`` field.
* The one deliberate exception is the *Blocked* column, which is
  **status-derived**: an ``active/`` handoff whose ``Status`` begins with
  ``BLOCKED`` is routed into the Blocked column, plus any rows listed in the
  single ``blocked/BLOCKED.md`` aggregation table. See :func:`build_board`.
* Metadata is a block of ``**Key**: value`` lines *above the first* ``##``
  heading (there is no YAML frontmatter). Every field is optional and free-text.
* Task progress is GitHub checkboxes (``- [ ]`` / ``- [x]``). ~46% of active
  handoffs have none; those fall back to a ``✅``-marker count, else no bar.

The parser fails soft everywhere: a malformed field yields ``None``/``NONE``
rather than raising, so a single weird file can never 500 the page.
"""

from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Iterator

STATES: tuple[str, ...] = ("active", "blocked", "completed", "archived")

# ONE box grammar for the board, the Flow counters, the timeline builders and the graph:
# exactly what ``backlog_row_check._boxes`` (the graph's scanner, ``index_state.scan_handoff``)
# accepts -- a ``-``/``*``/``+`` bullet OR a numbered item (``1. [x]``, ``2) [ ]``), one space,
# then the box. The board used to accept bullets only, so the 18 numbered boxes in
# model-architecture-readiness.md were on the graph and missing from the board.
# Group 1 = the mark. ``scripts/handoffs/build_handoff_timeline.py`` carries a copy (it runs
# without the dashboard package on its path); a test pins the copies equal.
BOX_MARKER = r"(?:[-*+]|\d+[.)]) \[([ xX])\]"
# A checkbox line, possibly indented / nested. Group 1 = the mark, group 2 = text.
CHECKBOX_RE = re.compile(rf"^[ \t]*{BOX_MARKER}[ \t]*(.*)$", re.M)
# A ``**Key**: value`` metadata line (only meaningful above the first ``##``).
# Allows an optional leading list marker so the bulleted ``- **Key**: value``
# variant is matched too, and the colon-inside-bold ``**Key:** value`` form
# (autokernel-loop.md writes ``**Priority:** HIGH``).
META_RE = re.compile(r"^\s*(?:[-*]\s+)?\*\*([^*]+?)(?:\*\*:|:\*\*)\s*(.*)$", re.M)
# A leading ``---`` … ``---`` YAML-ish frontmatter block (a handful of handoffs
# use this instead of bold-markdown metadata).
FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\s*?\n", re.S)
FRONTMATTER_KV_RE = re.compile(r"^([A-Za-z][\w \-]*?):\s*(.*)$", re.M)
# First ISO date inside a (possibly prose-laden) value.
DATE_RE = re.compile(r"(\d{4})-(\d{2})-(\d{2})")
# The leading ``# H1`` title.
H1_RE = re.compile(r"^#\s+(.+?)\s*$", re.M)
# A "done" marker used by files that track progress in prose, not checkboxes.
DONE_MARK = "✅"  # ✅
# Machine-generated sentinel blocks (capability registry) — strip before parsing.
SENTINEL_RE = re.compile(
    r"<!--\s*[\w:-]+:start\s*-->.*?<!--\s*[\w:-]+:end\s*-->",
    re.S,
)
# Skip these filenames when walking a state directory.
_SKIP_NAMES = {"README.md", "BLOCKED.md"}
# Routers, not handoffs: the master index, the campaign posture file and the six domain
# indices list handoffs rather than being one. They stay visible on the board but never
# count as outstanding handoffs. SAME SET as ``scripts/handoffs/index_state.py``
# ``REGISTERS`` minus README/BLOCKED (pinned by a test), so the backlog panel and the
# graph count the same 30 handoffs.
ROUTER_NAMES = frozenset({
    "inference-research-index.md",
    "routing-and-optimization-index.md",
    "research-evaluation-index.md",
    "user-facing-harness-index.md",
    "pipeline-integration-index.md",
    "reviewer-control-plane-index.md",
    "master-handoff-index.md",
    "CURRENT-CAMPAIGN.md",
})
# Backlog refactor 2026-11 (BRF-T2-2): a ``> **Folded into …`` blockquote banner marks a
# source handoff whose open work moved into another file. Only the blockquote form is a
# banner, so a "Folded into AR-3" remark on a task line never flips a file's lifecycle.
FOLDED_BANNER_RE = re.compile(r"^>\s*\*\*Folded into\b(.*)$", re.M | re.I)
_FOLDED_TARGET_RE = re.compile(r"\(([^)\s]+?\.md)(?:#[^)]*)?\)|`([^`\s]+?\.md)`")
# A roll-up box is a non-dispatchable parent whose children carry the work; counting it
# as well would double-count every decomposition.
ROLLUP_RE = re.compile(r"\[roll-up\]", re.I)
# D5 redirect map (old handoff file / retired row id -> fold target). Absent = empty map.
FOLDED_MAP_NAMES = (".folded.json", "active/.folded.json")


# --------------------------------------------------------------------------- #
# File discovery
# --------------------------------------------------------------------------- #
def iter_handoff_files(handoff_root: Path) -> Iterator[tuple[str, Path]]:
    """Yield ``(state, path)`` for every top-level ``*.md`` handoff.

    Non-recursive per state dir (a nested dir such as
    ``completed/docs-chapters-audit/`` is intentionally not treated as a card).
    ``README.md`` and the ``blocked/BLOCKED.md`` aggregation file are skipped —
    ``BLOCKED.md`` is handled specially by :func:`build_board`. A non-``.md``
    file (e.g. a stray ``.yaml`` in ``active/``) is ignored.
    """
    for state in STATES:
        state_dir = handoff_root / state
        if not state_dir.is_dir():
            continue
        for path in sorted(state_dir.glob("*.md")):
            if path.name in _SKIP_NAMES:
                continue
            yield state, path


# --------------------------------------------------------------------------- #
# Field parsing
# --------------------------------------------------------------------------- #
def _metadata_region(text: str) -> str:
    """Return the slice of ``text`` before the first ``##`` heading."""
    # Split on a line that begins a level-2+ heading.
    m = re.search(r"^##\s", text, re.M)
    return text[: m.start()] if m else text


def parse_metadata(text: str) -> dict[str, str]:
    """Extract ``{lowercased key: value}`` from the metadata region.

    Handles three real styles: bold ``**Key**: value`` lines, the bulleted
    ``- **Key**: value`` variant, and a leading ``---`` YAML-ish frontmatter
    block. The first value seen for a key wins.
    """
    meta: dict[str, str] = {}
    fm = FRONTMATTER_RE.match(text)
    if fm:
        for key, value in FRONTMATTER_KV_RE.findall(fm.group(1)):
            meta.setdefault(key.strip().lower(), value.strip())
    region = _metadata_region(text)
    for key, value in META_RE.findall(region):
        meta.setdefault(key.strip().lower(), value.strip())
    return meta


def parse_title(text: str, fallback_stem: str) -> str:
    """First ``# H1`` title, else a de-slugified filename."""
    m = H1_RE.search(text)
    if m:
        return m.group(1).strip()
    return fallback_stem.replace("-", " ").replace("_", " ").strip().title()


# Ordered (substring, canonical) rules — first hit wins. Values are uppercased.
_PRIORITY_RULES: tuple[tuple[str, str], ...] = (
    ("P0", "P0"),
    ("CRITICAL", "P0"),
    ("BLOCKER", "P0"),
    ("ACTIVE-HIGH", "HIGH"),
    ("HIGHEST", "HIGH"),
    ("HIGH", "HIGH"),
    ("P1", "HIGH"),
    ("MEDIUM", "MEDIUM"),
    ("MED", "MEDIUM"),
    ("P2", "MEDIUM"),
    ("LOW", "LOW"),
    ("P3", "LOW"),
)

_PRIORITY_BUCKET_ORDER = ("P0", "HIGH", "MEDIUM", "LOW", "NONE")
_DEAD_LANE_30_D = 30
_DEAD_LANE_90_D = 90


def _priority_from_value(raw: str) -> str:
    """Map a free-text priority value to ``P0|HIGH|MEDIUM|LOW|NONE``.

    Only the **leading token** is classified — values carry trailing rationale
    (``"MED — compiler can start today (no blockers)"``, ``"P2 — ... high
    payoff"``) where an unanchored substring scan would misfire (``BLOCKER`` in
    ``blockers``, ``HIGH`` in ``high payoff``). Matching is word-boundaried on
    that first token only.
    """
    token = re.split(r"[\s—–(;,/]+", (raw or "").strip(), maxsplit=1)[0].upper()
    if not token:
        return "NONE"
    for needle, canonical in _PRIORITY_RULES:
        if re.search(rf"\b{re.escape(needle)}\b", token):
            return canonical
    return "NONE"


def parse_priority(meta: dict[str, str]) -> str:
    """Map a handoff's ``Priority`` metadata to ``P0|HIGH|MEDIUM|LOW|NONE``."""
    return _priority_from_value(meta.get("priority", ""))


# High-precision "shelved-work" signal. Deliberately NARROW: only standalone park
# verbs (PARKED / SHELVED / DEPRIORITIZED / NO-GO / ABANDONED) or SUPERSEDED count,
# and only in the Status head + Priority value — so an actively-maintained handoff
# that merely mentions a deferred sub-lever mid-status is NOT mislabelled. An
# explicit ``**Lifecycle**`` field always wins (authoritative; set by the
# stale-open audit). This is a derived HINT for the board, never decision-gating.
_LIFECYCLE_META_KEYS = ("lifecycle", "lifecycle-state")
_PARKED_RE = re.compile(r"\b(PARKED|SHELVED|DEPRIORITI[SZ]ED|NO-?GO|ABANDONED|MOTHBALLED)\b")
_SUPERSEDED_RE = re.compile(r"\bSUPERSEDED\b")


def parse_lifecycle(meta: dict[str, str], status_full: str) -> str | None:
    """Return ``'parked'`` | ``'superseded'`` | ``None`` — a conservative signal.

    Precedence: an explicit ``**Lifecycle**: parked|superseded|live`` metadata
    field wins; otherwise a high-precision scan of the Status head (first 200
    chars) plus the Priority value. Returns ``None`` for anything not clearly
    shelved so the default is "assume live".
    """
    for key in _LIFECYCLE_META_KEYS:
        raw = (meta.get(key) or "").strip().lower()
        if raw:
            if raw.startswith("park"):
                return "parked"
            if raw.startswith("supersed"):
                return "superseded"
            return None  # explicit "live"/"active"/anything else → not shelved
    scan = ((status_full or "")[:200] + " " + meta.get("priority", "")).upper()
    if _PARKED_RE.search(scan):
        return "parked"
    if _SUPERSEDED_RE.search((status_full or "")[:200].upper()):
        return "superseded"
    return None


def _first_date(value: str | None) -> str | None:
    if not value:
        return None
    m = DATE_RE.search(value)
    if not m:
        return None
    year, month, day = (int(g) for g in m.groups())
    try:
        return datetime(year, month, day).strftime("%Y-%m-%d")
    except ValueError:
        return None  # e.g. a bogus 2026-13-40


_CREATED_KEYS = ("created", "date", "opened", "started")
_UPDATED_KEYS = ("updated", "last updated", "last-updated", "last touched", "revised")


def parse_dates(meta: dict[str, str]) -> dict[str, str | None]:
    """Best-effort ``created``/``updated`` ISO dates, tolerant of key synonyms.

    Real files use ``**Last Updated**`` and ``**Opened**`` as well as the plain
    ``Created``/``Updated`` keys.
    """
    created = next((d for k in _CREATED_KEYS if (d := _first_date(meta.get(k)))), None)
    updated = next((d for k in _UPDATED_KEYS if (d := _first_date(meta.get(k)))), None)
    return {"created": created, "updated": updated}


_ROLLUP_FIELD = re.compile(r"·\s*roll-up\s*:", re.I)
_FROZEN_FIELD = re.compile(r"·\s*(?:❄\s*)?frozen until\s*:", re.I)
_FROZEN_HEAD = re.compile(r"❄\s*FROZEN|❄\s*frozen until\s*:", re.I)


def _block_end(lines: list[str], i: int, ind: int) -> int:
    """Index one past the continuation block of the checkbox at ``lines[i]`` (indent ``ind``).

    Mirrors ``task_lint_core.block``: the block runs until a blank line, a heading, a checkbox at
    the same/shallower indent, or a dedented non-indented line. Nested child checkboxes and their
    sub-bullets stay inside the block (so ``· roll-up:`` / ``· frozen until:`` written 2-5 lines
    down, after progress/owner sub-bullets or ``· class:``, is still seen)."""
    j = i + 1
    while j < len(lines):
        nxt = lines[j]
        if not nxt.strip() or nxt.lstrip().startswith("#"):
            break
        cm = CHECKBOX_RE.match(nxt)
        nind = len(nxt) - len(nxt.lstrip())
        if cm and nind <= ind:
            break
        if not cm and nind <= ind and not nxt.startswith(" "):
            break
        j += 1
    return j


def _boxes_with_continuation(text: str) -> list[tuple[str, str, str]]:
    """(mark, first-line text, own continuation text) per checkbox.

    The OWN continuation (``task_lint_core.own_block`` semantics) is the box's full continuation
    block minus nested checkbox descendants and their deeper lines, so a child's ``· roll-up:`` never
    marks its parent while the parent's own annotation lines are found wherever they sit."""
    out: list[tuple[str, str, str]] = []
    lines = text.split("\n")
    in_fence = False
    for i, line in enumerate(lines):
        if re.match(r"^\s*(```|~~~)", line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = CHECKBOX_RE.match(line)
        if not m:
            continue
        ind = len(line) - len(line.lstrip())
        cont, skip = [], None
        for nxt in lines[i + 1:_block_end(lines, i, ind)]:
            nind = len(nxt) - len(nxt.lstrip())
            if CHECKBOX_RE.match(nxt):
                skip = nind
            elif skip is not None and nind > skip:
                continue
            else:
                skip = None
                cont.append(nxt)
        out.append((m.group(1), m.group(2), "\n".join(cont)))
    return out


_CLASS_ROLLUP_FIELD = re.compile(r"·\s*class\s*:\s*\[?roll-up\b", re.I)


def _is_rollup_box(task_text: str, cont: str) -> bool:
    return bool(ROLLUP_RE.search(task_text) or _ROLLUP_FIELD.search(cont) or _CLASS_ROLLUP_FIELD.search(cont))


def _is_frozen_box(task_text: str, cont: str) -> bool:
    return bool(_FROZEN_HEAD.search(task_text) or _FROZEN_FIELD.search(cont))


def classify_boxes(text: str) -> dict[str, int]:
    """Open-box breakdown ``{owned_open, needs_owner, rollup, frozen, raw_total, done}``.

    ``raw_total`` = every unticked box (owned_open + needs_owner + rollup + frozen); ``done`` is the
    ticked non-rollup boxes. ``owned_open + needs_owner`` equals the open count of ``count_tasks``."""
    out = {"owned_open": 0, "needs_owner": 0, "rollup": 0, "frozen": 0, "raw_total": 0, "done": 0}
    for mark, task_text, cont in _boxes_with_continuation(text):
        rollup = _is_rollup_box(task_text, cont)
        if mark in ("x", "X"):
            out["done"] += 0 if rollup else 1
            continue
        out["raw_total"] += 1
        if rollup:
            out["rollup"] += 1
        elif _is_frozen_box(task_text, cont):
            out["frozen"] += 1
        elif "NEEDS-OWNER" in task_text or "NEEDS-OWNER" in cont:
            out["needs_owner"] += 1
        else:
            out["owned_open"] += 1
    return out


def count_tasks(text: str) -> tuple[int, int, str, list[dict]]:
    """Return ``(done, total, progress_source, tasks)``.

    * ``progress_source == "checkboxes"``: ``total`` checkboxes, ``done`` checked.
    * ``progress_source == "markers"``: no checkboxes, but ``done`` counts ``✅``
      markers in the body (``total == 0`` → the UI shows a marker chip, no ratio).
    * ``progress_source == "none"``: no progress signal at all.

    ``tasks`` is the structured checklist (only populated for the checkbox case);
    each item is ``{"done": bool, "text": str}``.

    Boxes tagged ``[roll-up]`` (non-dispatchable parents) are skipped: their children
    are the tracked work, so counting the parent too would double-count. Handoff standard
    (2026-11-19): the roll-up mark may sit on a ``· roll-up:`` continuation line, and an OPEN
    box marked frozen (``❄ FROZEN`` on its first line or a ``frozen until:`` continuation) is
    not open work: it is listed with ``frozen: True`` and left out of ``total``.
    """
    tasks: list[dict] = []
    checked = 0
    for mark, task_text, cont in _boxes_with_continuation(text):
        if _is_rollup_box(task_text, cont):
            continue
        is_done = mark in ("x", "X")
        if not is_done and _is_frozen_box(task_text, cont):
            continue
        checked += 1 if is_done else 0
        tasks.append({"done": is_done, "text": task_text.strip()})
    total = len(tasks)
    if total:
        return checked, total, "checkboxes", tasks

    marker_count = text.count(DONE_MARK)
    if marker_count:
        return marker_count, 0, "markers", []
    return 0, 0, "none", []


def count_open_rollups(text: str) -> int:
    """Unticked ``[roll-up]`` boxes (what an index ``open`` count over-counts by)."""
    return sum(1 for mark, t in CHECKBOX_RE.findall(text or "")
               if mark == " " and ROLLUP_RE.search(t))


def parse_folded(text: str) -> str | None:
    """Target basename of a ``> **Folded into …`` banner.

    ``None`` = no banner; ``""`` = a banner that names no parseable ``.md`` link.
    """
    m = FOLDED_BANNER_RE.search(text or "")
    if not m:
        return None
    t = _FOLDED_TARGET_RE.search(m.group(1))
    if not t:
        return ""
    return (t.group(1) or t.group(2)).rsplit("/", 1)[-1]


def _folded_entry(value) -> dict | None:
    if isinstance(value, str) and value.strip():
        return {"target": value.strip().rsplit("/", 1)[-1], "track": None}
    if isinstance(value, dict):
        tgt = value.get("target") or value.get("into") or value.get("to")
        if isinstance(tgt, str) and tgt.strip():
            track = value.get("track") or value.get("anchor")
            return {"target": tgt.strip().rsplit("/", 1)[-1],
                    "track": track if isinstance(track, str) else None}
    return None


def load_folded_map(handoff_root: Path) -> dict:
    """Read the D5 ``.folded.json`` redirect map; ``{"files": {}, "ids": {}}`` when absent.

    Accepted shapes: ``{"files": {old.md: target.md | {"target", "track"}}, "ids":
    {OLD-ID: NEW-ID | {"target", "track"}}}`` or a flat ``{old.md: target.md}``. Keys and
    targets may carry a ``handoffs/<state>/`` prefix; they are normalised to basenames.
    Malformed input degrades to the empty map (fail soft, like the rest of the parser).
    """
    out: dict = {"files": {}, "ids": {}}
    for name in FOLDED_MAP_NAMES:
        try:
            data = json.loads((Path(handoff_root) / name).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not isinstance(data, dict):
            continue
        files = data.get("files", data.get("handoffs"))
        ids = data.get("ids", data.get("rows"))
        if files is None and ids is None:
            files = {k: v for k, v in data.items() if isinstance(k, str) and k.endswith(".md")}
        for bucket, src in (("files", files), ("ids", ids)):
            if not isinstance(src, dict):
                continue
            for key, value in src.items():
                entry = _folded_entry(value)
                if entry and isinstance(key, str) and key.strip():
                    k = key.strip().rsplit("/", 1)[-1] if bucket == "files" else key.strip()
                    out[bucket].setdefault(k, entry)
    return out


def resolve_folded_file(path, fmap: dict | None):
    """Follow a stale handoff path through the fold chain, keeping the caller's form.

    ``x.md`` -> ``y.md``; ``handoffs/<state>/x.md`` -> ``handoffs/active/y.md``. Paths
    that were never folded (and non-strings) come back unchanged; cycles stop.
    """
    files = (fmap or {}).get("files") or {}
    if not isinstance(path, str) or not path or not files:
        return path
    head, _, base = path.rpartition("/")
    cur, seen = base, set()
    while cur in files and cur not in seen:
        seen.add(cur)
        cur = files[cur]["target"]
    if cur == base:
        return path
    if not head:
        return cur
    parts = head.split("/")
    if parts[-1] in STATES:
        parts[-1] = "active"
    return "/".join(parts + [cur])


def resolve_folded_id(row_id, fmap: dict | None):
    """Follow a retired index row id through the ``ids`` chain (unchanged if never folded)."""
    ids = (fmap or {}).get("ids") or {}
    cur, seen = row_id, set()
    while isinstance(cur, str) and cur in ids and cur not in seen:
        seen.add(cur)
        cur = ids[cur]["target"]
    return cur


def _status_short(status: str, limit: int = 140) -> str:
    """A compact one-line status for the card chip."""
    # Collapse whitespace, cut at the first sentence/em-dash boundary if short.
    flat = re.sub(r"\s+", " ", status).strip()
    if len(flat) <= limit:
        return flat
    return flat[: limit - 1].rstrip() + "…"  # ellipsis


def _iso_date(raw: str | None) -> datetime | None:
    """Parse a handoff date string (date or timestamp) into ``datetime``.

    Handles both compact dates from ``**Updated**`` metadata and full ISO-ish
    timestamps generated elsewhere (including a trailing ``Z`` UTC marker).
    """
    if not raw:
        return None
    value = raw.strip()
    if value.endswith("Z"):
        value = value[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(value)
    except ValueError:
        m = DATE_RE.search(value)
        if not m:
            return None
        try:
            dt = datetime(*map(int, m.groups()), tzinfo=timezone.utc)
        except ValueError:
            return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def _age_days(raw: str | None, *, now: datetime | None = None) -> int | None:
    """Whole days since ``raw`` relative to ``now`` (UTC, default now)."""
    dt = _iso_date(raw)
    if dt is None:
        return None
    today = (now or datetime.now(timezone.utc)).date()
    return max(0, (today - dt.astimezone(timezone.utc).date()).days)


# A handoff physically in ``active/`` whose status reads as blocked/parked/waiting
# is routed to the Blocked column. Kept HIGH-PRECISION: negative guards win, so an
# ambiguous item stays in Active rather than being wrongly flagged Blocked. Applied
# to the FULL status (not the truncated chip), so a mid-sentence signal isn't lost.
_BLOCKED_NEG_RE = re.compile(
    r"does\s*n[o']?t\s+(?:block|gate)|is\s+not\s+blocked|not\s+blocked\b|"
    r"un-?blocked|no\s+longer\s+blocked|blocker[s]?\b[^.;]*\b(?:resolved|cleared|lifted|gone)",
    re.I)
_BLOCKED_LEAD_RE = re.compile(
    r"^\s*\**\s*(?:BLOCKED|QUEUED|PARKED|PROPOSAL|ON[\s-]*HOLD|DEFERRED|PAUSED|AWAITING)\b",
    re.I)
_ACTIVE_LEAD_RE = re.compile(r"^\s*\**\s*active\b", re.I)
_LEAD_CLAUSE_SPLIT = re.compile(r"\s[—–]\s|\s-\s|;|\.\s")
_BLOCKED_POS_RE = re.compile(
    r"\bblocked\s+(?:on|by|pending|awaiting|until)\b|\bwaiting\s+(?:on|for)\b|"
    r"\bawaiting\b|\bon\s+hold\b|\bparked\b|\bneeds?\s+operator\b|"
    r"\bpending\s+operator\b|\bneeds?\s+approval\b|\bpending\s+approval\b",
    re.I)


def _is_blocked_status(status: str) -> bool:
    """True if a handoff's status reads as blocked / parked / waiting-on-a-dependency.

    Used to route an ``active/`` handoff into the Blocked column. High-precision:
    the negative guards (``does not block``, ``blocker … resolved``) win, so
    ambiguous or already-cleared items stay in Active.
    """
    s = status or ""
    if _BLOCKED_NEG_RE.search(s):
        return False
    if _ACTIVE_LEAD_RE.match(s):
        # An explicit ``active — …`` status is active work; a later mention of a frozen/parked
        # sub-track (harness-program: "active — HS-4 decided … HS-19b ❄ FROZEN …") must not
        # reroute the whole handoff. Only a blocked signal in the LEADING clause counts.
        lead = _LEAD_CLAUSE_SPLIT.split(s, 1)[0]
        return bool(_BLOCKED_POS_RE.search(lead))
    return bool(_BLOCKED_LEAD_RE.match(s) or _BLOCKED_POS_RE.search(s))


def _blocked_reason(card: dict, status_full: str = "", limit: int = 120) -> str:
    """A concise, always-non-empty reason for a card in the Blocked column."""
    if str(card.get("blocked_on") or "").strip():
        return _status_short(str(card["blocked_on"]), limit)
    flat = re.sub(r"\s+", " ", status_full or "").strip()
    m = _BLOCKED_LEAD_RE.match(flat) or _BLOCKED_POS_RE.search(flat)
    if m:
        dot = flat.rfind(". ", 0, m.start())
        start = dot + 2 if dot >= 0 else 0
        return _status_short(flat[start:], limit)
    if flat:
        return _status_short(flat, limit)
    if str(card.get("status_short") or "").strip():
        return _status_short(card["status_short"], limit)
    return "in blocked/ (no status recorded)" if str(card.get("id", "")).startswith("blocked/") else "blocked (no reason recorded)"


def _scrub_html(md: str) -> str:
    """Light defensive scrub of raw markdown before client-side rendering.

    Handoffs are trusted internal localhost-only docs, but we still strip the
    obvious script-injection vectors so a pasted snippet can't run in the modal.
    This is not a full sanitizer (the content is trusted); it is defense in depth.
    """
    md = re.sub(r"<\s*script\b.*?<\s*/\s*script\s*>", "", md, flags=re.S | re.I)
    md = re.sub(r"<\s*script\b[^>]*>", "", md, flags=re.I)
    md = re.sub(r"\son\w+\s*=\s*(\"[^\"]*\"|'[^']*'|[^\s>]+)", "", md, flags=re.I)
    md = re.sub(r"javascript:", "", md, flags=re.I)
    return md


# --------------------------------------------------------------------------- #
# Card assembly
# --------------------------------------------------------------------------- #
def _closed_box_key(text: str) -> str:
    return " ".join(text.split())[:120].casefold()


def _companion_archived_done(path: Path, active_text: str) -> int:
    """Count unique non-rollup `[x]` boxes in companion archive/history files for `path`.

    Active handoffs periodically archive completed `[x]` boxes into
    `handoffs/archived/<snapshot>/<name>` (e.g. `2026-11-pre-reset/`) or
    `<stem>-history*.md` splits to keep active files small for LLM context windows.
    Reuniting those deduplicated `[x]` counts preserves true completion ratios.
    """
    handoff_root = path.parent.parent
    arch = handoff_root / "archived"
    comp = handoff_root / "completed"
    stem = path.stem
    companions: list[Path] = []
    seen_files: set[Path] = set()
    if arch.is_dir():
        for cp in (*sorted(arch.glob(f"*/{path.name}")), *sorted(arch.glob(f"{stem}-history*.md"))):
            if cp.is_file() and cp != path and cp not in seen_files:
                seen_files.add(cp)
                companions.append(cp)
    if comp.is_dir():
        for cp in sorted(comp.glob(f"{stem}-history*.md")):
            if cp.is_file() and cp != path and cp not in seen_files:
                seen_files.add(cp)
                companions.append(cp)
    if not companions:
        return 0

    active_done: set[str] = set()
    for mark, task_text, cont in _boxes_with_continuation(active_text):
        if _is_rollup_box(task_text, cont):
            continue
        if mark in ("x", "X"):
            active_done.add(_closed_box_key(task_text))

    extra_done: set[str] = set()
    for cp in companions:
        try:
            cp_text = SENTINEL_RE.sub("", cp.read_text(encoding="utf-8", errors="replace"))
        except OSError:
            continue
        for mark, task_text, cont in _boxes_with_continuation(cp_text):
            if mark not in ("x", "X"):
                continue
            if _is_rollup_box(task_text, cont):
                continue
            key = _closed_box_key(task_text)
            if key not in active_done:
                extra_done.add(key)
    return len(extra_done)


def parse_file(state: str, path: Path, *, detail: bool = False) -> dict:
    """Parse one handoff into a card dict.

    ``detail=False`` returns a compact card (for the board). ``detail=True``
    additionally returns the full status, the scrubbed markdown ``body`` and the
    structured ``tasks`` list (for the modal).
    """
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        text = ""
    # Strip machine-generated sentinel blocks (e.g. master-handoff-index.md).
    text = SENTINEL_RE.sub("", text)

    meta = parse_metadata(text)
    dates = parse_dates(meta)
    done, total, source, tasks = count_tasks(text)
    box_breakdown = classify_boxes(text)
    done_in_file = done
    archived_done = 0
    if state in ("active", "blocked") and path.name not in ROUTER_NAMES and source == "checkboxes":
        archived_done = _companion_archived_done(path, text)
        if archived_done > 0:
            done += archived_done
            total += archived_done
    folded_into = parse_folded(text)
    status_full = meta.get("status", "")
    try:
        mtime = path.stat().st_mtime
    except OSError:
        mtime = 0.0

    # Title: H1 heading, else a frontmatter ``title:`` field, else the filename.
    h1 = H1_RE.search(text)
    if h1:
        title = h1.group(1).strip()
    elif meta.get("title"):
        title = meta["title"]
    else:
        title = path.stem.replace("-", " ").replace("_", " ").strip().title()

    card = {
        "id": f"{state}/{path.stem}",
        "state": state,
        "title": title,
        "priority": parse_priority(meta),
        "status_short": _status_short(status_full),
        "blocked_hint": _is_blocked_status(status_full),
        "lifecycle": ("folded" if folded_into is not None
                      else parse_lifecycle(meta, status_full)),
        "folded_into": folded_into or None,
        "router": path.name in ROUTER_NAMES,
        "done": done,
        "total": total,
        "progress_source": source,
        "created": dates["created"],
        "updated": dates["updated"],
        "mtime": round(mtime, 3),
    }
    if state == "blocked" or card["blocked_hint"]:
        card["blocked_reason"] = _blocked_reason(card, status_full)
    if box_breakdown["raw_total"]:
        card["open_breakdown"] = {k: v for k, v in box_breakdown.items() if k != "done"}
    if archived_done > 0:
        card["done_in_file"] = done_in_file
        card["archived_done"] = archived_done
    if detail:
        card["status"] = status_full
        card["categories"] = meta.get("categories", "")
        card["tasks"] = tasks
        card["body"] = _scrub_html(text)
    return card


# --------------------------------------------------------------------------- #
# BLOCKED.md table parsing
# --------------------------------------------------------------------------- #
def _split_table_row(line: str) -> list[str]:
    """Split a markdown table row into trimmed cells."""
    cells = line.strip().strip("|").split("|")
    return [c.strip() for c in cells]


def _is_separator_row(cells: Iterable[str]) -> bool:
    return all(re.fullmatch(r":?-{2,}:?", c or "") for c in cells) if cells else False


def _link_target(cell: str) -> str | None:
    """Extract a ``handoffs/...`` basename from a ``[text](path.md)`` cell."""
    m = re.search(r"\(([^)]+\.md)\)", cell)
    if not m:
        return None
    target = m.group(1)
    stem = Path(target).stem
    # Normalise ``../active/foo.md`` and ``foo.md`` to an ``active/foo`` id when we can.
    for state in STATES:
        if f"/{state}/" in target or target.startswith(f"{state}/"):
            return f"{state}/{stem}"
    return None


def parse_blocked_table(handoff_root: Path) -> list[dict]:
    """Parse ``blocked/BLOCKED.md`` into synthetic blocked cards.

    Skips the ``_None currently tracked here_`` placeholder row. Returns an empty
    list when nothing is genuinely blocked (the common case).
    """
    path = handoff_root / "blocked" / "BLOCKED.md"
    if not path.is_file():
        return []
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []

    # Isolate the "Current Blocked Work" table section.
    section = text
    m = re.search(r"^##\s+Current Blocked Work\s*$", text, re.M)
    if m:
        rest = text[m.end():]
        nxt = re.search(r"^##\s", rest, re.M)
        section = rest[: nxt.start()] if nxt else rest

    rows: list[dict] = []
    header_seen = False
    for line in section.splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = _split_table_row(line)
        if _is_separator_row(cells):
            continue
        if not header_seen:
            header_seen = True  # first pipe row is the header
            continue
        if not cells or not cells[0]:
            continue
        title = cells[0]
        # Skip the placeholder / "none tracked" sentinel row.
        if re.search(r"_?none\b", title, re.I) and "track" in " ".join(cells).lower():
            continue
        if title.startswith("_") and title.endswith("_"):
            continue
        handoff = cells[3] if len(cells) > 3 else ""
        rows.append(
            {
                "id": _link_target(handoff) or f"blocked/{re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-') or 'item'}",
                "state": "blocked",
                "title": re.sub(r"\*+", "", title).strip(),
                "priority": _priority_from_token(cells[2] if len(cells) > 2 else ""),
                "status_short": _status_short(cells[4] if len(cells) > 4 else ""),
                "blocked_on": cells[1] if len(cells) > 1 else "",
                "done": 0,
                "total": 0,
                "progress_source": "none",
                "created": None,
                "updated": None,
                "activity": None,
                "activity_source": None,
                "mtime": 0.0,
            }
        )
    return rows


def _priority_from_token(token: str) -> str:
    return _priority_from_value(token)


# --------------------------------------------------------------------------- #
# Board
# --------------------------------------------------------------------------- #
def build_board(handoff_root: Path, *, file_activity: dict | None = None,
                dirty_ids: set | None = None) -> dict:
    """Assemble the full kanban payload from a live directory scan.

    Columns are keyed by the four states. Active handoffs whose ``Status`` begins
    with ``BLOCKED`` are moved into the Blocked column (status-derived), joined by
    any rows in ``blocked/BLOCKED.md``.

    ``file_activity`` (``{"state/stem": "YYYY-MM-DD", ...}``, the git-derived
    last-touched map) and ``dirty_ids`` (handoffs with uncommitted edits) are
    optional recency signals; when omitted the board falls back to frontmatter
    dates exactly as before. See ``_derive_activity``.
    """
    columns: dict[str, list[dict]] = {s: [] for s in STATES}
    # Folded sources (banner, moved out of active/) get their own column: they carry only
    # a closed ledger and must not read as handoffs finished (BRF-T2-2).
    columns["folded"] = []

    for state, path in iter_handoff_files(handoff_root):
        card = parse_file(state, path)
        if card.get("lifecycle") == "folded" and state != "active":
            _derive_activity(card, file_activity, dirty_ids)
            columns["folded"].append(card)
            continue
        # Derive the recency signal while the card still carries its real id
        # (the blocked reroute below keeps the id but rewrites ``state``).
        _derive_activity(card, file_activity, dirty_ids)
        # Status-derived Blocked column: an active handoff whose full Status reads
        # as blocked/parked/waiting (see ``_is_blocked_status``) moves here.
        if state == "active" and card.get("blocked_hint"):
            card = {**card, "state": "blocked"}
            columns["blocked"].append(card)
        else:
            columns[state].append(card)

    columns["blocked"].extend(parse_blocked_table(handoff_root))
    # Every Blocked card carries a visible reason (BLOCKED.md ``blocked_on``, else the status).
    for c in columns["blocked"]:
        if not str(c.get("blocked_reason") or "").strip():
            c["blocked_reason"] = _blocked_reason(c)

    # Stable, useful ordering per column.
    for state, cards in columns.items():
        cards.sort(key=_card_sort_key("completed" if state == "folded" else state))

    counts = {s: len(columns[s]) for s in STATES}
    counts["folded"] = len(columns["folded"])
    counts["routers"] = sum(1 for s in ("active", "blocked") for c in columns[s] if c.get("router"))
    bix = box_index_summary(handoff_root.parent)
    for s_ in ("active", "blocked"):
        for c in columns[s_]:
            got = bix.get("_per_file", {}).get(str(c.get("id", "")).split("/", 1)[-1] + ".md")
            if got:
                c["box_counts"] = got
    bix.pop("_per_file", None)
    # Recursive totals: the columns are top-level only (nested snapshot dirs such as
    # ``archived/2026-11-pre-reset/`` are not cards), so expose the full file count alongside.
    for s_ in ("archived", "completed"):
        d = handoff_root / s_
        counts[f"{s_}_total"] = (sum(1 for p in d.rglob("*.md") if p.name not in _SKIP_NAMES)
                                 if d.is_dir() else 0)
    backlog = _backlog_summary(columns)
    backlog["reconciliation"] = _reconciliation(columns, backlog, bix)
    return {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "columns": columns,
        "counts": counts,
        "backlog": backlog,
        "box_index": bix,
    }


def _reconciliation(columns: dict[str, list[dict]], backlog: dict, bix: dict) -> dict:
    """One canonical open-box count with its full breakdown.

    ``actionable`` (= owned_open + needs_owner) is the board's ``open_tasks`` and the graph's open
    sum; ``raw_total`` additionally includes unticked roll-up parents and frozen boxes. Uses the
    ``.box-index.json`` counts when that index is available and fresh, else the parser's own counts
    (``source`` says which)."""
    parser = {"owned_open": 0, "needs_owner": 0, "rollup": 0, "frozen": 0, "raw_total": 0}
    for c in outstanding_cards(columns):
        for k, v in (c.get("open_breakdown") or {}).items():
            if k in parser:
                parser[k] += v
    parser["actionable"] = parser["owned_open"] + parser["needs_owner"]
    out = dict(parser)
    out["source"] = "handoff_parser"
    bc = bix.get("counts") or {}
    if bix.get("available") and not bix.get("stale") and bc:
        owned, nown, frozen = int(bc.get("open", 0)), int(bc.get("needs-owner", 0)), int(bc.get("frozen", 0))
        out.update({"owned_open": owned, "needs_owner": nown, "frozen": frozen,
                    "actionable": owned + nown,
                    "raw_total": owned + nown + frozen + parser["rollup"],
                    "source": "box_index"})
    out["open_tasks"] = backlog.get("open_tasks", 0)
    out["parser"] = parser
    out["agrees"] = out["actionable"] == out["open_tasks"]
    return out


BRIEF_COUNT_KEYS = ("briefed", "brief_total", "brief_unverified", "brief_fresh", "brief_drift", "brief_stale",
                    "brief_orphaned", "brief_pending", "brief_backfill_review")
BOX_COUNT_STATES = ("open", "blocked", "frozen", "needs-owner", "outside_backlog", "held", "proposals_pending")


def box_index_summary(repo: Path) -> dict:
    """Handoff standard C0.4/C3: the generated `.box-index.json` counts the hub shows -- open / blocked / frozen /
    needs-owner / outside_backlog / held, per handoff file and in total -- plus the hold list and a staleness badge.
    Read with regenerate=False (the hub never builds it inline; refresh_hub_view regenerates). Never raises."""
    out = {"available": False, "stale": True, "counts": {}, "holds": [], "holds_source": None, "_per_file": {}}
    try:
        sys.path.insert(0, str(repo / "scripts" / "handoffs"))
        try:
            import box_index as _bi  # noqa: PLC0415
        finally:
            sys.path.pop(0)
        doc = _bi.load(repo, regenerate=False)
    except Exception as exc:  # noqa: BLE001
        out["stale_reason"] = f"{type(exc).__name__}: {exc}"
        return out
    if not doc or not doc.get("boxes"):
        out["stale_reason"] = (doc or {}).get("stale_reason") or "box index never built"
        return out
    per: dict[str, dict] = {}
    for r in doc["boxes"].values():
        if r.get("state") == "done":
            continue
        d = per.setdefault(Path(r.get("file", "")).name, {k: 0 for k in BOX_COUNT_STATES} | {"holds": []})
        if r.get("state") in d:
            d[r["state"]] += 1
        if r.get("gate_open"):
            d["blocked"] += 1
        if r.get("outside_backlog"):
            d["outside_backlog"] += 1
        if r.get("state") == "needs-owner" and r.get("proposed_by"):
            d["proposals_pending"] += 1          # C1: LLM proposals awaiting the owning session
        if r.get("holds"):
            d["held"] += 1
            d["holds"] = sorted(set(d["holds"]) | set(r["holds"]))
    c = doc.get("counts") or {}
    out.update({"available": True, "stale": bool(doc.get("stale")), "stale_reason": doc.get("stale_reason"),
                "counts": {k: int(c.get(k, 0)) for k in BOX_COUNT_STATES} | {"lint_ok": int(c.get("lint_ok", 0)),
                                                                           "total": int(c.get("total", 0))},
                # task-brief layer P2: brief coverage briefed/brief_total (every box needs a brief) + states
                "briefs": {k: int(c.get(k, 0)) for k in BRIEF_COUNT_KEYS},
                "holds": doc.get("holds") or [], "holds_source": doc.get("holds_source"), "_per_file": per})
    return out


def outstanding_cards(columns: dict[str, list[dict]]) -> list[dict]:
    """The Active + Blocked cards that are real handoffs -- the graph's handoff set.

    Mirrors ``index_state.handoff_paths``: file-backed cards in ``active/`` and
    ``blocked/`` minus the routers (``ROUTER_NAMES``); synthetic ``BLOCKED.md`` table rows
    are not files and do not count; a stem present in both directories counts once, as
    the ``blocked/`` copy (the active one is a compatibility pointer).
    """
    cards = [c for s in ("active", "blocked") for c in columns.get(s, ())
             if not c.get("router") and "blocked_on" not in c]
    blocked_stems = {c["id"].split("/", 1)[1] for c in cards if c["id"].startswith("blocked/")}
    return [c for c in cards
            if not (c["id"].startswith("active/") and c["id"].split("/", 1)[1] in blocked_stems)]


def _backlog_summary(columns: dict[str, list[dict]]) -> dict:
    """Exact outstanding-work snapshot: how far from clearing the backlog.

    Outstanding = the real handoffs in the Active + Blocked columns
    (:func:`outstanding_cards`, the same set the graph counts; routers excluded).
    ``open_tasks`` counts unchecked checkboxes there; ``pct_open_done`` is progress
    within outstanding handoffs that have task checklists; ``pct_all_done`` is over
    every tracked task.
    """
    outstanding = outstanding_cards(columns)
    open_handoffs = len(outstanding)
    open_tasks = open_done = open_total = open_done_in_file = open_done_archived = 0
    now = datetime.now(timezone.utc)
    bucket_map: dict[str, dict[str, int]] = {
        p: {
            "priority": p,
            "open_handoffs": 0,
            "open_untracked_handoffs": 0,
            "open_tasks_total": 0,
            "open_tasks_done": 0,
        }
        for p in _PRIORITY_BUCKET_ORDER
    }
    dead_lane_30 = dead_lane_90 = dead_lane_unknown = 0
    dead_lane_candidates: list[dict] = []

    for c in outstanding:
        pri = c.get("priority", "NONE")
        bucket = bucket_map.setdefault(
            pri,
            {
                "priority": pri,
                "open_handoffs": 0,
                "open_untracked_handoffs": 0,
                "open_tasks_total": 0,
                "open_tasks_done": 0,
            },
        )
        bucket["open_handoffs"] += 1

        if c.get("progress_source") == "checkboxes":
            open_total += c["total"]
            open_done += c["done"]
            open_done_in_file += c.get("done_in_file", c["done"])
            open_done_archived += c.get("archived_done", 0)
            open_tasks += c["total"] - c["done"]
            bucket["open_tasks_total"] += c["total"]
            bucket["open_tasks_done"] += c["done"]
        else:
            bucket["open_untracked_handoffs"] += 1

        age = _age_days(c.get("activity"), now=now)
        lane = None
        if age is None:
            dead_lane_unknown += 1
            lane = "unknown_activity"
        elif age > _DEAD_LANE_90_D:
            dead_lane_90 += 1
            dead_lane_30 += 1
            lane = "over_90"
        elif age > _DEAD_LANE_30_D:
            dead_lane_30 += 1
            lane = "over_30"
        if lane:
            dead_lane_candidates.append({
                "id": c.get("id"),
                "title": c.get("title"),
                "priority": pri,
                "activity": c.get("activity"),
                "activity_source": c.get("activity_source"),
                "age_days": age,
                "lane": lane,
            })

    reunited_prefixes = tuple(
        f"{c['id'].split('/', 1)[1]}-history"
        for c in outstanding
        if c.get("archived_done", 0) > 0 and "/" in str(c.get("id", ""))
    )
    all_done = all_total = 0
    for col_state, cards in columns.items():
        for c in cards:
            if c.get("progress_source") != "checkboxes":
                continue
            if reunited_prefixes and col_state in ("archived", "completed", "folded"):
                c_stem = str(c.get("id", "")).split("/", 1)[-1]
                if c_stem.startswith(reunited_prefixes):
                    continue
            all_total += c["total"]
            all_done += c["done"]

    priority_buckets = [
        bucket_map[p]
        for p in _PRIORITY_BUCKET_ORDER
        if bucket_map[p]["open_handoffs"] or bucket_map[p]["open_untracked_handoffs"]
    ]

    dead_lane_candidates.sort(
        key=lambda c: (
            _PRIORITY_ORDER.get(c.get("priority", "NONE"), 4),
            c.get("age_days") is None,
            -(c.get("age_days") or 0),
            str(c.get("title") or "").lower(),
        )
    )

    # Outstanding handoffs with no checklist can't be measured in tasks — surface
    # the count so the number isn't silently read as "0 work left". Routers are not
    # handoffs, so they no longer inflate this (it read 8 = the 8 router files).
    open_untracked = sum(1 for c in outstanding if c.get("progress_source") != "checkboxes")
    routers = sum(1 for s in ("active", "blocked") for c in columns.get(s, ()) if c.get("router"))
    return {
        "open_handoffs": open_handoffs,
        "open_untracked_handoffs": open_untracked,
        "routers_excluded": routers,
        "open_tasks": open_tasks,
        "open_tasks_done": open_done,
        "open_tasks_done_in_file": open_done_in_file,
        "open_tasks_done_archived": open_done_archived,
        "open_tasks_total": open_total,
        "pct_open_done": round(100 * open_done / open_total, 1) if open_total else None,
        "all_tasks_done": all_done,
        "all_tasks_total": all_total,
        "pct_all_done": round(100 * all_done / all_total, 1) if all_total else None,
        "priority_buckets": priority_buckets,
        "dead_lane": {
            "over_30": dead_lane_30,
            "over_90": dead_lane_90,
            "unknown_activity": dead_lane_unknown,
            "candidates": dead_lane_candidates[:12],
        },
    }


_PRIORITY_ORDER = {"P0": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3, "NONE": 4}


def _derive_activity(card: dict, file_activity: dict | None,
                     dirty_ids: set | None) -> None:
    """Set ``card['activity']`` (recency date) and ``card['activity_source']``.

    The date is the **max** of the available candidates — a stale frontmatter
    ``Updated`` field must not out-rank a newer commit — falling back to
    ``created``, else ``None``:

    * ``updated`` — the file's declared ``Updated``/``Last Updated`` date;
    * ``git``     — the last commit day that touched the file (``file_activity``);
    * ``wip``     — the file's mtime date, but **only when git-dirty** (covers
      uncommitted/untracked edits; the dirty gate keeps bulk-``touch`` noise out).

    Candidates are ordered most-current-first so a date tie labels ``wip > git >
    updated`` (``max`` keeps the first of equal maxima). Purely additive: with no
    signals passed, ``activity`` is the frontmatter ``updated`` (else ``created``).
    """
    cid = card.get("id", "")
    candidates: list[tuple[str, str]] = []
    if dirty_ids and cid in dirty_ids and card.get("mtime"):
        wip = datetime.fromtimestamp(card["mtime"], timezone.utc).strftime("%Y-%m-%d")
        candidates.append(("wip", wip))
    if file_activity and (git_day := file_activity.get(cid)):
        candidates.append(("git", git_day))
    if card.get("updated"):
        candidates.append(("updated", card["updated"]))

    if candidates:
        source, activity = max(candidates, key=lambda t: t[1])
    elif card.get("created"):
        source, activity = "created", card["created"]
    else:
        source, activity = None, None
    card["activity"] = activity
    card["activity_source"] = source


def _card_sort_key(state: str):
    if state in ("completed", "archived"):
        # Most-recently-touched first.
        return lambda c: (-(c.get("mtime") or 0.0), c["title"].lower())
    # Active/blocked: priority first, then most-recent activity (git/mtime-derived,
    # falling back to frontmatter dates). Synthetic BLOCKED.md rows have no activity.
    return lambda c: (
        _PRIORITY_ORDER.get(c.get("priority", "NONE"), 4),
        c.get("activity") is None,
        _neg_date(c.get("activity")),
        c["title"].lower(),
    )


def _neg_date(iso: str | None) -> float:
    """Numeric sort key that puts later dates first (ascending sort, descending date).

    Must be numeric, not a formatted string: negating a timestamp and
    zero-padding does NOT reverse lexicographic order (the constant sign +
    magnitude digits still sort ascending), which silently ordered columns
    oldest-first. Accepts a bare ``YYYY-MM-DD`` or a full ISO timestamp.
    """
    if not iso:
        return 0.0
    try:
        return -datetime.fromisoformat(iso).timestamp()
    except ValueError:
        return 0.0
