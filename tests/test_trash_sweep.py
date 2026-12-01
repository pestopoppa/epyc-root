import json
import os
import stat
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/safety/trash-sweep.sh"


def run_sweep(tmp_path, *args, **extra):
    trash = tmp_path / "trash"
    env = dict(os.environ, TRASH_ROOT=str(trash), SAFETY_AUDIT_LOG=str(tmp_path / "audit"), **extra)
    return subprocess.run(["bash", str(SCRIPT), *args], env=env, text=True, capture_output=True, check=False)


def _read_audit_records(tmp_path: Path) -> list[dict]:
    audit = tmp_path / "audit"
    if not audit.exists():
        return []
    return [json.loads(line) for line in audit.read_text(encoding="utf-8").splitlines() if line.strip()]


def test_retry_skip_and_continue(tmp_path):
    trash = tmp_path / "trash"
    trash.mkdir()
    readonly = trash / "20200101-000000-readonly"
    readonly.mkdir()
    (readonly / "file").write_text("data")
    readonly.chmod(0o555)
    stuck = trash / "20200101-000000-stuck"
    stuck.write_text("stuck")
    normal = trash / "20200101-000000-normal"
    normal.write_text("normal")
    tools = tmp_path / "bin"
    tools.mkdir()
    wrapper = tools / "rm"
    wrapper.write_text(
        '#!/bin/bash\nfor arg in "$@"; do\n  case "$arg" in *-stuck) echo "simulated immutable" >&2; exit 1;; esac\ndone\nexec /bin/rm "$@"\n'
    )
    wrapper.chmod(0o755)
    result = run_sweep(tmp_path, "--older-than", "now", PATH=f"{tools}:{os.environ['PATH']}")
    assert result.returncode == 0, result.stderr
    assert not readonly.exists() and not normal.exists() and stuck.exists()
    assert r"simulated\ immutable" in result.stdout and str(stuck) in result.stdout
    assert "owner=" in result.stdout and "skipped entries: 1" in result.stdout
    records = _read_audit_records(tmp_path)
    assert any(r["cat"] == "TRASH_SWEEP_SKIP" and str(stuck) in r["msg"] for r in records)
    assert sum(1 for r in records if r["cat"] == "TRASH_SWEEP") == 2


def test_outside_links_are_refused(tmp_path):
    trash = tmp_path / "trash"
    trash.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "keep").write_text("safe")
    (trash / "20200101-000000-link").symlink_to(outside, target_is_directory=True)
    nested = trash / "20200101-000000-nested"
    nested.mkdir()
    (nested / "link").symlink_to(outside, target_is_directory=True)
    result = run_sweep(tmp_path, "--older-than", "now")
    assert result.returncode == 0, result.stderr
    assert (outside / "keep").read_text() == "safe"
    assert nested.exists() and (trash / "20200101-000000-link").is_symlink()
    assert "skipped entries: 2" in result.stdout


def test_age_and_dry_run(tmp_path):
    trash = tmp_path / "trash"
    trash.mkdir()
    old = trash / "20200101-000000-old"
    old.touch()
    future = trash / "20990101-000000-future"
    future.touch()
    result = run_sweep(tmp_path, "--older-than", "24h", "--dry-run")
    assert result.returncode == 0 and "[dry-run] would remove " + str(old) in result.stdout
    assert str(future) not in result.stdout and old.exists()
    result = run_sweep(tmp_path, "--older-than", "1")
    assert result.returncode == 0 and not old.exists() and future.exists()


@pytest.mark.parametrize("args", [[], ["--older-than"], ["--older-than", "0"], ["--bad"]])
def test_bad_args(tmp_path, args):
    (tmp_path / "trash").mkdir()
    assert run_sweep(tmp_path, *args).returncode != 0


def test_missing_root(tmp_path):
    assert run_sweep(tmp_path, "--older-than", "now").returncode != 0


def test_non_traversable_readonly_and_zero_mode_dirs_are_chmodded_and_removed(tmp_path):
    trash = tmp_path / "trash"
    trash.mkdir()

    dir0444 = trash / "20200101-000000-dir0444"
    dir0444.mkdir()
    f1 = dir0444 / "locked.txt"
    f1.write_text("locked")
    f1.chmod(0o444)
    dir0444.chmod(0o444)

    dir0000 = trash / "20200101-000000-dir0000"
    nested = dir0000 / "inner"
    nested.mkdir(parents=True)
    f2 = nested / "deep.txt"
    f2.write_text("deep")
    f2.chmod(0o444)
    nested.chmod(0o000)
    dir0000.chmod(0o000)

    file0444 = trash / "20200101-000000-file0444"
    file0444.write_text("ro")
    file0444.chmod(0o444)

    try:
        result = run_sweep(tmp_path, "--older-than", "now")
        assert result.returncode == 0, result.stderr
        assert not dir0444.exists(), result.stdout
        assert not dir0000.exists(), result.stdout
        assert not file0444.exists(), result.stdout
        assert "skipped entries: 0" in result.stdout
        records = _read_audit_records(tmp_path)
        assert len(records) == 3
        assert all(r["cat"] == "TRASH_SWEEP" and r["level"] == "INFO" for r in records)
    finally:
        # Ensure pytest tmp_path cleanup succeeds even if an assertion failed.
        for p in (dir0444, dir0000, nested, f1, f2, file0444):
            if p.exists():
                p.chmod(0o700 if p.is_dir() else 0o600)


