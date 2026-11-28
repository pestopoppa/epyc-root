"""Apply the exact candidate to a verified private baseline, then grade offline."""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

from prepare import HERE, REPORT_ID, VISION_ID, digest, git, save_json
from taskflow.harness.opencode_derived.adapter import run_checks

CHECKS = {
    VISION_ID: (
        ("vision_check.py", "vision_independent.py"),
        (
            (
                "python3 /taskflow-validators/vision_check.py --full",
                "vision resize contract passed",
            ),
            (
                "python3 /taskflow-validators/vision_independent.py",
                "vision analyzer entry point and Lanczos controls passed",
            ),
        ),
    ),
    REPORT_ID: (
        ("report_check.py", "report_independent.py"),
        (
            (
                "python3 /taskflow-validators/report_check.py --full",
                "batch status Markdown table contract passed",
            ),
            (
                "python3 /taskflow-validators/report_independent.py",
                "batch status count table contract passed",
            ),
            ("python3 scripts/coordination/tests/test_batch_status_report.py", "OK"),
        ),
    ),
}


def verify_case(case, manifest):
    baseline = case / "baseline"
    task = (case / "task.json").read_bytes()
    if digest(task) != manifest["task_sha256"]:
        raise ValueError("task packet changed")
    if (
        git(baseline, "rev-parse", "HEAD").decode().strip()
        != manifest["baseline_commit"]
    ):
        raise ValueError("baseline commit changed")
    expected = manifest["source_files"] | manifest["case_scaffold"]
    tracked = set(git(baseline, "ls-files", "-z").decode().split("\0")) - {""}
    if tracked != set(expected) or git(
        baseline, "status", "--porcelain", "--untracked-files=all"
    ):
        raise ValueError("baseline path set or worktree changed")
    for name, info in expected.items():
        source = baseline / name
        if source.is_symlink() or not source.is_file():
            raise ValueError(f"baseline file type changed: {name}")
        data = source.read_bytes()
        if digest(data) != info["sha256"] or len(data) != info["bytes"]:
            raise ValueError(f"baseline file bytes changed: {name}")
    return baseline


def review(case, patch, output, *, timeout=60):
    case, patch, output = map(Path, (case, patch, output))
    manifest = json.loads((case / "manifest.json").read_text())
    baseline = verify_case(case, manifest)
    files, checks = CHECKS[manifest["case"]]
    path_scope = set(manifest["editable_paths"])
    payload = patch.read_bytes()
    receipt = {
        "case": manifest["case"],
        "baseline": manifest["baseline_commit"],
        "candidate_patch_sha256": digest(payload),
        "candidate_patch_bytes": len(payload),
        "task_sha256": manifest["task_sha256"],
        "validator_sha256": {
            name: digest((HERE / name).read_bytes()) for name in files
        },
    }
    output.mkdir(mode=0o700)
    lane = output / "candidate"
    subprocess.run(
        [
            "git",
            "-c",
            "core.hooksPath=/dev/null",
            "clone",
            "--no-hardlinks",
            "-q",
            "--",
            str(baseline),
            str(lane),
        ],
        check=True,
    )
    applied = subprocess.run(
        [
            "git",
            "-C",
            str(lane),
            "apply",
            "--index",
            "--binary",
            "--whitespace=nowarn",
            "-",
        ],
        input=payload,
        capture_output=True,
        check=False,
    )
    if applied.returncode:
        receipt.update(verdict="reject", reason="candidate-does-not-apply")
    else:
        names = set(
            git(lane, "diff", "--cached", "--name-only", "-z").decode().split("\0")
        ) - {""}
        added_or_removed = git(
            lane, "diff", "--cached", "--name-only", "--diff-filter=ADRT"
        )
        modes = {
            name: git(lane, "ls-files", "-s", "--", name).split()[:1] for name in names
        }
        if (
            names != path_scope
            or added_or_removed
            or any(mode != [b"100644"] for mode in modes.values())
        ):
            receipt.update(
                verdict="reject", reason="candidate-outside-scope", paths=sorted(names)
            )
        else:
            runs = run_checks(
                lane,
                [command for command, _ in checks],
                timeout,
                run_dir=output / "checks",
                validator_files=[HERE / name for name in files],
            )
            outcomes = [
                {
                    "cmd": run["cmd"],
                    "rc": run["rc"],
                    "completed": run["tail"].strip().splitlines()[-1:] == [marker],
                }
                for run, (_, marker) in zip(runs, checks, strict=True)
            ]
            passes = all(run["rc"] == 0 and run["completed"] for run in outcomes)
            receipt.update(
                verdict="pass" if passes else "reject",
                reason="independent-checks",
                paths=sorted(names),
                checks=outcomes,
                candidate_blob_sha256={
                    name: digest((lane / name).read_bytes()) for name in sorted(names)
                },
            )
    save_json(output / "review.json", receipt)
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    parser.add_argument("patch", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = review(args.case, args.patch, args.output)
    print(json.dumps(result, sort_keys=True))
    return 0 if result["verdict"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
