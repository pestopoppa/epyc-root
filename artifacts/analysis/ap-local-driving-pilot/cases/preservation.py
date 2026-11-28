"""Replay a historically accepted exact patch through current local Taskflow offline."""

from __future__ import annotations

import argparse
import json
import os
import shlex
import shutil
import subprocess
from pathlib import Path
from unittest.mock import patch as substitute

from prepare import digest, git, save_json
from taskflow import dispatch, schema
from taskflow.harness.opencode_derived import adapter

ACCEPTANCE_SHA = "80ddfcf159b6cc82c007137d0af4f0b0d168c1780c4f8edd153d8bcc1b50b1a9"
CASE_SHA = "08d950e7bfe1447adbd9f0fe124f1bfcf0b34cf5b6199e6c80b7049474f4a655"
RETAINED_PACKET_SHA = "db1bbb41692859678d5a5b8c7bd4dcdde5ef78fddec9f171a6ae8a9bfa06ae0c"
CANDIDATE_SHA = "033d249644f0de8f35fe876c5cb69049abb0f077cf5d834ef46f14a0d714a447"
TASK_ENV_SHA = "65abb3f4db8cc69ac0a53eca561fa9bc71fbb92dc832ff913f16d125e5289cc2"
DEPS_SHA = "1b5b4a2b378fa1cc1be7ec8d23be8b90789a3d7cdb72619ebd275676859271a4"
COMMAND = "python3 .taskflow-task-env.py python3 -m pytest --noconftest -q tests/unit/test_vl_describe_resize.py"


def sealed(path, sha):
    value = path.read_bytes()
    if digest(value) != sha:
        raise ValueError(f"historical artifact did not match its seal: {path}")
    return value


def make_baseline(case, manifest, baseline):
    baseline.mkdir(mode=0o700)
    for name, expected in manifest["baseline_files"].items():
        source = case / "baseline" / name
        if source.is_symlink() or not source.is_file():
            raise ValueError(f"historical baseline file type changed: {name}")
        data = sealed(source, expected["sha256"])
        if (
            len(data) != expected["bytes"]
            or bool(source.stat().st_mode & 0o111) != expected["executable"]
        ):
            raise ValueError(f"historical baseline metadata changed: {name}")
        target = baseline / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    git(baseline, "init", "-q", "--template=")
    git(baseline, "add", "-f", ".")
    env = dict(
        os.environ,
        GIT_AUTHOR_DATE="2000-01-01T00:00:00Z",
        GIT_COMMITTER_DATE="2000-01-01T00:00:00Z",
    )
    subprocess.run(
        [
            "git",
            "-C",
            str(baseline),
            "-c",
            "core.hooksPath=/dev/null",
            "-c",
            "user.name=Taskflow",
            "-c",
            "user.email=taskflow@localhost",
            "commit",
            "-qm",
            "Pinned MM-5 preservation baseline",
        ],
        env=env,
        check=True,
    )
    base = git(baseline, "rev-parse", "HEAD").decode().strip()
    git(baseline, "update-ref", "refs/remotes/origin/main", base)
    return base


def grade_assets(case):
    root = case.parents[1]
    deps = root / "python-packages"
    manifest = json.loads(sealed(root / "DEPENDENCIES.json", DEPS_SHA))["files"]
    observed = {
        p.relative_to(deps).as_posix()
        for p in deps.rglob("*")
        if p.is_file() or p.is_symlink()
    }
    if observed != set(manifest):
        raise ValueError("historical grading dependency path set changed")
    for name, value in manifest.items():
        member = deps / name
        if member.is_symlink() or not member.is_file():
            raise ValueError(f"historical dependency file type changed: {name}")
        sealed(member, value)
    executable, _ = adapter.asset_paths()
    return executable, deps


