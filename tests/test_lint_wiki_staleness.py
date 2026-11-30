#!/usr/bin/env python3
"""Unit tests for WIKI-LINT-NONVIDYA-STALENESS-1 (`.claude/skills/project-wiki/scripts/lint_wiki.py`).

Verifies on isolated fixture repositories (wiki + source_manifest.json + intake_index.yaml):
  - `wiki/*.md` staleness detection against `wiki/source_manifest.json` (fresh, aging/behind,
    disk-hash drift, and STALE > stale_days ERROR)
  - Direct non-Vidya `research/intake_index.yaml` `dive-overturned` & `claim_corrections`
    citation checks (including `#record` and unaffected-claim exemptions)
  - ZERO Vidya imports, ZERO `scripts/vidya` / `contradiction_queue.jsonl` accesses, and ZERO
    subprocess invocations
  - `--wiki-diff-brief` CLI text & JSON output + exit codes (`0` clean, `1` on errors)
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LINT_SCRIPT = ROOT / ".claude" / "skills" / "project-wiki" / "scripts" / "lint_wiki.py"


def _load_lint_module():
    spec = importlib.util.spec_from_file_location("lint_wiki_staleness_under_test", LINT_SCRIPT)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _write(path: Path, text: str, *, mtime_ts: float | None = None) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    if mtime_ts is not None:
        os.utime(path, (mtime_ts, mtime_ts))
    return path


def _iso_utc(ts: float) -> str:
    return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _build_fixture_repo(
    tmp_path: Path,
    *,
    now_dt: datetime,
    include_stale_page: bool = False,
    include_aging_page: bool = False,
    include_disk_drift_page: bool = False,
    include_overturned_cites: bool = False,
) -> Path:
    now_ts = now_dt.timestamp()
    recent_src_ts = (now_dt - timedelta(days=1)).timestamp()
    older_src_ts = (now_dt - timedelta(days=5)).timestamp()
    fresh_page_ts = (now_dt - timedelta(hours=2)).timestamp()
    aging_page_ts = (now_dt - timedelta(days=10)).timestamp()
    stale_page_ts = (now_dt - timedelta(days=40)).timestamp()

    # wiki.yaml with explicit thresholds (14d aging / 30d stale)
    _write(
        tmp_path / "wiki.yaml",
        """lint:
  stale_days: 30
  aging_days: 14
  unactioned_intake_days: 7
  enabled_passes:
    - wiki_staleness
    - overturned_citations
""",
    )

    # Source files tracked in wiki/source_manifest.json
    src_fresh_text = "# Fresh Source\n\nVerified findings.\n"
    src_updated_text = "# Updated Source\n\nNew post-compile evidence.\n"
    src_drift_orig = "# Drifted Source\n\nOriginal manifest content.\n"
    src_drift_disk = "# Drifted Source\n\nModified on disk after manifest touch!\n"

    _write(tmp_path / "docs" / "fresh-source.md", src_fresh_text, mtime_ts=older_src_ts)
    _write(tmp_path / "handoffs" / "active" / "updated-handoff.md", src_updated_text, mtime_ts=recent_src_ts)
    _write(tmp_path / "docs" / "drifted-source.md", src_drift_disk, mtime_ts=recent_src_ts)

    manifest = {
        "kind": "project-wiki-source-manifest",
        "schema_version": 1,
        "mode": "touch:scoped",
        "last_compile": _iso_utc((now_dt - timedelta(days=2)).timestamp()),
        "scan_time": _iso_utc(recent_src_ts),
        "last_touch": {
            "at": _iso_utc(recent_src_ts),
            "advanced": {"added": 2, "changed": 1, "removed": 0},
            "scope_paths": ["handoffs/active/updated-handoff.md", "docs/fresh-source.md"],
        },
        "sources": [
            {
                "path": "docs/fresh-source.md",
                "type": "docs",
                "modified": _iso_utc(older_src_ts),
                "content_hash": _sha256(src_fresh_text),
            },
            {
                "path": "handoffs/active/updated-handoff.md",
                "type": "handoff-active",
                "modified": _iso_utc(recent_src_ts),
                "content_hash": _sha256(src_updated_text),
            },
            {
                "path": "docs/drifted-source.md",
                "type": "docs",
                "modified": _iso_utc(older_src_ts),
                "content_hash": _sha256(src_drift_orig),
            },
        ],
    }
    _write(tmp_path / "wiki" / "source_manifest.json", json.dumps(manifest, indent=2) + "\n")
    _write(tmp_path / "wiki" / "SCHEMA.md", "# Schema\n", mtime_ts=stale_page_ts)
    _write(tmp_path / "wiki" / "INDEX.md", "# Index\n\n- [Clean](clean-page.md)\n", mtime_ts=fresh_page_ts)

    # Research intake index with verified, dive-overturned, and partial claim_corrections entries.
    _write(
        tmp_path / "research" / "intake_index.yaml",
        """entries:
  - id: intake-100
    title: Clean Verified Paper
    verification: dive-verified
    verdict: adopt_patterns
  - id: intake-326
    title: Mem0 Cloud-Only Premise Overturned
    verification: dive-overturned
    verdict: worth_investigating
  - id: intake-547
    title: Partial Claim Overturn Entry
    verification: dive-verified
    verdict: adopt_patterns
    claim_corrections:
      - claim_index: 4
        effect: overturned
        note: Claim 4 falsified at pinned commit
      - claim_index: 5
        effect: unaffected
        note: Claim 5 verified verbatim
  - id: intake-926
    title: Overturned Entry With Specific Unaffected Claim
    verification: dive-overturned
    verdict: worth_investigating
    claim_corrections:
      - claim_index: 0
        effect: unaffected
        note: Claim 0 stands independently
      - claim_index: 2
        effect: narrowed
        note: Claim 2 narrowed
