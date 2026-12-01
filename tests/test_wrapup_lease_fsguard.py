"""Tests for WRAPUP-LEASE-FSGUARD: wrap-up lease bootstrap passes INC-20260823 containment hook.

Verifies:
  1. The exact `wrapup-lease-bootstrap` bash block extracted from `agents/commands/wrap-up.md`
     (both bare and combined with acquire/release/finish in a single bash call) is ALLOWED by
     the real `scripts/hooks/check_filesystem_containment.sh` hook and `filesystem_containment_scan.py`
     with `EPYC_FS_ACK` explicitly unset.
  2. The same command is also allowed by `scripts/hooks/check_destructive_scratch.sh`.
  3. Negative control: the legacy `rm -f -- "$WRAPUP_TOKEN_FILE"` cleanup is STILL refused
     (exit 2, `unresolvable_target`) by the real containment hook when `EPYC_FS_ACK` is unset.
  4. Executing the exact extracted bootstrap + acquire + release + re-acquire + finish in ONE
     bash invocation acquires, releases, and cleans up both token file and token directory cleanly.
  5. `scripts/safety/wrapup_token_cleanup.py` enforces fail-closed containment invariants
     (rejects symlinks, bad basenames, out-of-root paths, non-regular token files, and never
     deletes unexpected sibling files).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
WRAP_COMMAND = REPO_ROOT / "agents" / "commands" / "wrap-up.md"
CONTAINMENT_HOOK = REPO_ROOT / "scripts" / "hooks" / "check_filesystem_containment.sh"
SCRATCH_HOOK = REPO_ROOT / "scripts" / "hooks" / "check_destructive_scratch.sh"
CLEANUP_HELPER = REPO_ROOT / "scripts" / "safety" / "wrapup_token_cleanup.py"


def _extract_bootstrap_block() -> str:
    text = WRAP_COMMAND.read_text(encoding="utf-8")
    marked = text.split("<!-- wrapup-lease-bootstrap:start -->", 1)[1].split(
        "<!-- wrapup-lease-bootstrap:end -->", 1
    )[0]
    return marked.split("```bash", 1)[1].split("```", 1)[0].strip()


def _hook_env() -> dict[str, str]:
    env = dict(os.environ)
    env.pop("EPYC_FS_ACK", None)
    return env


def _run_hook(hook: Path, command: str, cwd: Path = REPO_ROOT) -> subprocess.CompletedProcess:
    payload = json.dumps(
        {
            "tool_name": "Bash",
            "tool_input": {"command": command},
            "cwd": str(cwd),
        }
    )
    return subprocess.run(
        ["bash", str(hook)],
        input=payload,
        text=True,
        capture_output=True,
        cwd=str(REPO_ROOT),
        env=_hook_env(),
        check=False,
    )


def _init_temp_repo(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    repo.mkdir()
    subprocess.run(["git", "init", "-q", "-b", "main", str(repo)], check=True)
    subprocess.run(["git", "-C", str(repo), "config", "user.email", "t@example.com"], check=True)
    subprocess.run(["git", "-C", str(repo), "config", "user.name", "tester"], check=True)
    (repo / "README.md").write_text("seed\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(repo), "add", "README.md"], check=True)
    subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", "seed"], check=True)
    return repo


def test_bootstrap_block_and_single_call_pass_containment_hook_without_ack():
    bootstrap = _extract_bootstrap_block()
    assert 'rm -f -- "$WRAPUP_TOKEN_FILE"' not in bootstrap
    assert 'rmdir -- "$WRAPUP_TOKEN_DIR"' not in bootstrap

    single_call = (
        f"{bootstrap}\n"
        "wrapup_lease_acquire\n"
        '"${LEASE[@]}" --status\n'
        "wrapup_lease_release\n"
        "wrapup_lease_acquire\n"
        "wrapup_lease_finish\n"
    )

    for label, cmd in (("bootstrap_only", bootstrap), ("single_call_roundtrip", single_call)):
        res = _run_hook(CONTAINMENT_HOOK, cmd)
        assert res.returncode == 0, (
            f"{label} refused by INC-20260823 containment hook without EPYC_FS_ACK:\n"
            f"stdout={res.stdout}\nstderr={res.stderr}"
        )
        scratch_res = _run_hook(SCRATCH_HOOK, cmd)
        assert scratch_res.returncode == 0, (
            f"{label} refused by destructive-scratch hook:\n"
            f"stdout={scratch_res.stdout}\nstderr={scratch_res.stderr}"
        )


def test_negative_control_legacy_rm_var_is_still_refused_by_containment_hook():
    legacy = _extract_bootstrap_block() + '\nrm -f -- "$WRAPUP_TOKEN_FILE"\n'
    res = _run_hook(CONTAINMENT_HOOK, legacy)
    assert res.returncode == 2, f"negative control failed (expected rc=2): {res.stdout} {res.stderr}"
    assert "INC-20260823" in res.stderr
    assert "WRAPUP_TOKEN_FILE" in res.stderr


def test_single_bash_call_runs_acquire_release_and_cleanup_cleanly(tmp_path: Path):
    repo = _init_temp_repo(tmp_path)
    lock_dir = tmp_path / "locks"
    token_parent = tmp_path / "tokens"
    token_parent.mkdir()

    single_call = (
        _extract_bootstrap_block()
        + r"""
