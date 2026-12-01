#!/usr/bin/env python3
"""Unit tests for scripts/coordination/churn/autonomy_digest.py (AUTONOMY-DIGEST-REVIEW)."""
from __future__ import annotations

import datetime as dt
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

_COORD = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_COORD / "churn"))
import autonomy_digest as ad

NOW = dt.datetime(2026, 12, 1, 20, 0, tzinfo=dt.UTC)
REAL_HUMAN_ONLY = Path("/workspace/coordination/session-bus/human_only_paths.yaml")


def _git(repo: Path, *args: str, env_extra: dict[str, str] | None = None) -> None:
    env = os.environ.copy()
    env.setdefault("GIT_AUTHOR_NAME", "Codex Bot")
    env.setdefault("GIT_AUTHOR_EMAIL", "codex@example.com")
    env.setdefault("GIT_COMMITTER_NAME", "Codex Bot")
    env.setdefault("GIT_COMMITTER_EMAIL", "codex@example.com")
    if env_extra:
        env.update(env_extra)
    subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        capture_output=True,
        text=True,
        env=env,
    )


def _init_repo(tmp_path: Path, name: str = "repo", branch: str = "main") -> Path:
    repo = tmp_path / name
    repo.mkdir(parents=True)
    _git(repo, "init", "-b", branch)
    _git(repo, "config", "user.name", "Codex Bot")
    _git(repo, "config", "user.email", "codex@example.com")
    return repo


def _commit_file(
    repo: Path,
    rel_path: str,
    content: str,
    message: str,
    ts_iso: str,
    author_name: str = "Codex Bot",
    author_email: str = "codex@example.com",
) -> None:
    target = repo / rel_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    _git(repo, "add", rel_path)
    _git(
        repo,
        "commit",
        "-m",
        message,
        env_extra={
            "GIT_AUTHOR_NAME": author_name,
            "GIT_AUTHOR_EMAIL": author_email,
            "GIT_COMMITTER_NAME": author_name,
            "GIT_COMMITTER_EMAIL": author_email,
            "GIT_AUTHOR_DATE": ts_iso,
            "GIT_COMMITTER_DATE": ts_iso,
        },
    )


def _write_sample_human_only(path: Path) -> Path:
    path.write_text(
        """schema_version: session_bus.human_only_paths.v1
paths:
  - repo: epyc-root
    glob: "MEASUREMENT.md"
    why: "instrument constitution"
  - repo: epyc-root
    glob: "CLAUDE.md"
    why: "auto-loaded instruction surface"
  - repo: epyc-root
    glob: "agents/shared/*.md"
    why: "shared policy"
  - repo: epyc-root
    glob: "measurement/protocols/*.md"
    why: "protocol annexes"
  - repo: epyc-orchestrator
    glob: "orchestration/instrument_eras.yaml"
    why: "era registry"
branches:
  - repo: epyc-llama
    glob: "production-consolidated-*"
    why: "frozen production kernels"
    extra_requirement: "four-step experimental->promotion workflow"
""",
        encoding="utf-8",
    )
    return path


def test_parse_since_durations_and_iso():
    assert ad.parse_since("24h", now=NOW) == NOW - dt.timedelta(hours=24)
    assert ad.parse_since("30m", now=NOW) == NOW - dt.timedelta(minutes=30)
    assert ad.parse_since("7d", now=NOW) == NOW - dt.timedelta(days=7)
    assert ad.parse_since("1w", now=NOW) == NOW - dt.timedelta(weeks=1)
    assert ad.parse_since("2026-12-01T12:00:00Z", now=NOW) == dt.datetime(
        2026, 12, 1, 12, 0, tzinfo=dt.UTC
    )
    assert ad.parse_since("2026-12-01", now=NOW) == dt.datetime(
        2026, 12, 1, 0, 0, tzinfo=dt.UTC
    )
    with pytest.raises(ValueError):
        ad.parse_since("not-a-duration", now=NOW)


def test_load_real_human_only_paths_yaml():
    assert REAL_HUMAN_ONLY.is_file()
    warnings: list[str] = []
    cfg = ad.load_trust_boundary(REAL_HUMAN_ONLY, warnings=warnings)
    assert cfg.loaded is True
    assert not warnings
    globs = {r.glob for r in cfg.path_rules}
    assert "MEASUREMENT.md" in globs
    assert "CLAUDE.md" in globs
    assert "agents/shared/*.md" in globs
    assert "measurement/protocols/*.md" in globs
    assert "orchestration/instrument_eras.yaml" in globs
    branch_globs = {r.glob for r in cfg.branch_rules}
    assert "production-consolidated-*" in branch_globs


def test_fallback_yaml_parser_matches_rules(tmp_path):
    sample = _write_sample_human_only(tmp_path / "human_only_paths.yaml")
    parsed = ad._parse_human_only_yaml_fallback(sample.read_text(encoding="utf-8"))
    assert len(parsed["paths"]) == 5
    assert len(parsed["branches"]) == 1
    assert parsed["branches"][0]["glob"] == "production-consolidated-*"