""",
    )

    # Fresh clean page: uses verified intake-100, #record on overturned intake-326,
    # unaffected claims intake-547#05 and intake-926#00, plus a fenced code block example.
    clean_body = """# Clean Page

**Category**: `clean_page`

## Summary

Cites verified intake-100, discusses intake-326#record, relies on unaffected intake-547#05
and intake-926#00.

```text
Example inside fenced code block should not trigger: intake-326 and intake-547#04
```

## Source References

- [Fresh source](../docs/fresh-source.md)
"""
    _write(tmp_path / "wiki" / "clean-page.md", clean_body, mtime_ts=fresh_page_ts)

    if include_stale_page:
        stale_body = """# Stale Page

**Category**: `stale_page`

## Summary

Old compiled synthesis referencing updated handoff.

## Source References

- [Updated handoff](../handoffs/active/updated-handoff.md)
"""
        _write(tmp_path / "wiki" / "stale-page.md", stale_body, mtime_ts=stale_page_ts)

    if include_aging_page:
        aging_body = """# Aging Page

**Category**: `aging_page`

## Summary

Behind recently updated handoff by ~9 days (< 30d stale threshold).

## Source References

- [Updated handoff](../handoffs/active/updated-handoff.md)
"""
        _write(tmp_path / "wiki" / "aging-page.md", aging_body, mtime_ts=aging_page_ts)

    if include_disk_drift_page:
        drift_body = """# Disk Drift Page

**Category**: `disk_drift_page`

## Summary

Links to a source whose on-disk hash drifted past source_manifest.json.

## Source References

- [Drifted source](../docs/drifted-source.md)
"""
        _write(tmp_path / "wiki" / "disk-drift-page.md", drift_body, mtime_ts=fresh_page_ts)

    if include_overturned_cites:
        bad_cite_body = """# Overturned Cites Page

**Category**: `overturned_cites_page`

## Summary

- Bare overturned citation: intake-326 is treated as true.
- Specific overturned claim: intake-547#04 is relied upon.
- Bare citation to partial-overturn entry: intake-547 without claim qualifier.
- Non-unaffected claim on dive-overturned entry: intake-926#02.
- Meta-reference exempt: intake-326#record.

## Source References

