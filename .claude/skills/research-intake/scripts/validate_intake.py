#!/usr/bin/env python3
"""Validate the research intake index and taxonomy."""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print(
        "ERROR: PyYAML is not installed in " + sys.executable + ". Run this script with the "
        "orchestrator venv: /workspace/repos/epyc-orchestrator/.venv/bin/python .claude/skills/research-intake/scripts/validate_intake.py",
        file=sys.stderr,
    )
    sys.exit(1)

ROOT = Path(__file__).resolve().parents[4]  # epyc-root
sys.path.insert(0, str(ROOT / "scripts" / "vidya"))
from intake_assertion_kinds import validate_assertion_kinds as _validated_assertion_kinds  # noqa: E402
RESEARCH = ROOT / "research"
INDEX_PATH = RESEARCH / "intake_index.yaml"
CROSS_REFERENCE_MAP_PATH = (
    ROOT / ".claude" / "skills" / "research-intake" / "references" / "cross-reference-map.md"
)

REQUIRED_FIELDS = {
    "id", "arxiv_id", "url", "source_type", "title", "categories",
    "novelty", "relevance", "discovered_via", "verdict", "ingested_date",
}
READ_DEPTH_ENFORCED_FROM = "2026-10-07"
# ID-RI-ANCHOR-GATE: dive-verified entries ingested on/after this date need a script-written
# anchor_mark (found: true). Earlier entries are grandfathered.
ANCHOR_MARK_ENFORCED_FROM = "2026-11-08"
ANCHOR_VERIFIER_ID = "validate_intake.py/check-anchors/v1"
SOURCE_TYPES = {"paper", "blog", "repo"}
NOVELTY_VALUES = {"high", "medium", "low", "duplicate"}
RELEVANCE_VALUES = {"high", "medium", "low", "none"}
DISCOVERED_VIA_VALUES = {"seed", "input", "expansion", "search"}
VERDICT_VALUES = {
    "new_opportunity", "already_integrated", "worth_investigating",
    "not_applicable", "superseded", "adopt_patterns", "adopt_component",
}
# What a dive found a correction did to ONE claim. `unaffected` is the load-bearing member:
# without a way to say "this sibling survived", the only expressible verdict is blanket doubt.
# `uncertain` = a reader examined the correction prose and it still does not say what happened
# to this claim. Distinct from an absent record, which means nobody looked. Clears nothing.
CORRECTION_EFFECTS = {"overturned", "narrowed", "reattributed", "unaffected", "uncertain"}
INTEGRATION_DISPOSITION_VALUES = {
    "integrated", "knowledge_only", "monitor", "declined", "awaiting_dive",
}

# Default paths — overridden by wiki.yaml if present
_RESEARCH_ROOT_DEFAULT = "/mnt/raid0/llm/epyc-inference-research"


def _expand_path(p: str) -> Path:
    """Expand ${ENV_VAR:-default} patterns and return a Path.

    os.path.expandvars does not handle the bash ${VAR:-default} syntax,
    so we pre-process those patterns before calling expandvars.
    """
    def _replace_with_default(match: re.Match) -> str:
        var, default = match.group(1), match.group(2)
        return os.environ.get(var, default)

    p = re.sub(r'\$\{(\w+):-([^}]*)\}', _replace_with_default, p)
    return Path(os.path.expandvars(p))


def load_wiki_config() -> dict:
    """Load wiki.yaml from repo root. Returns empty dict if not found."""
    wiki_path = ROOT / "wiki.yaml"
    if wiki_path.exists():
        with open(wiki_path) as f:
            return yaml.safe_load(f) or {}
    return {}


def _get_crossref_dirs(config: dict) -> dict:
    """Build CROSSREF_DIRS from wiki.yaml config, falling back to defaults."""
    xref = config.get("cross_references", {})
    research_root = os.environ.get("EPYC_RESEARCH_ROOT", _RESEARCH_ROOT_DEFAULT)

    chapters_path = xref.get("chapters", {}).get("path", f"{research_root}/docs/chapters")
    experiments_path = xref.get("experiments", {}).get("path", f"{research_root}/docs/experiments")

    handoff_paths_cfg = xref.get("handoffs", {}).get("paths",
        ["handoffs/active", "handoffs/completed", "handoffs/archived"])
    handoff_paths = []
    for p in handoff_paths_cfg:
        expanded = _expand_path(p)
        handoff_paths.append(expanded if expanded.is_absolute() else ROOT / expanded)

    return {
        "chapters": _expand_path(chapters_path),
        "handoffs": handoff_paths,
        "experiments": _expand_path(experiments_path),
    }


def _get_taxonomy_path(config: dict) -> Path:
    """Get taxonomy path from wiki.yaml config, falling back to default."""
    tax_cfg = config.get("taxonomy", {})
    legacy = tax_cfg.get("legacy", "research/taxonomy.yaml")
    legacy_path = ROOT / legacy
    return legacy_path


def _load_aliases(config: dict) -> dict[str, str]:
    """Load category aliases from wiki/SCHEMA.md if it exists.

    Parses the Aliases table in SCHEMA.md. Each row maps one or more
    alias keys to a canonical category.
    Returns: {alias: canonical} mapping.
    """
    aliases = {}
    tax_cfg = config.get("taxonomy", {})
    schema_rel = tax_cfg.get("source", "wiki/SCHEMA.md")
    schema_path = ROOT / schema_rel
    if not schema_path.exists():
        return aliases

    with open(schema_path) as f:
        content = f.read()

    # Find the Aliases section and parse table rows
    in_aliases = False
    for line in content.splitlines():
        if line.strip().startswith("## Aliases"):
            in_aliases = True
            continue
        if in_aliases and line.strip().startswith("## "):
            break  # next section
        if not in_aliases:
            continue
        # Parse table rows: | alias1, alias2 | canonical |
        m = re.match(r'\|\s*`?([^|`]+?)`?\s*\|\s*`?([^|`]+?)`?\s*\|', line)
        if m:
            alias_part = m.group(1).strip()
            canonical = m.group(2).strip()
            # Skip header rows
            if alias_part in ("Alias", "---", "-----"):
                continue
            # Handle comma-separated aliases
            for alias in alias_part.split(","):
                alias = alias.strip().strip("`")
                if alias and alias not in ("Alias", "---"):
                    aliases[alias] = canonical

    return aliases


