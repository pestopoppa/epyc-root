"""Structural contract tests for SCG-FASTPATH and SCG-RULING-TO-FIELD in stack-change SKILL.md.

Verifies that `.claude/skills/stack-change/SKILL.md`:
  1. Keeps valid skill frontmatter and ordered Phase 0 -> Phase 1 / Never structure.
  2. Encodes SCG-FASTPATH inside Phase 0: when live serving is wrong and the operator
     wants an urgent fix now, Phase 0 presents (a) an operator-terminal fast-path
     relaunch with the exact target argv BEFORE (b) the permanent stack-change package
     behind it — instead of offering only (b).
  3. Encodes the explicit anti-bundling refusal inside Phase 0: refuses to bundle an
     unrelated lineup move (or opportunistic hygiene/model change) into an urgent
     production fix package unless the operator explicitly chooses to bundle it.
  4. Absorbs SCG-RULING-TO-FIELD inside Phase 0 intake: any operator ruling naming a
     launch recipe ("use X for model Y": quant, flags, drafter, KV type, placement,
     env knob) is treated as a stack-change intent landing as a registry field plus
     a compile check (or an explicit open `- [ ]` task tracking both), never stranded
     as handoff prose (handoff carries only a pointer).
  5. Reinforces all three invariants in `## Never`.
  6. Resolves every local markdown file and `#anchor` reference (including incident
     log origins `INC-20261003-urgent-fix-slowed-by-bundling` and
     `INC-20261003-dflash2-ruling-never-compiled`) against real headings on disk.
"""

from __future__ import annotations

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILL_PATH = REPO_ROOT / ".claude" / "skills" / "stack-change" / "SKILL.md"
INCIDENT_LOG_PATH = REPO_ROOT / "docs" / "reference" / "agent-config" / "INCIDENT_LOG.md"

_MD_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
_HEADING_RE = re.compile(r"^#{1,6}\s+(.*)$", re.MULTILINE)


def _skill_text() -> str:
    return SKILL_PATH.read_text(encoding="utf-8")


def _extract_section(text: str, start_heading: str, end_heading: str | None = None) -> str:
    start_idx = text.find(start_heading)
    assert start_idx != -1, f"missing section heading: {start_heading!r}"
    if end_heading is None:
        return text[start_idx:]
    end_idx = text.find(end_heading, start_idx + len(start_heading))
    assert end_idx != -1, f"missing closing heading {end_heading!r} after {start_heading!r}"
    return text[start_idx:end_idx]


def _slugify(heading: str) -> str:
    slug = re.sub(r"[*`_]", "", heading.strip().lower())
    slug = re.sub(r"[^a-z0-9 -]", "", slug)
    return slug.replace(" ", "-")


def test_skill_frontmatter_and_phase_layout() -> None:
    text = _skill_text()
    assert text.startswith("---\nname: stack-change\n")
    phase0_idx = text.find("### 0 — intent")
    phase1_idx = text.find("### 1 — scratch")
    never_idx = text.find("## Never")
    assert 0 < phase0_idx < phase1_idx < never_idx


def test_phase0_offers_fast_path_relaunch_before_permanent_package() -> None:
    phase0 = _extract_section(_skill_text(), "### 0 — intent", "### 1 — scratch")

    assert "SCG-FASTPATH" in phase0
    assert "INC-20261003-urgent-fix-slowed-by-bundling" in phase0
    assert re.search(r"live serving is wrong", phase0, re.IGNORECASE)
    assert re.search(r"urgent fix", phase0, re.IGNORECASE)
    assert re.search(r"MUST NOT offer only\s+`?\(b\)`?", phase0, re.IGNORECASE)

    match_a = re.search(
        r"-\s+\*\*\(a\)[^\n]*operator-terminal fast-path relaunch[^\n]*\*\*.*?`argv`",
        phase0,
        re.IGNORECASE | re.DOTALL,
    )
    match_b = re.search(
        r"-\s+\*\*\(b\)[^\n]*permanent stack-change package[^\n]*\*\*",
        phase0,
        re.IGNORECASE,
    )
    assert match_a is not None, "Phase 0 missing (a) operator-terminal fast-path relaunch with target argv"
    assert match_b is not None, "Phase 0 missing (b) permanent stack-change package"
    assert match_a.end() < match_b.start(), (
        "Phase 0 must present (a) fast-path relaunch with target argv strictly BEFORE (b) permanent package"
    )
    assert re.search(
        r"without modifying any real repo tree\s+before phase 6",
        phase0,
        re.IGNORECASE,
    )