def test_match_path_flags_human_only_and_promotion_production(tmp_path):
    cfg = ad.load_trust_boundary(_write_sample_human_only(tmp_path / "human_only.yaml"))

    # Both human_only and promotion_production
    m_meas = ad.match_path_flags("MEASUREMENT.md", cfg)
    assert {m["category"] for m in m_meas} == {"human_only", "promotion_production"}

    # Glob match from human_only_paths.yaml
    m_proto = ad.match_path_flags("measurement/protocols/annex_b.md", cfg)
    assert [m["category"] for m in m_proto] == ["human_only"]

    # Sub-repo prefixed human-only + promotion/production match
    m_eras = ad.match_path_flags("repos/epyc-orchestrator/orchestration/instrument_eras.yaml", cfg)
    assert {m["category"] for m in m_eras} == {"human_only", "promotion_production"}

    # Production kernel / operator artifacts / v11 promotion checklist
    assert {m["category"] for m in ad.match_path_flags("kernels/production/mmvq.cpp", cfg)} == {
        "promotion_production"
    }
    assert {
        m["category"] for m in ad.match_path_flags("artifacts/operator/summary.md", cfg)
    } == {"promotion_production"}
    assert {
        m["category"] for m in ad.match_path_flags("docs/v11-promotion-checklist.md", cfg)
    } == {"promotion_production"}

    # Trust-boundary self-protection
    assert {
        m["category"]
        for m in ad.match_path_flags("coordination/session-bus/human_only_paths.yaml", cfg)
    } == {"human_only"}

    # Clean normal files are not flagged
    assert ad.match_path_flags("scripts/coordination/churn/autonomy_digest.py", cfg) == []
    assert ad.match_path_flags("handoffs/active/churn-pipeline.md", cfg) == []


def test_match_branch_flags(tmp_path):
    cfg = ad.load_trust_boundary(_write_sample_human_only(tmp_path / "human_only.yaml"))
    hits = ad.match_branch_flags("production-consolidated-v11", cfg)
    assert len(hits) == 1
    assert hits[0]["category"] == "human_only_branch"
    assert ad.match_branch_flags("main", cfg) == []


def test_collect_git_activity_filters_window_author_and_flags(tmp_path):
    repo = _init_repo(tmp_path)
    _write_sample_human_only(tmp_path / "human_only.yaml")

    # Old commit outside 24h window
    _commit_file(
        repo,
        "CLAUDE.md",
        "old",
        "old commit outside window",
        "2026-11-28T10:00:00Z",
        author_name="Alice",
    )
    # Recent clean commit by Alice
    _commit_file(
        repo,
        "scripts/foo.py",
        "print(1)\n",
        "add helper",
        "2026-12-01T15:00:00Z",
        author_name="Alice",
    )
    # Recent flagged commit by Codex
    _commit_file(
        repo,
        "kernels/production/k1.cpp",
        "// kernel\n",
        "touch prod kernel",
        "2026-12-01T18:00:00Z",
        author_name="Codex Bot",
    )

    digest = ad.build_digest(
        repos=[repo],
        since_spec="24h",
        now=NOW,
        flags_dir=None,
        human_only_paths=tmp_path / "human_only.yaml",
        audit_log=None,
    )
    assert digest["schema"] == "autonomy_digest.v1"
    assert digest["summary"]["commit_count"] == 2
    assert digest["flagged_count"] == 1
    assert digest["flagged"][0]["path"] == "kernels/production/k1.cpp"
    assert digest["flagged"][0]["categories"] == ["promotion_production"]

    # Author filter isolates Alice (clean commit only)
    digest_alice = ad.build_digest(
        repos=[repo],
        since_spec="24h",
        now=NOW,
        author="Alice",
        flags_dir=None,
        human_only_paths=tmp_path / "human_only.yaml",
        audit_log=None,
    )
    assert digest_alice["summary"]["commit_count"] == 1
    assert digest_alice["flagged_count"] == 0


def test_frozen_branch_is_flagged(tmp_path):
    repo = _init_repo(tmp_path, branch="production-consolidated-v11")
    _commit_file(repo, "README.md", "hi\n", "init", "2026-12-01T19:00:00Z")

    digest = ad.build_digest(
        repos=[repo],
        since_spec="24h",
        now=NOW,
        flags_dir=None,
        human_only_paths=_write_sample_human_only(tmp_path / "human_only.yaml"),
        audit_log=None,
    )
    assert digest["flagged_count"] == 1
    assert digest["summary"]["branch_flagged_count"] == 1
    assert digest["flagged"][0]["kind"] == "branch"
    assert digest["flagged"][0]["branch"] == "production-consolidated-v11"


