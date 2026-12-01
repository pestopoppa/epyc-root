"""Unit tests for scripts/analysis/caf_burn_and_overprepare_audit.py."""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT_PATH = REPO_ROOT / "scripts" / "analysis" / "caf_burn_and_overprepare_audit.py"


def _load_audit_module() -> ModuleType:
    spec = importlib.util.spec_from_file_location("caf_burn_and_overprepare_audit", SCRIPT_PATH)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


AUDIT = _load_audit_module()


def _write_text(path: Path, text: str, mtime: float | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    if mtime is not None:
        os.utime(path, (mtime, mtime))


def _rollout_lines(tid: str, cwd: str, events: list[tuple[str, int, int, int]]) -> str:
    lines = [
        json.dumps(
            {
                "timestamp": events[0][0],
                "type": "session_meta",
                "payload": {"id": tid, "cwd": cwd},
            }
        )
    ]
    for ts, inp, cached, out in events:
        lines.append(
            json.dumps(
                {
                    "timestamp": ts,
                    "type": "event_msg",
                    "payload": {"type": "task_started"},
                }
            )
        )
        lines.append(
            json.dumps(
                {
                    "timestamp": ts,
                    "type": "event_msg",
                    "payload": {
                        "type": "token_count",
                        "info": {
                            "last_token_usage": {
                                "input_tokens": inp,
                                "cached_input_tokens": cached,
                                "output_tokens": out,
                            }
                        },
                    },
                }
            )
        )
        lines.append(
            json.dumps(
                {
                    "timestamp": ts,
                    "type": "event_msg",
                    "payload": {"type": "task_complete"},
                }
            )
        )
    return "\n".join(lines) + "\n"


def _git(repo: Path, *args: str, env_date: str | None = None) -> str:
    env = dict(os.environ)
    if env_date:
        env["GIT_AUTHOR_DATE"] = env_date
        env["GIT_COMMITTER_DATE"] = env_date
    res = subprocess.run(
        [
            "git",
            "-C",
            str(repo),
            "-c",
            "user.email=test@example.invalid",
            "-c",
            "user.name=Test",
            *args,
        ],
        check=True,
        capture_output=True,
        text=True,
        env=env,
    )
    return res.stdout.strip()


def test_caf_before_after_delta_and_vault_dedup(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    flags = tmp_path / "flags"
    lanes = tmp_path / "lanes"
    sessions = tmp_path / "sessions"
    vault = tmp_path / "vault"

    repo.mkdir()
    _git(repo, "init", "-q")
    _write_text(repo / "handoffs" / "active" / "h.md", "- [ ] Task 1\n- [ ] Task 2\n- [ ] Task 3\n")
    _git(repo, "add", ".")
    _git(repo, "commit", "-q", "-m", "base", env_date="2026-10-30T00:00:00Z")

    # Pre-CAF tick commit (2026-11-01T10:00:00Z)
    _write_text(repo / "handoffs" / "active" / "h.md", "- [x] Task 1\n- [ ] Task 2\n- [ ] Task 3\n")
    _git(repo, "add", ".")
    _git(repo, "commit", "-q", "-m", "pre-caf tick", env_date="2026-11-01T10:00:00Z")
    pre_sha = _git(repo, "rev-parse", "HEAD")

    # Post-CAF v3 tick commit (2026-11-02T10:00:00Z) — ticks 2 boxes
    _write_text(repo / "handoffs" / "active" / "h.md", "- [x] Task 1\n- [x] Task 2\n- [x] Task 3\n")
    _git(repo, "add", ".")
    _git(repo, "commit", "-q", "-m", "post-caf ticks", env_date="2026-11-02T10:00:00Z")
    post_sha = _git(repo, "rev-parse", "HEAD")

    _write_text(
        flags / "handoff-sessions.json",
        json.dumps({"sessions": {"s1": {"session_id": "thr-post"}}}),
    )
    _write_text(
        flags / "handoff-sessions.log",
        (
            f"2026-11-01T10:05:00Z TURN-END s0 session=thr-pre rc=0 wrapup={pre_sha}\n"
            f"2026-11-02T10:05:00Z TURN-END s1 session=thr-post rc=0 wrapup={post_sha}\n"
        ),
    )

    # Pre-CAF row in ready/sub/ and filing; Post-CAF row in ready/ and filing
    pre_ts = dt.datetime(2026, 11, 1, 12, 0, tzinfo=dt.timezone.utc).timestamp()
    post_ts = dt.datetime(2026, 11, 2, 12, 0, tzinfo=dt.timezone.utc).timestamp()
    _write_text(
        flags / "ready" / "sub" / "row-pre.json",
        json.dumps({"id": "row-pre", "owner": "s0", "published_at": "2026-11-01T12:00:00Z"}),
        mtime=pre_ts,
    )
    _write_text(flags / "filing-done" / "row-pre.FILED", "", mtime=pre_ts)
    _write_text(
        flags / "ready" / "row-post.json",
        json.dumps({"id": "row-post", "owner": "s1", "published_at": "2026-11-02T12:00:00Z"}),
        mtime=post_ts,
    )
    _write_text(flags / "filing-done" / "row-post.FILED", "", mtime=post_ts)

    # Vault has pre-CAF rollout (10,000 + 200 tokens, unattributed) and duplicate of post-CAF rollout
    _write_text(
        vault / "2026" / "11" / "01" / "rollout-pre.jsonl",
        _rollout_lines("thr-pre", str(repo), [("2026-11-01T09:00:00Z", 10_000, 9_000, 200)]),
    )
    post_jsonl = _rollout_lines("thr-post", str(lanes / "h-s1"), [("2026-11-02T09:00:00Z", 3_000, 2_700, 100)])
    _write_text(vault / "2026" / "11" / "02" / "rollout-post.jsonl", post_jsonl)
    _write_text(sessions / "2026" / "11" / "02" / "rollout-post.jsonl", post_jsonl)

    res = AUDIT.audit_caf_burn(
        flags=str(flags),
        repo=str(repo),
        sessions_dir=str(sessions),
        vault_dir=str(vault),
        lanes_dir=str(lanes),
        sqlite_path=None,
        until=dt.datetime(2026, 12, 1, 0, 0, tzinfo=dt.timezone.utc),
    )

    by_era = {e["era"]: e for e in res["eras"]}
    pre = by_era["pre_caf"]
    post = by_era["post_caf_v3"]

    # Pre: 10,200 total, 1,200 uncached; completed = 1 tick + 1 row + 1 filing = 3 -> 3,400.0 tok/task
    assert pre["total_tokens"] == 10_200
    assert pre["uncached_tokens"] == 1_200
    assert pre["completed_tpt_exact"] == 3
    assert pre["tokens_per_task_tpt"] == 3_400.0
    assert pre["attributed_tokens"] == 0

    # Post v3: deduplicated (not doubled!) -> 3,100 total, 400 uncached; completed = 2 ticks + 1 row + 1 filing = 4 -> 775.0 tok/task
    assert post["rollout_files_seen"] == 1
    assert post["total_tokens"] == 3_100
    assert post["uncached_tokens"] == 400
    assert post["attributed_tokens"] == 3_100
    assert post["completed_tpt_exact"] == 4
    assert post["tokens_per_task_tpt"] == 775.0

    # Delta: (775 - 3400) / 3400 = -77.21%
    assert res["comparisons"]["delta_pct_v3_vs_before_tpt"] == pytest.approx(-77.21, abs=0.01)


def test_48h_session_ratio_and_clone_filtering(tmp_path: Path) -> None:
    flags = tmp_path / "flags"
    tmp_root = tmp_path / "scratch"
    now_dt = dt.datetime(2026, 11, 29, 23, 55, 54, tzinfo=dt.timezone.utc)
    now_ts = now_dt.timestamp()

    # Alice: 2 rows published + 2 specs + 2 dryruns in 48h -> pub/prep = 2/4 = 0.5, prep/pub = 2.0
    for idx in (1, 2):
        job_dir = tmp_root / f"alice-job-{idx}"
        _write_text(job_dir / "spec.json", json.dumps({"owner": "alice"}), mtime=now_ts - 3600)
        _write_text(
            flags / "ready" / f"alice-row-{idx}.json",
            json.dumps(
                {
                    "id": f"alice-row-{idx}",
                    "owner": "alice",
                    "published_at": "2026-11-29T22:00:00Z",
                    "scratch_root": str(job_dir),
                }
            ),
            mtime=now_ts - 1800,
        )
        dry_dir = flags / "dryrun" / f"alice-row-{idx}"
        dry_dir.mkdir(parents=True, exist_ok=True)
        os.utime(dry_dir, (now_ts - 1800, now_ts - 1800))

    # Bob: 0 rows published + 3 PREDECLARATION.md in 48h -> pub/prep = 0.0, prep/pub = None
    for idx in (1, 2, 3):
        job_dir = tmp_root / f"bob-job-{idx}"
        _write_text(job_dir / "PREDECLARATION.md", "# pre", mtime=now_ts - 7200)
        _write_text(job_dir / "spec.json", json.dumps({"owner": "bob"}), mtime=now_ts - 7200)
        os.utime(job_dir, (now_ts - 7200, now_ts - 7200))

    # Cloned repo under scratch (must be excluded by repo-clone filter)
    clone_dir = tmp_root / "wt-fake-clone"
    _write_text(clone_dir / ".git", "gitdir: /dev/null", mtime=now_ts - 1000)
    _write_text(clone_dir / "artifacts" / "PREDECLARATION.md", "# stale", mtime=now_ts - 1000)
    os.utime(clone_dir, (now_ts - 1000, now_ts - 1000))

    rep = AUDIT.audit_overprepare(str(flags), str(tmp_root), now_dt=now_dt)
    assert rep["repo_clone_dirs_excluded"] == 1

    sessions = rep["windows"]["reset_boundary"]["sessions"]
    assert sessions["alice"]["published_rows"] == 2
    assert sessions["alice"]["prep_artifacts"] == 4
    assert sessions["alice"]["published_per_prep"] == pytest.approx(0.5, abs=1e-4)
    assert sessions["alice"]["prep_per_published"] == pytest.approx(2.0, abs=1e-2)

    assert sessions["bob"]["published_rows"] == 0
    assert sessions["bob"]["prep_artifacts"] == 6
    assert sessions["bob"]["published_per_prep"] == 0.0
    assert sessions["bob"]["prep_per_published"] is None


def test_zero_publish_7d_step_flagging_and_dispositions(tmp_path: Path) -> None:
    flags = tmp_path / "flags"
    tmp_root = tmp_path / "scratch"
    now_dt = dt.datetime(2026, 12, 1, 11, 0, 0, tzinfo=dt.timezone.utc)
    now_ts = now_dt.timestamp()
    three_days_ago = now_ts - 3 * 86400

    # Scratch predeclaration written 3 days ago, never published -> zero_published_7d = True
    pre_job = tmp_root / "dead-predecl-job"
    _write_text(pre_job / "PREDECLARATION.md", "# unused", mtime=three_days_ago)
    os.utime(pre_job, (three_days_ago, three_days_ago))

    # Scratch spec + dryrun converted in last 7 days
    live_job = tmp_root / "live-job"
    _write_text(live_job / "spec.json", json.dumps({"owner": "alice"}), mtime=three_days_ago)
    os.utime(live_job, (three_days_ago, three_days_ago))
    _write_text(
        flags / "ready" / "live-row.json",
        json.dumps(
            {
                "id": "live-row",
                "owner": "alice",
                "published_at": "2026-11-28T12:00:00Z",
                "scratch_root": str(live_job),
            }
        ),
        mtime=three_days_ago + 60,
    )
    dry_dir = flags / "dryrun" / "live-row"
    dry_dir.mkdir(parents=True, exist_ok=True)
    os.utime(dry_dir, (three_days_ago + 30, three_days_ago + 30))

    # Dispatcher prep steps written in last 7 days for slug "idle-slug" (which published 0 rows)
    _write_text(flags / "briefs" / "HANDOFF-idle-slug.md", "# brief", mtime=three_days_ago)
    _write_text(flags / "handoff-sessions" / "idle-slug" / "STATE.md", "# state", mtime=three_days_ago)
    _write_text(
        flags / "handoff-sessions" / "idle-slug" / "awaiting" / "wait.json",
        "{}",
        mtime=three_days_ago,
    )
    _write_text(
        flags / "handoff-sessions.log",
        "2026-11-27T15:43:41Z START idle-slug pid=123\n2026-11-27T15:44:49Z RESUME idle-slug pid=124\n",
    )

    rep = AUDIT.audit_overprepare(str(flags), str(tmp_root), now_dt=now_dt)
    wall = rep["windows"]["wall_now"]

    assert wall["scratch_steps_rolling_7d"]["predeclaration"]["zero_published_7d"] is True
    assert wall["scratch_steps_rolling_7d"]["spec"]["zero_published_7d"] is False
    assert wall["scratch_steps_rolling_7d"]["dryrun"]["zero_published_7d"] is False

    disp = wall["dispatcher_steps_rolling_7d"]["steps"]
    for key in AUDIT.DISPATCHER_STEPS:
        assert disp[key]["artifacts_written"] >= 1
        assert disp[key]["converted_to_published"] == 0
        assert disp[key]["zero_published_in_window"] is True

    by_step = {d["step"]: d for d in rep["step_dispositions"]}
    assert by_step["dispatcher_state_md"]["disposition"] == "CUT_HELD_BY_RESET_DIRECTIVE"
    assert by_step["predeclaration"]["disposition"] == "CUT_UNLESS_BOUND_TO_SPEC"
    assert by_step["dryrun"]["disposition"] == "RETAINED_REQUIRED_GATE"


def test_fail_closed_empty_and_missing_inputs(tmp_path: Path) -> None:
    missing_flags = tmp_path / "no-flags"
    missing_tmp = tmp_path / "no-tmp"
    missing_sess = tmp_path / "no-sess"
    missing_vault = tmp_path / "no-vault"
    missing_repo = tmp_path / "no-repo"
    missing_sqlite = tmp_path / "no-sqlite"
    out_json = tmp_path / "out" / "audit.json"

    rc_strict = AUDIT.main(
        [
            "--flags",
            str(missing_flags),
            "--tmp",
            str(missing_tmp),
            "--sessions",
            str(missing_sess),
            "--vault",
            str(missing_vault),
            "--repo",
            str(missing_repo),
            "--sqlite",
            str(missing_sqlite),
            "--now",
            "2026-12-01T11:00:00Z",
            "--out-json",
            str(out_json),
            "--strict",
        ]
    )
    assert rc_strict == 2
    payload = json.loads(out_json.read_text(encoding="utf-8"))
    assert "no_codex_rollout_files_found" in payload["caf_burn"]["data_gaps"]
    assert any(g.startswith("missing_flags_dir:") for g in payload["caf_burn"]["data_gaps"])
    assert any(g.startswith("missing_tmp_dir:") for g in payload["overprepare"]["data_gaps"])
    assert payload["caf_burn"]["comparisons"]["before_caf"]["tokens_per_task_tpt"] is None
    assert payload["overprepare"]["windows"]["wall_now"]["sessions"] == {}

    rc_ok = AUDIT.main(
        [
            "--flags",
            str(missing_flags),
            "--tmp",
            str(missing_tmp),
            "--sessions",
            str(missing_sess),
            "--vault",
            str(missing_vault),
            "--repo",
            str(missing_repo),
            "--sqlite",
            str(missing_sqlite),
            "--now",
            "2026-12-01T11:00:00Z",
            "--out-json",
            str(out_json),
        ]
    )
    assert rc_ok == 0
