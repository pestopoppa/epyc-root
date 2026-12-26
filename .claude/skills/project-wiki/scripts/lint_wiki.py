#!/usr/bin/env python3
"""Lint the project knowledge base for governance hygiene issues.

Runs lint passes against handoffs, intake index, wiki pages, and cross-references.
Reads thresholds from wiki.yaml, falls back to sensible defaults.

Exit code: 1 if any ERRORs found, 0 otherwise.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import time
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:
    print(
        "ERROR: PyYAML is not installed in " + sys.executable + ". Run this script with the "
        "orchestrator venv: /workspace/repos/epyc-orchestrator/.venv/bin/python .claude/skills/project-wiki/scripts/lint_wiki.py",
        file=sys.stderr,
    )
    sys.exit(1)

_YAML_LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
_INTAKE_CACHE: dict[tuple[str, int, int], list[dict[str, Any]]] = {}

ROOT = Path(__file__).resolve().parents[4]  # epyc-root
sys.path.insert(0, str(ROOT / "scripts" / "research"))
import intake_index_io as iio

# Severity levels
ERROR = "ERROR"
WARNING = "WARNING"
INFO = "INFO"

Issue = tuple[str, str, str]  # (severity, file, message)

ADMIN_WIKI_FILES = {"INDEX.md", "SCHEMA.md"}
SOURCE_REFERENCE_HEADINGS = {"Source References", "References"}


def load_wiki_config(root_dir: Path | None = None) -> dict:
    """Load wiki.yaml from repo root. Returns empty dict if not found."""
    base = root_dir or ROOT
    wiki_path = base / "wiki.yaml"
    if wiki_path.exists():
        with open(wiki_path, encoding="utf-8") as f:
            return yaml.load(f, Loader=_YAML_LOADER) or {}
    return {}


def _get_lint_config(config: dict) -> dict:
    """Extract lint thresholds from config with defaults."""
    lint = config.get("lint", {})
    default_passes = [
        "orphan_handoffs", "stale_entries", "wiki_staleness", "contradictory_status",
        "unactioned_intake", "missing_cross_refs", "wiki_article_structure",
        "wiki_link_targets", "wiki_orphans", "unsourced_bullets",
        "overturned_citations", "conflicted_citations", "contradictions",
    ]
    configured = list(lint.get("enabled_passes", default_passes))
    # Auto-enable non-Vidya wiki_staleness alongside stale_entries when wiki.yaml predates it.
    if "stale_entries" in configured and "wiki_staleness" not in configured:
        configured.append("wiki_staleness")
    return {
        "stale_days": lint.get("stale_days", 30),
        "aging_days": lint.get("aging_days", 14),
        "unactioned_intake_days": lint.get("unactioned_intake_days", 7),
        "enabled_passes": configured,
    }


def _load_intake_entries(index_path: Path) -> list[dict[str, Any]]:
    """Fast cached loader for research/intake_index.yaml using libyaml CSafeLoader when available."""
    files = iio.index_files(index_path)  # monolithic file or research/intake_index/ shards
    cache_key = tuple((str(f.resolve()), f.stat().st_mtime_ns, f.stat().st_size) for f in files)
    cached = _INTAKE_CACHE.get(cache_key)
    if cached is not None:
        return cached
    raw = iio.load_intake_index(index_path, loader=_YAML_LOADER)
    if isinstance(raw, list):
        entries = [e for e in raw if isinstance(e, dict)]
    elif isinstance(raw, dict):
        entries = [e for e in (raw.get("entries") or []) if isinstance(e, dict)]
    else:
        entries = []
    _INTAKE_CACHE[cache_key] = entries
    return entries


def _parse_iso_utc(value: Any) -> float | None:
    """Parse an ISO-8601 UTC timestamp string into POSIX epoch seconds."""
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        dt = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.timestamp()


def _file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _extract_md_links(content: str) -> list[str]:
    """Extract markdown link targets from content: [text](target.md)."""
    return re.findall(r'\[(?:[^\]]*)\]\(([^)]+\.md)\)', content)


def _extract_h2_headings(content: str) -> set[str]:
    """Extract level-2 markdown headings without trailing anchor text."""
    headings = set()
    for match in re.finditer(r"^##\s+(.+?)\s*$", content, flags=re.MULTILINE):
        heading = match.group(1).strip()
        headings.add(heading)
    return headings


def _extract_category(content: str) -> str | None:
    """Return the wiki category metadata value if present."""
    match = re.search(r"^\*\*Category\*\*:\s*`?([^`\n]+)`?\s*$", content, re.MULTILINE)
    if not match:
        return None
    return match.group(1).strip()


def _extract_referenced_handoffs(active_dir: Path) -> set[str]:
    """Parse all *-index.md files and extract referenced handoff filenames."""
    referenced = set()
    for index_file in active_dir.glob("*-index.md"):
        content = index_file.read_text(errors="replace")
        for link in _extract_md_links(content):
            # Normalize: strip relative paths, keep just filename
            referenced.add(Path(link).name)
    # Also check master-handoff-index.md
    master = active_dir / "master-handoff-index.md"
    if master.exists():
        content = master.read_text(errors="replace")
        for link in _extract_md_links(content):
            referenced.add(Path(link).name)
    return referenced


def check_orphan_handoffs(active_dir: Path) -> list[Issue]:
    """Pass 1: Find handoff files not referenced by any index."""
    issues: list[Issue] = []
    referenced = _extract_referenced_handoffs(active_dir)

    # Index files themselves are not orphans
    index_files = {f.name for f in active_dir.glob("*-index.md")}
    index_files.add("master-handoff-index.md")

    for md_file in sorted(active_dir.glob("*.md")):
        name = md_file.name
        if name in index_files:
            continue
        if name not in referenced:
            issues.append((WARNING, name, "Not referenced by any index file (orphan)"))

    return issues


def check_stale_entries(active_dir: Path, aging_days: int, stale_days: int) -> list[Issue]:
    """Pass 2: Flag files not modified recently."""
    issues: list[Issue] = []
    now = time.time()

    for md_file in sorted(active_dir.glob("*.md")):
        age_days = int((now - md_file.stat().st_mtime) / 86400)
        if age_days > stale_days:
            issues.append((ERROR, md_file.name, f"STALE ({age_days}d, threshold {stale_days}d)"))
        elif age_days > aging_days:
            issues.append((WARNING, md_file.name, f"Aging ({age_days}d, threshold {aging_days}d)"))

    return issues


def check_contradictory_status(active_dir: Path, completed_dir: Path) -> list[Issue]:
    """Pass 3: Flag status vs directory mismatches."""
    issues: list[Issue] = []
    # Match status lines that START with a done keyword (not "active (X complete, Y pending)")
    done_start = re.compile(r'^(completed|archived|done)\b', re.IGNORECASE)
    active_pattern = re.compile(r'\b(active|in.progress)\b', re.IGNORECASE)

    # Check active/ files claiming to be done
    for md_file in sorted(active_dir.glob("*.md")):
        content = md_file.read_text(errors="replace")
        status_match = re.search(r'\*\*Status\*\*:\s*(.+)', content)
        if status_match:
            status_text = status_match.group(1).strip()
            if done_start.search(status_text):
                issues.append((ERROR, md_file.name,
                    f"In active/ but status says '{status_text}' — should be moved to completed/"))

    # Check completed/ files claiming to be active
    if completed_dir.exists():
        for md_file in sorted(completed_dir.glob("*.md")):
            content = md_file.read_text(errors="replace")
            status_match = re.search(r'\*\*Status\*\*:\s*(.+)', content)
            if status_match:
                status_text = status_match.group(1).strip()
                if active_pattern.search(status_text) and not done_start.search(status_text):
                    issues.append((WARNING, f"completed/{md_file.name}",
                        f"In completed/ but status says '{status_text}'"))

    return issues


INTAKE_REFERENCE_RE = re.compile(
    r"(?i)\bintake-(\d+)((?:\s*/\s*(?:intake-)?\d+)*)"
)


def _intake_handoff_routes(
    active_dir: Path | None,
    completed_dir: Path | None,
) -> dict[str, set[str]]:
    """Map intake IDs to non-index handoffs that cite them.

    Slash shorthand such as ``intake-902/903/907`` expands to all three IDs.
    Coordination indices are excluded because an index listing is not an owner.
    """
    routes: dict[str, set[str]] = {}
    for directory in (active_dir, completed_dir):
        if directory is None or not directory.exists():
            continue
        for path in sorted(directory.glob("*.md")):
            if path.name.endswith("index.md") or path.name == "master-handoff-index.md":
                continue
            content = path.read_text(errors="replace")
            for match in INTAKE_REFERENCE_RE.finditer(content):
                numbers = [match.group(1), *re.findall(r"\d+", match.group(2))]
                for number in numbers:
                    intake_id = f"intake-{int(number):03d}"
                    routes.setdefault(intake_id, set()).add(str(path))
    return routes


def check_unactioned_intake(
    index_path: Path,
    max_age_days: int,
    active_dir: Path | None = None,
    completed_dir: Path | None = None,
) -> list[Issue]:
    """Pass 4: classify aged actionable intake instead of conflating states."""
    issues: list[Issue] = []
    if not iio.index_exists(index_path):
        return issues

    entries = _load_intake_entries(index_path)

    today = date.today()
    actionable_verdicts = {"worth_investigating", "new_opportunity"}
    handoff_routes = _intake_handoff_routes(active_dir, completed_dir)

    for entry in entries:
        verdict = entry.get("verdict", "")
        if verdict not in actionable_verdicts:
            continue
        if entry.get("handoffs_created") or entry.get("handoffs_updated"):
            continue

        ingested = entry.get("ingested_date", "")
        if not ingested:
            continue
        try:
            ingested_date = datetime.strptime(str(ingested), "%Y-%m-%d").date()
        except (ValueError, TypeError):
            continue

        age = (today - ingested_date).days
        if age > max_age_days:
            eid = entry.get("id", "unknown")
            title = entry.get("title", "untitled")[:60]
            disposition = entry.get("integration_disposition")
            verification = entry.get("verification")
            if handoff_routes.get(eid) or disposition == "integrated":
                category = "missing-routing-metadata"
                detail = "handoff citation/integrated disposition exists but routing fields are absent"
            elif disposition in {"knowledge_only", "monitor", "declined"}:
                continue
            elif disposition == "awaiting_dive" or verification == "stage1-unverified":
                category = "stage1-awaiting-dive"
                detail = "Stage-1 review still needs a primary-source dive"
            elif verification in {"dive-verified", "dive-overturned"}:
                category = "verified-unactioned"
                detail = "dive verification exists but no route or terminal disposition is recorded"
            else:
                category = "legacy-needs-disposition"
                detail = "legacy actionable entry has no explicit disposition"
            issues.append((
                WARNING,
                eid,
                f"[{category}] {detail}; verdict='{verdict}', {age}d old: {title}",
            ))

    return issues


_CLONE_REPOS_FARM_ENTRY_RE = re.compile(
    r"^\s*([A-Za-z0-9][A-Za-z0-9_-]*):[^:\s]+:[^:\s]+$"
)


def _symlink_farm_members(repo_root: Path) -> set[str]:
    """Return the sibling-repo names the repos/ symlink farm defines.

    The farm itself (repos/<name> symlinks into /mnt/raid0/llm) is created
    only in the shared clone by scripts/clone-repos.sh, but that script is
    tracked, so a lane worktree can read it and prove a target is
    cross-repo rather than dangling. An unreadable or unparseable script
    yields no members and the linter fails closed (no skips).
    """
    members: set[str] = set()
    path = repo_root / "scripts" / "clone-repos.sh"
    if not path.exists():
        return members
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return members
    in_farm = False
    for line in lines:
        if "repos=(" in line:
            in_farm = True
            continue
        if not in_farm:
            continue
        if ")" in line:
            break
        match = _CLONE_REPOS_FARM_ENTRY_RE.match(line)
        if match:
            members.add(match.group(1))
    return members


def _cross_repo_skip_message(repo_root: Path, target: Path) -> str | None:
    """Explain why ``target`` is skipped, or None when it must be checked.

    A target is provably cross-repo when its repo-relative path enters
    ``repos/<member>/`` for a member of the symlink farm, and this worktree
    does not actually carry that farm entry (a lane worktree, or a shared
    clone before clone-repos.sh ran). When the farm entry is present the
    target resolves normally and a real dangling link stays an ERROR.
    """
    normalized = Path(os.path.normpath(str(target)))
    try:
        parts = normalized.relative_to(repo_root).parts
    except ValueError:
        return None
    if len(parts) < 2 or parts[0] != "repos":
        return None
    member = parts[1]
    if member not in _symlink_farm_members(repo_root):
        return None
    farm_entry = repo_root / "repos" / member
    if farm_entry.is_symlink() or farm_entry.exists():
        return None
    return (
        "cross-repo target under repos/"
        f"{member} cannot be verified from this worktree (the repos/ symlink "
        "farm exists only in /workspace); skipped, not flagged dangling"
    )


def check_missing_crossrefs(active_dir: Path, completed_dir: Path) -> list[Issue]:
    """Pass 5: Check that markdown links in handoffs point to existing files."""
    issues: list[Issue] = []

    for md_file in sorted(active_dir.glob("*.md")):
        content = md_file.read_text(errors="replace")
        for link in _extract_md_links(content):
            # Skip external links and anchors
            if link.startswith("http") or link.startswith("#") or link.startswith("/"):
                continue
            # Resolve relative to the handoff's directory
            target_name = Path(link).name
            # Check in active/ and completed/
            found = (active_dir / target_name).exists()
            if not found and completed_dir.exists():
                found = (completed_dir / target_name).exists()
            # Also check parent-relative paths like ../completed/foo.md
            if not found:
                resolved = (active_dir / link).resolve()
                found = resolved.exists()
            if not found:
                skip = _cross_repo_skip_message(
                    active_dir.parent.parent, active_dir / link
                )
                if skip:
                    issues.append((INFO, md_file.name, f"{skip}: {link}"))
                    continue
                issues.append((ERROR, md_file.name,
                    f"Broken link: [{link}] target not found"))

    return issues


def check_wiki_article_structure(wiki_dir: Path) -> list[Issue]:
    """Pass 6: Check generated wiki pages have minimum reviewable structure."""
    issues: list[Issue] = []
    if not wiki_dir.exists():
        return [(ERROR, str(wiki_dir), "Wiki directory not found")]

    required_sections = {"Summary"}
    recommended_sections = {"Key Findings", "Open Questions", "Related Categories"}

    for md_file in sorted(wiki_dir.glob("*.md")):
        if md_file.name in ADMIN_WIKI_FILES:
            continue

        content = md_file.read_text(errors="replace")
        target = f"wiki/{md_file.name}"
        h1_count = len(re.findall(r"^#\s+.+", content, flags=re.MULTILINE))
        if h1_count == 0:
            issues.append((ERROR, target, "Missing top-level H1 heading"))
        elif h1_count > 1:
            issues.append((WARNING, target, f"Expected one H1 heading, found {h1_count}"))

        category = _extract_category(content)
        if not category:
            issues.append((
                WARNING,
                target,
                "Missing **Category** metadata; treating as a legacy/reference page",
            ))
            continue

        expected_slug = category.replace("_", "-")
        if md_file.stem != expected_slug:
            issues.append((
                WARNING,
                target,
                f"Category `{category}` does not match filename slug `{md_file.stem}`",
            ))

        headings = _extract_h2_headings(content)
        for section in sorted(required_sections):
            if section not in headings:
                issues.append((ERROR, target, f"Missing required section: ## {section}"))

        if not headings & SOURCE_REFERENCE_HEADINGS:
            issues.append((
                ERROR,
                target,
                "Missing source-reference section: ## Source References or ## References",
            ))

        for section in sorted(recommended_sections):
            if section not in headings:
                issues.append((WARNING, target, f"Missing recommended section: ## {section}"))

    return issues


def check_wiki_link_targets(wiki_dir: Path) -> list[Issue]:
    """Pass 7: Resolve every relative link a wiki page makes against the filesystem.

    Nothing else here does this. `check_missing_crossrefs` looks the other way
    (handoff -> wiki) and matches on basename found in EITHER active/ or
    completed/, so relocating a handoff between the two is invisible to it. That
    is how 151 wiki links rotted on 2026-08-16 — six handoffs moved to
    completed/ during a routine wrap-up prune and every lint pass stayed green.

    A link is a claim that a document says something. When it dangles, the claim
    is unsupported, so this is an ERROR, not a style warning.

    One deliberate exception: targets that enter repos/<member>/ for a member
    of the cross-repo symlink farm (scripts/clone-repos.sh). The farm exists
    only in the shared clone, so a lane worktree cannot verify such targets —
    they are reported as INFO there, and verified as hard errors in the shared
    clone where the farm is present.
    """
    issues: list[Issue] = []
    if not wiki_dir.exists():
        return [(ERROR, str(wiki_dir), "Wiki directory not found")]

    # Only relative links are ours to resolve; http(s) and bare anchors are not.
    link_re = re.compile(r"\[(?:[^\]]*)\]\((\.{1,2}/[^)\s]+?\.md)(#[^)\s]*)?\)")

    for md_file in sorted(wiki_dir.rglob("*.md")):
        content = md_file.read_text(errors="replace")
        # Strip fenced code blocks and inline code: a path inside backticks is
        # being *discussed*, not followed, and flagging it is a false positive.
        stripped = re.sub(r"```.*?```", "", content, flags=re.DOTALL)
        stripped = re.sub(r"`[^`\n]*`", "", stripped)

        seen: set[str] = set()
        for match in link_re.finditer(stripped):
            target, anchor = match.group(1), match.group(2)
            # Key on target AND anchor: two links to one file with different
            # anchors are two distinct claims, and keying on the path alone lets
            # a plain link earlier in the page mask a broken anchor later.
            key = f"{target}{anchor or ''}"
            if key in seen:
                continue
            seen.add(key)
            resolved = (md_file.parent / target).resolve()
            if not resolved.exists():
                skip = _cross_repo_skip_message(
                    wiki_dir.parent, md_file.parent / target
                )
                if skip:
                    issues.append((INFO, f"wiki/{md_file.name}", f"{skip}: {target}"))
                    continue
                issues.append((
                    ERROR, f"wiki/{md_file.name}",
                    f"Dangling link target: {target} (resolves to {resolved})",
                ))
                continue
            # An anchor that names a heading the target no longer has is the
            # same defect one level down: the citation points at a document,
            # but not at the passage it claims.
            if anchor:
                slug = anchor[1:].lower()
                body = resolved.read_text(errors="replace")
                heads = {
                    re.sub(r"[^a-z0-9\s-]", "", h.lower()).strip().replace(" ", "-")
                    for h in re.findall(r"^#{1,6}\s+(.+?)\s*$", body, flags=re.MULTILINE)
                }
                if slug and slug not in heads:
                    issues.append((
                        WARNING, f"wiki/{md_file.name}",
                        f"Link anchor not found in target: {target}{anchor}",
                    ))
    return issues


# ---------------------------------------------------------------- KT-1 passes

_INTAKE_CITE = re.compile(r"intake-\d+")
_PATH_CITE = re.compile(r"\]\([^)]+\)|`[^`\s]*/[^`\s]*`|\b[0-9a-f]{7,40}\b")


def check_wiki_orphans(wiki_dir: Path) -> list[Issue]:
    """Wiki pages with no inbound link from another page and absent from INDEX.md."""
    pages = {p.name for p in wiki_dir.glob("*.md")} - ADMIN_WIKI_FILES
    linked: set[str] = set()
    for p in wiki_dir.glob("*.md"):
        for link in _extract_md_links(p.read_text(encoding="utf-8", errors="ignore")):
            target = Path(link.split("#", 1)[0]).name
            if target and target != p.name:
                linked.add(target)
    return [(WARNING, f"wiki/{n}", "orphan page: no inbound wiki link and not in INDEX.md")
            for n in sorted(pages - linked)]


def check_unsourced_bullets(wiki_dir: Path) -> list[Issue]:
    """Bullets in `## Compiled Update` sections citing neither an intake entry, a path/link nor a SHA.

    A bullet whose section carries a non-empty Source References/Sources sub-list is only
    section-sourced (INFO: provenance exists but is not bound to the bullet). A bullet in a section
    with no source list at all is a WARNING. `### Open questions` / `### Related` are exempt.
    """
    issues: list[Issue] = []
    for p in sorted(wiki_dir.glob("*.md")):
        if p.name in ADMIN_WIKI_FILES:
            continue
        sections: list[tuple[list[tuple[int, str]], bool]] = []
        cur: list[tuple[int, str]] | None = None
        has_src = in_src = exempt = False
        for n, line in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            # KT-4 pages keep their updates demoted to `### Compiled Update` under `## Compile Log`
            if line.startswith("## ") or line.startswith("### Compiled Update"):
                if cur is not None:
                    sections.append((cur, has_src))
                cur = [] if line.lstrip("#").startswith(" Compiled Update") else None
                has_src = in_src = exempt = False
                continue
            if cur is None:
                continue
            if line.startswith(("### ", "#### ")):
                low = line.lower()
                in_src = "source" in low or "reference" in low
                exempt = any(k in low for k in ("open question", "related"))
                continue
            stripped = line.lstrip()
            if stripped[:2] not in ("- ", "* "):
                continue
            cited = bool(_INTAKE_CITE.search(line) or _PATH_CITE.search(line))
            if in_src:
                has_src = has_src or cited
            elif not exempt and not cited:
                cur.append((n, stripped))
        if cur is not None:
            sections.append((cur, has_src))
        for bullets, sourced in sections:
            for n, text in bullets:
                issues.append((INFO if sourced else WARNING, f"wiki/{p.name}:{n}",
                               ("section-sourced bullet: " if sourced else "unsourced bullet: ")
                               + text[:80]))
    return issues


_WIKI_SOURCE_LINK_RE = re.compile(r"\[(?:[^\]]*)\]\(([^)\s]+?\.md)(?:#[^)\s]*)?\)")
_WIKI_INTAKE_CITE_RE = re.compile(
    r"(?i)\bintake-(\d+)(?:#(\d+|record))?((?:\s*/\s*(?:intake-)?\d+(?:#(?:\d+|record))?)*)\b"
)


def _strip_fenced_code_preserving_lines(text: str) -> str:
    """Replace fenced code block bodies with empty lines so 1-indexed line numbers stay exact."""
    out_lines: list[str] = []
    in_fence = False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            out_lines.append("")
            continue
        out_lines.append("" if in_fence else line)
    return "\n".join(out_lines)


def _normalize_repo_rel_link(wiki_file: Path, link_target: str, repo_root: Path) -> str | None:
    if link_target.startswith(("http://", "https://", "#", "/")):
        return None
    resolved = Path(os.path.normpath(str(wiki_file.parent / link_target)))
    try:
        return resolved.relative_to(repo_root).as_posix()
    except ValueError:
        return None


def check_wiki_staleness(
    wiki_dir: Path,
    manifest_path: Path | None = None,
    aging_days: int = 14,
    stale_days: int = 30,
    *,
    now: float | None = None,
) -> list[Issue]:
    """Check `wiki/*.md` freshness against `wiki/source_manifest.json` (non-Vidya, KB-WM-4).

    Detects:
      - Wiki pages whose cited sources in `wiki/source_manifest.json` are newer than the page
        (ERROR when lag or page age > stale_days; WARNING when behind manifest sources),
      - Cited sources whose on-disk content hash drifted past `source_manifest.json` (WARNING),
      - Wiki pages exceeding `stale_days` (ERROR) or `aging_days` (WARNING) without recompilation,
      - Leftover retired `wiki/.last_compile` watermark files (INFO).
    """
    issues: list[Issue] = []
    if not wiki_dir.exists():
        return [(ERROR, str(wiki_dir), "Wiki directory not found")]

    mpath = manifest_path or (wiki_dir / "source_manifest.json")
    if not mpath.exists():
        return [(WARNING, "wiki/source_manifest.json", "source_manifest.json missing; cannot verify wiki staleness")]

    try:
        manifest = json.loads(mpath.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return [(ERROR, "wiki/source_manifest.json", f"Invalid source_manifest.json: {exc}")]

    if not isinstance(manifest, dict):
        return [(ERROR, "wiki/source_manifest.json", "source_manifest.json must be a JSON object")]

    if (wiki_dir / ".last_compile").exists():
        issues.append((
            INFO,
            "wiki/.last_compile",
            "Retired watermark file present (KB-WM-4); wiki/source_manifest.json is authoritative",
        ))

    repo_root = wiki_dir.parent.resolve()
    manifest_sources: dict[str, tuple[float | None, str | None]] = {}
    max_src_ts: float | None = None
    for entry in manifest.get("sources", []):
        if not isinstance(entry, dict) or not entry.get("path"):
            continue
        rel = str(entry["path"]).lstrip("./")
        mod_ts = _parse_iso_utc(entry.get("modified"))
        chash = str(entry["content_hash"]) if entry.get("content_hash") else None
        manifest_sources[rel] = (mod_ts, chash)
        if mod_ts is not None and (max_src_ts is None or mod_ts > max_src_ts):
            max_src_ts = mod_ts

    ts_candidates = [
        _parse_iso_utc(manifest.get("last_compile")),
        _parse_iso_utc(manifest.get("scan_time")),
        _parse_iso_utc((manifest.get("last_touch") or {}).get("at") if isinstance(manifest.get("last_touch"), dict) else None),
        max_src_ts,
    ]
    manifest_ts = max((t for t in ts_candidates if t is not None), default=None)
    now_ts = float(now) if now is not None else time.time()
    ref_ts = now_ts if now is not None else max([now_ts] + ([manifest_ts] if manifest_ts is not None else []))

    for md_file in sorted(wiki_dir.glob("*.md")):
        if md_file.name == "SCHEMA.md":
            continue
        target = f"wiki/{md_file.name}"
        page_mtime = md_file.stat().st_mtime
        age_days = int(max(0.0, ref_ts - page_mtime) / 86400)

        content = md_file.read_text(encoding="utf-8", errors="replace")
        stripped = _strip_fenced_code_preserving_lines(content)
        stripped = re.sub(r"`[^`\n]*`", "", stripped)

        newer_sources: list[tuple[str, float]] = []
        disk_drifted: list[str] = []
        seen_rel: set[str] = set()
        for match in _WIKI_SOURCE_LINK_RE.finditer(stripped):
            rel = _normalize_repo_rel_link(md_file.resolve(), match.group(1), repo_root)
            if not rel or rel in seen_rel or rel not in manifest_sources:
                continue
            seen_rel.add(rel)
            src_ts, expected_hash = manifest_sources[rel]
            if src_ts is not None and src_ts > page_mtime + 1.0:
                newer_sources.append((rel, src_ts))
            if expected_hash:
                disk_path = repo_root / rel
                if disk_path.is_file():
                    try:
                        if _file_sha256(disk_path) != expected_hash:
                            disk_drifted.append(rel)
                    except OSError:
                        pass

        if newer_sources:
            newest_path, newest_ts = max(newer_sources, key=lambda item: item[1])
            lag_days = int(max(0.0, newest_ts - page_mtime) / 86400)
            if lag_days > stale_days or age_days > stale_days:
                issues.append((
                    ERROR,
                    target,
                    f"STALE ({age_days}d old; {len(newer_sources)} cited source(s) in "
                    f"source_manifest.json up to {lag_days}d newer, threshold {stale_days}d; "
                    f"newest: {newest_path})",
                ))
            else:
                issues.append((
                    WARNING,
                    target,
                    f"Behind source_manifest.json ({len(newer_sources)} cited source(s) newer by "
                    f"up to {lag_days}d; page age {age_days}d, threshold {aging_days}d; "
                    f"newest: {newest_path})",
                ))
        elif disk_drifted:
            issues.append((
                WARNING,
                target,
                f"Cited source(s) modified on disk past source_manifest.json "
                f"({len(disk_drifted)} file(s); e.g. {disk_drifted[0]})",
            ))
        elif age_days > stale_days:
            issues.append((
                ERROR,
                target,
                f"STALE ({age_days}d since update, threshold {stale_days}d)",
            ))
        elif age_days > aging_days:
            issues.append((
                WARNING,
                target,
                f"Aging ({age_days}d since update, threshold {aging_days}d)",
            ))

    return issues


def _index_overturned_intake(index_path: Path) -> dict[int, dict[str, Any]]:
    """Build numeric-ID lookup of intake entries that are dive-overturned or have overturned claims."""
    out: dict[int, dict[str, Any]] = {}
    for entry in _load_intake_entries(index_path):
        raw_id = str(entry.get("id", "")).strip()
        m = re.match(r"(?i)^intake-(\d+)$", raw_id)
        if not m:
            continue
        num = int(m.group(1))
        ver = str(entry.get("verification", "")).strip().lower()
        is_dive_overturned = ver == "dive-overturned"
        overturned_claims: set[int] = set()
        unaffected_claims: set[int] = set()
        for cc in entry.get("claim_corrections") or []:
            if not isinstance(cc, dict) or "claim_index" not in cc:
                continue
            try:
                cidx = int(cc["claim_index"])
            except (TypeError, ValueError):
                continue
            eff = str(cc.get("effect", "")).strip().lower()
            if eff == "overturned":
                overturned_claims.add(cidx)
            elif eff == "unaffected":
                unaffected_claims.add(cidx)
        if is_dive_overturned or overturned_claims:
            out[num] = {
                "id": raw_id,
                "verification": ver or "unknown",
                "is_dive_overturned": is_dive_overturned,
                "overturned_claims": overturned_claims,
                "unaffected_claims": unaffected_claims,
                "title": str(entry.get("title", ""))[:80],
            }
    return out


def check_overturned_intake_citations(
    wiki_dir: Path,
    index_path: Path | None = None,
) -> list[Issue]:
    """Direct non-Vidya check of `wiki/*.md` citations against `research/intake_index.yaml`.

    Flags:
      - Bare `intake-NNN` citations to entries with `verification: dive-overturned` (ERROR) or
        any `claim_corrections[].effect == 'overturned'` (ERROR),
      - Targeted `intake-NNN#CC` citations to an overturned claim (ERROR) or to a
        `dive-overturned` entry where claim `#CC` is not explicitly marked `unaffected` (ERROR).
    Meta-references using `intake-NNN#record` are exempt (they discuss the record, asserting nothing).
    Makes ZERO Vidya imports or subprocess calls.
    """
    issues: list[Issue] = []
    if not wiki_dir.exists():
        return [(ERROR, str(wiki_dir), "Wiki directory not found")]

    ipath = index_path or (wiki_dir.parent / "research" / "intake_index.yaml")
    if not iio.index_exists(ipath):
        return [(WARNING, str(ipath), "intake_index.yaml not found; cannot verify overturned citations")]

    overturned_map = _index_overturned_intake(ipath)
    if not overturned_map:
        return issues

    for md_file in sorted(wiki_dir.glob("*.md")):
        if md_file.name in ADMIN_WIKI_FILES:
            continue
        raw_text = md_file.read_text(encoding="utf-8", errors="replace")
        cleaned = _strip_fenced_code_preserving_lines(raw_text)
        seen_in_file: set[tuple[int, str | None]] = set()

        for lineno, line in enumerate(cleaned.splitlines(), 1):
            for match in _WIKI_INTAKE_CITE_RE.finditer(line):
                refs: list[tuple[int, str | None]] = [(int(match.group(1)), match.group(2))]
                tail = match.group(3) or ""
                if tail:
                    for sub_m in re.finditer(r"(?:intake-)?(\d+)(?:#(\d+|record))?", tail, flags=re.IGNORECASE):
                        refs.append((int(sub_m.group(1)), sub_m.group(2)))

                for num, suffix in refs:
                    info = overturned_map.get(num)
                    if info is None:
                        continue
                    norm_suffix = suffix.lower() if isinstance(suffix, str) else None
                    if norm_suffix == "record":
                        continue
                    dedup_key = (num, norm_suffix)
                    if dedup_key in seen_in_file:
                        continue

                    eid = info["id"]
                    target = f"wiki/{md_file.name}:{lineno}"
                    if norm_suffix is None:
                        seen_in_file.add(dedup_key)
                        if info["is_dive_overturned"]:
                            issues.append((
                                ERROR,
                                target,
                                f"cites dive-overturned entry {eid} (use {eid}#record or an unaffected claim anchor)",
                            ))
                        else:
                            cc_list = sorted(info["overturned_claims"])
                            issues.append((
                                ERROR,
                                target,
                                f"bare citation to {eid} with overturned claim_corrections {cc_list} "
                                f"(cite an unaffected claim or {eid}#record)",
                            ))
                    else:
                        claim_idx = int(norm_suffix)
                        if claim_idx in info["overturned_claims"]:
                            seen_in_file.add(dedup_key)
                            issues.append((
                                ERROR,
                                target,
                                f"cites overturned claim {eid}#{claim_idx:02d} "
                                f"(claim_corrections effect='overturned')",
                            ))
                        elif info["is_dive_overturned"] and claim_idx not in info["unaffected_claims"]:
                            seen_in_file.add(dedup_key)
                            issues.append((
                                ERROR,
                                target,
                                f"cites {eid}#{claim_idx:02d} on dive-overturned entry "
                                f"(claim #{claim_idx} not marked unaffected)",
                            ))

    return issues


def check_conflicted_citations(
    wiki_dir: Path,
    as_of: str | None = None,
    *,
    index_path: Path | None = None,
) -> list[Issue]:
    """Non-Vidya citation check replacing quarantined Vidya `cite-check` (ZERO Vidya calls)."""
    _ = as_of  # retained strictly for backward-compatible positional/keyword signature
    return check_overturned_intake_citations(wiki_dir, index_path=index_path)


def check_contradictions(queue: Path | None = None) -> list[Issue]:
    """Read an explicit contradiction JSONL queue when provided; never calls quarantined Vidya paths."""
    if queue is None or not queue.exists():
        return []
    rows = [json.loads(ln) for ln in queue.read_text(encoding="utf-8").splitlines() if ln.strip()]
    return [(WARNING, f"{r['a']['path']}:{r['a']['line']}",
             f"contradicts {r['b']['path']}:{r['b']['line']} ({r['id']}, pending adjudication)")
            for r in rows if r.get("status") == "pending"]


def build_wiki_diff_brief(
    root_dir: Path | None = None,
    *,
    aging_days: int | None = None,
    stale_days: int | None = None,
    now: float | None = None,
) -> dict[str, Any]:
    """Build deterministic zero-LLM, zero-Vidya staleness + overturned-citation wiki diff brief."""
    base = Path(root_dir) if root_dir is not None else ROOT
    config = load_wiki_config(base)
    lint_cfg = _get_lint_config(config)
    eff_aging = lint_cfg["aging_days"] if aging_days is None else int(aging_days)
    eff_stale = lint_cfg["stale_days"] if stale_days is None else int(stale_days)

    wiki_dir = base / "wiki"
    manifest_path = wiki_dir / "source_manifest.json"
    index_path = base / "research" / "intake_index.yaml"

    manifest_meta: dict[str, Any] = {
        "present": manifest_path.exists(),
        "last_compile": None,
        "scan_time": None,
        "mode": None,
        "tracked_sources": 0,
        "last_touch": None,
    }
    if manifest_path.exists():
        try:
            mdata = json.loads(manifest_path.read_text(encoding="utf-8"))
            if isinstance(mdata, dict):
                manifest_meta.update({
                    "last_compile": mdata.get("last_compile"),
                    "scan_time": mdata.get("scan_time"),
                    "mode": mdata.get("mode"),
                    "tracked_sources": len(mdata.get("sources") or []),
                    "last_touch": mdata.get("last_touch"),
                })
        except (OSError, ValueError):
            pass

    staleness_issues = check_wiki_staleness(
        wiki_dir,
        manifest_path=manifest_path,
        aging_days=eff_aging,
        stale_days=eff_stale,
        now=now,
    )
    overturned_issues = check_overturned_intake_citations(wiki_dir, index_path=index_path)

    stale_errors = [
        {"severity": sv, "target": t, "message": m}
        for sv, t, m in staleness_issues if sv == ERROR
    ]
    aging_warnings = [
        {"severity": sv, "target": t, "message": m}
        for sv, t, m in staleness_issues if sv == WARNING
    ]
    overturned_list = [
        {"severity": sv, "target": t, "message": m}
        for sv, t, m in overturned_issues if sv in (ERROR, WARNING)
    ]

    total_errors = sum(1 for sv, _, _ in (*staleness_issues, *overturned_issues) if sv == ERROR)
    total_warnings = sum(1 for sv, _, _ in (*staleness_issues, *overturned_issues) if sv == WARNING)

    return {
        "schema": "epyc.wiki/diff_brief/v1",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "vidya_calls": 0,
        "thresholds": {"aging_days": eff_aging, "stale_days": eff_stale},
        "manifest": manifest_meta,
        "summary": {
            "errors": total_errors,
            "warnings": total_warnings,
            "stale_pages": len(stale_errors),
            "aging_or_behind_pages": len(aging_warnings),
            "overturned_citations": len(overturned_list),
            "status": "FAILED" if total_errors > 0 else "PASSED",
        },
        "stale_pages": stale_errors,
        "aging_or_behind_pages": aging_warnings,
        "overturned_citations": overturned_list,
    }


def format_wiki_diff_brief(brief: dict[str, Any]) -> str:
    """Format a concise operator-readable wiki staleness + overturned-citation diff brief."""
    m = brief["manifest"]
    s = brief["summary"]
    lines = [
        "=== Wiki Diff Brief (non-Vidya, vidya_calls=0) ===",
        f"Manifest: last_compile={m.get('last_compile')} | scan_time={m.get('scan_time')} | "
        f"mode={m.get('mode')} | sources={m.get('tracked_sources', 0)}",
    ]
    lt = m.get("last_touch")
    if isinstance(lt, dict):
        adv = lt.get("advanced") or {}
        scopes = lt.get("scope_paths") or []
        lines.append(
            f"Changed (last_touch @ {lt.get('at')}): "
            f"+{adv.get('added', 0)} added, ~{adv.get('changed', 0)} changed, "
            f"-{adv.get('removed', 0)} removed"
            + (f" | scope: {', '.join(scopes[:5])}" if scopes else "")
        )

    lines.append(
        f"Staleness: {s['stale_pages']} STALE error(s), "
        f"{s['aging_or_behind_pages']} aging/behind warning(s) "
        f"(thresholds: aging>{brief['thresholds']['aging_days']}d, stale>{brief['thresholds']['stale_days']}d)"
    )
    for item in brief["stale_pages"]:
        lines.append(f"  [ERROR] {item['target']}: {item['message']}")
    for item in brief["aging_or_behind_pages"]:
        lines.append(f"  [WARNING] {item['target']}: {item['message']}")

    lines.append(f"Overturned citations: {s['overturned_citations']} finding(s)")
    for item in brief["overturned_citations"]:
        lines.append(f"  [{item['severity']}] {item['target']}: {item['message']}")

    lines.append(f"Status: {s['status']} ({s['errors']} errors, {s['warnings']} warnings)")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    import argparse

    ap = argparse.ArgumentParser(description="Lint the project knowledge base")
    ap.add_argument("--root", type=Path, default=None, help="Override repo root directory (default: epyc-root)")
    ap.add_argument("--json", action="store_true", help="emit a JSON report instead of text")
    ap.add_argument("--json-out", help="also write the JSON report to this path")
    ap.add_argument("--only", help="comma-separated pass names to run (default: wiki.yaml)")
    ap.add_argument(
        "--wiki-diff-brief",
        action="store_true",
        help="emit a concise non-Vidya staleness + overturned-citation diff brief",
    )
    args = ap.parse_args(argv)
    base_root = args.root.resolve() if args.root is not None else ROOT

    if args.wiki_diff_brief:
        brief = build_wiki_diff_brief(base_root)
        if args.json_out:
            Path(args.json_out).parent.mkdir(parents=True, exist_ok=True)
            Path(args.json_out).write_text(json.dumps(brief, indent=2) + "\n", encoding="utf-8")
        if args.json:
            print(json.dumps(brief, indent=2))
        else:
            print(format_wiki_diff_brief(brief))
        return 1 if brief["summary"]["errors"] > 0 else 0

    config = load_wiki_config(base_root)
    lint_cfg = _get_lint_config(config)
    enabled = set(args.only.split(",")) if args.only else set(lint_cfg["enabled_passes"])

    active_dir = base_root / "handoffs" / "active"
    completed_dir = base_root / "handoffs" / "completed"
    index_path = base_root / "research" / "intake_index.yaml"
    wiki_dir = base_root / "wiki"

    handoff_passes = {"orphan_handoffs", "stale_entries", "contradictory_status", "missing_cross_refs"}
    if (enabled & handoff_passes) and not active_dir.exists():
        print(f"ERROR: Active handoffs directory not found at {active_dir}")
        return 1

    all_issues: list[Issue] = []
    pass_names = []

    # Pass 1: Orphan handoffs
    if "orphan_handoffs" in enabled:
        issues = check_orphan_handoffs(active_dir)
        all_issues.extend(issues)
        pass_names.append(("Orphan handoffs", issues))

    # Pass 2: Stale entries (handoffs)
    if "stale_entries" in enabled:
        issues = check_stale_entries(active_dir, lint_cfg["aging_days"], lint_cfg["stale_days"])
        all_issues.extend(issues)
        pass_names.append(("Stale entries", issues))

    # Pass 2b: Wiki page staleness against wiki/source_manifest.json (non-Vidya)
    if "wiki_staleness" in enabled:
        issues = check_wiki_staleness(
            wiki_dir,
            manifest_path=wiki_dir / "source_manifest.json",
            aging_days=lint_cfg["aging_days"],
            stale_days=lint_cfg["stale_days"],
        )
        all_issues.extend(issues)
        pass_names.append(("Wiki staleness", issues))

    # Pass 3: Contradictory status
    if "contradictory_status" in enabled:
        issues = check_contradictory_status(active_dir, completed_dir)
        all_issues.extend(issues)
        pass_names.append(("Contradictory status", issues))

    # Pass 4: Intake disposition
    if "unactioned_intake" in enabled:
        issues = check_unactioned_intake(
            index_path,
            lint_cfg["unactioned_intake_days"],
            active_dir if active_dir.exists() else None,
            completed_dir if completed_dir.exists() else None,
        )
        all_issues.extend(issues)
        pass_names.append(("Intake disposition", issues))

    # Pass 5: Missing cross-refs
    if "missing_cross_refs" in enabled:
        issues = check_missing_crossrefs(active_dir, completed_dir)
        all_issues.extend(issues)
        pass_names.append(("Missing cross-refs", issues))

    # Pass 6: Generated wiki article structure
    if "wiki_article_structure" in enabled:
        issues = check_wiki_article_structure(wiki_dir)
        all_issues.extend(issues)
        pass_names.append(("Wiki article structure", issues))

    # Pass 7: Wiki link targets resolve
    if "wiki_link_targets" in enabled:
        issues = check_wiki_link_targets(wiki_dir)
        all_issues.extend(issues)
        pass_names.append(("Wiki link targets", issues))

    # Non-Vidya wiki hygiene passes
    if "wiki_orphans" in enabled:
        issues = check_wiki_orphans(wiki_dir)
        all_issues.extend(issues)
        pass_names.append(("Wiki orphan pages", issues))

    if "unsourced_bullets" in enabled:
        issues = check_unsourced_bullets(wiki_dir)
        all_issues.extend(issues)
        pass_names.append(("Unsourced bullets", issues))

    if "overturned_citations" in enabled or "conflicted_citations" in enabled:
        issues = check_overturned_intake_citations(wiki_dir, index_path=index_path)
        all_issues.extend(issues)
        pass_names.append(("Overturned intake citations", issues))

    if "contradictions" in enabled:
        issues = check_contradictions()
        all_issues.extend(issues)
        pass_names.append(("Contradictions", issues))

    total_errors = sum(1 for i in all_issues if i[0] == ERROR)
    report = {
        "schema": "epyc.wiki/lint_report/v1",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "vidya_calls": 0,
        "summary": {"errors": total_errors,
                    "warnings": sum(1 for i in all_issues if i[0] == WARNING)},
        "passes": {name: {"count": len(iss), "issues": [
            {"severity": sv, "target": t, "message": m} for sv, t, m in iss]}
            for name, iss in pass_names},
    }
    if args.json_out:
        Path(args.json_out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.json_out).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    if args.json:
        print(json.dumps(report, indent=2))
        return 1 if total_errors else 0

    # Print report
    print("=" * 70)
    print("  Knowledge Base Lint Report")
    print("=" * 70)
    print()

    for pass_name, issues in pass_names:
        errors = [i for i in issues if i[0] == ERROR]
        warnings = [i for i in issues if i[0] == WARNING]
        print(f"### {pass_name}: {len(errors)} errors, {len(warnings)} warnings")
        if not issues:
            print("  (clean)")
        infos = sum(1 for i in issues if i[0] == INFO)
        for severity, target, msg in issues:
            if severity != INFO:
                print(f"  [{severity}] {target}: {msg}")
        if infos:
            print(f"  ({infos} INFO items; see --json)")
        print()

    # Summary
    total_errors = sum(1 for i in all_issues if i[0] == ERROR)
    total_warnings = sum(1 for i in all_issues if i[0] == WARNING)
    print("-" * 70)
    print(f"Summary: {total_errors} errors, {total_warnings} warnings")

    if total_errors > 0:
        print("FAILED: Fix errors above before proceeding.")
        return 1

    print("PASSED: No errors found.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
