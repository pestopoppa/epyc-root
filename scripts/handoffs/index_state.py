#!/usr/bin/env python3
"""index_state.py — generate handoff-index liveness state, and enforce index hygiene.

Owning handoff: handoffs/active/master-handoff-index.md (the router itself)
Companion:      docs/guides/agent-workflows/handoff-index-authoring.md (the row contract)
Reuses:         scripts/coordination/backlog_row_check.py (box parsing + classification)

WHY THIS EXISTS. Measured on 2026-08-10 across 172 active handoffs / 8 indices:

    78 of 172 handoffs (45%) were listed in 2+ indices  ->  one fact = N edits, N drifts
     7 of 172 were listed in NO index at all            ->  invisible to every session
     0 indices carried any liveness signal              ->  "does this exist" != "is this moving"

The third one is the expensive one. An index that lists a handoff tells a reader it EXISTS.
It never tells them whether anyone has advanced it. Reconstructing that by hand — mtimes, run
artifacts under /mnt/raid0/llm/tmp, counting boxes — is where the reading time actually goes,
and it is exactly what got missed when a two-week-old 227 GB operator decision (G9-disk) sat
unnoticed in a handoff body during a disk audit.

WHAT `last_advanced` MEANS, precisely, because the obvious implementation is wrong: it is the
date of the last commit that changed a CHECKBOX line, not the file mtime and not the last
commit. mtime moves when someone rewords a paragraph; the last commit moves when someone fixes
a typo. Neither is progress. A checkbox flip is the one edit that means work changed state, so
that is what gets dated. A handoff whose prose churns weekly but whose boxes have not moved
since May is exactly the thing this column exists to expose.

DELIBERATELY NOT INFERRED: whether the work is still WANTED. Form-screening cannot see that —
the 2026-07-29 read-certification audit measured liveness at 47% (n=19) and 29% (n=45) on
rows that all passed form checks (`handoffs/active/stale-open-audit-2026-07-18.md:211-250`;
attribution corrected 2026-09-07 — `backlog_queue_gen.py` QUOTES that audit at its own :32-35,
it never performed it). Note also what those rates are NOT: the non-live remainder is dominated
by parked-with-unfired-trigger, phase, operator-gated and standing-policy rows, so they are
LIVENESS rates and must never be read as an already-satisfied rate. So `open` counts here are an upper bound on real work, and quoting
them as a backlog size would restate that same over-count. This tool reports form and recency;
a human still certifies want.

WHY `open == 0` IS NOT "COMPLETE", and why `prune` exists. The wrap-up routine prunes finished
rows, and the obvious signal — `open == 0` — is the same category error as using mtime for
`last_advanced`: it reads the ABSENCE OF OPEN CHECKBOXES as the PRESENCE OF COMPLETION. Measured
2026-08-18 across 15 handoffs that reported `open == 0`; the first four inspected were all
false positives, in three distinct ways:

    meta-harness-optimization.md   a RETAINED COMPATIBILITY POINTER whose whole job is to keep a
                                   path alive; archiving it breaks the routing it exists to provide
    benchmark-results-dashboard.md status line says "artifact ingestion and UI remain open" —
                                   live work, stated in prose, never checkboxed
    fable5-architecture-review-2.md "a prompt, not a task list", status READY — nothing to complete
    orchestrator-nps4-48x4-notes.md "notes-only topology reference; not an implementation queue"

Pruning on `open == 0` would have archived live work out of the active tree. So `scan_handoff`
now also reads the STATUS REGION (title + `**Status**` lines) and emits `prune`, which is
CONSERVATIVE BY CONSTRUCTION: `candidate` is true only when boxes exist, none are open, and no
blocker phrase was found. Anything unrecognised stays a non-candidate. A blocker is reported
with the evidence line that produced it, so the reader can overrule it without re-deriving it.
This is a screen, not a verdict — same contract as the rest of this module: it reports form,
a human still certifies want.
"""

from __future__ import annotations

import argparse
import functools
import importlib.util
import json
import os
import re
import socket
import time
import subprocess
import sys
from collections import defaultdict
from datetime import date, datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
ACTIVE = REPO_ROOT / "handoffs" / "active"
BLOCKED = REPO_ROOT / "handoffs" / "blocked"
SIDECAR = ACTIVE / ".index-state.json"
GRAPH = ACTIVE / ".index-graph.json"
BOX_INDEX = ACTIVE / ".box-index.json"   # epyc.box-index.v1 (handoff standard §4), built by box_index.py
MASTER = ACTIVE / "master-handoff-index.md"
#: Generated priority data (tracked) and the operator's hand-edited overrides (tracked).
#: Precedence for a node's graph priority: override > file > derived heuristic.
PRIORITY_FILE = ACTIVE / "backlog-priority.json"
PRIORITY_OVERRIDE = ACTIVE / "backlog-priority.override.json"

#: Paths the SC12 citation-gate phase of `--check` scans. Mirrors citation_gate.DEFAULT_PATHS:
#: `research/` holds the intake index itself and `progress/` is a historical record, so gating
#: either would report the corpus citing itself rather than anyone relying on it.
SCANNED_PREFIXES = ("handoffs/", "wiki/", "docs/")
def _vidya_ledger() -> Path:
    """The ONE canonical ledger (scripts/vidya/ledger_home.py), never a per-worktree copy."""
    sys.path.insert(0, str(REPO_ROOT / "scripts" / "vidya"))
    try:
        from ledger_home import default_ledger_path  # noqa: PLC0415
        return default_ledger_path(REPO_ROOT)
    finally:
        sys.path.pop(0)


VIDYA_LEDGER = _vidya_ledger()
CITE_TIMEOUT = 120   # cite-check over a commit's changed paths: ~0.5s per file today
INGEST_TIMEOUT = 180  # ledger rebuild reads the whole intake index (~5s measured)

BEGIN = "<!-- BEGIN GENERATED index_state -->"
END = "<!-- END GENERATED index_state -->"

# Domain indices. The master is the router and owns no rows.
DOMAIN_INDICES = [
    "inference-research-index.md",
    "routing-and-optimization-index.md",
    "research-evaluation-index.md",
    "user-facing-harness-index.md",
    "pipeline-integration-index.md",
    "reviewer-control-plane-index.md",
]
ALL_INDICES = DOMAIN_INDICES + [MASTER.name, "CURRENT-CAMPAIGN.md"]

#: Registers, not work items: they list handoffs rather than being one.
REGISTERS = set(ALL_INDICES) | {"BLOCKED.md", "README.md"}

MAX_NEXT_ACTION = 140

_SPEC = importlib.util.spec_from_file_location(
    "brc", REPO_ROOT / "scripts" / "coordination" / "backlog_row_check.py")
brc = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(brc)

# `| ID | Track | [name](link.md) | next action | deps |`
#
# Cells are split on UNESCAPED pipes. A naive `[^|]*` per cell looks right and is
# wrong: a next-action seeded from a handoff can legitimately contain `\|` (e.g.
# `--spec-type ngram-simple\|ngram-cache`), and the escape still contains the pipe
# character, so the row silently fails to match — and a row that fails to match is
# indistinguishable from a handoff with no row at all. That turns a formatting nit
# into a phantom ORPHAN, i.e. the checker would under-report coverage while looking
# green on the rows it did parse. Split, don't pattern-match a fixed cell count.
_ROW_ID = re.compile(r"^\|\s*([A-Z]{3}-\d+)\s*\|")
_SPLIT = re.compile(r"(?<!\\)\|")
_LINK = re.compile(r"\(([A-Za-z0-9._/-]+\.md)\)")

# PER-TRACK GATES (BRF-T2-1, backlog refactor 2026-11, route 1b).
#
# A folded handoff carries one `## Track: <name>` section per source handoff. A track declares its
# own gates with ONE HTML comment inside its section (conventionally the line after the heading):
#
#     ## Track: kv-prefix-fork-and-paged-attention
#     <!-- gate: INF-65, BRF-T2-1 -->      row ids and/or task ids, comma-separated
#     <!-- gate: none -->                   explicitly ungated
#
# A ref that is an index row id gates on that row's handoff having dispatchable work (the same test
# a `Deps` cell uses); a `<ROW>#<track>` ref gates on that ONE track of a track-gated handoff having
# dispatchable work (route 1b, BRF-T7-1: when a handoff that gated another is folded into the same
# file, the gate names its track instead of the merged row, which would gate the file on itself);
# otherwise it is a TASK id and gates until every box carrying `**<id>**` is ticked. A section ends at the next `#`/`##` heading outside a code fence. A handoff with NO gate marker is legacy and
# takes exactly the pre-track code path — `## Track:` headings alone change nothing.
_TRACK_HEAD = re.compile(r"^##\s+Track:\s*(.+?)\s*#*\s*$")
_SECTION_END = re.compile(r"^#{1,2}\s")
_FENCE = re.compile(r"^\s*(```+|~~~+)")
_GATE_MARK = re.compile(r"^\s*<!--\s*gate:\s*(.*?)\s*-->\s*$")
_TASK_ID = re.compile(r"^\*\*([A-Za-z0-9][A-Za-z0-9._-]*)\*\*")   # legacy strict form, kept for importers

# A `[roll-up]` box is a non-dispatchable parent whose children carry the work. Counting it too
# double-counts every decomposition; the board's `count_tasks` has always skipped it, so the
# graph does the same (dashboard counting fix, 2026-11-03) and the two totals agree exactly.
_ROLLUP = re.compile(r"\[roll-up\]", re.I)
UNTRACKED = "(untracked)"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import task_lint_core as _l1  # noqa: E402  (THE shared box-id rule, body_id)


def _box_std_state(lines: list[str], lineno: int) -> str | None:
    """Handoff-standard state (`rollup` / `frozen` / ...) of the OPEN box at 1-based `lineno`, read from its own
    block (first line + continuation lines) via task_lint.box_state; None for a ticked box or on any parse error."""
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import task_lint as _tl
        i = lineno - 1
        m = _tl.L1.CHECKBOX.match(lines[i])
        if not m or m.group(2) in "xX":
            return None
        txt, _ = _tl.L1.block(lines, i)
        return _tl.box_state(txt)
    except Exception:  # noqa: BLE001 — counting must never crash on one odd box
        return None


def handoff_paths() -> dict[str, Path]:
    """`{filename: path}` for every live handoff — `active/` **and** `blocked/`.

    Completed and archived are deliberately absent: this is a picture of work in
    flight, and a graph that also plots 261 finished handoffs buries the ~180 that
    still need someone.

    WHEN A STEM EXISTS IN BOTH DIRECTORIES the blocked copy wins. That is not a
    tie-break, it is the repo's own convention: `active/swarm-dataset-distillation.md`
    is a 725-byte *compatibility pointer* ("retained so older active-handoff links
    stay stable. Do not add standalone work here") whose real 17.5 KB ledger lives
    in `blocked/`. Scanning `active/` alone therefore showed that row as having
    zero open tasks while the ledger it points at had three — the pointer is
    infrastructure, like an index, not a work item.
    """
    out: dict[str, Path] = {}
    for p in sorted(ACTIVE.glob("*.md")):
        if p.name not in REGISTERS:
            out[p.name] = p
    for p in sorted(BLOCKED.glob("*.md")):
        if p.name not in REGISTERS:
            out[p.name] = p          # blocked wins over an active pointer
    return out


def handoff_files() -> list[Path]:
    return sorted(handoff_paths().values())


