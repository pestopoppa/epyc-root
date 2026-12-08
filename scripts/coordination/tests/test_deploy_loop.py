"""PM-SINGLE-DEPLOY-LOOP tests: single-loop flock refusal, unique per-loop run IDs/logs, and DEPLOYED.json SHA verification."""
from __future__ import annotations

import fcntl
import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
COORD = HERE.parent
DEPLOY_LOOP = COORD / "rowflow" / "deploy_when_drained.sh"
DEPLOY_ROWFLOW = COORD / "rowflow" / "deploy_rowflow.sh"


def _git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(repo), "-c", "user.name=Test", "-c", "user.email=test@example.com", *args],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


def _init_repo(root: Path) -> tuple[Path, str]:
    repo = root / "repo"
    repo.mkdir()
    _git(repo, "init", "-q")
    rf_dir = repo / "scripts" / "coordination" / "rowflow"
    shutil.copytree(COORD / "rowflow", rf_dir, ignore=shutil.ignore_patterns("__pycache__", "*.bak*"))
    # Minimal stub rowflow.py so legacy-grants exits 0 with empty stdout
    (rf_dir / "rowflow.py").write_text(
        "#!/usr/bin/env python3\nimport sys\nif 'legacy-grants' in sys.argv:\n    sys.exit(0)\n"
    )
    (rf_dir / "x.txt").write_text("v1\n")
    (repo / "scripts" / "coordination" / "INSTALL.manifest").write_text(
        "bin/rowflow/x.txt scripts/coordination/rowflow/x.txt data\n"
    )
    replay = repo / "scripts" / "coordination" / "tests" / "replay"
    replay.mkdir(parents=True, exist_ok=True)
    (replay / "test_replay_gate.py").write_text("def test_ok():\n    assert True\n")
    (repo / "scripts" / "coordination" / "tests" / "test_rowflow_ok.py").write_text(
        "def test_ok():\n    assert True\n"
    )
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "init")
    sha = _git(repo, "rev-parse", "HEAD")
    return repo, sha


def _make_python_stub(stub_dir: Path) -> None:
    stub_dir.mkdir(exist_ok=True)
    real_py = shutil.which("python3")
    (stub_dir / "python3").write_text(
        '#!/bin/bash\n'
        'if [ "${1:-}" = "-m" ] && [ "${2:-}" = "pytest" ]; then\n'
        '  echo "1 passed in 0.01s"; exit 0\n'
        'fi\n'
        'case "${1:-}" in */destructive_scratch_scan.py) exit 0 ;; esac\n'
        f'exec "{real_py}" "$@"\n'
    )
    (stub_dir / "python3").chmod(0o755)


def test_second_concurrent_deploy_loop_refused_by_flock(tmp_path: Path) -> None:
    repo, _ = _init_repo(tmp_path)
    flags = tmp_path / "flags"
    scratch = tmp_path / "scratch"
    flags.mkdir()
    scratch.mkdir()
    lock_file = flags / ".deploy_when_drained.lock"

    fd = os.open(lock_file, os.O_CREAT | os.O_RDWR)
    fcntl.flock(fd, fcntl.LOCK_EX)
    try:
        res = subprocess.run(
            [
                "bash",
                str(DEPLOY_LOOP),
                "--repo",
                str(repo),
                "--ref",
                "HEAD",
                "--no-fetch",
                "--poll-s",
                "0",
            ],
            check=False, env=dict(os.environ, ROWFLOW_FLAGS=str(flags), REPLAY_SCRATCH=str(scratch)),
            capture_output=True,
            text=True,
            timeout=30,
        )
    finally:
        os.close(fd)

    assert res.returncode == 79, res.stdout + res.stderr
    assert "another deploy_when_drained.sh loop holds" in res.stderr
    assert not list(scratch.glob("deploy-loop-*.log"))