def run(case, attempt, output):
    accepted = json.loads(sealed(attempt / "OWNER-ACCEPTANCE.json", ACCEPTANCE_SHA))
    if not accepted["accepted"] or accepted["approved_by"] != "main":
        raise ValueError("historical artifact lacks owner acceptance")
    for handle in (
        "worker_receipt",
        "independent_ci",
        "independent_review_accounting",
        "review_seal",
        "review_final",
    ):
        reference = accepted[handle]
        sealed(Path(reference["path"]), reference["sha256"])
    historical = sealed(attempt / "worker/candidate/candidate.patch", CANDIDATE_SHA)
    assert accepted["candidate_patch_sha256"] == CANDIDATE_SHA
    manifest = json.loads(sealed(case / "case.json", CASE_SHA))
    (task,) = json.loads(sealed(case / "original-packet.json", RETAINED_PACKET_SHA))
    assets = grade_assets(case)
    task_env = json.loads(sealed(case / "task-env.json", TASK_ENV_SHA))
    run_checks = adapter.run_checks

    def historical_checks(lane, commands, timeout_s, **kwargs):
        # Bind the original offline model/path settings for the old app import.
        # The current checker already handles validation and container isolation.
        if any(
            path.name == "vision_contract.py"
            for path in kwargs.get("validator_files", ())
        ):
            prefix = shlex.join(
                ["env", *(f"{key}={value}" for key, value in task_env.items())]
            )
            commands = [f"{prefix} {command}" for command in commands]
        return run_checks(lane, commands, timeout_s, **kwargs)

    output.mkdir(mode=0o700)
    baseline = output / "baseline"
    base = make_baseline(case, manifest, baseline)
    task.update(
        brief_mode="off",
        test_cmds=[COMMAND],
        acceptance=COMMAND,
        done_when=f"cmd: {COMMAND}",
    )
    task["budget"]["wall_s"] = 300
    calls = []
    blob_before = {}

    def replay(packet, lane, run_dir, endpoint, family, *, prior_run=None):
        calls.append(run_dir.name)
        if prior_run is not None or run_dir.name != "worker":
            raise AssertionError("a correction was attempted on the accepted artifact")
        git(
            lane,
            "apply",
            "--binary",
            "--whitespace=nowarn",
            attempt / "worker/candidate/candidate.patch",
        )
        for name in manifest["editable_paths"]:
            blob_before[name] = digest((lane / name).read_bytes())
        return {
            "model": "historical-replay",
            "usage": {"input": 0, "cache_read": 0, "output": 0, "steps": 0},
            "wall_s": 0,
            "rc": 0,
            "hard_stop": False,
            "timed_out": False,
            "tools": [],
            "errors": [],
            "result": {"claimed_done": True, "summary": "Frozen accepted candidate"},
        }

    def paid_request(*args):
        calls.append("paid")
        raise AssertionError("paid work was attempted on the accepted artifact")

    approval = dispatch.paid_diagnostic.ApprovedCheck(
        task["key"], task["repo"], task["text_sha"], base, COMMAND
    )
    paid = dispatch.paid_diagnostic.PaidDiagnostics((approval,), paid_request)
    out = output / "dispatch"
    with (
        substitute.dict(schema.REPOS, {task["repo"]: baseline}),
        substitute.dict(os.environ, {"TASKFLOW_LANE_ROOT": str(output / "lanes")}),
        substitute.object(dispatch.local_llm, "spawn", replay),
        substitute.object(adapter, "asset_paths", lambda: assets),
        substitute.object(adapter, "run_checks", historical_checks),
    ):
        (row,) = dispatch.run(
            [task],
            "http://127.0.0.1:1/v1",
            out,
            False,
            False,
            gnx_trigger=False,
            check_fresh=False,
            paid_diagnostics=paid,
        )
    current = (out / "t00/worker.patch").read_bytes()
    terminal = (out / "t00/diff.patch").read_bytes()
    receipt = {
        "case": "MM-5/detailed",
        "condition": accepted["condition_id"],
        "historical_acceptance_sha256": ACCEPTANCE_SHA,
        "case_sha256": CASE_SHA,
        "historical_patch_sha256": digest(historical),
        "historical_patch_bytes": len(historical),
        "current_worker_patch_sha256": digest(current),
        "terminal_patch_sha256": digest(terminal),
        "calls": calls,
        "candidate_blob_sha256": blob_before,
        "dispatcher_row": row,
    }
    save_json(output / "preservation.json", receipt)
    assert row["verdict"] == "verified", row
    assert calls == ["worker"], calls
    assert row["paid_diagnostic"] == dispatch.paid_diagnostic.no_request(), row
    assert current == terminal == historical, "accepted artifact bytes changed"
    return {
        "verdict": row["verdict"],
        "calls": calls,
        "artifact_preserved": True,
        "patch_sha256": CANDIDATE_SHA,
        "patch_bytes": len(historical),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("historical_case", "historical_attempt", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    print(
        json.dumps(
            run(args.historical_case, args.historical_attempt, args.output),
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