def test_phase0_explicitly_refuses_bundling_unrelated_lineup_moves() -> None:
    phase0 = _extract_section(_skill_text(), "### 0 — intent", "### 1 — scratch")

    assert re.search(
        r"refuses to bundle an unrelated\s+lineup move",
        phase0,
        re.IGNORECASE,
    ), "Phase 0 must explicitly refuse bundling an unrelated lineup move"
    assert re.search(
        r"opportunistic hygiene.*model change",
        phase0,
        re.IGNORECASE,
    ), "Phase 0 anti-bundling refusal must cover opportunistic hygiene/model changes"
    assert re.search(
        r"unless the operator explicitly chooses to bundle it",
        phase0,
        re.IGNORECASE,
    ), "Phase 0 anti-bundling refusal must preserve explicit operator opt-in"
    assert re.search(
        r"never sit idle waiting in silence",
        phase0,
        re.IGNORECASE,
    ), "Phase 0 must require surfacing pending operator decisions immediately"


def test_phase0_absorbs_scg_ruling_to_field_intake_contract() -> None:
    phase0 = _extract_section(_skill_text(), "### 0 — intent", "### 1 — scratch")

    assert "SCG-RULING-TO-FIELD" in phase0
    assert "INC-20261003-dflash2-ruling-never-compiled" in phase0
    assert '"use X for model Y"' in phase0

    for recipe_surface in ("quant", "flags", "drafter", "KV type", "placement", "env knob"):
        assert recipe_surface.lower() in phase0.lower(), (
            f"SCG-RULING-TO-FIELD intake rule missing recipe surface {recipe_surface!r}"
        )

    assert re.search(r"stack-change intent", phase0, re.IGNORECASE)
    assert re.search(r"registry field plus a compile check", phase0, re.IGNORECASE)
    assert re.search(r"explicit open `- \[ \]` task", phase0, re.IGNORECASE)
    assert re.search(r"never strand.*handoff prose", phase0, re.IGNORECASE)
    assert re.search(
        r"handoff carries\s+\*\*only a pointer\*\*\s+to the stack-change package or to that open `- \[ \]` task",
        phase0,
        re.IGNORECASE,
    )


def test_never_section_reinforces_fastpath_antibundling_and_ruling_to_field() -> None:
    never = _extract_section(_skill_text(), "## Never", "## Verifies after phase 7")

    assert "SCG-FASTPATH" in never
    assert re.search(r"Never offer only the permanent package", never, re.IGNORECASE)
    assert re.search(r"\(a\)[\s\S]*?argv[\s\S]*?\(b\)", never, re.IGNORECASE)

    assert "INC-20261003-urgent-fix-slowed-by-bundling" in never
    assert re.search(r"Never bundle an unrelated lineup move", never, re.IGNORECASE)
    assert re.search(r"unless the operator explicitly chooses to\s+bundle it", never, re.IGNORECASE)

    assert "SCG-RULING-TO-FIELD" in never
    assert re.search(r"Never strand an operator launch-recipe ruling", never, re.IGNORECASE)
    assert re.search(r"registry field \+ compile check", never, re.IGNORECASE)
    assert re.search(r"only a pointer", never, re.IGNORECASE)


def test_skill_markdown_links_and_incident_anchors_resolve() -> None:
    text = _skill_text()
    links = _MD_LINK_RE.findall(text)
    assert links, "expected local markdown links in stack-change SKILL.md"

    incident_anchors_seen: set[str] = set()
    for raw_target in links:
        if raw_target.startswith(("http://", "https://")):
            continue
        file_part, _, anchor = raw_target.partition("#")
        resolved = (SKILL_PATH.parent / file_part).resolve()
        assert resolved.is_file(), f"broken markdown link in SKILL.md: {raw_target}"
        if anchor:
            headings = _HEADING_RE.findall(resolved.read_text(encoding="utf-8"))
            slugs = {_slugify(h) for h in headings}
            assert anchor in slugs, (
                f"broken anchor in SKILL.md: {raw_target} (anchor {anchor!r} not in {resolved})"
            )
            if resolved == INCIDENT_LOG_PATH.resolve():
                incident_anchors_seen.add(anchor)

    assert "inc-20261003-urgent-fix-slowed-by-bundling" in incident_anchors_seen
    assert "inc-20261003-dflash2-ruling-never-compiled" in incident_anchors_seen


def test_skill_has_no_bare_python_script_invocations() -> None:
    bare_call = re.compile(r"(?<![\w/.])python3?\s+(?:-\S+\s+)*(\S+\.py)\b")
    offenders: list[str] = []
    for lineno, line in enumerate(_skill_text().splitlines(), 1):
        for match in bare_call.finditer(line):
            offenders.append(f"L{lineno}: {match.group(0)}")
    assert offenders == []