wrapup_lease_acquire
token_before="$(cat "$WRAPUP_TOKEN_FILE")"
test -n "$token_before"
"${LEASE[@]}" --status | grep -q 'wrapup lock: HELD'
wrapup_lease_release
test -f "$WRAPUP_TOKEN_FILE"
wrapup_lease_acquire
test "$(cat "$WRAPUP_TOKEN_FILE")" = "$token_before"
wrapup_lease_finish
test ! -e "$WRAPUP_TOKEN_FILE"
test ! -e "$WRAPUP_TOKEN_DIR"
"""
    )

    # First prove this EXACT command string passes the real containment hook with no EPYC_FS_ACK.
    hook_res = _run_hook(CONTAINMENT_HOOK, single_call)
    assert hook_res.returncode == 0, hook_res.stdout + hook_res.stderr

    # Now execute the exact command in one bash invocation.
    env = _hook_env()
    env.update(
        {
            "WRAPUP_AGENT_ID": "test-agent",
            "WRAPUP_REPO": str(repo),
            "WRAPUP_LOCK_DIR": str(lock_dir),
            "TMPDIR": str(token_parent),
        }
    )
    run_res = subprocess.run(
        ["bash", "-euo", "pipefail", "-c", single_call],
        cwd=str(REPO_ROOT),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert run_res.returncode == 0, run_res.stdout + run_res.stderr
    assert list(token_parent.glob("epyc-wrapup-token.*")) == []


def test_exit_trap_releases_and_cleans_without_rm(tmp_path: Path):
    repo = _init_temp_repo(tmp_path)
    lock_dir = tmp_path / "locks"
    token_parent = tmp_path / "tokens"
    token_parent.mkdir()

    failing_call = _extract_bootstrap_block() + "\nwrapup_lease_acquire\nfalse\n"
    hook_res = _run_hook(CONTAINMENT_HOOK, failing_call)
    assert hook_res.returncode == 0, hook_res.stdout + hook_res.stderr

    env = _hook_env()
    env.update(
        {
            "WRAPUP_AGENT_ID": "test-agent",
            "WRAPUP_REPO": str(repo),
            "WRAPUP_LOCK_DIR": str(lock_dir),
            "TMPDIR": str(token_parent),
        }
    )
    run_res = subprocess.run(
        ["bash", "-euo", "pipefail", "-c", failing_call],
        cwd=str(REPO_ROOT),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert run_res.returncode != 0
    assert list(token_parent.glob("epyc-wrapup-token.*")) == []

    sys.path.insert(0, str(REPO_ROOT))
    from scripts.coordination.serialized_push import lock_path, repo_key

    assert not lock_path(lock_dir, repo_key(repo), "wrapup").exists()


def _run_cleanup(token_dir: str | Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(CLEANUP_HELPER), "--token-dir", str(token_dir)],
        capture_output=True,
        text=True,
        check=False,
    )


def test_cleanup_helper_security_invariants(tmp_path: Path):
    # 1. Valid token dir with lease.token -> removes both cleanly.
    good_dir = tmp_path / "epyc-wrapup-token.AbCd1234"
    good_dir.mkdir()
    (good_dir / "lease.token").write_text("opaque-token\n", encoding="utf-8")
    res = _run_cleanup(good_dir)
    assert res.returncode == 0, res.stderr
    assert not good_dir.exists()

    # 2. Idempotent on already-absent valid path.
    res_again = _run_cleanup(good_dir)
    assert res_again.returncode == 0, res_again.stderr

    # 3. Refuses wrong basename (must never delete arbitrary directory).
    bad_name = tmp_path / "not-a-wrapup-dir"
    bad_name.mkdir()
    (bad_name / "lease.token").write_text("keep\n", encoding="utf-8")
    res_bad = _run_cleanup(bad_name)
    assert res_bad.returncode == 2
    assert (bad_name / "lease.token").exists()

    # 4. Refuses symlinked token dir.
    target = tmp_path / "real-target"
    target.mkdir()
    (target / "lease.token").write_text("keep\n", encoding="utf-8")
    sym_dir = tmp_path / "epyc-wrapup-token.SymLink01"
    sym_dir.symlink_to(target)
    res_sym = _run_cleanup(sym_dir)
    assert res_sym.returncode == 2
    assert (target / "lease.token").exists()

    # 5. Refuses symlinked lease.token inside valid dir (must not unlink outside file).
    outside_secret = tmp_path / "keep.txt"
    outside_secret.write_text("precious\n", encoding="utf-8")
    tricky_dir = tmp_path / "epyc-wrapup-token.Tricky01"
    tricky_dir.mkdir()
    (tricky_dir / "lease.token").symlink_to(outside_secret)
    res_tricky = _run_cleanup(tricky_dir)
    assert res_tricky.returncode == 2
    assert outside_secret.exists()

    # 6. Preserves unexpected sibling file (removes lease.token only, does not recurse).
    sibling_dir = tmp_path / "epyc-wrapup-token.Sibling1"
    sibling_dir.mkdir()
    (sibling_dir / "lease.token").write_text("tok\n", encoding="utf-8")
    (sibling_dir / "extra.txt").write_text("keep\n", encoding="utf-8")
    res_sib = _run_cleanup(sibling_dir)
    assert res_sib.returncode == 0, res_sib.stderr
    assert not (sibling_dir / "lease.token").exists()
    assert (sibling_dir / "extra.txt").read_text(encoding="utf-8") == "keep\n"

    # 7. Refuses path outside containment roots.
    res_out = _run_cleanup("/etc/epyc-wrapup-token.12345678")
    assert res_out.returncode == 2
    assert "outside containment roots" in res_out.stderr


@pytest.mark.parametrize("symlink_path", [REPO_ROOT / ".claude" / "commands" / "wrap-up.md"])
def test_claude_command_symlink_points_to_updated_wrapup_md(symlink_path: Path):
    assert symlink_path.is_symlink()
    assert symlink_path.resolve() == WRAP_COMMAND.resolve()