def test_deploy_loop_lock_released_and_unique_run_ids_in_logs(tmp_path: Path) -> None:
    repo, sha = _init_repo(tmp_path)
    flags = tmp_path / "flags"
    scratch = tmp_path / "scratch"
    (flags / "bin" / "rowflow").mkdir(parents=True)
    scratch.mkdir()

    # Stub deploy script that writes DEPLOYED.json matching target sha
    stub_deploy = tmp_path / "stub_deploy.sh"
    stub_deploy.write_text(
        "#!/bin/bash\n"
        "set -euo pipefail\n"
        f'mkdir -p "{flags}/bin/rowflow"\n'
        f'printf \'{{"sha": "{sha}", "run_id": "%s"}}\\n\' "${{DEPLOY_RUN_ID:-}}" > "{flags}/bin/rowflow/DEPLOYED.json"\n'
        'echo "stub deploy run_id=${DEPLOY_RUN_ID:-none}"\n'
    )
    stub_deploy.chmod(0o755)

    env = dict(
        os.environ,
        ROWFLOW_FLAGS=str(flags),
        REPLAY_SCRATCH=str(scratch),
        DEPLOY_LOG_DIR=str(scratch),
    )
    env.pop("DEPLOY_RUN_ID", None)
    env.pop("DEPLOY_LOOP_LOG", None)

    r1 = subprocess.run(
        [
            "bash",
            str(DEPLOY_LOOP),
            "--repo",
            str(repo),
            "--ref",
            "HEAD",
            "--no-fetch",
            "--poll-s",
            "0",
            "--deploy-script",
            str(stub_deploy),
        ],
        check=False, env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )
    r2 = subprocess.run(
        [
            "bash",
            str(DEPLOY_LOOP),
            "--repo",
            str(repo),
            "--ref",
            "HEAD",
            "--no-fetch",
            "--poll-s",
            "0",
            "--deploy-script",
            str(stub_deploy),
        ],
        check=False, env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )

    assert r1.returncode == 0, r1.stdout + r1.stderr
    assert r2.returncode == 0, r2.stdout + r2.stderr

    logs = sorted(scratch.glob("deploy-loop-*.log"))
    assert len(logs) == 2, f"expected 2 distinct per-loop logs, got {logs}"
    assert logs[0].name != logs[1].name

    id1 = re.search(r"\[run_id=([^\]]+)\]", logs[0].read_text()).group(1)
    id2 = re.search(r"\[run_id=([^\]]+)\]", logs[1].read_text()).group(1)
    assert id1 != id2
    assert id1 in logs[0].name
    assert id2 in logs[1].name


