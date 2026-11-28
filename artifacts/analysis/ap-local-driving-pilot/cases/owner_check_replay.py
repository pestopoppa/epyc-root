"""Replay the exact native report draft and correction through normal Taskflow."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from unittest.mock import patch as substitute

from prepare import HERE, REPORT_ID, digest, git, save_json
from review import CHECKS, verify_case
from taskflow import dispatch, owner_checks, schema
from taskflow.harness.opencode_derived import workspace

FEEDBACK = (
    "The counts table must keep status text inside one Markdown cell and physical line. "
    "Apply the existing escaping and line-break handling to its dynamic status cell. "
    "Preserve the passing tables and the raw JSON report."
)


def file_hash(path):
    return digest(Path(path).read_bytes())


def check_receipt(entry, commands, validators):
    path = Path(entry["receipt"])
    source = path.read_bytes()
    assert path.stat().st_mode & 0o777 == 0o600
    data = json.loads(source)
    assert data["state"] == entry["state"]
    assert data["mechanical"] == {"reason": "mechanical", "verdict": "verified"}
    assert [check["command"] for check in data["checks"]] == [
        item.command for item in commands
    ]
    assert data["validators"] == [
        {
            "filename": item.path.name,
            "expected_sha256": item.sha256,
            "actual_sha256": item.sha256,
        }
        for item in validators
    ]
    return {
        "receipt_sha256": digest(source),
        "phase": entry["phase"],
        "candidate_commit": data["candidate"],
        "mechanical": data["mechanical"],
        "owner_state": data["state"],
        "executed_checks": [
            {
                "command": item["command"],
                "rc": item["rc"],
                "completed": item["completion_observed"],
            }
            for item in data["checks"]
        ],
    }


def run(case, initial, corrected, independent_grade, output, *, correction_origin):
    case, initial, corrected, independent_grade, output = map(
        Path, (case, initial, corrected, independent_grade, output)
    )
    manifest = json.loads((case / "manifest.json").read_bytes())
    assert manifest["case"] == REPORT_ID
    baseline = verify_case(case, manifest)
    base = manifest["baseline_commit"]
    task = json.loads((case / "task.json").read_bytes())
    draft = initial.read_bytes()
    final = corrected.read_bytes()
    expected = json.loads(independent_grade.read_bytes())
    assert expected["baseline"] == base
    assert expected["candidate_patch_sha256"] == digest(final)
    assert expected["task_sha256"] == manifest["task_sha256"]
    assert expected["verdict"] in {"pass", "reject"}
    filenames, checks = CHECKS[REPORT_ID]
    validators = tuple(
        owner_checks.ValidatorFile(HERE / name, file_hash(HERE / name))
        for name in filenames
    )
    commands = tuple(owner_checks.OwnerCommand(*check) for check in checks)
    config = owner_checks.OwnerChecks(
        task_key=task["key"],
        repo=task["repo"],
        text_sha=task["text_sha"],
        base=base,
        paths=tuple(manifest["editable_paths"]),
        validators=validators,
        commands=commands,
        feedback=FEEDBACK,
    )
    assert config.matches(task, base)
    calls = []

    def replay(packet, lane, run_dir, endpoint, family, *, prior_run=None):
        assert family == "local" and endpoint == "http://127.0.0.1:1/v1"
        phase = run_dir.name
        packet_text = json.dumps(packet, sort_keys=True)
        assert all(str(validator.path) not in packet_text for validator in validators)
        assert all(command.command not in packet_text for command in commands)
        if phase == "worker":
            assert prior_run is None and "local_verification_feedback" not in packet
            selected = draft
        elif phase == "correction" and calls == ["worker"]:
            assert prior_run == run_dir.parent / "worker"
            assert packet["local_verification_feedback"] == FEEDBACK
            assert git(lane, "diff", "--binary", f"{base}..HEAD") == draft
            workspace.git(lane, "apply", "--reverse", "--binary", "-", input=draft)
            selected = final
        else:
            raise AssertionError(f"unexpected replay phase: {phase}")
        calls.append(phase)
        run_dir.mkdir(mode=0o700)
        workspace.git(lane, "apply", "--binary", "-", input=selected)
        return {
            "model": "exact-patch-replay",
            "usage": {"input": 0, "cache_read": 0, "output": 0, "steps": 0},
            "wall_s": 0,
            "rc": 0,
            "timed_out": False,
            "hard_stop": False,
            "tools": [],
            "errors": [],
            "result": {
                "claimed_done": True,
                "summary": "Sealed native candidate replay",
            },
        }

    output.mkdir(mode=0o700)
    out = output / "dispatch"
    with (
        substitute.dict(schema.REPOS, {task["repo"]: baseline}),
        substitute.dict(os.environ, {"TASKFLOW_LANE_ROOT": str(output / "lanes")}),
        substitute.object(dispatch.local_llm, "spawn", replay),
    ):
        (row,) = dispatch.run(
            [task],
            "http://127.0.0.1:1/v1",
            out,
            False,
            False,
            gnx_trigger=False,
            check_fresh=False,
            owner_checks={task["key"]: config},
        )
    terminal_patch = out / "t00/diff.patch"
    first_patch = out / "t00/worker.patch"
    second_patch = out / "t00/correction.patch"
    assert calls == ["worker", "correction"], row
    assert first_patch.read_bytes() == draft, (
        "worker replay differs from native draft bytes"
    )
    assert second_patch.read_bytes() == terminal_patch.read_bytes() == final, (
        "corrected patch bytes drifted"
    )
    assert row["local_verification"][0] == {
        "reason": owner_checks.FAILED,
        "verdict": "rejected",
    }
    assert row["correction"] == "dispatched"
    assert (
        row["paid_diagnostic"]["attempts"]
        == row["paid_diagnostic"]["packet_bytes"]
        == 0
    )
    assert row["paid_diagnostic"]["exported_fields"] == []
    assert row["tokens"] == {"prompt": 0, "cached": 0, "uncached": 0, "output": 0}
    owner_receipts = [
        check_receipt(item, commands, validators) for item in row["owner_checks"]
    ]
    assert [item["phase"] for item in owner_receipts] == calls
    assert owner_receipts[0]["owner_state"] == "failed"
    assert [check["rc"] for check in owner_receipts[0]["executed_checks"]] == [0, 1, 0]
    assert (
        owner_receipts[0]["candidate_commit"] != owner_receipts[1]["candidate_commit"]
    )
    assert row["verdict"] == (
        "verified" if expected["verdict"] == "pass" else "rejected"
    )
    for current, prior in zip(
        owner_receipts[1]["executed_checks"], expected["checks"], strict=True
    ):
        assert (
            current["rc"] == prior["rc"] and current["completed"] == prior["completed"]
        )
    ledger = (out / "ledger.jsonl").read_text()
    assert FEEDBACK not in ledger
    assert all(command.command not in ledger for command in commands)
    receipt = {
        "schema": "epyc.ap-local-driving-pilot.owner-check-replay.v1",
        "case": task["key"],
        "baseline": base,
        "task_sha256": manifest["task_sha256"],
        "dispatcher_sha256": file_hash(dispatch.__file__),
        "owner_checks_module_sha256": file_hash(owner_checks.__file__),
        "validator_sha256": {item.path.name: item.sha256 for item in validators},
        "native_initial_patch_sha256": digest(draft),
        "correction_input_origin": correction_origin,
        "correction_input_patch_sha256": digest(final),
        "terminal_patch_sha256": file_hash(terminal_patch),
        "prior_independent_grade_sha256": file_hash(independent_grade),
        "replay_phase_calls": calls,
        "local_verification": row["local_verification"],
        "replayed_owner_checks": owner_receipts,
        "terminal_verdict": row["verdict"],
        "terminal_matches_independent_grade": True,
        "provider_model_calls": 0,
        "paid_diagnostic": row["paid_diagnostic"],
        "feedback_bytes": len(FEEDBACK.encode()),
        "feedback_sha256": digest(FEEDBACK.encode()),
        "raw_diagnostics_in_ledger": False,
    }
    save_json(output / "owner-check-replay.json", receipt)
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in (
        "case",
        "initial_patch",
        "corrected_patch",
        "independent_grade",
        "output",
    ):
        parser.add_argument(name, type=Path)
    parser.add_argument(
        "--correction-origin", choices=("trace-derived", "owner-reference", "native-published"), required=True
    )
    args = parser.parse_args()
    result = run(
        args.case,
        args.initial_patch,
        args.corrected_patch,
        args.independent_grade,
        args.output,
        correction_origin=args.correction_origin,
    )
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