- [Fresh source](../docs/fresh-source.md)
"""
        _write(tmp_path / "wiki" / "overturned-cites.md", bad_cite_body, mtime_ts=fresh_page_ts)

    return tmp_path


def test_wiki_staleness_detects_stale_aging_and_disk_drift(tmp_path: Path) -> None:
    lint = _load_lint_module()
    now_dt = datetime(2026, 11, 30, 12, 0, 0, tzinfo=timezone.utc)
    repo = _build_fixture_repo(
        tmp_path,
        now_dt=now_dt,
        include_stale_page=True,
        include_aging_page=True,
        include_disk_drift_page=True,
    )
    # Also plant retired wiki/.last_compile to verify INFO notice (manifest remains authoritative).
    _write(repo / "wiki" / ".last_compile", "2026-09-08T09:28:00Z\n")

    issues = lint.check_wiki_staleness(
        repo / "wiki",
        manifest_path=repo / "wiki" / "source_manifest.json",
        aging_days=14,
        stale_days=30,
        now=now_dt.timestamp(),
    )
    by_target = {target: (sev, msg) for sev, target, msg in issues}

    # Clean page and SCHEMA.md must NOT be flagged.
    assert "wiki/clean-page.md" not in by_target
    assert "wiki/SCHEMA.md" not in by_target

    # Stale page (> 30d behind manifest source) MUST be ERROR.
    assert by_target["wiki/stale-page.md"][0] == lint.ERROR
    assert "STALE" in by_target["wiki/stale-page.md"][1]
    assert "handoffs/active/updated-handoff.md" in by_target["wiki/stale-page.md"][1]

    # Aging / behind-manifest page (< 30d lag) MUST be WARNING.
    assert by_target["wiki/aging-page.md"][0] == lint.WARNING
    assert "Behind source_manifest.json" in by_target["wiki/aging-page.md"][1]

    # Disk content_hash drift past manifest MUST be WARNING.
    assert by_target["wiki/disk-drift-page.md"][0] == lint.WARNING
    assert "modified on disk past source_manifest.json" in by_target["wiki/disk-drift-page.md"][1]

    # Retired .last_compile surfaces as INFO.
    assert by_target["wiki/.last_compile"][0] == lint.INFO


def test_nonvidya_overturned_citation_detection_and_exemptions(tmp_path: Path) -> None:
    lint = _load_lint_module()
    now_dt = datetime(2026, 11, 30, 12, 0, 0, tzinfo=timezone.utc)
    repo = _build_fixture_repo(tmp_path, now_dt=now_dt, include_overturned_cites=True)

    issues = lint.check_overturned_intake_citations(
        repo / "wiki",
        index_path=repo / "research" / "intake_index.yaml",
    )
    # Clean page (verified intake-100, #record, unaffected #05/#00, fenced code block) has 0 issues!
    assert all("clean-page.md" not in target for _, target, _ in issues)

    # Overturned page triggers exact 4 ERRORs (and exempts intake-326#record).
    assert len(issues) == 4
    assert all(sev == lint.ERROR for sev, _, _ in issues)
    msgs = [msg for _, _, msg in issues]
    assert any("dive-overturned entry intake-326" in m for m in msgs)
    assert any("overturned claim intake-547#04" in m for m in msgs)
    assert any("bare citation to intake-547" in m for m in msgs)
    assert any("intake-926#02 on dive-overturned entry" in m for m in msgs)

    # check_conflicted_citations delegates to the same non-Vidya pass (no Vidya calls!).
    compat_issues = lint.check_conflicted_citations(
        repo / "wiki",
        index_path=repo / "research" / "intake_index.yaml",
    )
    assert compat_issues == issues


def test_zero_vidya_calls_static_and_runtime(tmp_path: Path, monkeypatch) -> None:
    src = LINT_SCRIPT.read_text(encoding="utf-8")
    assert "scripts\" / \"vidya\"" not in src
    assert "scripts/vidya" not in src
    assert "contradiction_queue.jsonl" not in src
    assert "import subprocess" not in src

    lint = _load_lint_module()
    now_dt = datetime(2026, 11, 30, 12, 0, 0, tzinfo=timezone.utc)
    repo = _build_fixture_repo(
        tmp_path,
        now_dt=now_dt,
        include_stale_page=True,
        include_overturned_cites=True,
    )

    def _forbid_subprocess(*args, **kwargs):  # pragma: no cover
        raise AssertionError("lint_wiki.py must make ZERO subprocess / Vidya calls")

    monkeypatch.setattr(subprocess, "run", _forbid_subprocess)
    monkeypatch.setattr(subprocess, "Popen", _forbid_subprocess)

    # All lint passes and diff brief execute cleanly with subprocess poisoned.
    assert lint.check_contradictions() == []
    brief = lint.build_wiki_diff_brief(repo, now=now_dt.timestamp())
    assert brief["vidya_calls"] == 0
    assert brief["summary"]["stale_pages"] == 1
    assert brief["summary"]["overturned_citations"] == 4
    assert brief["summary"]["errors"] == 5
    vidya_mods = [
        m for m in sys.modules
        if m == "vidya" or m.startswith(("vidya.", "scripts.vidya")) or ".vidya" in m
    ]
    assert vidya_mods == []


def test_cli_wiki_diff_brief_and_exit_codes(tmp_path: Path) -> None:
    now_dt = datetime.now(timezone.utc)

    # 1) Clean fixture -> exit code 0, concise diff brief reports PASSED & 0 Vidya calls.
    clean_repo = _build_fixture_repo(tmp_path / "clean", now_dt=now_dt)
    proc_clean = subprocess.run(
        [
            sys.executable,
            str(LINT_SCRIPT),
            "--root",
            str(clean_repo),
            "--wiki-diff-brief",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc_clean.returncode == 0, proc_clean.stdout + proc_clean.stderr
    assert "Wiki Diff Brief (non-Vidya, vidya_calls=0)" in proc_clean.stdout
    assert "+2 added, ~1 changed, -0 removed" in proc_clean.stdout
    assert "Staleness: 0 STALE error(s)" in proc_clean.stdout
    assert "Overturned citations: 0 finding(s)" in proc_clean.stdout
    assert "Status: PASSED (0 errors, 0 warnings)" in proc_clean.stdout

    # 2) Stale + overturned fixture -> exit code 1, text brief names stale page & overturned intake IDs.
    dirty_repo = _build_fixture_repo(
        tmp_path / "dirty",
        now_dt=now_dt,
        include_stale_page=True,
        include_aging_page=True,
        include_overturned_cites=True,
    )
    proc_dirty = subprocess.run(
        [
            sys.executable,
            str(LINT_SCRIPT),
            "--root",
            str(dirty_repo),
            "--wiki-diff-brief",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc_dirty.returncode == 1
    assert "wiki/stale-page.md" in proc_dirty.stdout
    assert "wiki/aging-page.md" in proc_dirty.stdout
    assert "intake-326" in proc_dirty.stdout
    assert "intake-547#04" in proc_dirty.stdout
    assert "Status: FAILED" in proc_dirty.stdout

    # 3) --wiki-diff-brief --json emits machine-readable schema with vidya_calls=0 and exit code 1.
    proc_json = subprocess.run(
        [
            sys.executable,
            str(LINT_SCRIPT),
            "--root",
            str(dirty_repo),
            "--wiki-diff-brief",
            "--json",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc_json.returncode == 1
    data = json.loads(proc_json.stdout)
    assert data["schema"] == "epyc.wiki/diff_brief/v1"
    assert data["vidya_calls"] == 0
    assert data["summary"]["stale_pages"] == 1
    assert data["summary"]["aging_or_behind_pages"] == 1
    assert data["summary"]["overturned_citations"] == 4
    assert data["summary"]["errors"] == 5

    # 4) Standard CLI --only wiki_staleness,overturned_citations exits 1 on dirty, 0 on clean.
    proc_only_dirty = subprocess.run(
        [
            sys.executable,
            str(LINT_SCRIPT),
            "--root",
            str(dirty_repo),
            "--only",
            "wiki_staleness,overturned_citations",
            "--json",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc_only_dirty.returncode == 1
    rep_dirty = json.loads(proc_only_dirty.stdout)
    assert rep_dirty["vidya_calls"] == 0
    assert rep_dirty["summary"]["errors"] == 5

    proc_only_clean = subprocess.run(
        [
            sys.executable,
            str(LINT_SCRIPT),
            "--root",
            str(clean_repo),
            "--only",
            "wiki_staleness,overturned_citations",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc_only_clean.returncode == 0