def _git_env() -> dict:
    """Subprocess env without the hook-injected git vars — see `last_advanced`."""
    return {k: v for k, v in os.environ.items()
            if k not in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE")}


@functools.lru_cache(maxsize=1)
def is_shallow() -> bool:
    """True when this repository has TRUNCATED history, so `last_advanced` cannot be computed.

    `last_advanced` walks history with a pickaxe. Truncate that history and the walk does not
    fail — it returns a confident WRONG answer: the oldest commit in a shallow clone looks like
    the commit that introduced every file, so every handoff reads as advanced on the tip's date.

    Measured at e0ceada9 in a `--depth 1` checkout (what `actions/checkout@v4` produces by
    default): 164 of 167 handoffs collapsed from their real dates to a single 2026-08-30, and
    all six domains reported an `Oldest advance` of the tip date instead of 2026-07-29. The
    content-derived columns were byte-identical, which is what makes the failure so misleading —
    it presents as a stale index rather than as an unanswerable question.

    Callers must therefore REFUSE rather than degrade. Returning `None` per row would be just as
    wrong and would look like "never advanced".
    """
    try:
        out = subprocess.run(["git", "rev-parse", "--is-shallow-repository"],
                             cwd=REPO_ROOT, capture_output=True, text=True,
                             timeout=30, env=_git_env())
    except (subprocess.TimeoutExpired, OSError):
        return False          # cannot tell; do not invent a blocker
    return out.returncode == 0 and out.stdout.strip() == "true"


#: Shown wherever a shallow repository blocks the git-derived columns. One string so the
#: check path and the write path cannot drift into describing the same condition differently.
SHALLOW_MSG = (
    "repository history is SHALLOW, so `last_advanced` (and the `Oldest advance` column "
    "derived from it) cannot be computed — a truncated walk reports every handoff as "
    "advanced on the tip commit's date. Re-run in a full clone, or `git fetch --unshallow`. "
    "In GitHub Actions set `actions/checkout` to `fetch-depth: 0`."
)


def last_advanced(path: Path) -> str | None:
    """Date of the most recent commit that changed a checkbox line in `path`.

    `-S'- [x]'` follows the COUNT of closed boxes, so it fires on a flip and stays
    quiet for prose edits. That is the whole point — see the module docstring.

    GIT_DIR/GIT_WORK_TREE/GIT_INDEX_FILE are stripped from the subprocess env:
    when this script runs from the handoff-timeline post-commit hook, git sets
    those vars (pointing at the *common* dir), which makes `git log -- <name>`
    resolve the pathspec against the wrong worktree root and the pickaxe finds
    nothing — every handoff then reads as never-advanced (the "—" column).
    Rediscovery from cwd restores the worktree view. (Observed 2026-08-13:
    foreground runs produced real dates, hook runs produced "—" for every row.)
    """
    env = _git_env()
    for needle in ("- [x]", "- [ ]"):
        try:
            out = subprocess.run(
                ["git", "log", "-1", "--format=%as", "-S", needle, "--", path.name],
                cwd=path.parent, capture_output=True, text=True, timeout=30, env=env)
        except (subprocess.TimeoutExpired, OSError):
            return None
        if out.returncode == 0 and out.stdout.strip():
            return out.stdout.strip()
    return None


# Status-region phrases that make `open == 0` mean something OTHER than "complete".
# Ordered: the first match wins, so the most disqualifying reasons are listed first.
# Deliberately phrase-based and narrow — a miss costs a false prune CANDIDATE (which a human
# then reviews), while a wrong match costs a handoff that can never be pruned. Prefer misses.
_PRUNE_BLOCKERS: tuple[tuple[str, re.Pattern[str]], ...] = (
    # 1. Pointers and frozen docs: archiving these BREAKS something that still resolves.
    ("pointer", re.compile(
        r"compatibility\s+pointer|retained\s+pointer|\bpointer\b.*\bretained\b"
        r"|do\s+not\s+add\s+new|no\s+standalone\s+implementation\s+queue", re.I)),
    ("frozen", re.compile(r"\bfrozen\b|\bimmutable\b|do\s+not\s+modify", re.I)),
    # 2. Documents that never carried tasks, so "0 open" was always true and never meant done.
    ("not-a-task-list", re.compile(
        r"not\s+an?\s+implementation\s+queue|not\s+a\s+task\s+list|notes[-\s]only"
        r"|\breference\b\s*(?:doc|only|$)|a\s+prompt,\s*not\s+a\s+task", re.I)),
    # 3. Open work asserted in PROSE while the boxes say nothing. The expensive case.
    ("prose-open", re.compile(
        r"remains?\s+open|still\s+open|remain\s+outstanding|outstanding\b"
        r"|\bin\s+progress\b|\bawaiting\b|\bpending\b|\bREADY\b|\bunresolved\b"
        r"|remains?\s+(?:gated|blocked)|not\s+yet\s+(?:run|started|validated)"
        # measured 2026-08-18: phrases that survived the first cut and still meant live work
        r"|mostly\s+done|partially\s+(?:done|complete)|still\s+landing|parked\s+on"
        r"|\bhold\b|do\s+not\s+deploy", re.I)),
)

# Section headings that ASSERT open work. Structural like the status region — a heading is a
# claim about the document, not incidental body prose — so this stays bounded and legible.
# Measured 2026-08-18: four handoffs survived the status-region screen and were still live,
# every one of them announcing it in a heading ("## Still open", "## Open Questions",
# "## NEXT STEP — top of queue"). Headings are checked over the WHOLE file; unlike body text
# there is no length at which a heading stops being a structural claim.
_OPEN_HEADING = re.compile(
    r"^#{1,6}\s+.*\b(?:still\s+open|open\s+questions?|open\s+items?|next\s+steps?"
    r"|remaining|outstanding|to\s*do|todo|not\s+done|blockers?)\b", re.I | re.M)

# A LINE-LEADING BOLD RUN is the other structural way these documents assert open work —
# `**Still OPEN (not measured-dead):** the Q8 dequant-GEMV kernel ...`. Deliberately narrow:
# the bold must OPEN the line (optionally after a list bullet) and the marker must sit inside
# the bold run, so an ordinary task line mentioning "remaining" cannot trip it.
_OPEN_BOLD = re.compile(
    r"^\s*(?:[-*]\s+)?\*\*[^*\n]{0,80}?\b(?:still\s+open|open\b|remaining|outstanding"
    r"|not\s+done|todo)\b[^*\n]{0,80}?\*\*", re.I | re.M)

# A handoff's status region: the H1 title plus any `**Status...**` line. Bounded so a long
# handoff whose BODY happens to contain "pending" is not disqualified by its own task text.
_STATUS_LINE = re.compile(r"^\s*(?:#\s|\*\*Status)", re.I)
_STATUS_SCAN_LINES = 40


def status_region(path: Path) -> list[str]:
    """Title + status lines only — never the task body (see `_STATUS_SCAN_LINES`)."""
    out = []
    try:
        with path.open(encoding="utf-8", errors="replace") as fh:
            for i, line in enumerate(fh):
                if i >= _STATUS_SCAN_LINES:
                    break
                if _STATUS_LINE.match(line):
                    out.append(line.rstrip("\n"))
    except OSError:
        return []
    return out


def prune_signal(path: Path, boxes: dict) -> dict:
    """Is `open == 0` here evidence of completion, or an artifact?

    Returns `{candidate, blocker, evidence}`. `candidate` is true ONLY for a handoff that
    has boxes, has none open, and shows no disqualifying status phrase. Everything else —
    including a handoff with no boxes at all — is a non-candidate with a stated reason.
    """
    if boxes["total"] == 0:
        return {"candidate": False, "blocker": "no-checkboxes",
                "evidence": "handoff carries no task boxes, so `open == 0` was never a completion signal"}
    if boxes["open"]:
        return {"candidate": False, "blocker": "open-tasks", "evidence": None}
    if boxes.get("frozen"):
        return {"candidate": False, "blocker": "frozen-tasks",
                "evidence": f"{boxes['frozen']} frozen box(es) wait on their `frozen until` event despite 0 open"}
    if boxes["blocked"] or boxes["guarded"]:
        # No OPEN boxes, but boxes that classify() refused to dispatch. Not finished work:
        # a guarded/blocked box is unresolved, and archiving it would bury the reason.
        return {"candidate": False, "blocker": "undispatchable-tasks",
                "evidence": f"{boxes['blocked']} blocked + {boxes['guarded']} guarded box(es) "
                            f"remain unresolved despite 0 open"}
    for line in status_region(path):
        for name, rx in _PRUNE_BLOCKERS:
            if rx.search(line):
                return {"candidate": False, "blocker": name, "evidence": line.strip()[:200]}
    try:
        body = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        body = ""
    for rx, name in ((_OPEN_HEADING, "open-section"), (_OPEN_BOLD, "open-assertion")):
        m = rx.search(body)
        if m:
            return {"candidate": False, "blocker": name,
                    "evidence": m.group(0).strip()[:200]}
    return {"candidate": True, "blocker": None, "evidence": None}


def parse_gate_refs(raw: str) -> list[str]:
    """`"INF-65, BRF-T2-1"` -> `["INF-65", "BRF-T2-1"]`; `"none"` / empty -> `[]`."""
    refs = [r.strip().strip("`") for r in raw.replace(";", ",").split(",")]
    return [r for r in refs if r and r.lower() != "none"]


def is_track_ref(ref: str, rows) -> bool:
    """`<ROW>#<track>` with a known row id: a per-track gate ref (BRF-T7-1), never a task id."""
    rid, sep, name = ref.partition("#")
    return bool(sep and name) and rid in rows


def scan_tracks(path: Path) -> list[dict]:
    """`## Track:` sections of a handoff, ONLY when at least one carries a gate marker.

    Returns `[]` for every legacy handoff (no marker anywhere) — the caller then takes the
    untouched pre-track path. Each section: `{name, line, end, gates}` where `gates` is the
    parsed ref list, or `None` for a section without a marker (it inherits the row's Deps).
    `markers` counts the gate comments found in the section (more than one is a --check error).
    """
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return []
    sections, cur, fence = [], None, None
    for i, line in enumerate(lines, 1):
        # Fenced code is never structure: a `# comment` line inside ``` would otherwise end the
        # track and silently drop every later box of that track into `(untracked)` (measured on
        # the first route-1a fold: all of multimodal-pipeline's boxes, via a bash comment).
        f = _FENCE.match(line)
        if f:
            mark = f.group(1)[0]
            fence = mark if fence is None else (None if fence == mark else fence)
            continue
        if fence is not None:
            continue
        m = _TRACK_HEAD.match(line)
        if m or _SECTION_END.match(line):
            if cur:
                cur["end"] = i - 1
                sections.append(cur)
            cur = {"name": m.group(1), "line": i, "end": None, "gates": None, "markers": 0} if m else None
            continue
        g = _GATE_MARK.match(line)
        if g and cur is not None:
            cur["markers"] += 1
            if cur["gates"] is None:
                cur["gates"] = parse_gate_refs(g.group(1))
    if cur:
        cur["end"] = len(lines)
        sections.append(cur)
    if not any(sec["gates"] is not None for sec in sections):
        return []
    return sections


def scan_handoff(path: Path) -> dict:
    """Box counts for one handoff, classified so non-tasks do not inflate `open`.

    A track-gated handoff (see `scan_tracks`) additionally gets `tracks`: the same four counts per
    `## Track:` section, plus an `(untracked)` pseudo-track for boxes outside every track (it
    inherits the row's Deps). Legacy handoffs get no `tracks` key at all, so their state is
    byte-identical to the pre-track output.
    """
    sections = scan_tracks(path)
    per: dict[str, dict] = {}

    def bucket(lineno: int) -> dict:
        sec = next((t for t in sections if t["line"] < lineno <= t["end"]), None)
        key = sec["name"] if sec else UNTRACKED
        if key not in per:
            per[key] = {"name": key, "line": sec["line"] if sec else 0,
                        "gates": sec["gates"] if sec else None,
                        "markers": sec["markers"] if sec else 0,
                        "open": 0, "closed": 0, "guarded": 0, "blocked": 0}
        return per[key]

    open_n = closed_n = guarded_n = blocked_n = frozen_n = 0
    refused: dict[str, str] = {}                 # line -> "operator" | "dep": why classify() refused it
    lines = path.read_text(encoding="utf-8", errors="replace").split("\n")
    for lineno, state, body, head in brc._boxes(path):
        std = _box_std_state(lines, lineno)
        # roll-up parent: its children are the tasks. Read from the box's OWN block, so a `· roll-up:`
        # continuation line (handoff_box.py split / the Stage-B migration) is skipped like a first-line tag.
        if _ROLLUP.search(body) or std == "rollup":
            continue
        b = bucket(lineno) if sections else None
        if state == "x":
            closed_n += 1
            if b is not None:
                b["closed"] += 1
            continue
        if std == "frozen":                      # handoff standard §3: frozen is its own bucket, never open
            frozen_n += 1
            if b is not None:
                b["frozen"] = b.get("frozen", 0) + 1
            continue
        code, reasons = brc.classify(path, lineno, state, body, head, use_box_index=False)
        # classify() is advisory: 0 == dispatchable, non-zero == refuse with a reason.
        if code == 0:
            open_n += 1
            kind = "open"
        elif any("DO-NOT-DISPATCH" in r or "reusable checklist" in r for r in reasons):
            guarded_n += 1
            kind = "guarded"
        else:
            blocked_n += 1
            kind = "blocked"
        if code != 0:
            refused[str(lineno)] = "operator" if any("DECLARES ITS OWNER" in r for r in reasons) else "dep"
        if b is not None:
            b[kind] += 1
    out = {"open": open_n, "closed": closed_n,
           "guarded": guarded_n, "blocked": blocked_n,
           "total": open_n + closed_n + guarded_n + blocked_n + frozen_n}
    if frozen_n:
        out["frozen"] = frozen_n
    if refused:
        out["refused"] = refused
    if sections:
        for sec in sections:                     # declared tracks appear even when empty
            if sec["name"] not in per:
                per[sec["name"]] = {"name": sec["name"], "line": sec["line"], "gates": sec["gates"],
                                    "markers": sec["markers"],
                                    "open": 0, "closed": 0, "guarded": 0, "blocked": 0}
        out["tracks"] = sorted(per.values(), key=lambda t: t["line"])
    return out


def companion_history_files(name: str, handoff_root: Path | None = None) -> list[Path]:
    """Archived/completed companion files holding slimmed-out `[x]` history for `name`.

    Slimming resets (e.g. `handoffs/archived/2026-11-pre-reset/<name>`) and history
    splits (`<stem>-history*.md`) move completed checkboxes out of `handoffs/active/<name>`
    to keep active files small for LLM context windows. Reuniting those companion files
    prevents active handoffs from looking perpetually ~0% complete in progress views.
    """
    root = handoff_root if handoff_root is not None else ACTIVE.parent
    stem = Path(name).stem
    found: list[Path] = []
    seen_paths: set[Path] = set()
    arch = root / "archived"
    comp = root / "completed"
    candidates: list[Path] = []
    if arch.is_dir():
        candidates.extend(sorted(arch.glob(f"*/{name}")))
        candidates.extend(sorted(arch.glob(f"{stem}-history*.md")))
    if comp.is_dir():
        candidates.extend(sorted(comp.glob(f"{stem}-history*.md")))
    for c in candidates:
        if c.is_file() and c not in seen_paths:
            seen_paths.add(c)
            found.append(c)
    return found


def _closed_box_key(body: str) -> str:
    return " ".join(body.split())[:120].casefold()


def count_archived_closed(active_path: Path, companions: list[Path]) -> int:
    """Unique non-rollup `[x]` boxes across `companions` not already in `active_path`."""
    if not companions:
        return 0
    active_closed: set[str] = set()
    try:
        active_lines = active_path.read_text(encoding="utf-8", errors="replace").split("\n")
        for lineno, state, body, _ in brc._boxes(active_path):
            if state == "x" and not (_ROLLUP.search(body) or _box_std_state(active_lines, lineno) == "rollup"):
                active_closed.add(_closed_box_key(body))
    except OSError:
        pass
    archived_closed: set[str] = set()
    for cp in companions:
        try:
            cp_lines = cp.read_text(encoding="utf-8", errors="replace").split("\n")
            for lineno, state, body, _ in brc._boxes(cp):
                if state != "x":
                    continue
                if _ROLLUP.search(body) or _box_std_state(cp_lines, lineno) == "rollup":
                    continue
                key = _closed_box_key(body)
                if key not in active_closed:
                    archived_closed.add(key)
        except OSError:
            continue
    return len(archived_closed)


_INTAKE_REF_RE = re.compile(r"\bintake-(\d{3,5})\b", re.I)
_BOX_ID_RE = re.compile(r"^\*\*([A-Za-z0-9_.:-]+)\*\*\s*(.*)")
_RESEARCH_SUBJ_RE = re.compile(r"\b(research|intake|stage[- ]?4|x-distilled|mega-batch)\b", re.I)
_ADD_OPEN_RE = re.compile(rf"^\+\s*{brc._BULLET}\[ \]\s*(.*)")
_REM_OPEN_RE = re.compile(rf"^-\s*{brc._BULLET}\[ \]\s*(.*)")
_ADD_DONE_RE = re.compile(rf"^\+\s*{brc._BULLET}\[[xX]\]\s*(.*)")


def _clean_box_snippet(raw: str) -> tuple[str | None, str]:
    s = " ".join(raw.strip().split())
    m = _BOX_ID_RE.match(s)
    if m:
        bid, rest = m.group(1), m.group(2).lstrip("—:-· ")
        return bid, (rest[:96] + "…" if len(rest) > 96 else rest)
    s_plain = re.sub(r"[*`]", "", s)
    return None, (s_plain[:96] + "…" if len(s_plain) > 96 else s_plain)


_CHURN_KINDS = ("ticked", "completed_archive", "removed_declined", "transferred_folded")
_DECLINE_EXIT_RE = re.compile(r"declin|won['’]?t[- ]?fix|supersed", re.IGNORECASE)


def _empty_inflow() -> dict:
    return {
        "open_intake_backed": 0, "open_followup_backed": 0,
        **{f"{kind}_{window}": 0 for window in ("7d", "48h")
           for kind in ("intake", "followup", "closed", "churn")},
        **{f"churn_breakdown_{window}": dict.fromkeys(_CHURN_KINDS, 0)
           for window in ("7d", "48h")},
        "recent_intakes": [], "recent_followups": [], "recent_churns": [],
    }


def collect_inflow_stats(repo_root: Path, handoff_files: dict[str, Path]) -> dict[str, dict]:
    """Consume canonical task identities once per commit, across edits and handoff moves.

    Retired records use path-qualified keys; collect() carries them into the graph summary.
    Full blobs make pure renames and annotations outside patch context observable.
    """
    from build_handoff_timeline import _canonical_boxes, _is_router, _path_state_stem

    out = {name: _empty_inflow() for name in handoff_files}
    owners = {}
    for name, path in handoff_files.items():
        owners[path.relative_to(repo_root).as_posix()] = name
        for box in _canonical_boxes(path.read_text(encoding="utf-8", errors="replace")):
            if box["open"]:
                origin = "intake" if _INTAKE_REF_RE.search(box["block"]) else "followup"
                out[name][f"open_{origin}_backed"] += 1
    cutoff_48h = int(datetime.now(timezone.utc).timestamp()) - 48 * 3600

    def git(*args):
        try:
            return subprocess.check_output(
                ["git", "-C", str(repo_root), *args], stderr=subprocess.DEVNULL,
                text=True, errors="replace", timeout=30)
        except (OSError, subprocess.SubprocessError):
            return ""

    raw = git("log", "--since=7.days", "--no-merges", "-M",
              "--format=COMMIT|%H|%ct|%cs|%s", "-p", "--", "handoffs/")
    recent_seen = defaultdict(set)
    for chunk in raw.split("COMMIT|")[1:]:
        header, _, patch = chunk.partition("\n")
        parts = header.split("|", 3)
        if len(parts) != 4:
            continue
        sha, stamp, day, subject = parts
        try:
            cts = int(stamp)
        except ValueError:
            continue
        in_48h = cts >= cutoff_48h
        ts = datetime.fromtimestamp(cts, timezone.utc).isoformat()
        before, after, destinations = [], [], {}
        fold = bool(re.search(r"\bfold(?:ed|ing)?\b", subject, re.IGNORECASE))
        folded_paths = set()
        for block in patch.split("diff --git a/")[1:]:
            paths = re.match(r"(.+?) b/(.+)\n", block)
            if not paths:
                continue
            old, new = paths.groups()
            if not re.match(r"handoffs/(active|blocked|completed|archived)/.+\.md$", old):
                continue
            old_text = git("show", f"{sha}^:{old}")
            new_text = git("show", f"{sha}:{new}")
            if re.search(r"^>\s*\*\*Folded into\b", new_text, re.MULTILINE | re.IGNORECASE):
                folded_paths.add(old)
            if _is_router(Path(old).stem):
                continue
            old_live = (old.split("/")[1] in ("active", "blocked")
                        and _path_state_stem(old) is not None)
            new_live = new.split("/")[1] in ("active", "blocked") and bool(new_text)
            if old_live:
                owner = owners.get(new) if new_live else None
                owner = owner or owners.get(old)
                if owner is None:
                    owner = "retired:" + old
                    out.setdefault(owner, _empty_inflow())
                owners[old] = owner
                rec = out[owner]
                if owner.startswith("retired:"):
                    header = "\n".join(old_text.splitlines()[:35])
                    rid = (re.search(r"\b(?:INF|EVL|RTG|PIP|REV|UFH|AP)-\d+\b", header)
                           or re.search(r"\b(?:INF|EVL|RTG|PIP|REV|UFH|AP)-\d+\b", subject)
                           or re.search(r"\b[A-Z][A-Z0-9]{1,9}-\d+\b", header))
                    rec.setdefault("retired", {
                        "id": rid.group() if rid else Path(old).stem,
                        "slug": Path(old).stem, "file": old,
                        "dest_state": new.split("/")[1] if new_text else "deleted",
                        "sha": sha, "date": day,
                    })
                destinations[old] = new if new_text else None
                before.extend(dict(box, path=old, owner=owner) for box in _canonical_boxes(old_text))
            after.extend(dict(box, path=new) for box in _canonical_boxes(new_text))

        # First consume unchanged state in place (including already-closed duplicates),
        # then edited flips, then cross-file transfers. Lists preserve multiplicity.
        pending = []
        for box in before:
            dest = destinations[box["path"]]
            hit = next((a for a in after if a["path"] == dest and a["key"] == box["key"]
                        and a["open"] == box["open"]), None)
            if hit is not None:
                after.remove(hit)
                if box["open"]:
                    pending.append((box, hit))
            elif box["open"]:
                pending.append((box, None))
        for box, hit in pending:
            if hit is None:
                dest = destinations[box["path"]]
                candidates = [a for a in after if a["key"] == box["key"]]
                # Prefer live transfers over archival copies left by a fold.
                candidates.sort(key=lambda a: (a["path"].split("/")[1] not in ("active", "blocked"),
                                               a["path"] != dest))
                if candidates:
                    hit = candidates[0]
                    after.remove(hit)
            rec = out[box["owner"]]
            dest = hit["path"] if hit else destinations[box["path"]]
            live_dest = dest and dest.split("/")[1] in ("active", "blocked")
            folded = fold or box["path"] in folded_paths
            if "retired" in rec and dest and not live_dest:
                rec["retired"]["dest_state"] = dest.split("/")[1]
            if hit and live_dest and hit["open"] and dest == destinations[box["path"]]:
                continue  # same task, including rewording and whole-file live renames
            if hit and _DECLINE_EXIT_RE.search(hit["text"]):
                kind = "removed_declined"
            elif hit and live_dest and dest != destinations[box["path"]]:
                kind = "transferred_folded"
            elif dest and not live_dest:
                kind = "transferred_folded" if folded else "completed_archive"
            elif hit and not hit["open"]:
                kind = "ticked"
            else:
                kind = "transferred_folded" if folded else "removed_declined"
            for window in ("7d", "48h") if in_48h else ("7d",):
                rec[f"churn_{window}"] += 1
                rec[f"churn_breakdown_{window}"][kind] += 1
                if kind in ("ticked", "completed_archive"):
                    rec[f"closed_{window}"] += 1
            if len(rec["recent_churns"]) < 8:
                cid, ctitle = _clean_box_snippet(box["text"])
                rec["recent_churns"].append({
                    "id": box["id"] or cid, "text": ctitle, "kind": kind,
                    "dest": dest if (dest and dest != box["path"] and (hit or not live_dest)) else None,
                    "sha": sha, "date": day, "window_48h": in_48h,
                })
        for box in after:
            if not box["open"] or box["path"].split("/")[1] not in ("active", "blocked"):
                continue
            owner = owners.get(box["path"])
            if owner is None:
                continue
            rec = out[owner]
            intakes = sorted({f"intake-{x}" for x in _INTAKE_REF_RE.findall(box["block"])}, reverse=True)
            origin = "intake" if intakes or _RESEARCH_SUBJ_RE.search(subject) else "followup"
            rec[f"{origin}_7d"] += 1
            if in_48h:
                rec[f"{origin}_48h"] += 1
            if box["key"] in recent_seen[owner]:
                continue
            recent_seen[owner].add(box["key"])
            recent = rec[f"recent_{origin}s"]
            if len(recent) < 5:
                bid, title = _clean_box_snippet(box["text"])
                recent.append({"id": bid, "title": title, "date": day, "ts": ts,
                               "window_48h": in_48h, "intakes": intakes[:3], "via": subject[:56]})
    return out


def _inflow_summary(nodes: list[dict], retired: list[dict]) -> dict:
    active = [n["inflow"] for n in nodes if "inflow" in n]
    records = active + retired
    summary = {f"{kind}_{window}": sum(r.get(f"{kind}_{window}", 0)
                                     for r in (active if kind in ("intake", "followup") else records))
               for window in ("7d", "48h") for kind in ("intake", "followup", "closed", "churn")}
    for window in ("7d", "48h"):
        summary[f"churn_breakdown_{window}"] = {
            kind: sum(r.get(f"churn_breakdown_{window}", {}).get(kind, 0) for r in records)
            for kind in _CHURN_KINDS}
        summary[f"retired_churn_{window}"] = [
            {**r["retired"], "exits": r[f"churn_{window}"], **r[f"churn_breakdown_{window}"]}
            for r in retired if r.get(f"churn_{window}")]
    return summary


def task_box_states(refs: set[str]) -> dict[str, dict]:
    """`{task_id: {"open": n, "closed": n, "where": [...]}}` for the referenced task ids.

    Live handoffs first; a ref not found there is looked up in `completed/` and `archived/` (a
    gate on a task whose handoff has since been completed must resolve, not dangle). Ids that are
    found nowhere are absent from the result — `--check` reports them as BAD GATE.
    """
    out: dict[str, dict] = {}
    if not refs:
        return out

    def scan(paths, wanted: set[str]) -> None:
        for p in paths:
            for lineno, state, body, _head in brc._boxes(p):
                tid = _l1.body_id(body.strip())       # THE shared box-id rule (Fable review S2)
                if not tid or tid not in wanted:
                    continue
                rec = out.setdefault(tid, {"open": 0, "closed": 0, "where": []})
                rec["closed" if state == "x" else "open"] += 1
                rec["where"].append(f"{p.relative_to(REPO_ROOT)}:{lineno}")

    scan(handoff_paths().values(), set(refs))
    missing = set(refs) - set(out)
    if missing:
        scan([p for d in ("completed", "archived") for p in sorted((ACTIVE.parent / d).glob("*.md"))],
             missing)
    return out


def parse_index_rows(index: Path) -> list[dict]:
    """Rows in the thin schema. Files not yet migrated simply yield nothing."""
    if not index.exists():
        return []
    rows, gen = [], False
    for lineno, line in enumerate(index.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        if "<!-- generated:start -->" in line:
            gen = True                         # the generated table (I.2) is a view, never a hand-written row
        if "<!-- generated:end -->" in line:
            gen = False
            continue
        if gen or not _ROW_ID.match(line):
            continue
        cells = [c.strip() for c in _SPLIT.split(line.strip())]
        # leading/trailing empties from the outer pipes
        cells = cells[1:-1] if cells and cells[0] == "" else cells
        if len(cells) != 5:
            rows.append({"id": cells[0] if cells else "?", "track": "", "index": index.name,
                         "line": lineno, "handoff": None, "next_action": "",
                         "deps": [], "malformed": len(cells)})
            continue
        rid, track, handoff_cell, action, deps = cells
        links = _LINK.findall(handoff_cell)
        rows.append({
            "id": rid, "track": track, "index": index.name, "line": lineno,
            "handoff": Path(links[0]).name if links else None,
            "next_action": action,
            "deps": [d.strip() for d in deps.replace("—", "").split(",") if d.strip()],
        })
    return rows


def collect() -> dict:
    rows = [r for i in DOMAIN_INDICES for r in parse_index_rows(ACTIVE / i)]
    owner, dupes = {}, defaultdict(list)
    for r in rows:
        if not r["handoff"]:
            continue
        dupes[r["handoff"]].append(r)
        owner.setdefault(r["handoff"], r)

    hpaths = handoff_paths()
    inflows = collect_inflow_stats(REPO_ROOT, hpaths)
    handoffs = {}
    for name, p in sorted(hpaths.items()):
        st = scan_handoff(p)
        row = owner.get(name)
        st["prune"] = prune_signal(p, st)
        if st["total"] > 0:
            arch_c = count_archived_closed(p, companion_history_files(name, p.parent.parent))
            if arch_c > 0:
                st["closed_in_file"] = st["closed"]
                st["archived_closed"] = arch_c
                st["closed"] += arch_c
                st["total"] += arch_c
        if name in inflows:
            st["inflow"] = inflows[name]
        st["last_advanced"] = last_advanced(p)
        st["state"] = "blocked" if p.parent == BLOCKED else "active"
        st["owner_index"] = row["index"] if row else None
        st["row_id"] = row["id"] if row else None
        handoffs[name] = st

    domains = defaultdict(lambda: {"handoffs": 0, "open": 0, "blocked": 0, "oldest_advance": None})
    for name, st in handoffs.items():
        d = st["owner_index"] or "UNASSIGNED"
        agg = domains[d]
        agg["handoffs"] += 1
        agg["open"] += st["open"]
        agg["blocked"] += st["blocked"]
        la = st["last_advanced"]
        if la and (agg["oldest_advance"] is None or la < agg["oldest_advance"]):
            agg["oldest_advance"] = la

    # ROW-ID COLLISIONS (added 2026-08-27).
    #
    # `rows` below is keyed BY ID, so two rows sharing an id do not merely go
    # unreported — the later one silently overwrites the earlier, which then
    # disappears from every check in this file (schema, dead link, prose length,
    # deps). The checker reported "0 problems" over exactly such a collision:
    # two INF-63 rows, one allocated locally while the other sat unfetched in
    # origin/main, merged into one index. Nothing downstream could see it.
    #
    # Collected BEFORE the dict comprehension collapses them, which is the only
    # place the second row still exists.
    id_sites: dict[str, list[str]] = {}
    for r in rows:
        id_sites.setdefault(r["id"], []).append(f"{r['index']}:{r['line']}")

    out = {"schema": "index_state.v1", "handoffs": handoffs,
           "retired_inflows": [r for r in inflows.values() if "retired" in r],
           "domains": dict(domains),
           "rows": {r["id"]: r for r in rows},
           "row_id_collisions": {i: s for i, s in id_sites.items() if len(s) > 1},
           "duplicates": {h: [r["index"] for r in v] for h, v in dupes.items() if len(v) > 1}}
    # Per-track gates: resolve the TASK-id refs (anything that is not a row id). Only present when
    # some handoff is track-gated, so a legacy tree's state file is byte-identical.
    task_refs = {g for st in handoffs.values() for t in st.get("tracks", ())
                 for g in (t["gates"] or ()) if g not in out["rows"] and not is_track_ref(g, out["rows"])}
    if any("tracks" in st for st in handoffs.values()):
        out["gate_tasks"] = task_box_states(task_refs)
    return out


def collect_light() -> dict:
    """Box-index-only state (C0.2): rows + per-handoff row_id/open/tracks WITHOUT `classify()` (27 s) or the
    `last_advanced` pickaxe. `open` here = unticked, non-roll-up, non-frozen, non-guarded boxes (= collect()'s
    open + blocked, the only thing box_index.build reads; any of them keeps a row ref
    unresolved), which is what `box_index.build` needs for gate resolution; the full counts stay in `collect()`."""
    rows = [r for i in DOMAIN_INDICES for r in parse_index_rows(ACTIVE / i)]
    owner = {}
    for r in rows:
        if r["handoff"]:
            owner.setdefault(r["handoff"], r)
    handoffs = {}
    for name, p in sorted(handoff_paths().items()):
        lines = p.read_text(encoding="utf-8", errors="replace").split("\n")
        secs = scan_tracks(p)
        per: dict[str, dict] = {}
        n_open = 0
        for lineno, state, body, _head in brc._boxes(p):
            if state == "x" or _ROLLUP.search(body):
                continue
            std = _box_std_state(lines, lineno)
            if std in ("rollup", "frozen"):
                continue
            if brc.box_is_guarded(p, lineno):   # review: same exclusion collect() applies (guarded != open/blocked)
                continue
            n_open += 1
            sec = next((t for t in secs if t["line"] < lineno <= t["end"]), None)
            if sec:
                per[sec["name"]] = per.get(sec["name"], 0) + 1
        row = owner.get(name)
        st = {"open": n_open, "blocked": 0, "row_id": row["id"] if row else None}
        if secs:
            st["tracks"] = [{"name": t["name"], "open": per.get(t["name"], 0), "blocked": 0} for t in secs]
        handoffs[name] = st
    return {"handoffs": handoffs, "rows": {r["id"]: r for r in rows}}


def render_block(state: dict) -> str:
    lines = [BEGIN,
             "| Domain | Handoffs | Open | Blocked | Oldest advance |",
             "|--------|----------|------|---------|----------------|"]
    for d in sorted(state["domains"], key=lambda k: (k == "UNASSIGNED", k)):
        a = state["domains"][d]
        label = d.replace("-index.md", "").replace(".md", "")
        lines.append(f"| {label} | {a['handoffs']} | {a['open']} | {a['blocked']} | "
                     f"{a['oldest_advance'] or '—'} |")
    lines.append(END)
    return "\n".join(lines)


GEN_START, GEN_END = "<!-- generated:start -->", "<!-- generated:end -->"
GEN_HEAD = ("| ID | Handoff | Next action (generated) | Deps | Rank | Open/Blocked/Frozen | Last advanced |\n"
            "|---|---|---|---|---|---|---|")
_ROW_REF = re.compile(r"^[A-Z]{3}-\d+$")
_DEPENDS_ON = re.compile(r"^\*\*Depends on\*\*:\s*(.*)$")


def _cell(text: str) -> str:
    return " ".join(str(text).replace("|", "/").split())


def generated_next_action(boxes: list[dict], exclude: set[str] | None = None) -> str:
    """Handoff standard I.2(c): the top DISPATCHABLE box (C0.1: the same `box_index.skip_reason` predicate
    taskflow/select.py uses -- lint, inputs, holds, gates, placement, class, held files), else HELD / BLOCKED /
    FROZEN / NEEDS-OWNER. Never a lint-failing or non-dispatchable box."""
    import box_index
    exclude = set(exclude or ())   # holds arrive on the records from holds.yaml (C3)
    live = [b for b in boxes if b.get("state") != "done"]
    live.sort(key=lambda b: (b.get("pos_in_backlog") is None, b.get("pos_in_backlog") or 0, b.get("line", 0)))
    for b in live:
        if box_index.dispatchable(b, exclude):
            body = re.sub(r"^\s*[-*] \[.\]\s*", "", b.get("text", ""))
            if b.get("id"):
                body = re.sub(r"^\*\*\s*(?:❄\s*)?" + re.escape(b["id"]) + r"\s*[—:–-]?\s*", "", body)
                return _cell(f"**{b['id']}** {body.replace('**', '').strip()[:110]}")
            return _cell(body.replace("**", "").strip()[:110])
    held = sorted({h for b in live for h in b.get("holds") or []})
    if held or (live and Path(live[0].get("file", "")).name in exclude):
        return _cell("FROZEN (operator hold" + (": " + ", ".join(held[:4]) if held else "") + ")")
    gated = sorted({g for b in live if b.get("state") == "open" and b.get("gate_open") for g in b.get("gate") or []})
    if gated:
        return _cell("BLOCKED: " + ", ".join(gated[:6]))
    frozen = [b for b in live if b.get("state") == "frozen"]
    pending = [b for b in live if b.get("state") in ("open", "needs-owner")]
    if pending:   # open but not admissible (lint / inputs / class / placement / proposal) -> owner must act
        return f"NEEDS-OWNER: {len(pending)}"
    if frozen:
        return _cell(f"FROZEN until {frozen[0].get('frozen_until') or '?'}"[:140])
    return "—"


MOVES = ACTIVE / ".moves.jsonl"   # C4: one line per moved box {box_id, text_sha, from, to, at} (handoff_box split-file)


def load_moves(path: Path | None = None) -> list[dict]:
    path = MOVES if path is None else path
    out = []
    try:
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if isinstance(d, dict) and d.get("from") and d.get("to") and d.get("op") != "assign-id":
                out.append(d)       # assign-id lines are identity renames in place, not file moves
    except OSError:
        pass
    return out


def moved_to(hname: str, moves: list[dict]) -> list[str]:
    """Files that boxes of `hname` moved to (chains followed: a.md -> b.md -> c.md lands on c.md), in first-move order."""
    out: list[str] = []
    frontier, seen = [hname], {hname}
    while frontier:
        f = frontier.pop(0)
        for m in moves:
            if m["from"] == f and m["to"] not in seen:
                seen.add(m["to"])
                frontier.append(m["to"])
                out.append(m["to"])
    return out


def _current_links(hname: str, moves: list[dict], owned: set[str]) -> tuple[list[str], list[str]]:
    """(files the generated row links, files whose boxes it counts) after a split: a file whose track moved out keeps
    its own link when it still exists and gains the destinations no other row owns; a file that moved away entirely
    is replaced by its destinations (C4 gap 3: generated rows never link a moved-away file)."""
    dests = [d for d in moved_to(hname, moves) if d not in owned and (ACTIVE / d).exists()]
    here = [hname] if (ACTIVE / hname).exists() or not dests else []
    return here + dests, here + dests


def render_domain_tables(state: dict, bdoc: dict, prio: dict) -> dict[str, str]:
    """{domain index file: generated table} — handoff standard I.2(c), emitted BESIDE the hand-written rows (Stage B).
    Next action = top dispatchable box (.box-index.json); Deps = the row's hand Deps ∪ `gate:` row refs in its
    boxes ∪ the handoff header `**Depends on**` row ids; Rank = backlog-priority.json."""
    by_file: dict[str, list[dict]] = defaultdict(list)
    for b in (bdoc.get("boxes") or {}).values():
        by_file[Path(b.get("file", "")).name].append(b)
    prows = (prio or {}).get("rows", {}) if isinstance(prio, dict) else {}
    out: dict[str, list[str]] = {i: [] for i in DOMAIN_INDICES}
    moves = load_moves()
    for rid, r in sorted(state["rows"].items()):
        idx, hname = r.get("index"), r.get("handoff")
        if idx not in out or not hname:
            continue
        owned = {h for h, st in state["handoffs"].items() if st.get("owner_index") and h != hname}
        links, counted = _current_links(hname, moves, owned)
        boxes = [b for f in counted for b in by_file.get(f, [])]
        deps = set(r.get("deps") or [])
        deps |= {g.split("#")[0] for b in boxes for g in (b.get("gate") or []) if _ROW_REF.match(g.split("#")[0])}
        hp = ACTIVE / hname
        if hp.exists():
            for line in hp.read_text(encoding="utf-8", errors="replace").split("\n")[:60]:
                m = _DEPENDS_ON.match(line.strip())
                if m:
                    deps |= set(re.findall(r"\b[A-Z]{3}-\d+\b", m.group(1)))
        deps.discard(rid)
        h = state["handoffs"].get(hname, {})
        rank = (prows.get(rid) or {}).get("rank")
        out[idx].append((rank is None, rank or 0, rid,
                         f"| {rid} | {' + '.join(f'[{f}]({f})' for f in links)} | {generated_next_action(boxes)} | "
                         f"{', '.join(sorted(deps)) or '—'} | {rank if rank is not None else '—'} | "
                         f"{h.get('open', 0)}/{h.get('blocked', 0)}/{h.get('frozen', 0)}{_owner_note(boxes)} | "
                         f"{h.get('last_advanced') or '—'} |"))
    return {i: "\n".join([GEN_START, GEN_HEAD] + [x[3] for x in sorted(rows)] + [GEN_END])
            for i, rows in out.items()}


def _owner_note(boxes: list[dict]) -> str:
    """C1: ` · needs-owner n (p proposals)` when the handoff has NEEDS-OWNER boxes."""
    n = sum(1 for b in boxes if b.get("state") == "needs-owner")
    p = sum(1 for b in boxes if b.get("state") == "needs-owner" and b.get("proposed_by"))
    return (f" · needs-owner {n}" + (f" ({p} proposals)" if p else "")) if n else ""


def splice_domain_table(text: str, block: str) -> str:
    if GEN_START in text and GEN_END in text:
        pre, rest = text.split(GEN_START, 1)
        _, post = rest.split(GEN_END, 1)
        return pre + block + post
    section = ("## Rows (generated)\n\nGenerated by `scripts/handoffs/index_state.py` from `.box-index.json`, the handoff "
               "headers and `backlog-priority.json` (handoff standard I.2). Do not edit; the hand-written rows above stay "
               "authoritative until Stage C.\n\n" + block + "\n\n")
    if "\n## Cross-domain" in text:
        pre, post = text.split("\n## Cross-domain", 1)
        return pre.rstrip("\n") + "\n\n" + section + "## Cross-domain" + post
    return text.rstrip("\n") + "\n\n" + section


def domain_table_updates(state: dict, bdoc: dict) -> dict[str, str]:
    """{index file: new text} for indices whose generated table differs from what is on disk."""
    prio, _ = load_priority_file(PRIORITY_FILE)
    upd = {}
    for idx, block in render_domain_tables(state, bdoc, prio).items():
        p = ACTIVE / idx
        if not p.exists():
            continue
        old = p.read_text(encoding="utf-8")
        new = splice_domain_table(old, block)
        if new != old:
            upd[idx] = new
    return upd


def write_block(state: dict) -> bool:
    """Splice the rollup into the master index. Returns True if the file changed."""
    text = MASTER.read_text(encoding="utf-8")
    block = render_block(state)
    if BEGIN in text and END in text:
        pre, rest = text.split(BEGIN, 1)
        _, post = rest.split(END, 1)
        new = pre + block + post
    else:
        new = text.rstrip("\n") + "\n\n## Backlog state (generated)\n\n" + block + "\n"
    if new != text:
        MASTER.write_text(new, encoding="utf-8")
        return True
    return False


def derive_readiness(nodes: list[dict], edges: list[dict],
                     task_states: dict[str, dict] | None = None) -> dict[str, int]:
    """Stamp `readiness` + `blocked_by` on every node IN PLACE; return the tally.

    THE RULE, and only this rule: a node is **blocked** iff at least one of its `dep` edge
    targets still has `open > 0`. Otherwise it is **ready**. A node with `open == 0` of its own
    is neither — it is `no_open`.

    THREE VALUES, NOT TWO. `no_open` is deliberately not called "closed" or "done": `open` here
    is the count of DISPATCHABLE boxes from `scan_handoff`, so `open == 0` also covers a handoff
    whose remaining boxes are all guarded (DO-NOT-DISPATCH / reusable checklist) or refused by
    `backlog_row_check.classify`. Calling that "closed" would assert a completion the counts do
    not support, and folding it into "ready" would put ten undispatchable rows on the dispatch
    frontier. It is the absence of a question, not an answer to one. Same ruling as this module's
    header ("WHY `open == 0` IS NOT 'COMPLETE'"), applied one level down.

    DERIVED, NEVER AUTHORED — exactly like `open` and `last_advanced`. There is no readiness
    column in the thin-row contract and there must not be one: the contract's ratified rule is
    that a row carries a pointer and a next step, and status never goes in a row. Readiness is
    status, and a hand-written one would be wrong within a day of the row it depends on moving.

    UNKNOWN DEP IDS ARE SKIPPED, not treated as blocking. `--check`'s `BAD DEP` already owns
    that error; making a dangling id also gate its source would report one bad cell twice and,
    worse, would silently park a dispatchable row behind a typo.

    NOT the same word as `node["state"]`, which is `active`/`blocked` meaning WHICH DIRECTORY
    the handoff file sits in (`handoffs/blocked/`). That is a filing decision a human made about
    the whole handoff; this is a computed property of the dep graph. A node can be
    `state="active"` + `readiness="blocked"`, or `state="blocked"` + `readiness="ready"` — both
    are meaningful and neither is a defect. They are never merged.

    Cycles are NOT special-cased here: every row on a dep cycle whose members have open work
    comes out `blocked`, which is the honest answer (none of them can ever become ready).
    `dep_cycles()` in `--check` is what names the cycle as a defect; this function only reports
    the consequence.

    PER-TRACK GATES (BRF-T2-1). A node carrying `tracks` (a track-gated folded handoff, see
    `scan_tracks`) is decided per track instead: a track with a `<!-- gate: … -->` marker is
    blocked ONLY by its own gates (a row id gates while that row has dispatchable work; a
    `<ROW>#<track>` ref gates while that one track of a track-gated node has dispatchable work; a
    task id gates while any box with that id is unticked — `task_states`); a track without a marker, and
    the `(untracked)` boxes, inherit the row's `dep` gates exactly as above. The row's own `Deps`
    therefore do not gate a track that declared its gates. Node level is derived from the tracks:
    `ready` if ANY track is ready, else `blocked` if any is blocked, else `no_open`; `blocked_by`
    is the union over blocked tracks when the node is blocked, `[]` otherwise. Each track gets its
    own `readiness` + `blocked_by`. Unknown gate refs are skipped (BAD GATE in `--check` owns
    them), mirroring unknown dep ids. Nodes without `tracks` take the legacy path unchanged.
    """
    open_by_id = {n["id"]: n.get("dispatchable", n.get("open", 0)) for n in nodes}
    gates: dict[str, set[str]] = {}
    for e in edges:
        if e.get("kind") != "dep":
            continue
        target_open = open_by_id.get(e["to"])
        if target_open is None:
            continue                       # unknown id — BAD DEP owns it; never gate on a typo
        if target_open > 0:
            gates.setdefault(e["from"], set()).add(e["to"])

    task_states = task_states or {}

    track_open = {f"{n['id']}#{t['name']}": t.get("dispatchable", t.get("open", 0))
                  for n in nodes for t in (n.get("tracks") or ())}

    def gate_open(ref: str) -> bool | None:
        if ref in open_by_id:
            return open_by_id[ref] > 0
        if ref in track_open:              # `<ROW>#<track>`: that one track has dispatchable work
            return track_open[ref] > 0
        if ref in task_states:
            return task_states[ref].get("open", 0) > 0
        return None                        # unknown ref — BAD GATE owns it; never gate on a typo

    counts = {"ready": 0, "blocked": 0, "no_open": 0}
    for n in nodes:
        blockers = sorted(gates.get(n["id"], ()))
        if n.get("tracks"):
            union: set[str] = set()
            for t in n["tracks"]:
                if t.get("gates") is None:
                    tb = blockers
                else:
                    tb = sorted(g for g in t["gates"] if gate_open(g))
                t["blocked_by"] = tb
                if t.get("dispatchable", t.get("open", 0)) == 0:
                    t["readiness"] = "no_open"
                elif tb:
                    t["readiness"] = "blocked"
                    union.update(tb)
                else:
                    t["readiness"] = "ready"
            kinds = {t["readiness"] for t in n["tracks"]}
            if n.get("dispatchable", n.get("open", 0)) == 0:
                n["readiness"] = "no_open"
            elif "ready" in kinds:
                n["readiness"] = "ready"
            elif "blocked" in kinds:
                n["readiness"] = "blocked"
            else:
                n["readiness"] = "no_open"
            n["blocked_by"] = sorted(union) if n["readiness"] == "blocked" else []
            counts[n["readiness"]] += 1
            continue
        n["blocked_by"] = blockers
        if n.get("dispatchable", n.get("open", 0)) == 0:
            n["readiness"] = "no_open"
        elif blockers:
            n["readiness"] = "blocked"
        else:
            n["readiness"] = "ready"
        counts[n["readiness"]] += 1
    return counts


GATE_BUCKETS = ("actionable", "inference_gated", "operator_gated", "dep_blocked")
# Explicit markers only: bracket tags, shouted words, or a leading word. Plain prose ("blocked GEMM") never counts.
_HELD_MARK = re.compile(r"(?i:\[(?:blocked|deferred|parked|hold|on[- ]hold)\b[^\]]*\])|"
                        r"\b(?:BLOCKED|DEFERRED|PARKED|ON HOLD|HELD)\b")
_OPERATOR_MARK = re.compile(r"(?i:\[(?:operator|hitl|hil)\b[^\]]*\]|\bcolab\b|\boff-host\b|"
                            r"stack[- ]change (?:approval|gate|sign-?off))|\b(?:HITL|HIL|D9)\b")
_HARDWARE_MARK = re.compile(r"(?i:\[(?:mi210|gpu|cpu[- ]bench)\b[^\]]*\]|\bsoak(?:ing)?\b|"
                            r"\b(?:needs|requires|gated on|waits? (?:on|for)|blocked on)\b[^.;\n]{0,40}?"
                            r"(?:\bMI210\b|\bGPU\b|CPU[- ]bench|llama-server|quiet host|whole[- ]host))")


# The patterns below run on the block with whitespace collapsed, so a hard-wrapped phrase still matches.
_BOX_REF = r"(?-i:\b[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*-\d+[a-z]?\b)"
_WAIT_DEP = re.compile(
    rf"stays (?:\[ \] )?open (?:solely )?(?:pending|until)\b[^.;]{{0,80}}?(?:\bsoak|\bhold\b|\banother box\b|{_BOX_REF})|"
    rf"\bsoak[- ]window\b|\bpending[- ](?:after|post)[- ](?:the )?(?:next )?(?:API |stack )?reload|"
    rf"\bwaiting on (?:another box|{_BOX_REF})", re.I)
_OPERATOR_WAIT = re.compile(
    r"\boperator (?:decision|approval|signature)\b|\bneeds an operator\b|\bhuman-only\b|\bratify script\b|"
    r"\brun/pause decision\b|\boperator\b[^.;]{0,60}?\brelaunch window\b|\brelaunch window\b[^.;]{0,60}?\boperator\b|"
    r"\bamendment bundle signed\b|(?<!merged )\bupstream PRs?\b(?!\s*#)|\bhardware proposal\b|\bMI350P\b|"
    r"\bpublication outline\b|\boperator click\b|\bconfigure github pages\b|\bgodaddy domain\b|"
    r"\bhost-side delegation\b|\boperator/host change\b|\bowner confirmations\b|"
    r"\bowner successors\b|\bcancel confirmation\b", re.I)
# Explicit sequencing / stack-change / live-work conditions: these hold even on a "non-inference" box.
_SEQUENCED = re.compile(
    rf"\bonly after\b[^.;]{{0,80}}?\b(?:pass(?:es)?|(?:are|is) fixed)\b|(?<!not )(?<!no longer )\bgated on\b|"
    rf"\bopens only if\b|\bafter {_BOX_REF} (?:correctness|parity|pass(?:es)?)\b|\bpost-v(?:11\b|7-promotion\b)|"
    rf"\bafter the re-embed\b", re.I)
_STACK_PACKAGE = re.compile(
    r"\bin the next stack-change package\b|\bbundle with the next signed stack change\b|"
    r"\bthrough the stack-change pipeline\b|\bgoverned package\b|\bdecide enabling the flag\b|"
    r"\bchoose per-role values\b", re.I)
_PARTIAL = re.compile(r"\bpartial\b|\bpartly present\b|\bplumbing already exists\b|\bwired into\b", re.I)
# "stays open until merged" is a landing wait, not a runtime one.
_PARTIAL_REMAINDER = re.compile(
    r"\bstays (?:\[ \](?! open until merged)|open\b(?! until merged))|\bpending (?:live|gpu|research)\b|"
    r"\bapi is reloaded\b|\bfresh sidecar receipt\b|\blive runtime\b|\bmeasured\b[^.;]{0,60}?\bvalues\b|"
    r"\bremaining: choose\b|\breceipt-measured\b|\blive no-harm\b", re.I)
_LIVE_WORK = re.compile(
    r"\borganic\b[^.;]{0,40}?\btraffic accrue|\bcompare live /chat\b|\blive no-harm\b|"
    r"\bmatched 30-request comparison\b|\brun identical tasks through\b|\bgfx90a mfma\b|"
    r"\bhip registered shared arena\b|\bllama\.cpp-experimental\b|\bre-emit verifier rows\b|"
    r"\bonce the API is back up\b|\bunder the live \d+-worker API\b|"
    r"\bmemory evaluation matrix\b|\brepeated end-to-end seeds\b|"
    r"\bstore_not_found\b|\bonce a profile store exists\b|"
    r"\bqueue_status\.py\b[^.;]{0,100}\brunnable READY rows\b", re.I)
_CLASS_INFERENCE = re.compile(r"(?:·|^\s*[-*])\s*\**class\**:\s*\**inference\b", re.I | re.M)
_LIVE = r"(?<![\w-])(?:live|inference|reload|relaunch|traffic|shadow|stack|run|served embedder|fresh baseline)(?![\w-])"
_WAITS = r"\b(?:pending|needs?|awaits?|awaiting|waits?|waiting|remains?|stays (?:\[ \] )?open|box stays)\b"
# An already-built partial: what is left is the live measurement. Overrides the "non-inference" self-description.
_BUILT_WAITING = re.compile(
    rf"\bcheckpoint #\d+\b(?=.{{0,200}}?\bpartial\b).{{0,300}}?{_WAITS}[^;]{{0,120}}?{_LIVE}|"
    rf"\bbuild done\b.{{0,200}}?(?<![\w-])(?:live|smoke|inference)(?![\w-])", re.I)
_INFERENCE_WAIT = re.compile(
    r"\bneeds an? (?:inference|gpu) window\b|\blive stack\b|\bstack is down\b|\brelaunch window\b|"
    r"\b48 ?h bootstrap\b|\bwall-hrs?\b|\bmeasure\b[^.;]{0,60}?\brate\b|\bre-baseline\b|"
    r"\bcalibrate the judge\b|\brun the\b[^.;]{0,60}?\bprobe\b", re.I)
_NO_INFERENCE = re.compile(r"\bnon-inference\b|\bzero[- ](?:compute|inference)\b|\bdoable now\b|"
                           r"\bdesign work\b|\bcode-only\b", re.I)

# Narrow runtime acceptance phrases, including checkpoint tails on otherwise offline work.
_RUNTIME_ACCEPTANCE = re.compile(
    r"\bpending\b[^;]{0,100}?\b(?:inference (?:a/b|eval)|live (?:paired|delegation)|"
    r"prospective[^;]{0,60}?traffic)\b|"
    r"\bstays open until live stack captures accrue\b|\brequires live local inference\b|"
    r"\ba/b on the eval tower\b|\bafter real traffic accumulates\b|"
    r"\bat the next api reload\b|\benable capture at reload and validate real-session traces\b|"
    r"\bper-role launch receipts\b|\bawaits the first autopilot trials after hold\b|"
    r"\bcannot be verified with the stack down\b|\bwhen factual_risk\.py is assessed for shadow.?enforce\b|"
    r"\bopen: the receipt\b[^;]{0,100}?\binference-gated\b|"
    r"\baudit: sv\. related to v11 native scoring[^.]*\. inference\.", re.I)
_HOLD_RELEASE = re.compile(
    r"\boperator explicitly lifts hold\b|\b(?:re-proved|re-check[^.;]{0,40}) at hold-lift\b|"
    r"\boperator edit needed\b", re.I)

# Specific residual-work statements override a box's non-inference label.
_RESIDUAL_DEP = re.compile(
    r"\b(?:P\d+\s*[–-]\s*P\d+) are FROZEN\b[^;]*;[^;]*\bdone\b[^;]*"
    r"\broll-up: children carry the work\b|"
    r"\bbox\s+[\w-]+\s*\(dep\)|"
    r"\bnot ticked until\s+[\w-]+\s+lands\b.{0,80}\bsub-tasks below are the remainder\b", re.I)
_RESIDUAL_LIVE = re.compile(
    r"\bcapture\s+two\s+[\w.]+\s+frontdoor windows\b[^;]*\bafter the next stack start\b|"
    r"\boffline replay builder DONE\b.{0,500}\bunjudgeable pending\b.{0,80}\blive windows\b|"
    r"\bphase [a-z] verdict:\s*which fixes measurably change\b[^.;]*\bon the\s+\d+B\b|"
    r"\bmove the demonstrated client fixes\b.{0,200}\bexperiment drivers\b.{0,200}"
    r"\bshared, model-independent harness settings\b", re.I)


def box_text(lines: list[str], i: int) -> str:
    """`own_block` of the checkbox at 0-based `i`, continued over blank lines into its indented notes."""
    text, nums = _l1.own_block(lines, i)
    indent = len(lines[i]) - len(lines[i].lstrip())
    j = nums[-1] + 1
    while j < len(lines):
        line = lines[j]
        if line.strip():
            if (len(line) - len(line.lstrip()) <= indent or line.lstrip().startswith("#")
                    or _l1.CHECKBOX.match(line)):
                break
            text += "\n" + line
        j += 1
    return text


def hold_release_context(lines: list[str], i: int) -> bool:
    """Recognize the hold-lift condition inherited from a parent checklist label."""
    indent = len(lines[i]) - len(lines[i].lstrip())
    for line in reversed(lines[:i]):
        if not line.strip() or len(line) - len(line.lstrip()) >= indent:
            continue
        if _l1.CHECKBOX.match(line):
            return False
        if re.search(r"restart-preconditions checklist.*each must be re-proved at hold-lift", line, re.I):
            return True
    return False


def gate_bucket(text: str, rec: dict | None = None, refused: str | None = None) -> str:
    """The ONE primary bucket of an open box: dep_blocked -> operator_gated -> inference_gated -> actionable.

    `text` is the box's own block, `rec` its `.box-index.json` record, `refused` why `classify()` refused it.
    "actionable" means no known blocker; it is NOT the dispatcher predicate (`box_index.skip_reason`), which
    also refuses boxes for form (lint, outside `### Backlog`, needs-owner)."""
    rec = rec or {}
    flat = " ".join(text.replace("`", "").split())
    cls = rec.get("class")
    if cls is None:
        tag = re.search(r"\[(non-inference|inference|operator-decision|blocked-external)\]", text)
        cls = tag.group(1) if tag else ("inference" if _l1.INFER.search(text) else "non-inference")
    if (rec.get("gate_open") or rec.get("gate_unknown") or rec.get("holds") or rec.get("inputs_missing")
            or refused == "dep" or cls == "blocked-external" or _HELD_MARK.search(text)
            or _WAIT_DEP.search(flat) or _SEQUENCED.search(flat) or _RESIDUAL_DEP.search(flat)):
        return "dep_blocked"
    if (refused == "operator" or cls == "operator-decision" or _l1.OPER.search(text)
            or _OPERATOR_MARK.search(text) or _OPERATOR_WAIT.search(flat)
            or _STACK_PACKAGE.search(flat) or _HOLD_RELEASE.search(flat)):
        return "operator_gated"
    if (cls == "inference" or _CLASS_INFERENCE.search(text) or _BUILT_WAITING.search(flat)
            or _RUNTIME_ACCEPTANCE.search(flat) or _RESIDUAL_LIVE.search(flat)):
        return "inference_gated"
    if _LIVE_WORK.search(flat) or (_PARTIAL.search(flat) and _PARTIAL_REMAINDER.search(flat)):
        return "inference_gated"
    if not _NO_INFERENCE.search(flat) and (_HARDWARE_MARK.search(text) or _INFERENCE_WAIT.search(flat)):
        return "inference_gated"
    return "actionable"


def effective_readiness(node: dict) -> str:
    """Honest handoff-level verdict from `gate_breakdown` plus the handoff-level blockers."""
    gb = node["gate_breakdown"]
    if node.get("open", 0) == 0:
        return "clear"
    if node.get("blocked_by") or node.get("state") == "blocked" or gb["dep_blocked"] == node["open"]:
        return "blocked"
    if gb["actionable"]:
        return "actionable"
    return "inference_only" if gb["inference_gated"] else "operator_gated"


def derive_gate_breakdown(nodes: list[dict], state: dict, records: dict, paths: dict) -> None:
    """Stamp `gate_breakdown`, `actionable_open`, `effective_readiness` on every node (after derive_readiness).

    Walks exactly the boxes `scan_handoff` counts into `open`, so the buckets sum to `node["open"]`. A box the
    state counts but the file no longer yields lands in dep_blocked: unknown is never claimed actionable."""
    for n in nodes:
        gb = dict.fromkeys(GATE_BUCKETS, 0)
        path = paths.get(n["handoff"]) if n.get("handoff") else None
        if path is not None:
            lines = path.read_text(encoding="utf-8", errors="replace").split("\n")
            refused = state["handoffs"].get(n["handoff"], {}).get("refused", {})
            blocked_tracks = [t for t in n.get("tracks") or () if t.get("readiness") == "blocked"]
            sections = scan_tracks(path) if blocked_tracks else []
            names = {t["name"] for t in blocked_tracks}
            for lineno, mark, body, _head in brc._boxes(path):
                std = _box_std_state(lines, lineno)
                if mark == "x" or std in ("rollup", "frozen") or _ROLLUP.search(body):
                    continue
                sec = next((t for t in sections if t["line"] < lineno <= t["end"]), None)
                if n.get("state") == "blocked" or (names and (sec["name"] if sec else UNTRACKED) in names):
                    gb["dep_blocked"] += 1
                    continue
                text = box_text(lines, lineno - 1) if _l1.CHECKBOX.match(lines[lineno - 1]) else body
                bucket = gate_bucket(text, records.get((n["handoff"], lineno)), refused.get(str(lineno)))
                if bucket == "actionable" and hold_release_context(lines, lineno - 1):
                    bucket = "operator_gated"
                gb[bucket] += 1
        gb["dep_blocked"] += max(0, n.get("open", 0) - sum(gb.values()))
        n["gate_breakdown"] = gb
        n["actionable_open"] = gb["actionable"]
        n["effective_readiness"] = effective_readiness(n)


def box_gate_edges(nodes: list[dict], records: dict, dep_edges: list[dict]) -> list[dict]:
    """Cross-handoff edges from UNRESOLVED box-level `gate:` refs (box id, row id or `ROW#track`).

    Same direction as `dep`: `from` waits on `to`. A pair that already has a `dep` edge is not repeated, and a
    resolved gate draws nothing. These never feed `readiness`: only some boxes of `from` are gated."""
    by_handoff = {n["handoff"]: n["id"] for n in nodes if n.get("handoff")}
    ids = {n["id"]: n for n in nodes}
    box_home: dict[str, set[str]] = defaultdict(set)
    for (name, _line), r in records.items():
        if r.get("id") and r.get("state") != "done" and name in by_handoff:
            box_home[r["id"]].add(by_handoff[name])
    have = {(e["from"], e["to"]) for e in dep_edges if e["kind"] == "dep"}
    found: set[tuple[str, str]] = set()
    for (name, _line), r in records.items():
        src = by_handoff.get(name)
        if not src or r.get("state") in ("done", "frozen", "rollup") or not r.get("gate_open"):
            continue
        for ref in r.get("gate") or ():
            row, sep, track = ref.partition("#")
            if row in ids:
                scope = ids[row]
                if sep:
                    scope = next((t for t in scope.get("tracks") or () if t["name"].lower() == track.lower()), {})
                targets = {row} if scope.get("open", 0) > 0 else set()
            else:
                targets = box_home.get(ref, set())
            found.update((src, dst) for dst in targets if dst != src and (src, dst) not in have)
    return [{"from": a, "to": b, "kind": "box_gate"} for a, b in sorted(found)]


def _campaign_tiers(nodes: list[dict], text: str) -> dict[str, int]:
    """Campaign membership per row id: 2 = named in the NEWEST block of
    CURRENT-CAMPAIGN.md, 1 = named in an older block, 0 = not named. A row is "named" when
    its row id (word-bounded) or its handoff stem appears in the block."""
    marks = [m.start() for m in re.finditer(r"(?m)^> \*\*20\d\d-\d\d-\d\d", text)]
    newest = text[marks[0]:marks[1]] if len(marks) > 1 else (text[marks[0]:] if marks else "")
    out: dict[str, int] = {}
    for n in nodes:
        pats = [r"\b" + re.escape(n["id"]) + r"\b"]
        if n.get("handoff"):
            pats.append(re.escape(n["handoff"][:-3] if n["handoff"].endswith(".md") else n["handoff"]))
        rx = re.compile("|".join(pats))
        out[n["id"]] = 2 if rx.search(newest) else (1 if rx.search(text) else 0)
    return out


def load_priority_file(path: Path) -> tuple[dict, list[str]]:
    """Read a ``backlog-priority`` style file. Returns ``(doc, problems)``.

    ``doc`` is ``{}`` when the file is absent (not a problem: the heuristic still applies) or
    unusable. Per-row entries with a non-numeric / out-of-range ``score`` are dropped and
    reported rather than coerced, so a typo can never become a silent priority of 0."""
    if not path.exists():
        return {}, []
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return {}, [f"PRIORITY FILE: {path.name} is not valid JSON ({exc})"]
    if not isinstance(doc, dict) or not isinstance(doc.get("rows", {}), dict):
        return {}, [f"PRIORITY FILE: {path.name} must be an object with a 'rows' object"]
    problems, rows = [], {}
    for rid, ent in doc.get("rows", {}).items():
        sc = ent.get("score") if isinstance(ent, dict) else None
        if isinstance(sc, bool) or not isinstance(sc, (int, float)) or not 0.0 <= float(sc) <= 1.0:
            problems.append(f"PRIORITY FILE: {path.name} row {rid} has score {sc!r}, need a number in 0..1")
            continue
        rows[rid] = ent
    return {**doc, "rows": rows}, problems


def derive_priority(nodes: list[dict], edges: list[dict], campaign_text: str = "",
                    file_doc: dict | None = None, override_doc: dict | None = None) -> dict:
    """Derive a priority ordering for the backlog graph. Adds to every node:
    ``priority`` (0.0 lowest .. 1.0 highest), ``priority_rank`` (1 = highest; ties share the
    best rank) and ``priority_basis`` ({source, campaign, unblocks, tier, basis, blocker, ...}).

    THREE SOURCES, in this precedence (recorded per node in ``priority_basis["source"]``):

    1. ``override``: the operator's hand-edited ``backlog-priority.override.json``
       (``rows.<ID>.score`` 0..1, optional ``note``/``tier``/``blocker``). Always wins.
    2. ``file``: ``backlog-priority.json``, generated from the operator's ordering method
       (inference rows packed by ROI/readiness/holds, non-inference blockers inheriting what
       they gate, unblocked non-inference first). A file entry for a row with no open work is
       ignored. Scores come from the file verbatim.
    3. ``heuristic``: the original derived ordering below, kept as the fallback so a row the
       file does not know (new since it was generated) still colours sensibly. Fallback rows are
       scaled to sit BELOW every file-sourced row, ordered among themselves by the heuristic,
       because a heuristic percentile and a file score are not on one scale. With no file at
       all, the heuristic percentile is used unscaled (the 2026-10-24 behaviour, unchanged).

    HEURISTIC (why derived). The thin-row contract deliberately carries NO priority column (see
    handoff-index-authoring.md: status/priority never go in a row), the index files are
    ordered alphabetically by track, and ``.index-state.json`` has no rank field. So the only
    honest signals are ones this repo already states:

    1. ``campaign``: is the row named in CURRENT-CAMPAIGN.md (2 = newest block, 1 = older)?
       The campaign file is the operator-facing record of what is being worked now.
    2. ``unblocks``: how many rows with open work are (transitively) gated by this row via
       ``dep`` edges. Finishing it frees that many.
    Sort key, high to low: has open work, campaign tier, unblocks, ready-before-blocked.
    A row with no open work is always lowest. This is an ordering, not a score: the
    percentile only spreads it over the colour ramp."""
    open_by_id = {n["id"]: n.get("dispatchable", n.get("open", 0)) for n in nodes}
    dependents: dict[str, set[str]] = {}
    for e in edges:
        if e.get("kind") == "dep":
            dependents.setdefault(e["to"], set()).add(e["from"])
    tiers = _campaign_tiers(nodes, campaign_text)
    keys: dict[str, tuple] = {}
    for n in nodes:
        seen: set[str] = set()
        stack = list(dependents.get(n["id"], ()))
        while stack:
            d = stack.pop()
            if d in seen or d == n["id"]:
                continue
            seen.add(d)
            stack.extend(dependents.get(d, ()))
        unblocks = sum(1 for d in seen if open_by_id.get(d, 0) > 0)
        n["priority_basis"] = {"campaign": tiers[n["id"]], "unblocks": unblocks}
        keys[n["id"]] = (1 if n.get("dispatchable", n.get("open", 0)) > 0 else 0, tiers[n["id"]], unblocks,
                         1 if n.get("readiness") == "ready" else 0)
    ordered = sorted(keys.values())
    total = len(nodes)
    first: dict[tuple, int] = {}
    last: dict[tuple, int] = {}
    for i, k in enumerate(ordered):
        first.setdefault(k, i)
        last[k] = i
    heur: dict[str, float] = {}
    for n in nodes:
        k = keys[n["id"]]
        mid = (first[k] + last[k]) / 2
        heur[n["id"]] = round(mid / (total - 1), 4) if total > 1 else 1.0

    file_rows = {rid: e for rid, e in (file_doc or {}).get("rows", {}).items()
                 if open_by_id.get(rid, 0) > 0}                     # unknown ids / no-open rows: ignored
    ovr_rows = {rid: e for rid, e in (override_doc or {}).get("rows", {}).items() if rid in open_by_id}
    floor = min((float(e["score"]) for e in file_rows.values()), default=None)
    scale = 1.0 if floor is None else floor                        # fallback rows live below the file's lowest
    tier_names = (file_doc or {}).get("tiers", {}) or {}
    counts = {"override": 0, "file": 0, "heuristic": 0}
    for n in nodes:
        rid = n["id"]
        pb = n["priority_basis"]
        if rid in ovr_rows:
            e = ovr_rows[rid]
            src, p = "override", round(float(e["score"]), 4)
            pb.update(source=src, note=e.get("note", ""))
            for k in ("tier", "blocker", "basis"):
                if k in e:
                    pb[k] = e[k]
        elif rid in file_rows:
            e = file_rows[rid]
            src, p = "file", round(float(e["score"]), 4)
            pb.update(source=src, tier=e.get("tier"), basis=e.get("basis", ""), blocker=e.get("blocker", ""),
                      unblocks_rows=list(e.get("unblocks", []))[:12], file_rank=e.get("rank"))
        else:
            src = "heuristic"
            p = round(heur[rid] * scale * (0.999 if floor is not None else 1.0), 4)
            pb.update(source=src)
        if pb.get("tier") is not None:
            pb["tier_name"] = tier_names.get(str(pb["tier"]), "")
        counts[src] += 1
        n["priority"] = p
    for n in nodes:
        n["priority_rank"] = 1 + sum(1 for m in nodes if m["priority"] > n["priority"])
    return {"campaign_tiers": sum(1 for v in tiers.values() if v),
            "campaign_newest": sum(1 for v in tiers.values() if v == 2),
            "sources": counts,
            "file_generated_at": (file_doc or {}).get("generated_at"),
            "file_rows_unused": sorted(set((file_doc or {}).get("rows", {})) - set(file_rows)),
            "open_rows_missing_from_file": sorted(r for r, o in open_by_id.items()
                                                  if o > 0 and file_doc and r not in file_doc.get("rows", {}))}


def _graph_head_sha() -> str | None:
    try:
        return subprocess.check_output(["git", "-C", str(REPO_ROOT), "rev-parse", "HEAD"],
                                       text=True, stderr=subprocess.DEVNULL, timeout=10).strip()
    except (OSError, subprocess.SubprocessError):
        return None


def build_graph(state: dict) -> dict:
    """Node/edge view of the backlog for the dashboard's graph panel.

    Nodes are index ROWS (not handoffs) so the graph and the indices share one
    identity — an `INF-11` on the board is the `INF-11` in the file.

    TWO EDGE KINDS, deliberately never merged:

    * `dep`  — from the hand-authored `Deps` column. Semantic: "this is blocked on
      that". Few, strong, and a human wrote each one.
    * `ref`  — derived: handoff A's markdown contains a link to handoff B. Factual
      and checkable ("A cites B"), with `weight` = how many times.

    Keeping them apart is the whole point. A heuristic sweep over *blocking
    language* produced 253 candidate edges and was rejected, because the phrasing
    does not disambiguate direction ("X gates Y" vs "gated by X") and a bulk import
    would have drawn authoritative-looking arrows pointing the wrong way. A link,
    by contrast, claims nothing about dependency or ordering — only that one
    document references another — so it can be derived without inventing meaning.
    Render them differently; never let a `ref` read as a `dep`.

    The other day-one signal is the LIVENESS MAP — colour by how long since a
    checkbox moved, size by open count — which the indices never carried.

    SCHEMA v2 (2026-09-07) adds a THIRD derived channel: per-node `readiness`
    (`ready` / `blocked` / `no_open`) plus the `blocked_by` ids that produced it,
    from `derive_readiness` — see that function for the rule and for why there are
    three values rather than two. Additive only; every v1 field keeps its name and
    meaning, which is why a v1 reader stays correct against a v2 file.

    PRICED HONESTLY: 136 of 160 open rows are already ready, so readiness buys
    little dispatch discrimination on its own. Its value is that a cycle-class
    defect — a row that can never become ready — now shows on the hub instead of
    requiring someone to run the computation by hand, which is how the INF-06 /
    INF-64 cycle was found at all.
    """
    now = datetime.now(timezone.utc)
    nodes, edges = [], []
    for rid, r in sorted(state["rows"].items()):
        h = r.get("handoff")
        st = state["handoffs"].get(h, {}) if h else {}
        la = st.get("last_advanced")
        age = None
        if la:
            try:
                age = (now.date() - date.fromisoformat(la)).days
            except ValueError:
                age = None
        nodes.append({
            "id": rid,
            "domain": (r["index"] or "").replace("-index.md", ""),
            "track": r["track"],
            "handoff": h,
            # Carried into the node so a hover answers "what do I do next?" without
            # a second request. It is already the one-line contract-bounded cell.
            "next_action": r["next_action"],
            "state": st.get("state", "active"),
            # `open` = every unticked task box in the file (dispatchable + guarded + blocked),
            # so it matches a direct count; `dispatchable` is the scheduler's narrower view and
            # is what readiness/gating use. (RTG-18: 11 guarded checklist boxes showed open=0.)
            "open": st.get("open", 0) + st.get("guarded", 0) + st.get("blocked", 0),
            "dispatchable": st.get("open", 0),
            "guarded": st.get("guarded", 0),
            "closed": st.get("closed", 0),
            "blocked": st.get("blocked", 0),
            "last_advanced": la,
            "age_days": age,
        })
        if st.get("archived_closed"):
            nodes[-1]["closed_in_file"] = st.get("closed_in_file", 0)
            nodes[-1]["archived_closed"] = st["archived_closed"]
        nodes[-1]["inflow"] = {**_empty_inflow(), **st.get("inflow", {})}
        if st.get("tracks"):
            # Per-track view of a track-gated (folded) handoff; legacy nodes carry no key.
            nodes[-1]["tracks"] = [{
                "name": t["name"], "line": t["line"], "gates": t["gates"],
                "open": t["open"] + t["guarded"] + t["blocked"], "dispatchable": t["open"],
            } for t in st["tracks"]]
        for dep in r["deps"]:
            edges.append({"from": rid, "to": dep, "kind": "dep"})

    # Reference edges: a link in A's markdown to B's file. Derived, but not
    # inferred — the link either exists or it does not.
    by_handoff = {n["handoff"]: n["id"] for n in nodes if n["handoff"]}
    paths = handoff_paths()
    seen: dict[tuple[str, str], int] = {}
    for handoff, src in by_handoff.items():
        path = paths.get(handoff)
        if path is None:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for target in set(_LINK.findall(text)):
            name = Path(target).name
            dst = by_handoff.get(name)
            if dst and dst != src:
                seen[(src, dst)] = text.count(name)
    for (src, dst), weight in sorted(seen.items()):
        edges.append({"from": src, "to": dst, "kind": "ref", "weight": weight})

    readiness = derive_readiness(nodes, edges, state.get("gate_tasks"))
    records = {(Path(r["file"]).name, r["line"]): r for r in box_index_doc(state)["boxes"].values()}
    derive_gate_breakdown(nodes, state, records, paths)
    edges.extend(box_gate_edges(nodes, records, edges))
    try:
        campaign_text = (ACTIVE / "CURRENT-CAMPAIGN.md").read_text(encoding="utf-8", errors="replace")
    except OSError:
        campaign_text = ""
    file_doc, _ = load_priority_file(PRIORITY_FILE)
    override_doc, _ = load_priority_file(PRIORITY_OVERRIDE)
    prio = derive_priority(nodes, edges, campaign_text, file_doc, override_doc)

    return {
        "schema": "index_graph.v2",
        "head_sha": _graph_head_sha(),
        "generated_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "nodes": nodes,
        "edges": edges,
        "domains": sorted({n["domain"] for n in nodes}),
        "edge_kinds": {
            "dep": "hand-authored Deps column — semantic: blocked on",
            "ref": "derived: this handoff's markdown links to that one — no dependency claim",
            "box_gate": "derived: an open box in `from` has an unresolved `gate:` ref into `to` — partial block",
        },
        "effective_readiness_values": {
            "actionable": "at least one open box with no known blocker, and no handoff-level blocker",
            "inference_only": "no actionable box; at least one waits on inference / hardware / soak",
            "operator_gated": "no actionable or inference box; waits on the operator / off-host",
            "blocked": "handoff-level blocker, or every open box is gated / held",
            "clear": "no open box",
        },
        "readiness_values": {
            "ready": "open work and no `dep` target that still has open work — dispatchable now",
            "blocked": "open work, but at least one `dep` target still has open > 0",
            "no_open": "open == 0, so there is nothing to dispatch and nothing to gate. NOT "
                       "'closed': open == 0 also covers a handoff whose remaining boxes are all "
                       "guarded (DO-NOT-DISPATCH) or refused by backlog_row_check, and naming "
                       "that 'done' would assert a completion the counts do not support",
        },
        "readiness_counts": readiness,
        # `open`/`closed` skip `[roll-up]` parents (scan_handoff); consumers that used to
        # subtract roll-ups themselves (dashboard/pipeline_status.py) key off this flag.
        "rollups_excluded": True,
        "priority_basis": {
            "method": "override file > backlog-priority.json > derived heuristic (no authored priority "
                      "field exists in the index rows)",
            "order": "per node, priority_basis.source says which won. file/override: the operator's "
                     "ordering method (tier + rank in backlog-priority.json). heuristic: has open work "
                     "> CURRENT-CAMPAIGN.md membership (2 newest block, 1 older) > rows transitively "
                     "gated via dep edges > ready before blocked; heuristic rows sit below file rows",
            "tiers": (file_doc or {}).get("tiers", {}),
            "priority": "0.0 lowest .. 1.0 highest, mid-rank percentile; priority_rank 1 = highest",
            **prio,
        },
        "inflow_summary": _inflow_summary(nodes, state.get("retired_inflows", [])),
    }


def dep_cycles(state: dict) -> list[str]:
    """One error per elementary cycle in the hand-authored `Deps` graph.

    Iterative DFS with an explicit stack -- the graph is tiny, but recursion depth is not the
    reason to avoid recursion here: the path stack IS the error message, and reconstructing it
    from a recursive traversal is fiddlier than carrying it.

    Unknown dep ids are skipped rather than reported; BAD DEP already owns that error, and
    emitting both for one bad cell would double-count a single defect.
    """
    rows = state["rows"]
    errs: list[str] = []
    seen_cycles: set[frozenset] = set()
    colour: dict[str, int] = {}          # 0/absent = unvisited, 1 = on stack, 2 = done

    for root in sorted(rows):
        if colour.get(root):
            continue
        # stack entries: (node, path-to-node, iterator over its deps)
        stack = [(root, [root], iter(sorted(d for d in rows[root].get("deps", []) if d in rows)))]
        colour[root] = 1
        while stack:
            node, path, it = stack[-1]
            nxt = next(it, None)
            if nxt is None:
                colour[node] = 2
                stack.pop()
                continue
            if colour.get(nxt) == 1:                      # back edge -> cycle
                cycle = path[path.index(nxt):] + [nxt]
                key = frozenset(cycle)
                if key not in seen_cycles:
                    seen_cycles.add(key)
                    errs.append(
                        "DEP CYCLE: " + " -> ".join(cycle) + " — every row on this cycle is "
                        "permanently unreachable; one of these edges is expressing something "
                        "other than 'blocked on' and must be deleted")
            elif not colour.get(nxt):
                colour[nxt] = 1
                stack.append(
                    (nxt, path + [nxt],
                     iter(sorted(d for d in rows[nxt].get("deps", []) if d in rows))))
    return errs


def hold_problems(state: dict, paths: dict | None = None) -> list[str]:
    """C3: `BAD HOLD` for a holds.yaml schema error or a target that resolves to nothing (handoff file, row id, box
    ID). Sessions are not resolved here (the registry lives under the flags dir); text_sha box targets are accepted."""
    hp = REPO_ROOT / "handoffs" / "active" / "holds.yaml"
    if not hp.exists():
        return ["BAD HOLD: handoffs/active/holds.yaml is missing — the dispatcher and taskflow fail closed without it"]
    sys.path.insert(0, str(REPO_ROOT / "scripts" / "coordination"))
    try:
        import holds as _H  # noqa: PLC0415
        # Validate EVERY copy a reader may resolve (Fable S2): the hub-first path the readers use AND this checkout.
        copies = []
        for cand in (Path(_H.path()), hp):
            if cand.exists() and cand.resolve() not in [x.resolve() for x in copies]:
                copies.append(cand)
        errs, hl = [], None
        for cand in copies:
            got = _H.load(str(cand.parents[2]))
            if got is None:
                errs.append(f"BAD HOLD: unreadable {cand} — every reader fails closed until it parses")
            elif cand.resolve() == hp.resolve():
                hl = got
        if hl is None:
            return errs
        errs += [f"BAD HOLD: {e}" for e in _H.validate(hl)]
    finally:
        sys.path.pop(0)
    paths = paths if paths is not None else handoff_paths()
    names = set(paths) | {p.name for p in (REPO_ROOT / "handoffs").glob("*/*.md")}
    ids: set[str] = set()
    for p in paths.values():
        ids |= set(re.findall(r"\*\*\s*(?:❄\s*)?([A-Za-z][A-Za-z0-9]*(?:[-._][A-Za-z0-9]+)+)", p.read_text(errors="replace")))
    for h in hl:
        for f in h.get("handoffs") or []:
            if Path(str(f)).name not in names:
                errs.append(f"BAD HOLD: {h['id']} targets handoff {f} which does not exist")
        for r in h.get("rows") or []:
            if str(r) not in state.get("rows", {}):
                errs.append(f"BAD HOLD: {h['id']} targets row {r} which no index declares")
        for b in h.get("boxes") or []:
            if str(b) not in ids and not re.fullmatch(r"[0-9a-f]{16}", str(b)):
                errs.append(f"BAD HOLD: {h['id']} targets box {b} which no handoff carries")
    return errs


def check(state: dict) -> list[str]:
    errs = []
    paths = handoff_paths()
    errs += hold_problems(state, paths)

    for rid, sites in sorted(state.get("row_id_collisions", {}).items()):
        errs.append(f"ID COLLISION: row id {rid} is used by {len(sites)} rows ({', '.join(sites)}) — "
                    f"all but the last are invisible to every other check here; renumber the "
                    f"one published later")

    for h, idxs in sorted(state["duplicates"].items()):
        errs.append(f"DUPLICATE: {h} has rows in {len(idxs)} indices: {', '.join(sorted(set(idxs)))}")

    # Per-track gate markers (BRF-T2-1): a ref that is neither a row id nor a known task id would
    # silently ungate its track, exactly like a dangling Deps id — same severity as BAD DEP.
    gate_tasks = state.get("gate_tasks", {})
    for h, st in sorted(state["handoffs"].items()):
        for t in st.get("tracks", ()):
            if t.get("markers", 0) > 1:
                errs.append(f"BAD GATE: {h} track '{t['name']}' (line {t['line']}) has "
                            f"{t['markers']} gate markers — exactly one per track")
            for g in t.get("gates") or ():
                if is_track_ref(g, state["rows"]):
                    rid, _, name = g.partition("#")
                    host = state["handoffs"].get(state["rows"][rid].get("handoff") or "", {})
                    if not any(x["name"] == name for x in host.get("tracks", ())):
                        errs.append(f"BAD GATE: {h} track '{t['name']}' (line {t['line']}) gates on "
                                    f"{g}: row {rid}'s handoff has no gated track '{name}'")
                    continue
                if g not in state["rows"] and g not in gate_tasks:
                    errs.append(f"BAD GATE: {h} track '{t['name']}' (line {t['line']}) gates on "
                                f"unknown id {g} (neither an index row nor a task box)")

    orphans = sorted(h for h, st in state["handoffs"].items() if not st["owner_index"])
    for h in orphans:
        errs.append(f"ORPHAN: {h} has no index row (invisible to dispatch)")

    for rid, r in sorted(state["rows"].items()):
        if r.get("malformed"):
            errs.append(f"SCHEMA: row {rid} ({r['index']}:{r['line']}) has {r['malformed']} cells, "
                        f"expected 5 — an unescaped pipe in a cell will do this")
        elif not r["handoff"]:
            errs.append(f"SCHEMA: row {rid} ({r['index']}:{r['line']}) has no handoff link")
        elif r["handoff"] not in paths:
            errs.append(f"DEAD LINK: row {rid} -> {r['handoff']} is in neither "
                        f"handoffs/active/ nor handoffs/blocked/")
        if len(r["next_action"]) > MAX_NEXT_ACTION:
            errs.append(f"PROSE: row {rid} next-action is {len(r['next_action'])} chars "
                        f"(max {MAX_NEXT_ACTION}) — status belongs in the handoff, not the index")
        for d in r["deps"]:
            if d not in state["rows"]:
                errs.append(f"BAD DEP: row {rid} depends on unknown id {d}")

    # DEP CYCLES (added 2026-09-07).
    #
    # BAD DEP above catches a dep pointing at nothing. It cannot catch a dep pointing at
    # something that points back, and a cycle is strictly worse than a dangling id: every row
    # on it is permanently unreachable under any readiness rule, while still rendering as an
    # ordinary dispatchable row in its index, in the master rollup and on the hub graph. It is
    # invisible precisely because each individual edge is well-formed.
    #
    # Found by running the readiness computation for the first time: INF-06 and INF-64 each
    # listed the other, because the back-edge was expressing RIDER-OF ("this handoff is a rider
    # on that one") in a column whose only semantic is BLOCKED-ON. That is the same direction
    # ambiguity that got the 253-candidate heuristic edge import rejected in build_graph; here
    # it had already landed as a hand-authored edge.
    errs.extend(dep_cycles(state))

    # PRIORITY DATA FILES. A syntactically broken or out-of-range file would silently fall back
    # to the heuristic (or, worse, to a score of 0), so a commit that breaks one fails here.
    # Coverage gaps (open rows the file does not list) are advisory: new rows appear daily.
    for pf in (PRIORITY_FILE, PRIORITY_OVERRIDE):
        _doc, probs = load_priority_file(pf)
        errs.extend(probs)

    # SAME FILENAME IN BOTH active/ AND completed/ (added 2026-08-16).
    #
    # Found by the operator, not by this checker: FOUR handoffs were sitting in
    # both directories at once, and `--check` was blind to every one. The states
    # it conflates are genuinely different — one copy is stale residue, another
    # is a live handoff whose completed ledger kept the same name — but they all
    # produce the same symptom: `handoff_paths()` resolves a row to the ACTIVE
    # copy while a reader following a `completed/` link gets a different
    # document, and neither knows the other exists.
    #
    # The legitimate shape is a POINTER STUB: an active file that exists only to
    # link at its historical ledger. That is allowed, and detected by the link
    # rather than by name, so a real duplicate cannot disguise itself as one.
    active_dir = ACTIVE
    completed_dir = REPO_ROOT / "handoffs" / "completed"
    if active_dir.is_dir() and completed_dir.is_dir():
        completed_names = {f.name for f in completed_dir.glob("*.md")}
        for f in sorted(active_dir.glob("*.md")):
            if f.name not in completed_names:
                continue
            try:
                body = f.read_text(encoding="utf-8")
            except OSError:
                body = ""
            points_at_ledger = f"../completed/{f.name}" in body
            if points_at_ledger:
                continue          # a deliberate compatibility pointer, not a duplicate
            errs.append(
                f"SPLIT IDENTITY: {f.name} exists in BOTH handoffs/active/ and "
                f"handoffs/completed/. A row resolves to the active copy while a "
                f"completed/ link reaches a different document. Either delete the "
                f"stale copy, or rename the completed one to "
                f"'{f.stem}-completed-through-YYYY-MM-DD.md' and link it from the "
                f"active file's Completed Scope")

    if MASTER.exists():
        text = MASTER.read_text(encoding="utf-8")
        if BEGIN not in text:
            errs.append("FRESHNESS: master index has no generated block — run without --check")
        elif render_block(state) not in text:
            # A shallow repository makes this comparison unanswerable rather than false: the
            # rendered `Oldest advance` is garbage, so it disagrees with a master index that
            # may be perfectly current. Say THAT, and never the generic remedy — "run without
            # --check" here would splice the garbage into the committed file (see is_shallow).
            if is_shallow():
                errs.append(f"FRESHNESS: cannot verify — {SHALLOW_MSG}")
            else:
                errs.append(
                    "FRESHNESS: master index generated block is stale — run without --check")
    return errs


def live_lineup_drift_warnings(lineup_path: Path | None = None, *, live_probe: bool = True,
                               max_fresh_s: float = 300.0) -> list[str]:
    if lineup_path is None:
        if os.environ.get("EPYC_INDEX_SKIP_LIVE_LINEUP") == "1":
            return []
        override = os.environ.get("EPYC_LIVE_LINEUP_PATH")
        paths = [Path("/mnt/raid0/llm/views/epyc-orchestrator-main/orchestration/derived/live_lineup.json"),
                 Path("/mnt/raid0/llm/epyc-orchestrator/orchestration/derived/live_lineup.json")]
        lineup_path = Path(override) if override else next((p for p in paths if p.exists()), paths[0])
    warnings: list[str] = []
    age = None
    try:
        data = json.loads(lineup_path.read_text())
        if not isinstance(data, dict) or data.get("schema") != "epyc.live_lineup.v1":
            raise ValueError("invalid schema")
        age = time.time() - float(data["generated_ts"])
        drift = data.get("drift") or []
        if not isinstance(drift, list) or not all(isinstance(d, dict) for d in drift):
            raise ValueError("invalid drift")
        warnings = [str(d.get("message") or d) for d in drift]
        if age <= max_fresh_s:
            return warnings
    except (OSError, ValueError, TypeError, KeyError):
        age = None
    root = Path("/mnt/raid0/llm/views/epyc-orchestrator-main")
    if live_probe and root.is_dir():
        for port in (8070, 8074, 8083, 8090, 8197, 8198):
            try:
                with socket.create_connection(("127.0.0.1", port), timeout=0.25):
                    pass
            except OSError:
                continue
            sys.path.insert(0, str(root))
            try:
                from src.runtime.live_lineup import build_live_lineup
                live = build_live_lineup(root)
                return [str(d.get("message") or d) for d in (live.get("drift") or [])]
            except Exception:  # noqa: BLE001 — advisory probe must never block the check
                break
            finally:
                if str(root) in sys.path:
                    sys.path.remove(str(root))
    if age is not None and age > 86400:
        warnings.append(f"live_lineup.json is stale ({age:.0f}s old)")
    return warnings


def moved_row_warnings(state: dict, moves: list[dict] | None = None) -> list[str]:
    """C4 gap 3: a HAND row naming a file whose track(s) moved (.moves.jsonl) still points dispatch at the old file."""
    moves = load_moves() if moves is None else moves
    if not moves:
        return []
    out = []
    owned = {h for h, st in state["handoffs"].items() if st.get("owner_index")}
    for rid, r in sorted(state["rows"].items()):
        h = r.get("handoff")
        if not h:
            continue
        dests = moved_to(h, moves)
        if not dests:
            continue
        n = sum(1 for m in moves if m["from"] == h)
        unowned = [d for d in dests if d not in owned]
        gone = not (ACTIVE / h).exists()
        out.append(f"MOVED: row {rid} ({r.get('index')}:{r.get('line')}) names {h}, whose track moved "
                   f"({n} box(es)) to {', '.join(dests)} (.moves.jsonl)"
                   + (f"; {h} no longer exists - repoint the row" if gone else "")
                   + (f"; unowned destination(s) {', '.join(unowned)} need a **Row**/**Domain** header" if unowned else ""))
    return out


def graph_freshness_warnings(state: dict) -> list[str]:
    """Return advisory findings for the generated backlog graph.

    The graph is a cached dashboard view. Its absence or staleness should be visible to
    maintainers running ``--check``, but it must not change the existing hard-check result.
    ``generated_at`` is the sole volatile field in ``build_graph``; all other fields are
    compared as JSON values, so object-key ordering is naturally irrelevant while list
    ordering remains significant.
    """
    try:
        current = json.loads(GRAPH.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return [f"generated graph is missing: {_graph_display_path()}"]
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        return [f"generated graph is unreadable or invalid JSON: "
                f"{_graph_display_path()} ({exc})"]

    if not isinstance(current, dict):
        return [f"generated graph is malformed: {_graph_display_path()} "
                "(expected a JSON object)"]

    expected = build_graph(state)
    current_without_timestamp = {k: v for k, v in current.items() if k != "generated_at"}
    expected_without_timestamp = {k: v for k, v in expected.items() if k != "generated_at"}
    if current_without_timestamp != expected_without_timestamp:
        return [f"generated graph is stale: {_graph_display_path()} differs from "
                "the graph built from this checkout"]
    return []


def _graph_display_path() -> str:
    try:
        return str(GRAPH.relative_to(REPO_ROOT))
    except ValueError:
        return str(GRAPH)


def priority_file_warnings(state: dict) -> list[str]:
    """Advisory only: the generated priority file has drifted from the indices. A drifted file
    still works (override > file > heuristic, unknown rows are ignored and new rows fall back),
    it just prioritises less well, so this never fails `--check`."""
    doc, _ = load_priority_file(PRIORITY_FILE)
    if not doc:
        return []
    out = []
    rows = state["rows"]
    unknown = sorted(r for r in doc.get("rows", {}) if r not in rows)
    if unknown:
        out.append(f"{PRIORITY_FILE.name} lists {len(unknown)} row(s) no longer in any index "
                   f"({', '.join(unknown[:5])}); ignored")
    open_missing = sorted(rid for rid, r in rows.items()
                          if r.get("handoff") and state["handoffs"].get(r["handoff"], {}).get("open", 0) > 0
                          and rid not in doc.get("rows", {}))
    if open_missing:
        out.append(f"{len(open_missing)} open row(s) are not in {PRIORITY_FILE.name} "
                   f"({', '.join(open_missing[:5])}); they sort below file-ranked rows by the heuristic")
    try:
        age = (datetime.now(timezone.utc).date()
               - date.fromisoformat(str(doc.get("generated_at", ""))[:10])).days
        if age > 14:
            out.append(f"{PRIORITY_FILE.name} was generated {age} days ago; regenerate it")
    except ValueError:
        out.append(f"{PRIORITY_FILE.name} has no parseable generated_at")
    return out


def scratch_warnings(state: dict) -> list[str]:
    """WARNINGS (never failures) for the **Scratch** header field (operator, 2026-10-04).

    Every handoff declares where its scratch lives so the wrap-up / `/log` cleanup step is a
    listing of that root (scripts/system/scratch_cleanup.py). Existing handoffs predate the field,
    so a missing one is reported as ONE summary line, while a present-but-invalid declaration is
    reported per file — that one is always a mistake worth fixing now.
    """
    spec = importlib.util.spec_from_file_location(
        "scratch_cleanup", REPO_ROOT / "scripts" / "system" / "scratch_cleanup.py")
    try:
        sc = importlib.util.module_from_spec(spec)
        sys.modules.setdefault("scratch_cleanup", sc)
        spec.loader.exec_module(sc)
    except Exception as exc:  # noqa: BLE001 — a warning pass must never break --check
        return [f"SCRATCH (warning): cannot load scripts/system/scratch_cleanup.py ({exc})"]
    paths = handoff_paths()
    missing, out = [], []
    for name in sorted(state["handoffs"]):
        p = paths.get(name)
        if p is None or "index" in name or name.startswith("CURRENT-CAMPAIGN"):
            continue
        try:
            d = sc.parse_scratch(p.read_text(encoding="utf-8"))
        except OSError:
            continue
        if d is None:
            missing.append(name)
        elif d.errors:
            out.append(f"SCRATCH (warning): {name}: " + "; ".join(d.errors))
    if missing:
        out.append(f"SCRATCH (warning): {len(missing)} handoff(s) declare no **Scratch** field "
                   f"(e.g. {', '.join(missing[:3])}) — add one when you next touch the handoff; "
                   "docs/guides/agent-workflows/handoff-index-authoring.md § Scratch roots")
    return out


def citation_check() -> list[str]:
    """SC12 gate over the changed handoffs/wiki/docs since HEAD (the `--check` citation phase).

    Short-circuits immediately when Vidya is quarantined (holds.yaml `vidya-belief-quarantine`
    or VIDYA_CITE_CHECK=0), per the 2026-11-29 approved governance reset.
    """
    if os.environ.get("VIDYA_CITE_CHECK", "").lower() in ("0", "false", "off"):
        print("cite-check: skipped (VIDYA_CITE_CHECK=0)")
        return []
    holds_file = REPO_ROOT / "handoffs" / "active" / "holds.yaml"
    if holds_file.is_file() and "id: vidya-belief-quarantine" in holds_file.read_text(encoding="utf-8", errors="ignore"):
        print("cite-check: skipped (vidya-belief-quarantine active in holds.yaml)")
        return []
    env = _git_env()
    try:
        diff = subprocess.run(["git", "diff", "--name-only", "HEAD"], cwd=REPO_ROOT,
                              capture_output=True, text=True, timeout=30, env=env)
    except (subprocess.TimeoutExpired, OSError) as exc:
        return [f"cite-check: `git diff --name-only HEAD` failed ({exc}) — run "
                "scripts/vidya/cli.py cite-check --as-of <now> manually before committing"]
    if diff.returncode != 0:
        return [f"cite-check: `git diff --name-only HEAD` failed (exit {diff.returncode}): "
                + (diff.stdout or diff.stderr).rstrip()]
    # Prose only: data files (e.g. wiki/source_manifest.json) list source filenames such as
    # `intake-2792-...md` that read as bare citations but assert nothing (operator 2026-11-23).
    changed = [line for line in diff.stdout.splitlines()
               if line.startswith(SCANNED_PREFIXES) and line.endswith(".md")]
    if not changed:
        print("cite-check: no scanned paths changed, skipping")
        return []

    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    cli = [sys.executable, str(REPO_ROOT / "scripts" / "vidya" / "cli.py")]
    # Missing OR stale (index folded since the ledger last saw it) -> incremental sync, not a
    # silent 24% `unknown`. `sync` is idempotent, append-only and takes the host-wide write lock.
    try:
        stale_rc = subprocess.run(cli + ["--ledger", str(VIDYA_LEDGER), "sync", "--check"],
                                  cwd=REPO_ROOT, capture_output=True, text=True, timeout=60,
                                  env=env).returncode
    except (subprocess.TimeoutExpired, OSError):
        stale_rc = 1
    if stale_rc != 0 or not VIDYA_LEDGER.exists():
        print("cite-check: ledger missing or stale, syncing with `cli.py sync`")
        try:
            heal = subprocess.run(cli + ["--ledger", str(VIDYA_LEDGER), "sync", "--as-of", now],
                                  cwd=REPO_ROOT, capture_output=True, text=True,
                                  timeout=INGEST_TIMEOUT, env=env)
        except (subprocess.TimeoutExpired, OSError) as exc:
            return [f"cite-check: ledger sync failed ({exc}) — run "
                    "scripts/vidya/cli.py sync manually"]
        if heal.returncode != 0:
            return ["cite-check: ledger sync failed:\n" + (heal.stdout or heal.stderr).rstrip()]

    try:
        out = subprocess.run(cli + ["--ledger", str(VIDYA_LEDGER), "cite-check", "--as-of", now] + changed, cwd=REPO_ROOT,
                             capture_output=True, text=True, timeout=CITE_TIMEOUT, env=env)
    except (subprocess.TimeoutExpired, OSError) as exc:
        return [f"cite-check: citation gate failed ({exc}) — run "
                "scripts/vidya/cli.py cite-check --as-of <now> manually"]
    if out.returncode == 0:
        print("cite-check: clean — " + "  ".join(line for line in out.stdout.splitlines() if line))
        return []
    if out.returncode == 3:
        return [
            "cite-check: BLOCKING intake citations in the changed documents:\n"
            + (out.stdout or out.stderr).rstrip()
            + "\nFix: convert provenance references to intake-NNN#record, narrow entry-level "
            + "citations to intake-NNN#NN, or fix the prose. `review`/`unknown`/`weak` never block.",
        ]
    return [f"cite-check: citation gate failed (exit {out.returncode}):\n"
            + (out.stdout or out.stderr).rstrip()]


def task_lint_column(state: dict) -> list[str]:
    """Warn-only `task_lint` column for `--check` (BRF-T6-2, D6 stage 1).

    Runs `scripts/handoffs/task_lint.py` in REPORT mode over every live handoff and returns one
    line per handoff that has failing open boxes: `fail/open` plus the per-field failure counts.
    D6 stages enforcement: binding at fold commits and rowflow publish now, WARN-ONLY here, and
    blocking in `--check` only after the 1b sweep (BRF-T6-3). So this function never contributes
    to `errs` and never raises — a crash in the lint degrades to one advisory line.
    """
    try:
        spec = importlib.util.spec_from_file_location(
            "task_lint", REPO_ROOT / "scripts" / "handoffs" / "task_lint.py")
        tl = importlib.util.module_from_spec(spec)
        sys.path.insert(0, str(REPO_ROOT / "scripts" / "handoffs"))
        try:
            spec.loader.exec_module(tl)
        finally:
            sys.path.pop(0)
        rows, tot_open, tot_fail = [], 0, 0
        for name, path in sorted(handoff_paths().items()):
            n_open = n_fail = 0
            fields: dict[str, int] = defaultdict(int)
            for _ln, txt, ch in tl.boxes(str(path)):
                n_open += 1
                r = tl.score2(txt, ch)
                if r["fails"]:
                    n_fail += 1
                    for f in r["fails"]:
                        fields[f] += 1
            tot_open += n_open
            tot_fail += n_fail
            if n_fail:
                cols = " ".join(f"{k}={v}" for k, v in sorted(fields.items()))
                rows.append(f"  {n_fail:>4}/{n_open:<4} {cols:<28} {name}")
        head = (f"TASK-LINT (warn-only, D6 — never affects the exit code): {tot_fail}/{tot_open} open "
                f"boxes fail `task_lint.py report` across {len(rows)} handoff(s); fail/open, fields:")
        return [head] + rows
    except Exception as exc:  # noqa: BLE001 — advisory column must never break --check
        return [f"TASK-LINT (warn-only): lint unavailable ({type(exc).__name__}: {exc})"]


def box_index_doc(state: dict) -> dict:
    """The `.box-index.json` document for the current tree (handoff standard Rev 1 §4)."""
    sys.path.insert(0, str(REPO_ROOT / "scripts" / "handoffs"))
    try:
        import box_index
    finally:
        sys.path.pop(0)
    hs = state["handoffs"]
    row_open = {rid: bool(hs.get(r["handoff"], {}).get("open", 0) + hs.get(r["handoff"], {}).get("blocked", 0))
                for rid, r in state["rows"].items() if r.get("handoff")}
    prio, _ = load_priority_file(PRIORITY_FILE)
    track_open = {f"{rid}#{t['name']}": bool(t.get("open", 0) + t.get("blocked", 0))
                  for rid, r in state["rows"].items() if r.get("handoff")
                  for t in hs.get(r["handoff"], {}).get("tracks") or []}
    return box_index.build(REPO_ROOT, handoff_paths(), {n: h.get("row_id") for n, h in hs.items()}, row_open, prio,
                           track_open)


PROPOSAL_MAX_AGE_DAYS = 14
_PROPOSED_TS = re.compile(r"(\d{4}-\d{2}-\d{2})")


def annotate_box_counts(state: dict, bdoc: dict) -> None:
    """C1: per handoff `needs_owner` (NEEDS-OWNER boxes) and `proposals_pending` (NEEDS-OWNER boxes carrying
    `proposed-by`), from the box index. Only written when non-zero so a tree without proposals keeps its state bytes."""
    per: dict[str, dict] = defaultdict(lambda: {"needs_owner": 0, "proposals_pending": 0})
    for r in (bdoc.get("boxes") or {}).values():
        if r.get("state") == "needs-owner":
            d = per[Path(r.get("file", "")).name]
            d["needs_owner"] += 1
            if r.get("proposed_by"):
                d["proposals_pending"] += 1
    for name, h in state["handoffs"].items():
        for k, v in (per.get(name) or {}).items():
            if v:
                h[k] = v


def stale_proposals(bdoc: dict, today: str | None = None) -> list[str]:
    """`--check` warning (C1): files whose pending proposals are older than PROPOSAL_MAX_AGE_DAYS."""
    import datetime as _dtm
    now = _dtm.date.fromisoformat(today) if today else _dtm.date.today()
    old: dict[str, int] = defaultdict(int)
    for r in (bdoc.get("boxes") or {}).values():
        if r.get("state") == "needs-owner" and r.get("proposed_by"):
            m = _PROPOSED_TS.search(str(r["proposed_by"]))
            if m and (now - _dtm.date.fromisoformat(m.group(1))).days > PROPOSAL_MAX_AGE_DAYS:
                old[Path(r.get("file", "")).name] += 1
    return [f"PROPOSALS: {n} pending proposal(s) in {f} older than {PROPOSAL_MAX_AGE_DAYS} days — the owning session "
            f"accepts / edits / rejects them at wrap-up (wrap-up.md Step 2, Proposals)" for f, n in sorted(old.items())]


def brief_coverage_line(doc: dict) -> str:
    """`BRIEF-COVERAGE: briefed/total` over not-done boxes, plus the non-fresh brief states (task-brief layer P2)."""
    c = doc.get("counts") or {}
    tot, bri = c.get("brief_total", 0), c.get("briefed", 0)
    pct = f" ({100 * bri / tot:.1f}%)" if tot else ""
    extra = [f"{k[6:]} {c[k]}" for k in ("brief_unverified", "brief_drift", "brief_stale", "brief_orphaned",
                                          "brief_pending", "brief_backfill_review") if c.get(k)]
    return f"BRIEF-COVERAGE: {bri}/{tot} boxes briefed{pct}" + (f" — {', '.join(extra)}" if extra else "") + \
        " — missing briefs are gaps (backfill: scripts/coordination/taskflow/brief.py write)"


def box_index_check(state: dict, diff_base: str | None, gate_mode: str | None) -> tuple[list[str], list[str]]:
    """(warnings, errors) for `--check`: the diff-scoped a/f gate (`task_lint.diff_gate`: rule a fails, rule f warns;
    HANDOFF_BOX_GATE / --box-gate override) plus the size-limit findings of a fresh box index.

    `.box-index.json` is GITIGNORED and regenerated on read (box_index.load), so there is no committed copy to be
    stale; --check builds it in memory only to report limits."""
    warns, errs = [], []
    try:
        sys.path.insert(0, str(REPO_ROOT / "scripts" / "handoffs"))
        try:
            import task_lint
        finally:
            sys.path.pop(0)
        doc = box_index_doc(state)
        stale = sorted(domain_table_updates(state, doc))
        if stale:   # AK audit B10: generated surfaces warn, never fail a commit that did not touch them
            warns.append(f"GENERATED ROWS: stale in {', '.join(stale)} — run index_state.py")
        warns.extend(stale_proposals(doc))
        if doc["counts"].get("legacy_marker"):   # C7
            warns.append(f"LEGACY-MARKER: {doc['counts']['legacy_marker']} retired `[~] [>] [!]` line(s) remain — "
                         f"never dispatchable; `handoff_migrate.py <file>` rewrites them to `[ ]` + NEEDS-OWNER")
        warns.append(brief_coverage_line(doc))   # task-brief layer P2: every box needs a brief (amendment 2026-11-20)
        n_out = doc["counts"].get("outside_backlog", 0)
        if n_out:
            warns.append(f"BOX-INDEX: {n_out} open box(es) sit outside `### Backlog` in files that have one")
        lines, n = task_lint.diff_gate(REPO_ROOT, diff_base or "HEAD", gate_mode)   # S3: judge what the commit lands
        (errs if n else warns).extend(lines)
    except Exception as exc:  # noqa: BLE001 — advisory surface must never crash --check
        warns.append(f"BOX-INDEX/DIFF-GATE unavailable ({type(exc).__name__}: {exc})")
    return warns, errs


GENERATED_FILES = ("handoffs/active/.index-state.json", "handoffs/active/.index-graph.json",
                   "handoffs/active/master-handoff-index.md")
_ROW_SCOPED = re.compile(r"^(PROSE|BAD DEP|DEAD LINK): row (\S+)")


def writer_allowed() -> bool:
    """C5: the generated index files have ONE writer -- the hub regen (`EPYC_INDEX_WRITER=hub`, set by index_regen.py
    and refresh_hub_view.sh) or a run inside the hub view checkout itself (the cron-pinned refresh script predates the
    env var)."""
    if os.environ.get("EPYC_INDEX_WRITER") == "hub":
        return True
    try:
        sys.path.insert(0, str(REPO_ROOT / "scripts" / "coordination"))
        import toolroot  # noqa: PLC0415
        return REPO_ROOT.resolve() == Path(toolroot.HUB).resolve()
    except Exception:  # noqa: BLE001
        return False
    finally:
        sys.path.pop(0)


def commit_diff(diff_base: str | None) -> tuple[set[str], dict[str, set[int]]]:
    """(paths the commit touches, {path: added line numbers}) -- the staged diff, or the diff since --diff-base."""
    args = ["diff", "--unified=0", "--no-color"] + ([diff_base] if diff_base else ["--cached"])
    try:
        out = subprocess.run(["git", "-C", str(REPO_ROOT), *args], capture_output=True, text=True, timeout=60,
                             env=_git_env()).stdout
    except (OSError, subprocess.TimeoutExpired):
        return set(), {}
    paths, added, cur = set(), {}, None
    for line in out.split("\n"):
        if line.startswith("+++ b/"):
            cur = line[6:]
            paths.add(cur)
        elif line.startswith("@@") and cur:
            m = re.search(r"\+(\d+)(?:,(\d+))?", line)
            if m:
                a, n = int(m.group(1)), int(m.group(2) or 1)
                added.setdefault(cur, set()).update(range(a, a + n))
    return paths, added


def diff_scope(errs: list[str], state: dict, diff_base: str | None) -> tuple[list[str], list[str]]:
    """C5 / AK audit B10-B11: FRESHNESS fails only a commit that touches the generated files; PROSE / BAD DEP / DEAD
    LINK fail only for rows whose index line the commit adds or edits. Everything else stays a hard error. Returns
    (errors, downgraded-to-warnings)."""
    paths, added = commit_diff(diff_base)
    keep, warn = [], []
    touches_generated = bool(paths & set(GENERATED_FILES))
    for e in errs:
        if e.startswith("FRESHNESS:") and not touches_generated:
            warn.append(e + " (commit does not touch the generated files: warning; the hub regen refreshes them)")
            continue
        m = _ROW_SCOPED.match(e)
        if m:
            r = state.get("rows", {}).get(m.group(2)) or {}
            rel = f"handoffs/active/{r.get('index')}" if r.get("index") else None
            if not rel or r.get("line") not in added.get(rel, set()):
                warn.append(e + " (pre-existing row, not in this commit: warning)")
                continue
        keep.append(e)
    return keep, warn


# ---- ANTI-MISSED-FOLD-GATE-1: GO-fold guard ---------------------------------------------------
GO_FOLD_SINCE_DEFAULT = "2026-12-26"
_BOX_RE = re.compile(r"^\s*[-*]\s+\[( |x|X)\]\s+\**([A-Za-z0-9][A-Za-z0-9_.\-]*)")
_GO_RE = re.compile(r"\bGO\b|\bpromoted\b|\bwinner\b")
_NEG_RE = re.compile(r"NO[-_ ]GO|DON'?T GO|NOT GO|\bREJECT|\bFAIL|INCONCLUSIVE|\bRETIRED|\bSUPERSEDED", re.I)
_FOLD_SHA = re.compile(r"FOLD:\s*wired@(?:[A-Za-z0-9_.\-]+@)?[0-9a-fA-F]{7,40}\b")
_FOLD_BOX = re.compile(r"FOLD:\s*box=([A-Za-z0-9][A-Za-z0-9_.\-]*)")
_FOLD_NONE = re.compile(r"FOLD:\s*(?:superseded|no-code)\b")
_ISO = re.compile(r"\b(20\d\d-\d\d-\d\d)\b")


def _go_open_ids(root: Path) -> set[str]:
    ids: set[str] = set()
    for f in sorted((root / "handoffs" / "active").glob("*.md")):
        for ln in f.read_text(encoding="utf-8", errors="replace").splitlines():
            m = re.match(r"^\s*[-*]\s+\[ \]\s+\**([A-Za-z0-9][A-Za-z0-9_.\-]*)", ln)
            if m:
                ids.add(m.group(1))
    return ids


def _go_blocks(lines: list[str]):
    """Yield (lineno, id, block_text) for every `[x]` row; block = row + indented continuation."""
    for i, ln in enumerate(lines):
        m = _BOX_RE.match(ln)
        if not m or m.group(1) == " ":
            continue
        blk = [ln]
        for nxt in lines[i + 1:]:
            if nxt.strip() and nxt[:1] in " \t" and not _BOX_RE.match(nxt):
                blk.append(nxt)
            else:
                break
        yield i + 1, m.group(2), "\n".join(blk)


def _go_judge(rel: str, lineno: int, tid: str, text: str, open_ids: set[str]) -> str | None:
    if not _GO_RE.search(text) or _NEG_RE.search(text):
        return None
    if _FOLD_SHA.search(text) or _FOLD_NONE.search(text):
        return None
    m = _FOLD_BOX.search(text)
    if m:
        if m.group(1) in open_ids:
            return None
        return (f"GO-FOLD: {rel}:{lineno} {tid}: `FOLD: box={m.group(1)}` points to a missing or "
                f"non-open box; need an OPEN `[ ]` handoff checkbox with that ID")
    return (f"GO-FOLD: {rel}:{lineno} {tid}: `[x]` GO row has no fold evidence; add one of "
            f"`FOLD: wired@<sha>` | `FOLD: box=<OPEN-ID>` | `FOLD: superseded` | `FOLD: no-code`")


def go_fold_problems(root: Path, since: str = GO_FOLD_SINCE_DEFAULT, staged: bool = False,
                     strict: bool = True) -> list[str]:
    """GO-fold violations. staged: only added `[x]` lines in the cached diff; strict: rows dated >= since."""
    open_ids = _go_open_ids(root)
    errs: list[str] = []
    if staged:
        r = subprocess.run(["git", "diff", "--cached", "--unified=0", "--", "handoffs/active/*.md"],
                           cwd=root, capture_output=True, text=True)
        cur, lineno, pend = "", 0, None
        def flush():
            nonlocal pend
            if pend:
                e = _go_judge(cur, pend[0], pend[1], "\n".join(pend[2]), open_ids)
                if e:
                    errs.append(e)
            pend = None
        for ln in r.stdout.splitlines():
            if ln.startswith("+++ "):
                flush(); cur = ln[6:] if ln.startswith("+++ b/") else ln[4:]
            elif ln.startswith("@@"):
                flush()
                lineno = int(re.search(r"\+(\d+)", ln).group(1)) - 1
            elif ln.startswith("+") and not ln.startswith("+++"):
                lineno += 1
                body = ln[1:]
                m = _BOX_RE.match(body)
                if m:
                    flush()
                    pend = (lineno, m.group(2), [body]) if m.group(1) != " " else None
                elif pend and body.strip() and body[:1] in " \t":
                    pend[2].append(body)
                else:
                    flush()
            else:
                flush()
        flush()
        return errs
    if not strict:
        return errs
    for f in sorted((root / "handoffs" / "active").glob("*.md")):
        lines = f.read_text(encoding="utf-8", errors="replace").splitlines()
        for lineno, tid, text in _go_blocks(lines):
            dates = _ISO.findall(text)
            if not dates or max(dates) < since:
                continue
            e = _go_judge(f"handoffs/active/{f.name}", lineno, tid, text, open_ids)
            if e:
                errs.append(e)
    return errs


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true",
                    help="verify coverage/schema/freshness; write nothing; non-zero on failure")
    ap.add_argument("--summary", action="store_true", help="print the domain rollup and exit")
    ap.add_argument("--json", action="store_true", help="dump full state to stdout")
    ap.add_argument("--no-task-lint", action="store_true",
                    help="--check: skip the warn-only task_lint column (it never affects the exit code)")
    ap.add_argument("--box-gate", choices=("default", "off", "warn", "enforce"), default=None,
                    help="--check: diff-scoped task_lint gate on TOUCHED open boxes: rule a (no `done when`) fails, "
                         "rule f (dangling inputs) warns (operator decision 5, 2026-11-19); default $HANDOFF_BOX_GATE "
                         "or `default`")
    ap.add_argument("--box-index", action="store_true",
                    help="write ONLY handoffs/active/.box-index.json (gitignored; box_index.load() calls this on read)")
    ap.add_argument("--diff-base", default=None,
                    help="--check: judge boxes touched since this ref instead of the staged diff")
    ap.add_argument("--strict-go-fold", action="store_true",
                    help="fail on `[x]` GO rows dated >= --go-fold-since lacking a `FOLD:` tag")
    ap.add_argument("--check-staged", action="store_true",
                    help="fail on newly staged `[x]` GO rows in handoffs/active/*.md lacking a `FOLD:` tag")
    ap.add_argument("--go-fold-since", default=GO_FOLD_SINCE_DEFAULT, help="YYYY-MM-DD (default 2026-12-26)")
    args = ap.parse_args(argv)

    if args.strict_go_fold or args.check_staged:
        gerrs = go_fold_problems(REPO_ROOT, args.go_fold_since, staged=args.check_staged,
                                 strict=args.strict_go_fold)
        for e in gerrs:
            print(e)
        print(f"\n{len(gerrs)} problem(s)")
        return 1 if gerrs else 0

    if args.box_index:   # C0.2: box build ONLY (no classify, no pickaxe, no ledger) -- box_index.load() calls this
        sys.path.insert(0, str(REPO_ROOT / "scripts" / "handoffs"))
        import box_index
        tmp = BOX_INDEX.with_suffix(f".json.{os.getpid()}.tmp")
        tmp.write_text(box_index.dumps(box_index_doc(collect_light())), encoding="utf-8")
        os.replace(tmp, BOX_INDEX)
        return 0

    state = collect()

    if args.json:
        print(json.dumps(state, indent=2, sort_keys=True))
        return 0

    if args.summary:
        print(render_block(state))
        n = len(state["handoffs"])
        assigned = sum(1 for s in state["handoffs"].values() if s["owner_index"])
        print(f"\n{assigned}/{n} handoffs owned · {len(state['duplicates'])} duplicated · "
              f"{n - assigned} orphaned")
        try:
            print(brief_coverage_line(box_index_doc(state)))
        except Exception as exc:  # noqa: BLE001 — summary is advisory
            print(f"BRIEF-COVERAGE: unavailable ({type(exc).__name__}: {exc})")
        return 0

    if args.check:
        errs = check(state)
        for warning in graph_freshness_warnings(state):
            print(f"ADVISORY WARNING: {warning}", file=sys.stderr)
        for warning in priority_file_warnings(state):
            print(f"ADVISORY WARNING: {warning}", file=sys.stderr)
        for warning in live_lineup_drift_warnings():
            print(f"ADVISORY WARNING: {warning}", file=sys.stderr)
        for warning in moved_row_warnings(state):
            print(f"ADVISORY WARNING: {warning}", file=sys.stderr)
        errs += citation_check()
        errs += go_fold_problems(REPO_ROOT, GO_FOLD_SINCE_DEFAULT)
        errs, scoped = diff_scope(errs, state, args.diff_base)
        for w in scoped:
            print(f"ADVISORY WARNING: {w}", file=sys.stderr)
        bwarn, berr = box_index_check(state, args.diff_base, args.box_gate)
        errs += berr
        for w in bwarn:
            print(f"ADVISORY WARNING: {w}", file=sys.stderr)
        for e in errs:
            print(e)
        for w in scratch_warnings(state):
            print(w)
        if not args.no_task_lint:
            for line in task_lint_column(state):
                print(line, file=sys.stderr)
        print(f"\n{len(errs)} problem(s)")
        return 1 if errs else 0

    if not writer_allowed():
        print("REFUSING to write the generated index files: one writer only (handoff standard C5 / AK audit B10). "
              "The hub regen does it: scripts/coordination/index_regen.py (dispatcher, every 10 min) or "
              "scripts/dashboard/refresh_hub_view.sh. Sessions run `index_state.py --check` only (its FRESHNESS is a "
              "warning for a commit that does not touch the generated files). Override for the hub job: "
              "EPYC_INDEX_WRITER=hub.", file=sys.stderr)
        return 3

    # REFUSE to generate from a truncated history. This is the path the old failure message
    # sent people down ("run without --check"), and in a shallow clone it rewrites the
    # COMMITTED master index with a date that is simply wrong for 164 of 167 handoffs.
    # Writing nothing and exiting non-zero is the only safe answer.
    if is_shallow():
        print(f"REFUSING to write — {SHALLOW_MSG}", file=sys.stderr)
        return 2

    sys.path.insert(0, str(REPO_ROOT / "scripts" / "handoffs"))
    try:
        import box_index
    finally:
        sys.path.pop(0)
    bdoc = box_index_doc(state)
    annotate_box_counts(state, bdoc)          # C1: needs_owner / proposals_pending per handoff
    SIDECAR.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    graph = build_graph(state)
    GRAPH.write_text(json.dumps(graph, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    tmp = BOX_INDEX.with_suffix(f".json.{os.getpid()}.tmp")
    tmp.write_text(box_index.dumps(bdoc), encoding="utf-8")
    os.replace(tmp, BOX_INDEX)
    print(f"wrote {BOX_INDEX.relative_to(REPO_ROOT)} ({bdoc['counts']['total']} boxes; gitignored, regenerated on read)")
    for idx, text in domain_table_updates(state, bdoc).items():
        (ACTIVE / idx).write_text(text, encoding="utf-8")
        print(f"wrote generated rows in {idx}")
    changed = write_block(state)
    print(f"wrote {SIDECAR.relative_to(REPO_ROOT)}")
    rc = graph["readiness_counts"]
    deps = sum(1 for e in graph["edges"] if e["kind"] == "dep")
    print(f"wrote {GRAPH.relative_to(REPO_ROOT)} "
          f"({len(graph['nodes'])} nodes, {len(graph['edges'])} edges, {deps} dep) — "
          f"{rc['ready']} ready, {rc['blocked']} blocked, {rc['no_open']} no-open")
    print(f"master index block: {'updated' if changed else 'unchanged'}")
    print(render_block(state))
    return 0


if __name__ == "__main__":
    sys.exit(main())