def test_readonly_dir_with_outside_symlink_is_refused_and_never_chmods_target(tmp_path):
    trash = tmp_path / "trash"
    trash.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    target = outside / "secret.txt"
    target.write_text("keep")
    target.chmod(0o400)

    ro_escape = trash / "20200101-000000-ro-escape"
    ro_escape.mkdir()
    (ro_escape / "escape-link").symlink_to(target)
    ro_escape.chmod(0o444)

    try:
        result = run_sweep(tmp_path, "--older-than", "now")
        assert result.returncode == 0, result.stderr
        assert ro_escape.exists()
        assert target.exists() and target.read_text() == "keep"
        assert stat.S_IMODE(target.stat().st_mode) == 0o400
        assert "symlink\\ resolves\\ outside\\ trash\\ root" in result.stdout
        assert "skipped entries: 1" in result.stdout
        records = _read_audit_records(tmp_path)
        assert len(records) == 1
        assert records[0]["cat"] == "TRASH_SWEEP_SKIP"
        assert "symlink resolves outside trash root" in records[0]["msg"]
    finally:
        if ro_escape.exists():
            ro_escape.chmod(0o700)
        if target.exists():
            target.chmod(0o600)


def test_root_owned_permission_denied_tree_skips_logs_and_removes_rest(tmp_path):
    trash = tmp_path / "trash"
    trash.mkdir()

    root_sim = trash / "20200101-000000-rootowned"
    root_sim.mkdir()
    (root_sim / "artifact.bin").write_text("root-data")
    root_sim.chmod(0o555)

    ro_user = trash / "20200101-000000-user-ro"
    ro_user.mkdir()
    (ro_user / "file").write_text("u")
    ro_user.chmod(0o444)

    normal = trash / "20200101-000000-normal"
    normal.write_text("ok")

    tools = tmp_path / "bin"
    tools.mkdir()
    rm_wrap = tools / "rm"
    rm_wrap.write_text(
        "#!/bin/bash\n"
        'for arg in "$@"; do\n'
        '  case "$arg" in *-rootowned*) echo "rm: cannot remove \'$arg\': Permission denied" >&2; exit 1;; esac\n'
        "done\n"
        'exec /bin/rm "$@"\n'
    )
    rm_wrap.chmod(0o755)

    chmod_wrap = tools / "chmod"
    chmod_wrap.write_text(
        "#!/bin/bash\n"
        'for arg in "$@"; do\n'
        '  case "$arg" in *-rootowned*) echo "chmod: changing permissions of \'$arg\': Operation not permitted" >&2; exit 1;; esac\n'
        "done\n"
        'exec /bin/chmod "$@"\n'
    )
    chmod_wrap.chmod(0o755)

    try:
        result = run_sweep(tmp_path, "--older-than", "now", PATH=f"{tools}:{os.environ['PATH']}")
        assert result.returncode == 0, result.stderr
        assert root_sim.exists()
        assert not ro_user.exists()
        assert not normal.exists()
        assert str(root_sim) in result.stdout
        assert "Permission\\ denied" in result.stdout
        assert "skipped entries: 1" in result.stdout
        records = _read_audit_records(tmp_path)
        assert any(r["cat"] == "TRASH_SWEEP_SKIP" and str(root_sim) in r["msg"] for r in records)
        assert sum(1 for r in records if r["cat"] == "TRASH_SWEEP") == 2
    finally:
        for p in (root_sim, ro_user):
            if p.exists():
                p.chmod(0o700)


def test_dry_run_never_mutates_readonly_dir_or_audit_log(tmp_path):
    trash = tmp_path / "trash"
    trash.mkdir()
    ro_dir = trash / "20200101-000000-dry-ro"
    ro_dir.mkdir()
    (ro_dir / "f").write_text("x")
    ro_dir.chmod(0o444)
    normal = trash / "20200101-000000-dry-normal"
    normal.write_text("y")

    try:
        result = run_sweep(tmp_path, "--older-than", "now", "--dry-run")
        assert result.returncode == 0, result.stderr
        assert stat.S_IMODE(ro_dir.stat().st_mode) == 0o444
        assert normal.exists()
        assert not (tmp_path / "audit").exists()
        assert "skipped entries: 1" in result.stdout
        assert f"[dry-run] would remove {normal}" in result.stdout
    finally:
        if ro_dir.exists():
            ro_dir.chmod(0o700)


def test_audit_log_stays_valid_json_when_du_exits_nonzero_with_partial_output(tmp_path):
    trash = tmp_path / "trash"
    trash.mkdir()
    entry = trash / "20200101-000000-du-fail"
    entry.write_text("payload")

    tools = tmp_path / "bin"
    tools.mkdir()
    du_wrap = tools / "du"
    du_wrap.write_text('#!/bin/bash\nprintf "4096\\t%s\\n" "$2"\nexit 1\n')
    du_wrap.chmod(0o755)

    result = run_sweep(tmp_path, "--older-than", "now", PATH=f"{tools}:{os.environ['PATH']}")
    assert result.returncode == 0, result.stderr
    assert not entry.exists()
    records = _read_audit_records(tmp_path)
    assert len(records) == 1
    assert records[0]["cat"] == "TRASH_SWEEP"
    assert "size=unknown" in records[0]["msg"]