def test_collect_compute_rows_ready_grants_and_malformed(tmp_path):
    flags = tmp_path / "compute-flags"
    (flags / "ready").mkdir(parents=True)
    (flags / "grants").mkdir(parents=True)

    # In-window ready row
    (flags / "ready" / "row-new.json").write_text(
        json.dumps(
            {
                "id": "row-new",
                "owner": "codex-ni-main",
                "published_at": "2026-12-01T18:30:00Z",
                "kind": "compute",
                "lane": "cpu",
                "regions": "0-23",
                "estimate_s": 1200,
                "publish_warnings": ["w1", "w2"],
            }
        ),
        encoding="utf-8",
    )
    # Out-of-window ready row
    (flags / "ready" / "row-old.json").write_text(
        json.dumps(
            {
                "id": "row-old",
                "owner": "codex-ni-main",
                "published_at": "2026-11-29T18:30:00Z",
            }
        ),
        encoding="utf-8",
    )
    # Malformed ready JSON -> warning, not crash
    (flags / "ready" / "row-bad.json").write_text("{not json", encoding="utf-8")

    # In-window grant
    (flags / "grants" / "grant-new.json").write_text(
        json.dumps(
            {
                "id": "grant-new",
                "owner": "codex-ni-main",
                "at": "2026-12-01T19:00:00Z",
                "kind": "build",
                "pocket": "q3",
                "cpus": "84-87",
                "minutes": 5,
            }
        ),
        encoding="utf-8",
    )

    warnings: list[str] = []
    ready, grants = ad.collect_compute_rows(
        flags_dir=flags,
        since_dt=NOW - dt.timedelta(hours=24),
        until_dt=NOW,
        owner_filter="codex",
        warnings=warnings,
    )
    assert [r["id"] for r in ready] == ["row-new"]
    assert ready[0]["publish_warnings_count"] == 2
    assert [g["id"] for g in grants] == ["grant-new"]
    assert any("row-bad.json" in w for w in warnings)


def test_collect_dispatch_audit_window_and_counts(tmp_path):
    audit_path = tmp_path / "agent_dispatch_audit.jsonl"
    audit_path.write_text(
        "\n".join(
            [
                json.dumps(
                    {
                        "ts": "2026-11-20T00:00:00Z",
                        "verdict": "warn",
                        "findings": ["old_finding"],
                        "session_id": "s-old",
                    }
                ),
                json.dumps(
                    {
                        "ts": "2026-12-01T19:10:00Z",
                        "verdict": "warn",
                        "findings": ["no_model_non_project_type"],
                        "session_id": "s-1",
                    }
                ),
                json.dumps(
                    {
                        "ts": "2026-12-01T19:20:00Z",
                        "verdict": "ok",
                        "findings": [],
                        "session_id": "s-2",
                    }
                ),
                "{bad json line",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    warnings: list[str] = []
    res = ad.collect_dispatch_audit(
        audit_log=audit_path,
        since_dt=NOW - dt.timedelta(hours=24),
        until_dt=NOW,
        warnings=warnings,
    )
    assert res["present"] is True
    assert res["event_count"] == 2
    assert res["verdict_counts"] == {"ok": 1, "warn": 1}
    assert res["finding_counts"] == {"no_model_non_project_type": 1}
    assert res["distinct_sessions"] == 2
    assert any("malformed JSONL" in w for w in warnings)


def test_cli_json_md_and_fail_on_flagged(tmp_path, capsys):
    repo = _init_repo(tmp_path)
    human_only = _write_sample_human_only(tmp_path / "human_only.yaml")
    flags = tmp_path / "flags"
    (flags / "ready").mkdir(parents=True)
    (flags / "grants").mkdir(parents=True)

    now_iso = dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    _commit_file(repo, "scripts/clean.py", "x = 1\n", "clean change", now_iso)

    # Clean run with --fail-on-flagged -> exit 0
    rc_clean = ad.main(
        [
            "--repo",
            str(repo),
            "--flags-dir",
            str(flags),
            "--human-only-paths",
            str(human_only),
            "--audit-log",
            str(tmp_path / "missing.jsonl"),
            "--format",
            "json",
            "--fail-on-flagged",
        ]
    )
    assert rc_clean == 0
    out_clean = json.loads(capsys.readouterr().out)
    assert out_clean["schema"] == "autonomy_digest.v1"
    assert out_clean["flagged_count"] == 0

    # Add a flagged commit touching v11-promotion-checklist.md
    _commit_file(
        repo,
        "docs/v11-promotion-checklist.md",
        "# checklist\n",
        "edit promotion checklist",
        now_iso,
    )
    rc_flagged = ad.main(
        [
            "--repo",
            str(repo),
            "--flags-dir",
            str(flags),
            "--human-only-paths",
            str(human_only),
            "--audit-log",
            str(tmp_path / "missing.jsonl"),
            "--format",
            "md",
            "--fail-on-flagged",
        ]
    )
    assert rc_flagged == 1
    md_out = capsys.readouterr().out
    assert "# Autonomy Digest" in md_out
    assert "docs/v11-promotion-checklist.md" in md_out
    assert "promotion_production" in md_out


def test_cli_invalid_since_returns_2(tmp_path, capsys):
    rc = ad.main(["--repo", str(tmp_path), "--since", "bogus"])
    assert rc == 2
    assert "Invalid --since" in capsys.readouterr().err


if __name__ == "__main__":
    raise SystemExit("REFUSING: pytest-fixture suite; run: python -m pytest scripts/coordination/tests/test_autonomy_digest.py -q")
