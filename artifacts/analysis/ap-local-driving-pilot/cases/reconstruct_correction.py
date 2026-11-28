"""Reconstruct the scoped report artifact from sealed OpenCode snapshot events."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path

from prepare import REPORT_ID, REPORT_SOURCE, digest, git, save_json
from review import verify_case
from taskflow.harness.opencode_derived import workspace

SHA1 = re.compile(r"^[0-9a-f]{40}$")


def fit_snapshot(lane, expected):
    observed = git(lane, "write-tree").decode().strip()
    if not SHA1.fullmatch(expected) or observed != expected:
        raise ValueError("reconstructed Git tree differs from the recorded snapshot")
    if git(lane, "diff", "--name-only", "-z"):
        raise ValueError("workspace differs from its staged snapshot")
    return observed


def scoped_edit(lane, part, target):
    state = part["state"]
    claimed = state["input"]
    meta = state["metadata"]
    if (
        (part.get("tool") or part["name"]) != "edit"
        or state["status"] != "completed"
        or meta["truncated"]
        or claimed["path"] != "/case/" + REPORT_SOURCE
    ):
        raise ValueError("scoped change lacks one completed untruncated exact edit")
    (file,) = meta["files"]
    if file["file"] != REPORT_SOURCE or file["status"] != "modified":
        raise ValueError("edit metadata disagrees with scope")
    before = target.read_bytes()
    old = claimed["oldString"].encode("utf-8")
    new = claimed["newString"].encode("utf-8")
    if not old or old == new or before.count(old) != 1:
        raise ValueError("scoped edit lacks a unique exact old-string match")
    after = before.replace(old, new, 1)
    target.write_bytes(after)
    git(lane, "add", "--", REPORT_SOURCE)
    return {
        "before_sha256": digest(before),
        "after_sha256": digest(after),
        "old_string_sha256": digest(old),
        "new_string_sha256": digest(new),
        "reported_tool_patch_sha256": digest(file["patch"].encode()),
    }


def run(case, draft_patch, initial_grade, resume_root, out):
    case, draft_patch, initial_grade, resume_root, out = map(
        Path, (case, draft_patch, initial_grade, resume_root, out)
    )
    manifest = json.loads((case / "manifest.json").read_bytes())
    assert manifest["case"] == REPORT_ID
    baseline = verify_case(case, manifest)
    assert manifest["editable_paths"] == [REPORT_SOURCE]
    checkpoint = json.loads((resume_root / "worker/checkpoint.json").read_bytes())
    prior_receipt = (resume_root / "worker/receipt.json").read_bytes()
    prior_session = (resume_root / "worker/session.json").read_bytes()
    assert digest(prior_receipt) == checkpoint["receipt.json"]
    assert digest(prior_session) == checkpoint["session.json"]
    receipt_bytes = (resume_root / "correction/receipt.json").read_bytes()
    receipt = json.loads(receipt_bytes)
    assert receipt["resumed"] is True and receipt["status"] == "worker_error"
    assert (
        not receipt.get("candidate_patch_sha256") and "candidate_state" not in receipt
    )
    assert receipt["prior_receipt_sha256"] == digest(prior_receipt)
    corrected_session = (resume_root / "correction/session.json").read_bytes()
    previous = json.loads(prior_session)
    current = json.loads(corrected_session)
    old_messages = previous["messages"]
    assert current["info"]["id"] == previous["info"]["id"] == receipt["session"]
    assert current["messages"][: len(old_messages)] == old_messages
    events = current["messages"][len(old_messages) :]
    assert events[0]["type"] == "user" and events[-1]["type"] == "idle"
    draft = draft_patch.read_bytes()
    assert (resume_root / "worker/candidate.patch").read_bytes() == draft
    grade = json.loads(initial_grade.read_bytes())
    assert (
        grade["candidate_patch_sha256"] == digest(draft)
        and grade["verdict"] == "reject"
    )

    out.mkdir(mode=0o700)
    lane = out / "reconstructed"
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
    workspace.git(lane, "apply", "--index", "--binary", "-", input=draft)
    target = lane / REPORT_SOURCE
    initial_blob = digest(target.read_bytes())
    assert grade["candidate_blob_sha256"] == {REPORT_SOURCE: initial_blob}
    snapshots = []
    edits = []
    tmp_writes = 0
    last_tree = None
    for index, event in enumerate(events[1:-1], start=len(old_messages) + 1):
        assert event["type"] == "assistant" and "snapshot" in event
        snapshot = event["snapshot"]
        before = fit_snapshot(lane, snapshot["start"])
        if last_tree is not None and before != last_tree:
            raise ValueError("gap between correction snapshots")
        tools = [
            part for part in event.get("content", []) if part.get("type") == "tool"
        ]
        names = [(part.get("tool") or part["name"]) for part in tools]
        changed = snapshot["files"]
        if changed:
            if changed != [REPORT_SOURCE] or len(tools) != 1:
                raise ValueError(
                    "snapshot includes unexplained or out-of-scope workspace changes"
                )
            edits.append(
                {"message_index": index, **scoped_edit(lane, tools[0], target)}
            )
        else:
            for part in tools:
                if (part.get("tool") or part["name"]) in {"edit", "write"}:
                    temporary = part["state"]["input"]["path"]
                    if (
                        not temporary.startswith("/tmp/")
                        or ".." in Path(temporary).parts
                    ):
                        raise ValueError(
                            "unaccounted write without a workspace snapshot change"
                        )
                    tmp_writes += 1
        last_tree = fit_snapshot(lane, snapshot["end"])
        if bool(changed) != (before != last_tree):
            raise ValueError("recorded changed paths disagree with tree transition")
        snapshots.append(
            {
                "message_index": index,
                "start": before,
                "end": last_tree,
                "scoped_files": changed,
                "tools": names,
            }
        )
    if (
        not edits
        or snapshots[-1]["scoped_files"]
        or last_tree != snapshots[-1]["start"]
    ):
        raise ValueError("missing post-edit terminal snapshot")
    if (
        git(lane, "diff", "--cached", "--name-only", "-z")
        != REPORT_SOURCE.encode() + b"\0"
    ):
        raise ValueError("reconstructed candidate exceeds scope")
    patch = git(lane, "diff", "--binary", "--cached", "HEAD")
    assert patch != draft and patch
    (out / "reconstructed.patch").write_bytes(patch)
    summary = {
        "schema": "epyc.ap-local-driving-pilot.trace-derived-correction.v1",
        "case": REPORT_ID,
        "artifact_origin": "trace-derived from native worker-error exit",
        "native_candidate_published": False,
        "native_status": receipt["status"],
        "baseline": manifest["baseline_commit"],
        "initial_patch_sha256": digest(draft),
        "initial_scoped_blob_sha256": initial_blob,
        "native_receipt_sha256": digest(receipt_bytes),
        "prior_checkpoint_sha256": digest(
            (resume_root / "worker/checkpoint.json").read_bytes()
        ),
        "sealed_prior_session_sha256": digest(prior_session),
        "sealed_correction_session_sha256": digest(corrected_session),
        "prior_messages_exact_prefix": len(old_messages),
        "starting_tree": snapshots[0]["start"],
        "terminal_tree": last_tree,
        "fully_replayed_snapshots": snapshots,
        "exact_scoped_edits": edits,
        "outside_checkout_tmp_edit_count": tmp_writes,
        "reconstructed_patch_bytes": len(patch),
        "reconstructed_patch_sha256": digest(patch),
        "terminal_scoped_blob_sha256": digest(target.read_bytes()),
        "controller_edits_beyond_recorded_tools": 0,
    }
    save_json(out / "reconstruction.json", summary)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("case", "initial_patch", "initial_grade", "resume_root", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    receipt = run(
        args.case, args.initial_patch, args.initial_grade, args.resume_root, args.output
    )
    print(json.dumps(receipt, sort_keys=True))


if __name__ == "__main__":
    main()