class _DuplicateKeyLoader(yaml.SafeLoader):
    """SafeLoader that records duplicate mapping keys instead of silently dropping them.

    WHY THIS EXISTS: PyYAML's default behaviour on a duplicate key is last-one-wins, with no
    warning. On 2026-08-09 an audit found 538 index entries carrying two
    `cross_references.intake_entries` blocks each — the earlier list silently discarded on every
    load — and this validator had passed cleanly through all 538 for as long as they existed,
    because by the time it inspects the parsed structure the duplicate is already gone. The check
    therefore has to happen at PARSE time; there is no way to see it afterwards.

    Nothing was lost in that particular case (the surviving block was a superset every time), but
    the file was malformed YAML that a strict parser rejects, and the next occurrence has no
    reason to be so lucky.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.duplicate_keys: list[str] = []

    def construct_mapping(self, node, deep=False):  # noqa: D102 - see class docstring
        seen: set = set()
        for key_node, _ in node.value:
            try:
                key = self.construct_object(key_node, deep=deep)
            except yaml.constructor.ConstructorError:
                continue
            try:
                if key in seen:
                    line = key_node.start_mark.line + 1
                    self.duplicate_keys.append(f"line {line}: duplicate key '{key}'")
                seen.add(key)
            except TypeError:  # unhashable key — YAML itself will complain
                continue
        return super().construct_mapping(node, deep=deep)


def load_yaml(path: Path, dup_errors: list[str] | None = None) -> object:
    """Load YAML. If `dup_errors` is given, duplicate-key findings are appended to it."""
    with open(path) as f:
        loader = _DuplicateKeyLoader(f)
        try:
            data = loader.get_single_data()
            if dup_errors is not None:
                dup_errors.extend(loader.duplicate_keys)
        finally:
            loader.dispose()
    return data


def validate_taxonomy(taxonomy: dict) -> list[str]:
    errors = []
    cats = taxonomy.get("categories", {})
    if not cats:
        errors.append("Taxonomy has no categories defined")
    for key, val in cats.items():
        if not isinstance(val, dict):
            errors.append(f"Category '{key}' is not a mapping")
            continue
        for field in ("label", "description", "related_chapters"):
            if field not in val:
                errors.append(f"Category '{key}' missing field '{field}'")
    return errors


def _absorbed_ids(entries: list[dict]) -> set[str]:
    """Ids a surviving entry declares it absorbed, from its `merged_ids` field.

    Merging a duplicate away leaves a hole in the id sequence forever, and renumbering to close it
    is refused (schema § ID Sequencing). So the allowance is data: a gap is accepted only where a
    surviving entry names the id it absorbed.

    Read from a structured field rather than parsed out of the `merge_history` prose. The first
    version regexed the note for "Merged intake-NNN", which quietly made a validation rule depend
    on how a human worded a sentence -- reword the note and four entries become sequencing errors
    with no hint why. The prose is still there for the reader; this is for the program.
    """
    out: set[int] = set()
    for entry in entries:
        for mid in entry.get("merged_ids") or []:
            if isinstance(mid, str) and mid.startswith("intake-"):
                try:
                    out.add(int(mid.split("-", 1)[1]))   # compare as ints: intake-002 == intake-2
                except ValueError:
                    continue
    return out


HANDOFF_STATUSES: tuple[str, ...] = ("active", "completed", "archived", "blocked")


class _HandoffReferences:
    """Resolve current files and the committed 1a/1b folds, never guessed stems.

    A fold's member tracks are lifted intact by later folds. Keep the first
    track encountered while following file redirects, rather than replacing it
    with the intermediate owner's track.

    A fold is authored while its destination is active, but the destination can
    be archived later — with its tracks intact. That fold is then TERMINAL
    HISTORY, not a live owner: it must still exist under
    ``handoffs/<status>/`` and must still carry the named track, so citations
    resolve, but nothing may infer that the final owner is active from it.
    Accepting only ``handoffs/active/`` made every reference through such a fold
    unresolvable the moment the owner was archived (2026-11-05 mi210 archive:
    5,877 validator errors from one entry in each route list).
    """

    def __init__(self, root: Path, directories: list[Path]):
        self.root = root
        self.directories = directories
        self.redirects: dict[str, set[tuple[str, str | None]]] = {}
        self.body_tracks: dict[str, set[str]] = {}
        self.tracks: dict[Path, list[str]] = {}
        self.mapping_error: str | None = None
        # "<file>" or "<file>#<track>" -> (target path under handoffs/, target track | None)
        self.successors: dict[str, tuple[str, str | None]] = {}
        try:
            meq_sources = set()
            for route in ("1a", "1b"):
                path = root / "docs/design/backlog-refactor-2026-11" / f"fold-list-{route}.json"
                if not path.exists():
                    continue
                data = json.loads(path.read_text(), object_pairs_hook=_unique_json_object)
                if data.get("schema") != f"brf-fold-list-{route}.v1":
                    raise ValueError(f"unsupported fold schema in {path.name}")
                if route == "1a":
                    meq_sources.update(data.get("excluded", {}).get(
                        "model_evaluation_queue_BRF-T1-MEQ", []))
                for fold in data["folds"]:
                    destination = fold["destination"]
                    dest_path = Path(destination)
                    if (len(dest_path.parts) != 3
                            or dest_path.parts[0] != "handoffs"
                            or dest_path.parts[1] not in HANDOFF_STATUSES
                            or dest_path.suffix != ".md"):
                        raise ValueError(f"invalid fold destination {destination!r}")
                    for source, target in fold["redirects"]["files"].items():
                        target_file, track = self._split(target)
                        if (Path(source).name != source or not source.endswith(".md")
                                or target_file != dest_path.name):
                            raise ValueError(f"invalid fold redirect {source!r} -> {target!r}")
                        self.redirects.setdefault(source, set()).add((destination, track))
                    for body in fold.get("tracks", []):
                        if (body.get("kind") == "anchor body -> track"
                                and body["from_file"] == dest_path.name):
                            track = body["track"]
                            if not isinstance(track, str) or not track.strip():
                                raise ValueError("invalid anchor body track")
                            self.body_tracks.setdefault(dest_path.name, set()).add(track)
            # BRF-T1-MEQ ran separately from the 1a folds. Its anchor rename
            # and member folds are recorded in the committed fold registry.
            # Only consume the sources explicitly carved out of the 1a list.
            registry = root / "handoffs/active/.folded.json"
            if meq_sources and registry.exists():
                files = json.loads(registry.read_text(), object_pairs_hook=_unique_json_object)["files"]
                for source in meq_sources:
                    if source not in files:
                        continue
                    target, track = files[source]["target"], files[source]["track"]
                    if (Path(source).name != source or not source.endswith(".md")
                            or not isinstance(target, str) or Path(target).name != target
                            or not target.endswith(".md")
                            or (track is not None and (not isinstance(track, str) or not track.strip()))):
                        raise ValueError(f"invalid MEQ fold redirect for {source!r}")
                    located = self._locate_handoff(target)
                    if located is None:
                        raise ValueError(f"dangling MEQ fold target {target!r}")
                    self.redirects.setdefault(source, set()).add((located, track))
            self._load_successors()
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
            self.mapping_error = f"invalid committed fold mapping: {exc}"

    def _load_successors(self) -> None:
        """Load the committed archive-successor map and validate it.

        Some destinations were archived under a RENAMED file, and some tracks were
        split into their own file after the fold lists were written. Neither is
        recoverable by basename, so the move is recorded explicitly
        (``archive-successors.json``). Every target file (and named track) must
        exist, and following successors must not cycle.
        """
        path = self.root / "docs/design/backlog-refactor-2026-11/archive-successors.json"
        if not path.exists():
            return
        data = json.loads(path.read_text(), object_pairs_hook=_unique_json_object)
        if data.get("schema") != "brf-archive-successors.v1":
            raise ValueError(f"unsupported schema in {path.name}")
        for entry in data["successors"]:
            source, target, commit = entry["from"], entry["to"], entry["commit"]
            if not isinstance(commit, str) or not re.fullmatch(r"[0-9a-f]{7,40}", commit):
                raise ValueError(f"successor {source!r} lacks a commit sha")
            src_file, _, src_track = source.partition("#")
            tgt_file, _, tgt_track = target.partition("#")
            tgt = Path(tgt_file)
            if (Path(src_file).name != src_file or not src_file.endswith(".md")
                    or (("#" in source) and not src_track.strip())
                    or tgt.is_absolute() or ".." in tgt.parts or "." in tgt.parts
                    or len(tgt.parts) < 3 or tgt.parts[0] != "handoffs"
                    or tgt.parts[1] not in HANDOFF_STATUSES
                    or (len(tgt.parts) > 3 and tgt.parts[1] != "archived")
                    or tgt.suffix != ".md"
                    or (("#" in target) and not tgt_track.strip())):
                raise ValueError(f"invalid successor {source!r} -> {target!r}")
            if source in self.successors:
                raise ValueError(f"duplicate successor for {source!r}")
            if not (self.root / tgt).is_file():
                raise ValueError(f"successor target missing: {target!r}")
            if tgt_track and self._headings(self.root / tgt).count(tgt_track) != 1:
                raise ValueError(f"successor track missing: {target!r}")
            self.successors[source] = (tgt_file, tgt_track or None)
        for source, (target, tgt_track) in self.successors.items():
            tgt_parts = Path(target).parts
            tgt_key = f"{Path(target).name}#{tgt_track}" if tgt_track else Path(target).name
            # Same-basename relocation into handoffs/archived/<subdir>/ is a terminal snapshot target,
            # not a redirect cycle back to the unresolved basename or live active file.
            if tgt_key == source:
                if tgt_parts[1] == "archived" and len(tgt_parts) > 3:
                    continue
                raise ValueError(f"cyclic successor chain at {source!r}")
            seen, key = {source}, tgt_key
            while key in self.successors:
                if key in seen:
                    raise ValueError(f"cyclic successor chain at {source!r}")
                seen.add(key)
                nxt_target, nxt_track = self.successors[key]
                nxt_parts = Path(nxt_target).parts
                nxt_key = f"{Path(nxt_target).name}#{nxt_track}" if nxt_track else Path(nxt_target).name
                if nxt_key == key and nxt_parts[1] == "archived" and len(nxt_parts) > 3:
                    break
                key = nxt_key

    def _headings(self, owner: Path) -> list[str]:
        if owner not in self.tracks:
            headings = []
            fence = None
            for line in owner.read_text().splitlines():
                marker = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
                if marker:
                    run = marker.group(1)
                    if fence is None:
                        fence = run
                    elif (run[0] == fence[0] and len(run) >= len(fence)
                          and not marker.group(2).strip()):
                        fence = None
                    continue
                if fence is None:
                    heading = re.fullmatch(r"##\s+Track:\s*(.+?)\s*#*\s*", line)
                    if heading:
                        headings.append(heading.group(1))
            self.tracks[owner] = headings
        return self.tracks[owner]

    def _locate_handoff(self, name: str) -> str | None:
        """Find one handoff basename under any status directory.

        A fold registry target may itself have been archived after the fold; it
        is still the file the redirect names. More than one match is ambiguous
        and refused rather than picked by directory order.
        """
        found = [
            f"handoffs/{status}/{name}"
            for status in HANDOFF_STATUSES
            if (self.root / "handoffs" / status / name).is_file()
        ]
        if len(found) > 1:
            raise ValueError(f"ambiguous handoff {name!r} across status directories")
        return found[0] if found else None

    @staticmethod
    def _split(ref: str) -> tuple[str, str | None]:
        if not isinstance(ref, str) or not ref:
            raise ValueError("handoff reference must be non-empty text")
        filename, sep, fragment = ref.partition("#")
        if sep and (not fragment.startswith(("track:", "track-")) or not fragment[6:].strip()):
            raise ValueError("handoff fragment must name '#track:<name>' or '#track-<name>'")
        return filename, fragment[6:] if sep else None

    def _find(self, path: Path, exact: bool) -> Path | None:
        if exact or len(path.parts) == 3:
            candidates = [self.root / path]
        elif len(path.parts) == 2:
            candidates = [self.root / "handoffs" / path]
        else:
            candidates = [directory / path for directory in self.directories]
        found = {candidate.resolve() for candidate in candidates if candidate.is_file()}
        if len(found) > 1:
            raise ValueError("ambiguous handoff basename")
        return found.pop() if found else None

    def resolve(self, ref: str) -> tuple[Path, str | None]:
        if self.mapping_error:
            raise ValueError(self.mapping_error)
        filename, track = self._split(ref)
        path = Path(filename)
        statuses = {"active", "completed", "archived", "blocked"}
        if (path.is_absolute() or ".." in path.parts or path.suffix != ".md"
                or not (len(path.parts) == 1
                        or (len(path.parts) == 2 and path.parts[0] in statuses)
                        or (len(path.parts) == 3 and path.parts[0] == "handoffs"
                            and path.parts[1] in statuses))):
            raise ValueError("not found (unsupported handoff path)")
        visited = set()
        mapped = False
        while path.name in self.redirects:
            if path.name in visited:
                raise ValueError("cyclic committed fold mapping")
            visited.add(path.name)
            targets = self.redirects[path.name]
            if len(targets) != 1:
                raise ValueError("ambiguous committed fold mapping")
            destination, inherited_track = next(iter(targets))
            path = Path(destination)
            track = track or inherited_track
            mapped = True
        if mapped and track is None and path.name in self.body_tracks:
            tracks = self.body_tracks[path.name]
            if len(tracks) != 1:
                raise ValueError("ambiguous committed anchor body track")
            track = next(iter(tracks))
        owner = self._find(path, mapped)
        if owner is None and mapped:
            # The destination was archived after the fold was recorded: it is
            # terminal history and still resolves under handoffs/<status>/.
            located = self._locate_handoff(path.name)
            owner = (self.root / located).resolve() if located else None
        if owner is None:
            succ = self.successors.get(path.name)
            if succ:
                path = Path(succ[0])
                track = track or succ[1]
                owner = self._find(path, True)
        if owner is None:
            raise ValueError("not found" + (" (dangling committed fold target)" if mapped else ""))
        if track is not None:
            headings = self._headings(owner)
            succ = self.successors.get(f"{owner.name}#{track}") if track not in headings else None
            if succ:
                owner = (self.root / succ[0]).resolve()
                return owner, succ[1]
            count = headings.count(track)
            if count != 1:
                reason = "missing" if count == 0 else "ambiguous"
                raise ValueError(f"{reason} '## Track: {track}' in {owner.name}")
        return owner, track


def validate_index(entries: list[dict], valid_categories: set[str],
                   crossref_dirs: dict | None = None) -> list[str]:
    errors = []
    seen_ids = set()
    seen_arxiv = set()
    prev_num = 0
    absorbed_ids = _absorbed_ids(entries)
    handoff_refs = _HandoffReferences(ROOT, crossref_dirs.get("handoffs", [])) if crossref_dirs else None

    for i, entry in enumerate(entries):
        eid = entry.get("id", f"<missing at index {i}>")

        # Required fields
        missing = REQUIRED_FIELDS - set(entry.keys())
        if missing:
            errors.append(f"{eid}: missing required fields: {missing}")

        # Required fields must be NON-EMPTY, not merely present.
        #
        # WHY: on 2026-08-09 an audit found 9 entries whose required `url` was present with a null
        # value, which the presence check above accepts. This is the same shape as the duplicate-key
        # gap fixed the same day -- a check that looks like it enforces something and does not.
        #
        # `url` has a legitimate empty case: operator-supplied inline material (a pasted write-up, a
        # screenshot, a leaked archive) genuinely has no canonical URL, and inventing one would be
        # worse than leaving it blank. So the rule is that an entry must be LOCATABLE by at least one
        # of url / arxiv_id / locator_note, where locator_note is a written explanation of why
        # neither identifier exists. That keeps the honest case honest and still refuses a silently
        # blank field.
        if not any(
            str(entry.get(k) or "").strip() for k in ("url", "arxiv_id", "locator_note")
        ):
            errors.append(
                f"{eid}: not locatable — needs a non-empty 'url' or 'arxiv_id', or a "
                f"'locator_note' explaining why neither exists"
            )
        for field in ("title", "id", "source_type", "verdict"):
            if field in entry and not str(entry.get(field) or "").strip():
                errors.append(f"{eid}: required field '{field}' is present but empty")

        # ID format and sequencing
        if isinstance(eid, str) and eid.startswith("intake-"):
            try:
                num = int(eid.split("-", 1)[1])
                # A merged-away id leaves a permanent gap: renumbering would break every
                # reference, and the gap is not an accident. The allowance is derived from the
                # data rather than hardcoded -- a surviving entry has to SAY it absorbed that id
                # in its `merge_history`, so a gap nobody explained is still an error.
                expected = prev_num + 1
                while expected in absorbed_ids:
                    expected += 1
                if num != expected:
                    errors.append(f"{eid}: ID not sequential (expected intake-{expected:03d})")
                prev_num = num
            except ValueError:
                errors.append(f"{eid}: malformed ID number")
        else:
            errors.append(f"Entry {i}: ID must start with 'intake-'")

        # Uniqueness
        if eid in seen_ids:
            errors.append(f"{eid}: duplicate ID")
        seen_ids.add(eid)

        arxiv_id = entry.get("arxiv_id")
        if arxiv_id is not None:
            if arxiv_id in seen_arxiv:
                errors.append(f"{eid}: duplicate arxiv_id '{arxiv_id}'")
            seen_arxiv.add(arxiv_id)

        # Enum validation
        st = entry.get("source_type")
        if st and st not in SOURCE_TYPES:
            errors.append(f"{eid}: invalid source_type '{st}'")

        nov = entry.get("novelty")
        if nov and nov not in NOVELTY_VALUES:
            errors.append(f"{eid}: invalid novelty '{nov}'")

        rel = entry.get("relevance")
        if rel and rel not in RELEVANCE_VALUES:
            errors.append(f"{eid}: invalid relevance '{rel}'")

        dv = entry.get("discovered_via")
        if dv and dv not in DISCOVERED_VIA_VALUES:
            errors.append(f"{eid}: invalid discovered_via '{dv}'")

        ver = entry.get("verdict")
        if ver and ver not in VERDICT_VALUES:
            errors.append(f"{eid}: invalid verdict '{ver}'")

        disposition = entry.get("integration_disposition")
        if disposition and disposition not in INTEGRATION_DISPOSITION_VALUES:
            errors.append(
                f"{eid}: invalid integration_disposition '{disposition}'"
            )

        evidence = entry.get("disposition_evidence")
        if evidence is not None:
            if not isinstance(evidence, list) or not evidence:
                errors.append(
                    f"{eid}: disposition_evidence must be a non-empty list"
                )
            elif not all(isinstance(item, str) and item.strip() for item in evidence):
                errors.append(
                    f"{eid}: disposition_evidence must contain non-empty strings"
                )

        if disposition:
            if not evidence:
                errors.append(
                    f"{eid}: integration_disposition requires disposition_evidence"
                )
            if disposition == "integrated" and not (
                entry.get("handoffs_created") or entry.get("handoffs_updated")
            ):
                errors.append(
                    f"{eid}: integrated disposition requires a created or updated handoff"
                )
            if (
                disposition == "awaiting_dive"
                and entry.get("verification") != "stage1-unverified"
            ):
                errors.append(
                    f"{eid}: awaiting_dive disposition requires "
                    "verification='stage1-unverified'"
                )

        # Credibility score validation (optional field)
        cred = entry.get("credibility_score")
        if cred is not None:
            if not isinstance(cred, int) or cred < 0 or cred > 6:
                errors.append(f"{eid}: credibility_score must be integer 0-6, got {cred!r}")

        # Contradicting evidence validation (optional field)
        contra = entry.get("contradicting_evidence")
        if contra is not None:
            if not isinstance(contra, list):
                errors.append(f"{eid}: contradicting_evidence must be a list, got {type(contra).__name__}")
            elif not all(isinstance(s, str) for s in contra):
                errors.append(f"{eid}: contradicting_evidence must contain only strings")

        # Category validation
        cats = entry.get("categories", [])
        if not isinstance(cats, list) or len(cats) == 0:
            errors.append(f"{eid}: categories must be a non-empty list")
        else:
            for cat in cats:
                if cat not in valid_categories:
                    errors.append(f"{eid}: unknown category '{cat}'")

        # claim_corrections: which claims a dive's correction actually touched (schema
        # § claim_corrections). Shape-checked because a malformed record is worse than none: it
        # looks like per-claim precision and silently reverts to blanketing the entry.
        corr = entry.get("claim_corrections")
        if corr is not None:
            n_claims = len(entry.get("key_claims") or [])
            if not isinstance(corr, list):
                errors.append(f"{eid}: claim_corrections must be a list")
            else:
                for j, rec in enumerate(corr):
                    if not isinstance(rec, dict):
                        errors.append(f"{eid}: claim_corrections[{j}] must be a mapping")
                        continue
                    ci = rec.get("claim_index")
                    if not isinstance(ci, int) or not (0 <= ci < n_claims):
                        errors.append(
                            f"{eid}: claim_corrections[{j}].claim_index must index key_claims "
                            f"(0..{n_claims - 1})"
                        )
                    if rec.get("effect") not in CORRECTION_EFFECTS:
                        errors.append(
                            f"{eid}: claim_corrections[{j}].effect must be one of "
                            f"{sorted(CORRECTION_EFFECTS)}"
                        )
                    if not str(rec.get("note") or "").strip():
                        errors.append(
                            f"{eid}: claim_corrections[{j}] needs a 'note' — an unexplained "
                            "per-claim verdict cannot be reviewed or overturned later"
                        )

        # Explicit current assertion kinds are scope-bound producer metadata.
        try:
            _validated_assertion_kinds(entry)
        except ValueError as exc:
            errors.append(f"{eid}: {exc}")

        # Read-depth gate (added 2026-10-06): either scientific dive state must carry read_depth FULL|PARTIAL
        # and per-claim anchors. WebFetch digests (DIGEST) are discovery-only. Forward-only: applies to
        # entries ingested on/after READ_DEPTH_ENFORCED_FROM or that declare read_depth at all.
        if entry.get("verification") in ("dive-verified", "dive-overturned"):
            rd = entry.get("read_depth")
            gated = rd is not None or str(entry.get("ingested_date") or "") >= READ_DEPTH_ENFORCED_FROM
            if gated:
                if rd not in ("FULL", "PARTIAL"):
                    errors.append(f"{eid}: {entry.get('verification')} requires read_depth FULL|PARTIAL (got {rd!r}); "
                                  "DIGEST/WebFetch reads stay stage1-unverified")
                if not entry.get("claim_anchors"):
                    errors.append(f"{eid}: {entry.get('verification')} requires non-empty claim_anchors")
                elif str(entry.get("ingested_date") or "") >= ANCHOR_MARK_ENFORCED_FROM:
                    for ai, anc in enumerate(entry["claim_anchors"]):
                        mark = anc.get("anchor_mark") if isinstance(anc, dict) else None
                        if not isinstance(mark, dict) or mark.get("found") is not True:
                            errors.append(
                                f"{eid}: claim_anchors[{ai}] has no passing anchor_mark; run "
                                "validate_intake.py --check-anchors --write-marks (only the script writes it)")

        # depends_on: the evidential edge (schema § depends_on). Shape-checked here because a
        # malformed dependency is worse than an absent one -- it looks like propagation coverage
        # and provides none.
        deps = entry.get("depends_on")
        if deps is not None:
            if not isinstance(deps, list):
                errors.append(f"{eid}: depends_on must be a list")
            else:
                for j, dep in enumerate(deps):
                    if not isinstance(dep, dict):
                        errors.append(f"{eid}: depends_on[{j}] must be a mapping")
                        continue
                    target = dep.get("entry")
                    if not isinstance(target, str) or not target.startswith("intake-"):
                        errors.append(
                            f"{eid}: depends_on[{j}].entry must be an intake id"
                        )
                    elif target == eid:
                        errors.append(f"{eid}: depends_on[{j}] points at itself")
                    if not str(dep.get("why") or "").strip():
                        errors.append(
                            f"{eid}: depends_on[{j}] needs a 'why' -- an unexplained dependency "
                            "cannot be reviewed, and 18% of citations are dependencies, so the "
                            "reason is the only thing separating this from a cross-reference"
                        )
                    ci = dep.get("claim_index")
                    if ci is not None and not isinstance(ci, int):
                        errors.append(f"{eid}: depends_on[{j}].claim_index must be an integer")

        # Cross-reference files, including historical folds and their lifted tracks.
        xrefs = entry.get("cross_references", {})
        if isinstance(xrefs, dict) and crossref_dirs:
            for ref_type, ref_list in xrefs.items():
                if not isinstance(ref_list, list):
                    continue
                for ref_file in ref_list:
                    if ref_type == "chapters" and "chapters" in crossref_dirs:
                        path = crossref_dirs["chapters"] / ref_file
                        if not path.exists():
                            errors.append(f"{eid}: cross-ref chapter '{ref_file}' not found")
                    elif ref_type == "handoffs" and "handoffs" in crossref_dirs:
                        try:
                            handoff_refs.resolve(ref_file)
                        except ValueError as exc:
                            errors.append(f"{eid}: cross-ref handoff '{ref_file}' {exc}")
                    elif ref_type == "experiments" and "experiments" in crossref_dirs:
                        path = crossref_dirs["experiments"] / ref_file
                        if not path.exists():
                            errors.append(f"{eid}: cross-ref experiment '{ref_file}' not found")

    return errors


_ARXIV_URL_RE = re.compile(r"arxiv\.org/(?:abs|pdf)/([0-9v.]+)", re.I)


# ---------------------------------------------------------------------------
# ID-RI-ANCHOR-GATE: quote re-find as a gate the author cannot satisfy by assertion.
# ---------------------------------------------------------------------------
def _anchor_quote_sha(quote: str) -> str:
    from canonical import normalized_quote
    return hashlib.sha256(normalized_quote(quote).encode("utf-8")).hexdigest()


def check_anchors(entries: list[dict]) -> tuple[list[dict], list[str]]:
    """Verify every claim_anchor. Returns (findings, errors); each finding is
    {entry, index, verdict, detail, anchor_mark}. Verdicts: verified, quote_sha_mismatch,
    quote_not_found, no_retained_source, cross_pasted. Passing proves containment, not entailment.
    """
    from machine_anchor import verify_source_anchor
    findings: list[dict] = []
    owners: dict[str, list[tuple[str, int]]] = {}
    for e in entries:
        for i, a in enumerate(e.get("claim_anchors") or []):
            if isinstance(a, dict) and isinstance(a.get("quote"), str) and a.get("quote_sha256"):
                owners.setdefault(str(a["quote_sha256"]), []).append((str(e.get("id")), i))
    for e in entries:
        eid = str(e.get("id"))
        for i, a in enumerate(e.get("claim_anchors") or []):
            if not isinstance(a, dict):
                continue
            quote = a.get("quote")
            f = {"entry": eid, "index": i, "verdict": None, "detail": "", "anchor_mark": None}
            findings.append(f)
            if not isinstance(quote, str) or not quote:
                f.update(verdict="no_quote", detail="anchor carries no quote text (hash-only/legacy); nothing to re-find")
                continue
            if not a.get("quote_sha256"):
                f.update(verdict="no_quote_sha", detail="anchor has a quote but no quote_sha256 (legacy)")
                continue
            if _anchor_quote_sha(quote) != a.get("quote_sha256"):
                if hashlib.sha256(quote.encode("utf-8")).hexdigest() == a.get("quote_sha256"):
                    f.update(verdict="legacy_raw_sha",
                             detail="hash of the raw (un-normalised) quote; accepted for legacy entries")
                else:
                    f.update(verdict="quote_sha_mismatch", detail="recomputed quote_sha256 differs")
                    continue
                if not isinstance(a.get("source_artifact"), dict):
                    continue
            ids = {o[0] for o in owners.get(str(a["quote_sha256"]), [])}
            if len(ids) > 1:
                f.update(verdict="cross_pasted",
                         detail="same quote_sha256 under " + ", ".join(sorted(ids)))
                continue
            if not isinstance(a.get("source_artifact"), dict):
                f.update(verdict="no_retained_source",
                         detail="no source_artifact; containment cannot be re-found (legacy/unretained)")
                continue
            ok, why = verify_source_anchor(a, entry_url=e.get("url") if isinstance(e.get("url"), str) else None)
            art = a["source_artifact"]
            # Only a quote actually re-read and not found may write found:false. Any other failure means
            # the original could not be checked here (root holds other sources, extractor changed), and
            # must not overwrite an existing mark.
            if not ok and why not in ANCHOR_CHECKED_NOT_FOUND:
                f.update(verdict="source_unavailable", detail=why)
                continue
            f["anchor_mark"] = {"verifier": ANCHOR_VERIFIER_ID,
                                "source_raw_sha256": art.get("raw_sha256"), "found": bool(ok)}
            f.update(verdict="verified" if ok else "quote_not_found", detail=why)
    errs = []
    dates = {str(e.get("id")): str(e.get("ingested_date") or "") for e in entries}
    for f in findings:
        if f["verdict"] in ("quote_sha_mismatch", "quote_not_found", "cross_pasted"):
            f["grandfathered"] = dates.get(f["entry"], "") < ANCHOR_MARK_ENFORCED_FROM
            if not f["grandfathered"]:
                errs.append(f"{f['entry']}: claim_anchors[{f['index']}] {f['verdict']}: {f['detail']}")
    return findings, errs


ANCHOR_CHECKED_NOT_FOUND = ("unknown: quoted span is absent from the extracted original",
                            "unknown: normalized quote digest does not match")


def write_anchor_marks(index_path: Path, findings: list[dict]) -> int:
    """Insert `anchor_mark` after the anchor's quote_sha256 line (textual, so the 90k-line index is
    not re-serialised). Only this function emits marks; the author never does."""
    text = index_path.read_text(encoding="utf-8")
    lines = text.split("\n")
    n = 0
    # One pass over the index, not one per finding; edits then go bottom-up so line numbers stay valid.
    sha_lines: dict[str, list[int]] = {}
    for k, ln in enumerate(lines):
        if "quote_sha256:" in ln:
            m = re.match(r"^\s*(?:- )?quote_sha256:\s*['\"]?([^\s'\"]+)['\"]?\s*$", ln)
            if m:
                sha_lines.setdefault(m.group(1), []).append(k)
    targets = []
    for f in findings:
        hits = sha_lines.get(_find_sha_for(f), []) if f.get("anchor_mark") else []
        if len(hits) == 1:
            targets.append((hits[0], f["anchor_mark"]))
    for at, mark in sorted(targets, key=lambda x: x[0], reverse=True):
        hits = [at]
        ln = lines[at]
        indent = len(ln) - len(ln.lstrip(" "))
        if ln.lstrip(" ").startswith("- "):
            indent += 2
        nxt = hits[0] + 1
        if nxt < len(lines) and lines[nxt].lstrip().startswith("anchor_mark:"):
            # A block-style mark (`anchor_mark:` then indented `verifier:` / `source_raw_sha256:` /
            # `found:` lines) has child lines; deleting only the key line left them orphaned under the
            # anchor and corrupted the index (733 marks hit on 2026-12-05). Delete every following
            # line that is more indented than the mark key, then the key itself.
            mark_indent = len(lines[nxt]) - len(lines[nxt].lstrip(" "))
            end = nxt + 1
            while end < len(lines) and lines[end].strip() and \
                    len(lines[end]) - len(lines[end].lstrip(" ")) > mark_indent:
                end += 1
            del lines[nxt:end]
        raw = mark["source_raw_sha256"]
        lines.insert(hits[0] + 1, " " * indent + "anchor_mark: {verifier: %s, source_raw_sha256: %s, found: %s}" % (
            mark["verifier"], raw if raw else "null", "true" if mark["found"] else "false"))
        n += 1
    if n:
        index_path.write_text("\n".join(lines), encoding="utf-8")
    return n


def _find_sha_for(f: dict) -> str:
    return f.get("quote_sha256", "")


def check_anchor_marks(entries: list[dict], findings: list[dict]) -> list[str]:
    """A recorded anchor_mark must equal what the script recomputes (a hand-written mark is a forgery)."""
    by = {(f["entry"], f["index"]): f for f in findings}
    errs = []
    for e in entries:
        for i, a in enumerate(e.get("claim_anchors") or []):
            if isinstance(a, dict) and "anchor_mark" in a:
                f = by.get((str(e.get("id")), i))
                got = f["anchor_mark"] if f else None
                if got is None or a["anchor_mark"] != got:
                    errs.append(f"{e.get('id')}: claim_anchors[{i}] anchor_mark does not match script recomputation")
    return errs


# ---------------------------------------------------------------------------
# ID-RI-LANE-HEAD: pin the revision in-house citations were read at; refuse stale ones.
# ---------------------------------------------------------------------------
_LANE_LOC = re.compile(
    r"^(?P<path>[\w./-]+?):L?\d+(?:-L?\d+)?\b.*@\s*(?P<sha>[0-9a-f]{7,40})\s*$")


def _git(root: Path, *args: str) -> tuple[int, str]:
    import subprocess
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    return r.returncode, r.stdout


def _squash(t: str) -> str:
    return re.sub(r"\s+", " ", t).strip()


def _quote_in(blob: str, quote: str) -> bool:
    hay = _squash(blob)
    frags = [_squash(x) for x in re.split(r"\s*(?:\.\.\.|…|\s\|\s)\s*", quote) if _squash(x)]
    pos = 0
    for fr in frags:
        k = hay.find(fr, pos)
        if k < 0:
            return False
        pos = k + len(fr)
    return bool(frags)


def check_lane_anchors(entries: list[dict], root: Path | None = None,
                       upstream: str = "origin/main") -> list[dict]:
    """Findings for in-house `path:Lx-Ly @ sha7` anchors. A locator is in-house when its sha resolves
    as a commit in this repo. Verdicts: ok, stale_epoch (path changed/moved/removed since sha7),
    quote_not_at_sha, path_absent_at_sha. Anchors whose sha is not in this repo are skipped
    (external-repo locators)."""
    root = root or ROOT
    out = []
    for e in entries:
        for i, a in enumerate(e.get("claim_anchors") or []):
            if not isinstance(a, dict):
                continue
            m = _LANE_LOC.match(str(a.get("locator", "")).strip().split(" (")[0].strip()) or \
                _LANE_LOC.match(str(a.get("locator", "")).strip())
            if not m:
                continue
            sha, path = m["sha"], m["path"]
            rc, _ = _git(root, "cat-file", "-e", f"{sha}^{{commit}}")
            if rc != 0:
                continue
            f = {"entry": str(e.get("id")), "index": i, "path": path, "sha": sha, "verdict": "ok", "detail": ""}
            out.append(f)
            rc, blob = _git(root, "show", f"{sha}:{path}")
            if rc != 0:
                f.update(verdict="path_absent_at_sha", detail=f"{path} not present at {sha}")
                continue
            if not _quote_in(blob, str(a.get("quote", ""))):
                f.update(verdict="quote_not_at_sha", detail="quote not found in git show output")
                continue
            rc, names = _git(root, "diff", "--name-only", f"{sha}..{upstream}", "--", path)
            if rc != 0:
                f.update(verdict="stale_epoch", detail=f"cannot diff {sha}..{upstream}")
            elif names.strip():
                f.update(verdict="stale_epoch",
                         detail=f"{path} changed since {sha} (re-read before Stage-3 citation)")
    return out


def _locator_key(entry: dict) -> str:
    """Normalized identity of the source an entry points at, or '' if it has no locator.

    `arxiv_id: 2604.08224` and `url: https://arxiv.org/abs/2604.08224` name the same paper. The
    existing duplicate-`arxiv_id` check cannot see that, which is how intake-418 and intake-797 —
    the same arXiv paper, recorded once each way — both passed validation for months. Found on
    2026-08-10 by the Vidya alias-candidate generator, not by the validator.
    """
    arxiv = entry.get("arxiv_id")
    if isinstance(arxiv, str) and arxiv.strip():
        return "arxiv:" + re.sub(r"v\d+$", "", arxiv.strip().lower().removesuffix(".pdf"))
    url = entry.get("url")
    if isinstance(url, str) and url.strip():
        m = _ARXIV_URL_RE.search(url)
        if m:
            return "arxiv:" + re.sub(r"v\d+$", "", m.group(1).lower())
        return "url:" + re.sub(r"^https?://(www\.)?", "", url.strip().lower().rstrip("/"))
    return ""


def check_laundered_arxiv_ids(entries: list[dict]) -> list[str]:
    """Flags an entry with an arXiv URL and a null `arxiv_id`.

    A hard ERROR since 2026-08-10, when the D5 merges removed the last three instances. It was
    a warning only while those existed, because filling the field in on any of them trips the
    duplicate-`arxiv_id` error and would have left the index un-validatable for every session.

    The duplicate-`arxiv_id` rule above is a hard error, so an entry that fills the field in and
    collides cannot be saved. On 2026-08-10 a sweep found **exactly 3** entries in 1,067 with an
    arXiv URL and no `arxiv_id` — all three `novelty: duplicate`, all three from one 2026-07-08
    batch, and all three carrying an id that already existed on another entry. Every one of them
    would have failed validation had the field been present.

    That is the "can I pass this check by deleting what it inspects?" failure, and the check cannot
    see it by construction: absence of a field is indistinguishable from a source that has no
    arXiv id, unless you look at the URL. So this looks at the URL.
    """
    out = []
    for entry in entries:
        url = entry.get("url")
        if not isinstance(url, str) or entry.get("arxiv_id"):
            continue
        m = _ARXIV_URL_RE.search(url)
        if m:
            out.append(
                f"{entry.get('id')}: url is an arXiv link ({m.group(1)}) but arxiv_id is empty — "
                "fill it in; an omitted identifier silently bypasses the duplicate-arxiv_id check"
            )
    return out


def check_duplicate_locators(entries: list[dict]) -> list[str]:
    """WARNINGS (not errors) for entries pointing at an identical normalized locator.

    Deliberately not fatal. A shared URL is strong evidence of a duplicate entry but not proof:
    a repository or project page can legitimately back two distinct artifacts, and this project
    has a recorded lesson against conflating a companion repo with the paper it accompanies. So
    this reports and a human decides — the failure it prevents is the silent one, where nobody
    ever learns the two entries exist.
    """
    groups: dict[str, list[str]] = {}
    explained: dict[str, int] = {}
    for entry in entries:
        key = _locator_key(entry)
        eid = entry.get("id")
        if key and isinstance(eid, str):
            groups.setdefault(key, []).append(eid)
            if str(entry.get("shared_locator_rationale") or "").strip():
                explained[key] = explained.get(key, 0) + 1
    # A group every member of which explains the sharing is a decided case, not an open one. The
    # warning exists to surface undecided collisions; leaving it firing forever after the decision
    # is how a check trains people to ignore it.
    groups = {k: v for k, v in groups.items() if explained.get(k, 0) < len(v)}
    return [
        f"{len(ids)} entries share locator {key}: {sorted(ids)} — merge, or record why they differ"
        for key, ids in sorted(groups.items())
        if len(ids) > 1
    ]


def check_ingested_date_types(entries: list[dict]) -> list[str]:
    """ERRORS for an ingested_date YAML parsed as a date rather than a string.

    An unquoted `ingested_date: 2026-10-20` loads as datetime.date. The vidya adapter coerces it
    back to ISO text, but the index contract is a quoted 'YYYY-MM-DD' string, and an unquoted
    value broke the vidya ledger rebuild on 2026-10-20. A coercion is a symptom patch, so the
    validator refuses the file and names the entry.
    """
    out = []
    for entry in entries:
        value = entry.get("ingested_date")
        if value is not None and not isinstance(value, str):
            out.append(
                f"{entry.get('id')}: ingested_date {value!r} parsed as {type(value).__name__}, "
                "not a quoted string — quote it as 'YYYY-MM-DD' in intake_index.yaml"
            )
    return out


def check_merge_map(entries: list[dict]) -> list[str]:
    """The redirect map must list every absorbed id.

    A merged id resolves to nothing rather than to the wrong paper -- that is the whole reason
    renumbering is refused -- but "nothing" is only acceptable if it is recoverable. The map is
    what makes it recoverable, so a merge that does not reach the map re-creates exactly the
    unresolvable reference the policy claims to avoid. Checked here rather than trusted to a
    generation step somebody remembers to run.
    """
    absorbed = {mid for e in entries for mid in (e.get("merged_ids") or [])
                if isinstance(mid, str)}
    map_path = RESEARCH / "intake_merge_map.md"
    if not absorbed:
        return []
    if not map_path.exists():
        return [
            f"{len(absorbed)} merged id(s) recorded but research/intake_merge_map.md is missing "
            "— run resolve_intake_id.py --write-map"
        ]
    text = map_path.read_text()
    missing = sorted(m for m in absorbed if m not in text)
    return [
        f"intake_merge_map.md is missing {len(missing)} absorbed id(s) ({', '.join(missing[:5])})"
        " — run resolve_intake_id.py --write-map"
    ] if missing else []


def validate_cross_reference_map(map_path: Path, crossref_dirs: dict) -> list[str]:
    """Verify Markdown targets listed in the intake cross-reference map.

    Only Category-to-File Mapping rows are inspected.  The File Locations section
    is documentation about directories, not a source of references.  The map has
    historically used bare names and ``completed/name.md`` forms. Both use the
    same strict file/fold/track resolver as intake-index cross-references.
    """
    if not map_path.exists():
        return [f"cross-reference-map: not found at {map_path}"]

    errors = []
    row_pattern = re.compile(
        r"^\s*-\s+\*\*(Chapters|Handoffs|Experiments)\*\*:\s*(.*)$"
    )
    reference_pattern = re.compile(r"`([^`]+\.md(?:#[^`]+)?)`")
    handoff_refs = _HandoffReferences(ROOT, crossref_dirs["handoffs"])

    in_category_mapping = False
    for line in map_path.read_text().splitlines():
        if line.startswith("## Category → File Mapping"):
            in_category_mapping = True
            continue
        if in_category_mapping and line.startswith("## "):
            break
        if not in_category_mapping:
            continue
        row = row_pattern.match(line)
        if not row:
            continue
        ref_type, content = row.groups()
        for ref in reference_pattern.findall(content):
            if ref_type == "Chapters":
                found = (crossref_dirs["chapters"] / ref).is_file()
            elif ref_type == "Experiments":
                found = (crossref_dirs["experiments"] / ref).is_file()
            else:
                try:
                    handoff_refs.resolve(ref)
                except ValueError as exc:
                    errors.append(f"cross-reference-map: handoffs '{ref}' {exc}")
                continue
            if not found:
                errors.append(
                    f"cross-reference-map: {ref_type.lower()} '{ref}' not found"
                )

    return errors


def _nonempty_text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _plan_cells(line: str) -> list[str]:
    line = line.strip()
    if not line.startswith("|") or not line.endswith("|"):
        raise ValueError("unsupported Markdown row: expected enclosing pipes")
    # A literal pipe inside a cell must be written escaped (`\|`); compare the unescaped text.
    return [cell.strip().replace("\\|", "|") for cell in re.split(r"(?<!\\)\|", line[1:-1])]


def _unique_json_object(pairs: list[tuple]) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def _handoff_path(ref: object, root: Path) -> Path | None:
    if not _nonempty_text(ref):
        return None
    path = Path(ref)
    roots = (root / "handoffs/active", root / "handoffs/completed")
    if path.suffix != ".md":
        return None
    if len(path.parts) == 1:
        found = [d / path for d in roots if (d / path).is_file()]
        if len(found) > 1:
            return None
        path = found[0] if found else roots[0] / path
    elif len(path.parts) == 3 and path.parts[:2] in {
        ("handoffs", "active"), ("handoffs", "completed"),
    }:
        path = root / path
    else:
        return None
    path = path.resolve()
    return path if path.parent in roots else None


def intake_box_lint(path: Path, task_id: str) -> list[str]:
    """Handoff standard C1/C6: every box intake Stage 4 applies passes `task_lint` dispatch -- explicit `[class]` tag,
    `· done when:` (unless drafted NEEDS-OWNER), `· gate:` stated (`none` is explicit) and every `· inputs:` path
    existing -- so intake never emits a box that later needs an LLM proposal. Errors name the box and the field."""
    import sys as _sys
    _sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "scripts" / "handoffs"))
    try:
        import task_lint as _tl
        import task_lint_core as _l1
    finally:
        _sys.path.pop(0)
    lines = path.read_text(encoding="utf-8").split("\n")
    i = next((n for n, l in enumerate(lines) if _l1.CHECKBOX.match(l) and _l1.head_id(l) == task_id), None)
    if i is None:
        return [f"{task_id}: applied box not found in {path.name}"]
    own, _ = _l1.own_block(lines, i)
    r = _tl.dispatch_result(own, 0)
    out = []
    if r["class_basis"] != "explicit":
        out.append(f"{task_id}: intake box needs an explicit [class] tag (handoff_box.py add --class)")
    if r["state"] != "needs-owner":
        if r["class"] in _tl.DONE_WHEN_REQUIRED and not r["done_when"]:
            out.append(f"{task_id}: intake box needs `· done when:` (or --needs-owner for a draft)")
        if "gate" not in r["fields"]:
            out.append(f"{task_id}: intake box needs `· gate:` (box/row IDs, or `none`)")
    if r["inputs_missing"]:
        out.append(f"{task_id}: intake box `· inputs:` paths do not exist: {', '.join(r['inputs_missing'])}")
    return out


def session_cleanup_eligible(session: object) -> bool:
    """Ingestion completion alone cannot discard steering/actionable state."""
    if not isinstance(session, dict):
        return False
    stage4 = session.get("stage4")
    return (
        isinstance(stage4, dict) and stage4.get("reconciled") is True
        and (session.get("stage") == "stage4-complete"
             or (session.get("stage") == 4 and stage4.get("status") == "complete"))
    )


_V2_FILING_FIELDS = {
    "format_version", "entry_updates", "opportunity_reviews", "actionable_additions",
    "steering_reconciliation", "opportunity_scan", "outcome_reviews", "proposed_tasks",
}
_TASK_ID_PATTERN = r"[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+(?:\.[A-Za-z0-9]+)*"
_CHECKBOX_TASK = re.compile(
    rf"^[ \t]*-[ \t]+\[[ xX]\][ \t]+(?:\*\*)?({_TASK_ID_PATTERN})"
    r"(?=[ \t]*(?:—|:|\*\*)|[ \t]+)"
)


def _checkbox_task_id(line: object) -> str | None:
    """Extract an ID from one actual checkbox line, not a prose/JSON mention."""
    if (not isinstance(line, str) or not line or "\n" in line or "\r" in line
            or len(line.splitlines()) != 1):
        return None
    match = _CHECKBOX_TASK.match(line)
    return match.group(1) if match else None


def _owner_checkboxes(text: str) -> dict[str, list[str]]:
    """Keep exact lines, excluding fenced examples, for owner-bound evidence."""
    tasks: dict[str, list[str]] = {}
    fence = None
    for line in text.splitlines():
        marker = re.match(r"^[ \t]*(`{3,}|~{3,})(.*)$", line)
        if fence is not None:
            if (marker and marker[1][0] == fence[0]
                    and len(marker[1]) >= len(fence) and not marker[2].strip()):
                fence = None
            continue
        if marker:
            fence = marker[1]
            continue
        task_id = _checkbox_task_id(line)
        if task_id is not None:
            tasks.setdefault(task_id, []).append(line)
    return tasks


def _v2_actionable_union(session: dict, filing: dict, preapproval: bool,
                         recommendations: dict[str, str], errors: list[str]) -> dict[str, dict]:
    """Stage 3 unions in memory; Stage 4 requires already reconciled additions."""
    ledger = session.get("actionable_ledger")
    additions = filing.get("actionable_additions")
    if not isinstance(ledger, list) or not isinstance(additions, list):
        raise ValueError("actionable_ledger and actionable_additions must be lists")
    retained = {}
    fields = {"ledger_id", "source", "action", "terminal_mapping"}
    for row in ledger:
        if not isinstance(row, dict) or not all(
                _nonempty_text(row.get(f)) for f in ("ledger_id", "source", "action")):
            raise ValueError("retained actionable row requires nonempty ledger_id/source/action")
        rid = row["ledger_id"]
        if rid in retained:
            errors.append(f"session: duplicate recommendation ID {rid}")
        retained[rid] = row
        if preapproval:
            if ("terminal_mapping" in row and row["terminal_mapping"] is not None
                    and not _nonempty_text(row["terminal_mapping"])):
                raise ValueError(f"{rid}: retained terminal_mapping must be text or null")
        elif (not _nonempty_text(row.get("terminal_mapping"))
              or row["terminal_mapping"] != recommendations.get(rid)):
            errors.append(f"{rid}: terminal_mapping must exactly match the approved table")
    union = dict(retained)
    seen_additions = set()
    for row in additions:
        if not isinstance(row, dict) or set(row) != fields or not all(
                _nonempty_text(row[f]) for f in fields):
            raise ValueError("actionable addition requires exactly nonempty ledger_id/source/action/terminal_mapping")
        rid = row["ledger_id"]
        if rid in seen_additions:
            errors.append(f"actionable_additions: duplicate recommendation ID {rid}")
        seen_additions.add(rid)
        if row["terminal_mapping"] != recommendations.get(rid):
            errors.append(f"{rid}: addition terminal_mapping must exactly match the plan table")
        if preapproval:
            if rid in retained:
                errors.append(f"{rid}: actionable addition shadows retained ledger ID")
            else:
                union[rid] = row
        elif retained.get(rid) != row:
            errors.append(f"{rid}: Stage-4 addition must already occur identically in reconciled actionable_ledger (including source/action)")
    if set(union) != set(recommendations):
        errors.append(f"recommendation coverage mismatch: missing={sorted(set(recommendations) - set(union))}, extra={sorted(set(union) - set(recommendations))}")
    return union


def _v2_steering_rows(rows: object, label: str, final: bool,
                      definitions: set[str], errors: list[str]) -> dict[int, dict]:
    if not isinstance(rows, list):
        raise ValueError(f"{label} must be a list")
    result = {}
    previous = 0
    fields = {"seq", "stage", "verbatim", "disposition", "plan_ref"}
    for row in rows:
        if not isinstance(row, dict) or not fields <= set(row):
            raise ValueError(f"{label} row requires seq/stage/verbatim/disposition/plan_ref")
        seq = row["seq"]
        if type(seq) is not int or seq <= 0:
            raise ValueError(f"{label}.seq must be a positive integer")
        if seq <= previous:
            errors.append(f"{label}: seq must be unique and increasing ({seq})")
        previous = seq
        if (type(row["stage"]) is not int or row["stage"] not in (1, 2, 3)
                or not _nonempty_text(row["verbatim"])):
            raise ValueError(f"{label}[{seq}] requires stage 1/2/3 and nonempty verbatim")
        if "ts" in row and not _nonempty_text(row["ts"]):
            raise ValueError(f"{label}[{seq}].ts must be nonempty text when present")
        disposition = row["disposition"]
        ref = row["plan_ref"]
        if not isinstance(disposition, str) or disposition not in {"planned", "context-only", "declined"}:
            raise ValueError(f"{label}[{seq}]: unsupported steering disposition")
        if ref is not None and not _nonempty_text(ref):
            raise ValueError(f"{label}[{seq}].plan_ref must be text or null")
        if "reason" in row and not isinstance(row["reason"], str):
            raise ValueError(f"{label}[{seq}].reason must be text")
        if final:
            if "reason" not in row:
                raise ValueError(f"{label}[{seq}] requires reason")
            if disposition == "planned":
                if ref not in definitions:
                    errors.append(f"{label}[{seq}]: planned steering requires a declared P/K/M reference")
            elif ref is not None or not _nonempty_text(row["reason"]):
                errors.append(f"{label}[{seq}]: {disposition} requires null plan_ref and a nonempty grounded reason")
        result[seq] = row
    return result


def _validate_v2_coverage(session: dict, filing: dict, recommendations: dict[str, str],
                          definitions: set[str], preapproval: bool, root: Path,
                          proposed_owners: set[Path],
                          recommendation_cells: dict[str, tuple[str, str]]) -> list[str]:
    """Check declarations and evidence presence, never operational equivalence.

    A source-first scan can expose an action absent from both inventories through
    its explicit ledger_ids. It does not establish corpus completeness. Acceptance,
    closure premises, owner suitability and truth remain independent main review.
    Inputs and checkpoint files are never changed.
    """
    errors: list[str] = []
    union = _v2_actionable_union(session, filing, preapproval, recommendations, errors)
    for rid, row in union.items():
        cells = recommendation_cells.get(rid)
        if cells is None:
            continue  # Coverage mismatch is already reported by the union check.
        source, action = cells
        # Preserve the source spelling; citation suffixes identify a record or
        # one claim, not a license to replace the retained source identity.
        source_refs = [row["source"]]
        if _nonempty_text(row.get("source_ref")):
            source_refs.append(row["source_ref"])
        source_matches = any(
            source == original or ("#" not in original and re.fullmatch(
                re.escape(original) + r"#(?:record|[0-9]{2})", source))
            for original in source_refs)
        if not source_matches:
            errors.append(f"{rid}: table Source or review must match the immutable ledger source/source_ref (optional #record/#NN suffix)")
        if action != row["action"]:
            errors.append(f"{rid}: table Retained recommendation must exactly match immutable ledger action")
    retained = _v2_steering_rows(
        session.get("steering_ledger"), "session.steering_ledger", False, definitions, errors)
    reconciled_rows = filing.get("steering_reconciliation")
    reconciled = _v2_steering_rows(
        reconciled_rows, "steering_reconciliation", True, definitions, errors)
    for seq, row in retained.items():
        final_row = reconciled.get(seq)
        immutable = ("seq", "stage", "verbatim") + (("ts",) if "ts" in row else ())
        if final_row is None or any(final_row.get(f) != row[f] for f in immutable):
            errors.append(f"steering_reconciliation[{seq}]: retained steering lost or reworded (including timestamp)")
    for seq in set(reconciled) - set(retained):
        if retained and seq <= max(retained):
            errors.append(f"steering_reconciliation[{seq}]: new seq collides with retained sequence range")
    if not preapproval and session["steering_ledger"] != reconciled_rows:
        errors.append("Stage-4 steering_ledger must exactly match full steering_reconciliation")

    scan = filing.get("opportunity_scan")
    if not isinstance(scan, list) or not scan:
        raise ValueError("opportunity_scan must be a nonempty list")
    scan_fields = {"scan_id", "source_ref", "implementation_ref", "mechanism", "consumer",
                   "application", "disposition", "ledger_ids", "basis"}
    scan_ids = set()
    covered = set()
    for row in scan:
        if not isinstance(row, dict) or set(row) != scan_fields:
            raise ValueError("opportunity_scan row requires exactly " + ", ".join(sorted(scan_fields)))
        if not all(_nonempty_text(row[f]) for f in scan_fields - {"ledger_ids", "basis"}):
            raise ValueError("opportunity_scan source/implementation/mechanism/consumer/application/disposition/scan_id must be nonempty text")
        scan_id = row["scan_id"]
        if scan_id in scan_ids:
            errors.append(f"opportunity_scan: duplicate scan_id {scan_id}")
        scan_ids.add(scan_id)
        disposition = row["disposition"]
        if disposition not in {"actionable", "covered", "context-only", "declined"}:
            raise ValueError(f"{scan_id}: unsupported opportunity_scan disposition")
        ids = row["ledger_ids"]
        if not isinstance(ids, list) or not all(map(_nonempty_text, ids)):
            raise ValueError(f"{scan_id}: ledger_ids must be a list of nonempty strings")
        if len(ids) != len(set(ids)):
            errors.append(f"{scan_id}: duplicate ledger_ids")
        if disposition == "actionable" and not ids:
            errors.append(f"{scan_id}: actionable scan requires nonempty ledger_ids")
        if not isinstance(row["basis"], str) or (disposition != "actionable" and not _nonempty_text(row["basis"])):
            raise ValueError(f"{scan_id}: non-actionable scan requires explicit basis (basis must be text)")
        missing = set(ids) - set(union)
        if missing:
            errors.append(f"{scan_id}: unresolved opportunity_scan ledger_ids {sorted(missing)}")
        covered.update(ids)
    if set(recommendations) - covered:
        errors.append(f"opportunity_scan missing recommendations: {sorted(set(recommendations) - covered)}")

    proposed_tasks = filing.get("proposed_tasks")
    if not isinstance(proposed_tasks, list):
        raise ValueError("proposed_tasks must be a list")
    owner_tasks: dict[Path, dict[str, list[str]]] = {}

    def current_tasks(owner: str) -> tuple[Path, dict[str, list[str]]]:
        path = _handoff_path(owner, root)
        if path is None or not (path.is_file() or (preapproval and path in proposed_owners)):
            raise ValueError(f"task owner {owner!r} does not resolve to an existing owner or packaged stub")
        if path not in owner_tasks:
            owner_tasks[path] = (_owner_checkboxes(path.read_text(encoding="utf-8"))
                                 if path.is_file() else {})
        return path, owner_tasks[path]

    packaged_tasks = {}
    proposed_keys = set()
    for task in proposed_tasks:
        if (not isinstance(task, dict) or not {"owner", "task_text"} <= set(task)
                or set(task) - {"owner", "task_text", "previous_task_text"}
                or not _nonempty_text(task["owner"])):
            raise ValueError("proposed task requires owner/task_text and permits optional previous_task_text")
        task_id = _checkbox_task_id(task["task_text"])
        if task_id is None:
            raise ValueError("proposed task_text must be one paste-ready checkbox line with a task ID")
        has_previous = "previous_task_text" in task
        if has_previous and _checkbox_task_id(task["previous_task_text"]) != task_id:
            raise ValueError(f"{task_id}: previous_task_text must be an exact incumbent checkbox line with the same ID")
        path, existing = current_tasks(task["owner"])
        key = (path, task_id)
        if key in proposed_keys:
            errors.append(f"proposed_tasks: duplicate owner/task ID {task['owner']} / {task_id}")
        proposed_keys.add(key)
        packaged_tasks[key] = task["task_text"]
        if len(existing.get(task_id, [])) > 1:
            errors.append(f"{task_id}: current owner has ambiguous duplicate checkbox IDs")
        if preapproval:
            incumbent = existing.get(task_id, [])
            if has_previous and incumbent != [task["previous_task_text"]]:
                errors.append(f"{task_id}: previous_task_text must match the exact current owner checkbox")
            if incumbent and incumbent != [task["task_text"]] and not has_previous:
                errors.append(f"{task_id}: changing an existing checkbox requires exact previous_task_text; silent task ID collision")
        if not preapproval and existing.get(task_id) != [task["task_text"]]:
            errors.append(f"{task_id}: Stage-4 proposed task must match exact applied owner checkbox")
        elif not preapproval:
            errors.extend(intake_box_lint(path, task_id))

    outcomes = filing.get("outcome_reviews")
    if not isinstance(outcomes, dict):
        raise ValueError("outcome_reviews must be an object keyed by recommendation ID")
    if set(outcomes) != set(recommendations):
        errors.append(f"outcome review coverage mismatch: missing={sorted(set(recommendations) - set(outcomes))}, extra={sorted(set(outcomes) - set(recommendations))}")
    outcome_fields = {"required_outcome", "review_status", "review_basis", "task_refs"}
    ref_fields = {"owner", "task_id", "task_text", "acceptance"}
    referenced_keys = set()
    for rid, review in outcomes.items():
        if not isinstance(review, dict) or set(review) != outcome_fields or not all(
                _nonempty_text(review[f]) for f in outcome_fields - {"task_refs"}):
            raise ValueError(f"{rid}: outcome review requires required_outcome/review_status/review_basis/task_refs")
        status = review["review_status"]
        if status not in {"preserved", "closed-with-basis"}:
            errors.append(f"{rid}: unresolved or unsupported outcome review_status {status!r}")
        task_refs = review["task_refs"]
        if not isinstance(task_refs, list):
            raise ValueError(f"{rid}: outcome task_refs must be a list")
        terminal = recommendations.get(rid, "")
        packets = set(re.findall(r"\b[PKM]\d+\b", terminal))
        if any(p.startswith("P") for p in packets) and (status != "preserved" or not task_refs):
            errors.append(f"{rid}: immediate mapping requires preserved outcome and nonempty task_refs")
        if not any(p.startswith("P") for p in packets) and status != "closed-with-basis":
            errors.append(f"{rid}: closure/decline requires closed-with-basis outcome review")
        if not packets and task_refs:
            errors.append(f"{rid}: explicit decline must not carry task_refs")
        if status == "preserved" and not task_refs:
            errors.append(f"{rid}: preserved outcome requires nonempty task_refs")
        ref_keys = set()
        ids = set()
        for ref in task_refs:
            if not isinstance(ref, dict) or set(ref) != ref_fields or not all(
                    _nonempty_text(ref[f]) for f in ref_fields):
                raise ValueError(f"{rid}: task_ref requires exactly nonempty owner/task_id/task_text/acceptance")
            task_id = _checkbox_task_id(ref["task_text"])
            if task_id != ref["task_id"]:
                errors.append(f"{rid}: task_id must match ID extracted from exact checkbox task_text")
            path, existing = current_tasks(ref["owner"])
            key = (path, ref["task_id"])
            if key in ref_keys:
                errors.append(f"{rid}: duplicate task_ref owner/task ID")
            ref_keys.add(key)
            referenced_keys.add(key)
            ids.add(ref["task_id"])
            in_owner = existing.get(ref["task_id"]) == [ref["task_text"]]
            in_package = packaged_tasks.get(key) == ref["task_text"]
            # A proposed edit supersedes the current line only for this owner.
            proposed_key = (path, ref["task_id"])
            matches = (in_package if preapproval and proposed_key in proposed_keys else in_owner)
            if not matches:
                errors.append(f"{rid}: task_ref {ref['owner']} / {ref['task_id']} does not match exact owner checkbox or Stage-3 proposed_tasks package")
        terminal_ids = set(re.findall(
            rf"(?<![A-Za-z0-9-]){_TASK_ID_PATTERN}(?![A-Za-z0-9-])", terminal))
        if terminal_ids - ids:
            errors.append(f"{rid}: terminal task references missing owner-bound task_refs {sorted(terminal_ids - ids)}")
    for path, task_id in sorted(proposed_keys - referenced_keys):
        errors.append(f"proposed_tasks: {path.relative_to(root)} / {task_id} has no outcome_review.task_ref mapping")
    return errors


def validate_plan_payload(session: dict, plan_path: Path, entries: list[dict],
                          categories: set[str], root: Path) -> list[str]:
    """Read-only structural checks, without approval inference or semantic grading.

    Stage 3 requires a format_version=2 JSON fence under '## Stage-3 filing payload'
    when checkpoint stage3_filing is absent. That fence cannot contain its own hash.
    Persisted payloads must carry the exact plan digest; Stage 4 never falls back
    to the fence. Unversioned and explicit v1 Stage-4 payloads retain legacy checks.
    """
    errors = []
    try:
        root = Path(root).resolve()
        plan_bytes = Path(plan_path).read_bytes()
        text = plan_bytes.decode("utf-8")
        digest = hashlib.sha256(plan_bytes).hexdigest()
        if not isinstance(session, dict):
            raise ValueError("session must be an object")
        preapproval = "stage3_filing" not in session
        if preapproval:
            if session.get("stage") not in (3, "stage3"):
                raise ValueError("Stage 4 requires persisted session.stage3_filing")
            sections = re.findall(
                r"(?ms)^## Stage-3 filing payload[ \t]*\r?\n(.*?)(?=^## |\Z)", text)
            if len(sections) != 1:
                raise ValueError("expected one 'Stage-3 filing payload' section")
            fence = re.fullmatch(
                r"\s*```json[ \t]*\r?\n(.*?)\r?\n```[ \t]*\s*", sections[0], re.S)
            if fence is None:
                raise ValueError("filing payload section must contain exactly one JSON fence")
            filing = json.loads(fence.group(1), object_pairs_hook=_unique_json_object)
            if not isinstance(filing, dict):
                raise ValueError("Stage-3 filing payload must be an object")
        else:
            filing = session["stage3_filing"]
            if not isinstance(filing, dict):
                raise ValueError("session.stage3_filing must be an object")
            if filing.get("plan_sha256") != digest:
                errors.append("stage3_filing.plan_sha256 does not match exact plan bytes")

        version = filing.get("format_version")
        if "format_version" in filing and (type(version) is not int or version not in (1, 2)):
            raise ValueError("format_version must be integer 1 or 2; unsupported explicit version")
        stage = session.get("stage")
        stage3 = stage in (3, "stage3")
        stage4 = stage in (4, "stage4", "stage4-in-progress", "stage4-complete")
        if version == 1 and (preapproval or not stage4):
            raise ValueError("format_version: 1 is supported only for persisted Stage-4 payloads")
        v2 = version == 2
        if (preapproval or stage3) and not v2:
            raise ValueError("new Stage-3 filing fence requires format_version: 2")
        if v2:
            allowed = _V2_FILING_FIELDS | {"proposed_stubs"}
            if not preapproval:
                allowed.add("plan_sha256")
            if not _V2_FILING_FIELDS <= set(filing) or set(filing) - allowed:
                raise ValueError("v2 filing requires " + ", ".join(sorted(_V2_FILING_FIELDS))
                                 + "; permits only optional proposed_stubs and persisted plan_sha256")

        marker = "## Complete recommendation mapping\n"
        if text.count(marker) != 1:
            raise ValueError("expected one 'Complete recommendation mapping' section")
        section = text.split(marker, 1)[1].split("\n## ", 1)[0]
        rows = [_plan_cells(line) for line in section.splitlines()
                if line.lstrip().startswith("|")]
        header = ["Ledger row", "Source or review", "Retained recommendation",
                  "Terminal plan mapping"]
        if (len(rows) < 3 or rows[0] != header or len(rows[1]) != 4
                or not all(re.fullmatch(r":?-+:?", cell) for cell in rows[1])):
            raise ValueError("unsupported recommendation table: expected approved four-column format")
        recommendations = {}
        recommendation_cells = {}
        definitions = set(re.findall(
            r"(?m)^\|[ \t]*([PKM]\d+)(?:[ \t]+[^\n|]*)?[ \t]*\|", text))
        for cells in rows[2:]:
            if len(cells) != 4 or not all(cells):
                raise ValueError("recommendation rows require four nonempty cells")
            rid, source, action, terminal = cells
            if rid in recommendations:
                errors.append(f"plan: duplicate recommendation ID {rid}")
            recommendations[rid] = terminal
            recommendation_cells[rid] = (source, action)
            refs = set(re.findall(r"\b[PKM]\d+\b", terminal))
            if refs - definitions:
                errors.append(f"{rid}: undefined terminal references {sorted(refs - definitions)}")
            if not refs and not re.fullmatch(r"decline\s*(?::|→)\s*\S.*", terminal):
                errors.append(f"{rid}: terminal needs a declared P/K/M reference or explicit decline")

        stubs = filing.get("proposed_stubs", [])
        if not isinstance(stubs, list):
            raise ValueError("proposed_stubs must be a list")
        proposed_owners = set()
        for stub in stubs:
            if not isinstance(stub, dict) or set(stub) != {
                "path", "content", "index_file", "index_row",
            }:
                raise ValueError("stub package requires path/content/index_file/index_row")
            path = _handoff_path(stub["path"], root)
            if (path is None or path.parent != root / "handoffs/active"
                    or path in proposed_owners):
                raise ValueError("stub path must name a unique active handoff")
            if v2 and not preapproval:
                if not path.is_file():
                    raise ValueError("Stage-4 packaged stub must resolve to an applied active handoff")
            elif path.exists():
                raise ValueError("stub path must name a unique new active handoff")
            if not _nonempty_text(stub["content"]):
                raise ValueError("stub content must be nonempty text")
            if v2 and not preapproval and path.read_bytes() != stub["content"].encode("utf-8"):
                errors.append(f"Stage-4 packaged stub {stub['path']!r} content does not match the approved stub")
            domain = r"(?:inference-research|routing-and-optimization|research-evaluation|user-facing-harness|pipeline-integration|reviewer-control-plane)"
            if (not isinstance(stub["index_file"], str)
                    or not re.fullmatch(rf"handoffs/active/{domain}-index\.md", stub["index_file"])
                    or not (root / stub["index_file"]).is_file()):
                raise ValueError("stub index_file must name an existing domain index")
            row = stub["index_row"]
            if not isinstance(row, str) or len(row.splitlines()) != 1:
                raise ValueError("stub package requires exactly one index row")
            cells = _plan_cells(row)
            if (len(cells) != 5 or not all(cells) or len(cells[3]) > 140
                    or not re.fullmatch(r"[A-Z]+-\d+", cells[0])):
                raise ValueError("stub index_row violates the five-cell thin-row contract")
            link = re.fullmatch(r"\[[^\]]+\]\(([^)]+)\)", cells[2])
            if link is None or _handoff_path(link.group(1), root) != path:
                raise ValueError("stub index_row must link to its packaged handoff")
            if v2 and not preapproval:
                index_text = (root / stub["index_file"]).read_text(encoding="utf-8")
                if index_text.splitlines().count(row) != 1:
                    errors.append(f"Stage-4 packaged stub {stub['path']!r} requires its exact approved index_row once in the applied index")
            proposed_owners.add(path)

        updates = filing.get("entry_updates")
        if not isinstance(updates, list):
            raise ValueError("stage3_filing.entry_updates must be a list")
        if not isinstance(entries, list) or not all(isinstance(e, dict) for e in entries):
            raise ValueError("index entries must be a list of mappings")
        proposed = copy.deepcopy(entries)
        by_id = {entry.get("id"): entry for entry in proposed}
        patch_fields = {"id", "integration_disposition", "handoffs_updated",
                        "handoffs_created", "disposition_evidence"}
        seen_updates = set()
        for patch in updates:
            if not isinstance(patch, dict) or set(patch) != patch_fields:
                raise ValueError("entry update requires exactly " + ", ".join(sorted(patch_fields)))
            eid = patch["id"]
            if not _nonempty_text(eid) or eid not in by_id or eid in seen_updates:
                raise ValueError(f"unknown or duplicate entry update ID {eid!r}")
            seen_updates.add(eid)
            if not _nonempty_text(patch["integration_disposition"]):
                raise ValueError(f"{eid}: proposed integration_disposition must be text")
            for field in ("handoffs_updated", "handoffs_created", "disposition_evidence"):
                if not isinstance(patch[field], list) or not all(map(_nonempty_text, patch[field])):
                    raise ValueError(f"{eid}: proposed {field} must contain nonempty strings")
            for ref in patch["handoffs_updated"] + patch["handoffs_created"]:
                path = _handoff_path(ref, root)
                if path is None or not (path.is_file() or path in proposed_owners):
                    errors.append(f"{eid}: proposed owner {ref!r} does not resolve")
            by_id[eid].update(copy.deepcopy(patch))
        errors.extend(validate_index(proposed, categories))

        if v2:
            errors.extend(_validate_v2_coverage(
                session, filing, recommendations, definitions, preapproval, root,
                proposed_owners, recommendation_cells))
        else:
            ledger = session.get("actionable_ledger")
            if not isinstance(ledger, list) or not ledger:
                raise ValueError("session.actionable_ledger must be a nonempty list")
            seen = set()
            for row in ledger:
                if not isinstance(row, dict) or not _nonempty_text(row.get("ledger_id")):
                    raise ValueError("actionable ledger row requires a nonempty ledger_id")
                rid = row["ledger_id"]
                if rid in seen:
                    errors.append(f"session: duplicate recommendation ID {rid}")
                seen.add(rid)
                if not preapproval and (
                        not _nonempty_text(row.get("terminal_mapping"))
                        or row["terminal_mapping"] != recommendations.get(rid)):
                    errors.append(f"{rid}: terminal_mapping must exactly match the approved table")
            if seen != set(recommendations):
                errors.append(f"recommendation coverage mismatch: missing={sorted(set(recommendations) - seen)}, extra={sorted(seen - set(recommendations))}")

        reviews = filing.get("opportunity_reviews")
        if not isinstance(reviews, dict):
            raise ValueError("stage3_filing.opportunity_reviews must be an object")
        required_reviews = definitions if v2 else {packet for packet in definitions if packet.startswith("P")}
        if required_reviews - set(reviews):
            label = "P/K/M" if v2 else "immediate"
            errors.append(f"missing {label} opportunity reviews: {sorted(required_reviews - set(reviews))}")
        fields = ("project_objective", "implementation_ref", "gap", "operational_change",
                  "benefit_direction", "owner", "execution_conditions", "closure_basis")
        for packet, review in reviews.items():
            if packet not in definitions and (v2 or f"**{packet} —" not in text):
                errors.append(f"opportunity review {packet!r} is not declared in the plan")
            if not isinstance(review, dict) or not all(_nonempty_text(review.get(f)) for f in fields):
                errors.append(f"{packet}: opportunity review requires nonempty text in {fields}")
                continue
            path = _handoff_path(review["owner"], root)
            if path is None or not (path.is_file() or path in proposed_owners):
                errors.append(f"{packet}: opportunity review owner does not resolve")

        if v2:
            return errors

        # Resolve task references from definitions, never from their own mentions
        # in the terminal table. Only declared owners are read; no corpus sweep.
        task_pattern = r"[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+(?:\.[A-Za-z0-9]+)*"
        definition_pattern = rf"\*\*({task_pattern})(?=[ \t]*(?:—|:|\*\*))"
        task_definitions = set(re.findall(definition_pattern, text))
        owner_refs = [
            ref for patch in updates
            for ref in patch["handoffs_updated"] + patch["handoffs_created"]
        ] + [
            review["owner"] for review in reviews.values()
            if isinstance(review, dict) and _nonempty_text(review.get("owner"))
        ]
        for ref in set(owner_refs):
            path = _handoff_path(ref, root)
            if path is not None and path.is_file():
                task_definitions.update(re.findall(
                    definition_pattern, path.read_text(encoding="utf-8")))
        for stub in stubs:
            task_definitions.update(re.findall(definition_pattern, stub["content"]))
        for rid, terminal in recommendations.items():
            tasks = set(re.findall(rf"(?<![A-Za-z0-9-]){task_pattern}(?![A-Za-z0-9-])", terminal))
            missing = tasks - task_definitions
            if missing:
                errors.append(f"{rid}: undefined terminal task references {sorted(missing)}")
    except (OSError, UnicodeError, ValueError, TypeError, KeyError, AttributeError) as exc:
        errors.append(f"plan/session: unsupported format or unreadable input: {exc}")
    return errors


def _stage2_quality_errors(run_dir: Path | None = None, session: object = None) -> list[str]:
    """stage2-quality/v1 hook: run the shared auditor, or check a session's bound quality receipt.

    Legacy sessions without stage2_* fields are untouched. Any nonzero quality exit maps to
    this validator's exit 1; typed exit codes are preserved in the error text.
    """
    import importlib.util as _ilu
    spec = _ilu.spec_from_file_location("audit_stage2_quality", Path(__file__).with_name("audit_stage2_quality.py"))
    audit = sys.modules.get("audit_stage2_quality")
    if audit is None:
        audit = _ilu.module_from_spec(spec)
        sys.modules["audit_stage2_quality"] = audit  # dataclasses need the module registered
        spec.loader.exec_module(audit)
    if run_dir is not None:
        try:
            audit.require_stage2_quality(run_dir)
            return []
        except audit.Stage2QualityError as exc:
            return [f"stage2-quality exit {exc.exit_code} [{f['rule_id']}] "
                    f"{f.get('entry_id') or f.get('worker_id') or '-'}: {f['message']}"
                    for f in exc.report["findings"] if not f.get("waived") and f.get("severity") != "INFO"] \
                or [f"stage2-quality exit {exc.exit_code}"]
    if not isinstance(session, dict) or not any(
            k in session for k in ("stage2_quality_report", "stage2_run_dir", "stage2_quality_sha256")):
        return []
    rd = session.get("stage2_run_dir")
    report = session.get("stage2_quality_report") or (str(Path(rd) / "quality-report.json") if rd else None)
    if not report or not session.get("stage2_quality_sha256"):
        return ["session: stage2 quality binding needs stage2_quality_report|stage2_run_dir and stage2_quality_sha256"]
    return [f"session: {e}" for e in audit.verify_quality_receipt(
        report, session["stage2_quality_sha256"], run_dir=rd if rd and Path(rd).exists() else None)]


def _sc76_audit_errors(session: object, session_path: Path | None = None) -> list[str]:
    """Check a session-bound claim-grouped SC76 summary (run_sc76_audit.py). Legacy sessions untouched."""
    if not isinstance(session, dict) or not any(k in session for k in ("sc76_audit_summary", "sc76_audit_sha256")):
        return []
    ref = session.get("sc76_audit_summary")
    if not ref:
        return ["session: sc76_audit_sha256 needs sc76_audit_summary"]
    p = Path(ref) if Path(ref).is_absolute() else ROOT / ref
    if not p.is_file() and session_path is not None:
        p = Path(session_path).parent / ref
    try:
        data = p.read_bytes()
        s = json.loads(data)
    except (OSError, ValueError) as exc:
        return [f"session: sc76 audit summary unreadable: {exc}"]
    errs = []
    if session.get("sc76_audit_sha256") and hashlib.sha256(data).hexdigest() != session["sc76_audit_sha256"]:
        errs.append("session: sc76_audit_sha256 does not match the summary on disk")
    if not isinstance(s, dict):
        return errs + ["session: sc76 audit summary is not an object"]
    counts = s.get("counts") if isinstance(s.get("counts"), dict) else {}
    try:
        total = int(s.get("total") or 0)
        counted = sum(int(v) for v in counts.values())
    except (TypeError, ValueError):
        return errs + ["session: sc76 audit total/counts are not integers"]
    if s.get("schema_version") != 1 or s.get("grouped_by") != ["entry", "claim_index"]:
        errs.append("session: sc76 audit must be schema_version 1 grouped_by [entry, claim_index]")
    if total <= 0 or counted != total or (isinstance(s.get("results"), list) and len(s["results"]) != total):
        errs.append(f"session: sc76 audit incomplete (total={total}, counted={counted})")
    if counts.get("not_entailed") != 0 or s.get("missing_keys"):
        errs.append(f"session: sc76 audit has not_entailed={counts.get('not_entailed')} "
                    f"missing_keys={len(s.get('missing_keys') or [])}")
    return errs


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan-file", type=Path)
    parser.add_argument("--session-file", type=Path)
    parser.add_argument("--check-anchors", action="store_true",
                        help="re-find every claim_anchors quote, flag cross-pasted quotes (ID-RI-ANCHOR-GATE)")
    parser.add_argument("--write-marks", action="store_true",
                        help="with --check-anchors: script-write anchor_mark into the index")
    parser.add_argument("--check-lane-anchors", action="store_true",
                        help="validate in-house path:Lx-Ly @ sha7 anchors; stale_epoch on changed path (ID-RI-LANE-HEAD)")
    parser.add_argument("--stage2-run", type=Path,
                        help="run the stage2-quality/v1 gate (audit_stage2_quality.py) on a Stage-2 run dir")
    args = parser.parse_args()
    if args.stage2_run is not None and args.plan_file is None:
        q_errs = _stage2_quality_errors(run_dir=args.stage2_run)
        for e in q_errs:
            print(f"  ERROR: {e}")
        print("FAILED: stage2 quality gate" if q_errs else "OK: stage2 quality gate passed")
        return 1 if q_errs else 0
    if args.check_anchors or args.check_lane_anchors:
        raw = load_yaml(INDEX_PATH)
        ents = raw if isinstance(raw, list) else raw.get("entries", [])
        rc = 0
        if args.check_anchors:
            findings, errs = check_anchors(ents)
            errs += check_anchor_marks(ents, findings)
            # Index the back-fill by (entry, anchor index): the old per-finding scan over every entry
            # was quadratic and dominated a full-index run.
            by_key = {(str(e.get("id")), j): a.get("quote_sha256")
                      for e in ents for j, a in enumerate(e.get("claim_anchors") or []) if isinstance(a, dict)}
            for f in findings:
                f["quote_sha256"] = by_key.get((f["entry"], f["index"])) or ""
            if args.write_marks:
                print(f"anchor_marks written: {write_anchor_marks(INDEX_PATH, findings)}")
            from collections import Counter
            print("anchor verdicts:", dict(Counter(f["verdict"] for f in findings)))
            print("legacy-grandfathered flags (warning only):",
                  sum(1 for f in findings if f.get("grandfathered")))
            for e in errs:
                print(f"  ERROR: {e}")
            rc |= 1 if errs else 0
        if args.check_lane_anchors:
            lf = check_lane_anchors(ents)
            bad = [f for f in lf if f["verdict"] != "ok"]
            print(f"lane anchors checked: {len(lf)}, flagged: {len(bad)}")
            for f in bad:
                print(f"  {f['verdict']}: {f['entry']}[{f['index']}] {f['path']} @ {f['sha']}: {f['detail']}")
            rc |= 1 if bad else 0
        return rc
    if (args.plan_file is None) != (args.session_file is None):
        parser.error("--plan-file and --session-file must be supplied together")
    errors = []
    config = load_wiki_config()
    crossref_dirs = _get_crossref_dirs(config)

    # Validate taxonomy
    taxonomy_path = _get_taxonomy_path(config)
    if not taxonomy_path.exists():
        print(f"ERROR: Taxonomy not found at {taxonomy_path}")
        return 1
    taxonomy = load_yaml(taxonomy_path)
    errors.extend(validate_taxonomy(taxonomy))
    valid_categories = set(taxonomy.get("categories", {}).keys())

    # Load aliases from SCHEMA.md (extends valid categories without modifying taxonomy.yaml)
    aliases = _load_aliases(config)
    if aliases:
        # Add alias keys and their canonical targets to valid set
        valid_categories.update(aliases.keys())
        valid_categories.update(aliases.values())
        print(f"INFO: Loaded {len(aliases)} category aliases from SCHEMA.md")

    errors.extend(validate_cross_reference_map(CROSS_REFERENCE_MAP_PATH, crossref_dirs))

    # Validate index
    if not INDEX_PATH.exists():
        if args.plan_file is not None:
            errors.append("plan/session validation requires the intake index")
        print(f"WARNING: Index not found at {INDEX_PATH} — skipping index validation")
        if errors:
            for e in errors:
                print(f"  ERROR: {e}")
            return 1
        print("OK: Taxonomy valid, no index to validate")
        return 0

    dup_errors: list[str] = []
    data = load_yaml(INDEX_PATH, dup_errors=dup_errors)
    if dup_errors:
        shown = dup_errors[:20]
        for d in shown:
            errors.append(f"{INDEX_PATH.name}: {d}")
        if len(dup_errors) > len(shown):
            errors.append(
                f"{INDEX_PATH.name}: ... and {len(dup_errors) - len(shown)} more duplicate keys "
                "(a duplicate key is silently last-one-wins in YAML — the earlier value is lost)"
            )
    entries = data if isinstance(data, list) else data.get("entries", [])
    if not entries:
        print("WARNING: Index is empty")
    else:
        errors.extend(validate_index(entries, valid_categories, crossref_dirs))
        errors.extend(check_laundered_arxiv_ids(entries))
        errors.extend(check_merge_map(entries))
        for warning in check_duplicate_locators(entries):
            print(f"WARNING: {warning}")
        errors.extend(check_ingested_date_types(entries))

    if args.plan_file is not None:
        try:
            session = json.loads(args.session_file.read_text(encoding="utf-8"),
                                 object_pairs_hook=_unique_json_object)
            errors.extend(validate_plan_payload(
                session, args.plan_file, entries, valid_categories, ROOT))
            errors.extend(_stage2_quality_errors(session=session))
            errors.extend(_sc76_audit_errors(session, args.session_file))
            if args.stage2_run is not None:
                errors.extend(_stage2_quality_errors(run_dir=args.stage2_run))
        except (OSError, UnicodeError, ValueError) as exc:
            errors.append(f"session-file: unreadable or unsupported JSON: {exc}")

    if errors:
        print(f"FAILED: {len(errors)} error(s) found:")
        for e in errors:
            print(f"  {e}")
        return 1

    print(f"OK: Taxonomy valid, {len(entries)} index entries validated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