def test_deploy_loop_requires_deployed_json_sha_match(tmp_path: Path) -> None:
    repo, sha = _init_repo(tmp_path)
    flags = tmp_path / "flags"
    scratch = tmp_path / "scratch"
    (flags / "bin" / "rowflow").mkdir(parents=True)
    scratch.mkdir()
    deployed = flags / "bin" / "rowflow" / "DEPLOYED.json"

    env = dict(os.environ, ROWFLOW_FLAGS=str(flags), REPLAY_SCRATCH=str(scratch))
    env.pop("DEPLOY_RUN_ID", None)
    env.pop("DEPLOY_LOOP_LOG", None)

    # 1) Missing DEPLOYED.json -> fails even when deploy script exits 0
    noop_deploy = tmp_path / "noop_deploy.sh"
    noop_deploy.write_text("#!/bin/bash\nexit 0\n")
    noop_deploy.chmod(0o755)
    res_missing = subprocess.run(
        [
            "bash",
            str(DEPLOY_LOOP),
            "--repo",
            str(repo),
            "--ref",
            "HEAD",
            "--no-fetch",
            "--poll-s",
            "0",
            "--deploy-script",
            str(noop_deploy),
        ],
        check=False, env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert res_missing.returncode == 4, res_missing.stdout + res_missing.stderr
    assert "DEPLOY VERIFY FAILED" in res_missing.stderr

    # 2) Mismatched DEPLOYED.json SHA -> fails
    deployed.write_text(json.dumps({"sha": "0" * 40}))
    res_mismatch = subprocess.run(
        [
            "bash",
            str(DEPLOY_LOOP),
            "--repo",
            str(repo),
            "--ref",
            "HEAD",
            "--no-fetch",
            "--poll-s",
            "0",
            "--deploy-script",
            str(noop_deploy),
        ],
        check=False, env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert res_mismatch.returncode == 4, res_mismatch.stdout + res_mismatch.stderr
    assert "DEPLOY VERIFY FAILED" in res_mismatch.stderr
    assert sha in res_mismatch.stderr

    # 3) Matching DEPLOYED.json SHA -> succeeds
    match_deploy = tmp_path / "match_deploy.sh"
    match_deploy.write_text(
        f'#!/bin/bash\nprintf \'{{"sha": "{sha}"}}\\n\' > "{deployed}"\n'
    )
    match_deploy.chmod(0o755)
    res_match = subprocess.run(
        [
            "bash",
            str(DEPLOY_LOOP),
            "--repo",
            str(repo),
            "--ref",
            "HEAD",
            "--no-fetch",
            "--poll-s",
            "0",
            "--deploy-script",
            str(match_deploy),
        ],
        check=False, env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert res_match.returncode == 0, res_match.stdout + res_match.stderr
    assert f"VERIFIED DEPLOYED.json sha={sha}" in res_match.stdout


def test_deploy_rowflow_unique_gate_logs_and_deployed_sha_check(tmp_path: Path) -> None:
    repo, sha = _init_repo(tmp_path)
    flags = tmp_path / "flags"
    scratch = tmp_path / "scratch"
    stub_bin = tmp_path / "stub"
    (flags / "bin" / "rowflow").mkdir(parents=True)
    scratch.mkdir()
    _make_python_stub(stub_bin)

    # Pre-seed a future SNAPSHOT timestamp in keeper log so verify passes deterministically
    future_ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() + 60))
    (flags / "ws58-calendar-keeper.log").write_text(f"{future_ts} SNAPSHOT free=q0 busy= cands=0 assigned=0\n")

    env = dict(
        os.environ,
        ROWFLOW_FLAGS=str(flags),
        REPLAY_SCRATCH=str(scratch),
        PATH=str(stub_bin) + os.pathsep + os.environ["PATH"],
    )
    env.pop("DEPLOY_RUN_ID", None)

    # Run 1: installs x.txt and writes DEPLOYED.json with sha and run_id
    r1 = subprocess.run(
        [
            "bash",
            str(DEPLOY_ROWFLOW),
            "--repo",
            str(repo),
            "--ref",
            "HEAD",
            "--no-light-claim",
            "--verify-s",
            "5",
        ],
        check=False, env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert r1.returncode == 0, r1.stdout + r1.stderr
    rec = json.loads((flags / "bin" / "rowflow" / "DEPLOYED.json").read_text())
    assert rec["sha"] == sha
    assert rec.get("run_id")

    # Tamper DEPLOYED.json to an older ancestor SHA while manifest files still match, then re-run:
    # deploy_rowflow must refresh & verify DEPLOYED.json to target SHA.
    (repo / "scripts" / "coordination" / "rowflow" / "note.txt").write_text("bump\n")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "doc bump")
    sha2 = _git(repo, "rev-parse", "HEAD")
    (flags / "bin" / "rowflow" / "DEPLOYED.json").write_text(json.dumps({"sha": sha}))
    # Run 2 immediately in the same/next second -> distinct unit/replay log files and updated DEPLOYED.json
    r2 = subprocess.run(
        [
            "bash",
            str(DEPLOY_ROWFLOW),
            "--repo",
            str(repo),
            "--ref",
            "HEAD",
            "--no-light-claim",
            "--verify-s",
            "5",
        ],
        check=False, env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert r2.returncode == 0, r2.stdout + r2.stderr
    rec2 = json.loads((flags / "bin" / "rowflow" / "DEPLOYED.json").read_text())
    assert rec2["sha"] == sha2
    unit_logs = sorted(scratch.glob("deploy-*-unit.log"))
    replay_logs = sorted(scratch.glob("deploy-*-replay.log"))
    assert len(unit_logs) == 2
    assert len(replay_logs) == 2
    assert unit_logs[0].name != unit_logs[1].name
    assert replay_logs[0].name != replay_logs[1].name


def test_installer_fails_on_post_write_sha_mismatch(tmp_path: Path) -> None:
    repo, sha = _init_repo(tmp_path)
    flags = tmp_path / "flags"
    scratch = tmp_path / "scratch"
    stub_bin = tmp_path / "stub"
    (flags / "bin" / "rowflow").mkdir(parents=True)
    scratch.mkdir()
    _make_python_stub(stub_bin)
    python_stub = stub_bin / "python3"
    text = python_stub.read_text()
    text = text.replace(
        'exec "',
        'if [ "${1:-}" = "-" ] && [ "${3:-}" = "HEAD" ]; then\n'
        '  target=$2\n'
        '  "' + shutil.which("python3") + '" "$@" || exit $?\n'
        '  printf \'{"sha":"wrong"}\\n\' > "$target"\n'
        '  exit 0\n'
        'fi\nexec "',
    )
    python_stub.write_text(text)
    env = dict(os.environ, ROWFLOW_FLAGS=str(flags), REPLAY_SCRATCH=str(scratch),
               PATH=str(stub_bin) + os.pathsep + os.environ["PATH"])
    result = subprocess.run(
        ["bash", str(DEPLOY_ROWFLOW), "--repo", str(repo), "--ref", "HEAD",
         "--no-light-claim", "--verify-s", "0"],
        check=False, env=env, capture_output=True, text=True, timeout=60,
    )
    assert result.returncode == 3, result.stdout + result.stderr
    assert "POST-DEPLOY FAIL" in result.stderr
    assert sha in result.stderr
