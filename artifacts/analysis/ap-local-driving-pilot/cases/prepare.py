"""Build private, scoped Taskflow snapshots from exact Git blobs."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VISION_SOURCE = "src/vision/pipeline.py"
ORCHESTRATOR = Path("/workspace/repos/epyc-orchestrator")
ORCHESTRATOR_REV = "fdc58a45da6ca60b71e0dff2df9fbfb6c41c8836"
VISION_COMMAND = "python3 pilot_checks/vision_check.py"
VISION_ID = "AP-FRESH-VISION-DIMENSIONS"
VISION_GOAL = (
    "- [ ] **AP-FRESH-VISION-DIMENSIONS** Fix vision preprocessing when a valid oversized "
    "image has a one-pixel minor axis. Make the resize warning identify the original "
    "input dimensions and the configured limit. Preserve the existing proportional "
    "downscale for ordinary oversized images, RGB conversion, and the no-resize path."
)
ROOT_REPO = HERE.parents[3]
ROOT_REV = "0bf379d9a0e81a7846e83556ba258587a3b56522"
REPORT_SOURCE = "scripts/coordination/batch_status_report.py"
REPORT_COMMAND = "python3 pilot_checks/report_check.py"
REPORT_ID = "AP-FRESH-BATCH-MARKDOWN-CELLS"
REPORT_GOAL = (
    "- [ ] **AP-FRESH-BATCH-MARKDOWN-CELLS** Keep dynamic text in the inference-batch "
    "status report's Markdown tables inside a single cell and physical line. Preserve "
    "literal pipes in rendered cells, including a pipe immediately after a literal "
    "backslash. Replace CRLF, LF and CR line breaks within cells with spaces. Keep "
    "ordinary Markdown rows, the JSON report and eligibility behavior unchanged."
)
sys.path.insert(0, str(ROOT_REPO / "scripts" / "coordination"))
from taskflow import schema

FORBIDDEN = [*schema.FORBIDDEN, "pilot_checks/**", "AGENTS.md"]


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])


def digest(data):
    return hashlib.sha256(data).hexdigest()


def save_json(path, value):
    path.write_text(
        json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )


def prepare(
    output,
    *,
    case_id,
    repo_name,
    repo,
    revision,
    files,
    goal,
    editable,
    command,
    where,
    smoke=None,
    acceptance_note,
    wall_s,
):
    case = output / case_id
    case.mkdir(mode=0o700)
    lane = case / "baseline"
    lane.mkdir(mode=0o700)
    source_files = {}
    bundled_files = {}
    for name in files:
        data = git(repo, "show", f"{revision}:{name}")
        destination = lane / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(data)
        source_files[name] = {"sha256": digest(data), "bytes": len(data)}
    if smoke:
        smoke_path = lane / "pilot_checks" / smoke
        smoke_path.parent.mkdir()
        data = (HERE / smoke).read_bytes()
        smoke_path.write_bytes(data)
        bundled_files[str(smoke_path.relative_to(lane))] = {
            "sha256": digest(data),
            "bytes": len(data),
        }
    git(lane, "init", "-q", "--template=")
    git(lane, "add", "-f", ".")
    env = dict(
        os.environ,
        GIT_AUTHOR_DATE="2000-01-01T00:00:00Z",
        GIT_COMMITTER_DATE="2000-01-01T00:00:00Z",
    )
    subprocess.run(
        [
            "git",
            "-C",
            str(lane),
            "-c",
            "core.hooksPath=/dev/null",
            "-c",
            "user.name=Taskflow",
            "-c",
            "user.email=taskflow@localhost",
            "commit",
            "-qm",
            f"Pinned source for {case_id}",
        ],
        env=env,
        check=True,
    )
    base = git(lane, "rev-parse", "HEAD").decode().strip()
    git(lane, "update-ref", "refs/remotes/origin/main", base)
    task = {
        "schema": "epyc.task.v1",
        "id": case_id,
        "key": case_id,
        "text_sha": schema.text_sha(goal),
        "handoff": "handoffs/active/briefs/AP-LOCAL-DRIVING-PILOT.md",
        "owner_slug": "autopilot-program",
        "track": "local-model-canary-followthrough",
        "class": "non-inference",
        "kind": "code",
        "tier": "terra",
        "repo": repo_name,
        "goal": goal,
        "done_when": f"cmd: {command}",
        "test_cmds": [command],
        "inputs": list(editable),
        "outputs": [],
        "refs": [],
        "forbidden": FORBIDDEN,
        "where": [where],
        "approach": acceptance_note,
        "acceptance": command,
        "brief_state": "fresh",
        "brief_author": "owner",
        "brief_accepted": "auto",
        "acceptance_matches_done_when": True,
        "non_goals": ["Keep candidate edits within the listed implementation scope."],
        "budget": {
            "turns": 240,
            "tokens": 120000,
            "wall_s": wall_s,
            "ctx": 131072,
            "excerpt_chars": 1800,
        },
        "thinking": False,
        "preserve_thinking": True,
        "slot": 0,
        "local_model": {"id": "qwen38_flash_next_ud_iq4xs_local"},
        "request_cap": {"agent_cap_tokens": 32768, "max_request_wall_frac": None},
    }
    save_json(case / "task.json", task)
    save_json(case / "tasks.json", [task])
    manifest = {
        "case": case_id,
        "repo": repo_name,
        "original_source_revision": revision,
        "baseline_commit": base,
        "source_files": source_files,
        "case_scaffold": bundled_files,
        "editable_paths": list(editable),
        "source_sensitivity": "private-local project source",
        "task_bytes": (case / "task.json").stat().st_size,
        "task_sha256": digest((case / "task.json").read_bytes()),
    }
    save_json(case / "manifest.json", manifest)
    print(case)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--case", choices=("vision", "report"), default="vision")
    parser.add_argument("--wall-s", type=int, default=3600)
    args = parser.parse_args()
    if args.wall_s < 1:
        parser.error("--wall-s must be positive")
    if args.case == "report":
        prepare(
            args.output,
            case_id=REPORT_ID,
            repo_name="epyc-root",
            repo=ROOT_REPO,
            revision=ROOT_REV,
            files=(
                REPORT_SOURCE,
                "scripts/coordination/entry_verdict.py",
                "scripts/coordination/batch_ledger.py",
                "scripts/coordination/tests/test_batch_status_report.py",
            ),
            goal=REPORT_GOAL,
            editable=(REPORT_SOURCE,),
            command=REPORT_COMMAND,
            where=f"epyc-root:{REPORT_SOURCE}::render_markdown",
            smoke="report_check.py",
            wall_s=args.wall_s,
            acceptance_note="Follow the existing CLI rendering path. The supplied offline smoke check exercises a report with a multiline load blocker.",
        )
        return
    prepare(
        args.output,
        case_id=VISION_ID,
        repo_name="epyc-orchestrator",
        repo=ORCHESTRATOR,
        revision=ORCHESTRATOR_REV,
        files=(VISION_SOURCE, "src/vision/config.py"),
        goal=VISION_GOAL,
        editable=(VISION_SOURCE,),
        command=VISION_COMMAND,
        where=f"epyc-orchestrator:{VISION_SOURCE}::VisionPipeline._preprocess_image",
        smoke="vision_check.py",
        wall_s=args.wall_s,
        acceptance_note="Use the existing preprocessing contract. The supplied offline Pillow smoke check exercises the resize path.",
    )


if __name__ == "__main__":
    main()
