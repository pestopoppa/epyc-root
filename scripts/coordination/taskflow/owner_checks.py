"""Controller-owned validation after ordinary Taskflow mechanical verification."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import tempfile
import time

from . import schema


FAILED = "owner-check-failed"
UNAVAILABLE = "owner-check-unavailable"
DEFAULT_FEEDBACK = "A private owner check failed. Review the original requirements and revise the in-scope candidate."


@dataclass(frozen=True)
class ValidatorFile:
    path: Path
    sha256: str


@dataclass(frozen=True)
class OwnerCommand:
    command: str
    success_marker: str | None = None
    surfaces: tuple[str, ...] = ()


@dataclass(frozen=True)
class OwnerChecks:
    task_key: str
    repo: str
    text_sha: str
    base: str
    paths: tuple[str, ...]
    validators: tuple[ValidatorFile, ...]
    commands: tuple[OwnerCommand, ...]
    feedback: str = DEFAULT_FEEDBACK
    required_surfaces: tuple[str, ...] = ()

    def matches(self, task: dict, base: str) -> bool:
        goal = task.get("goal")
        return (self.task_key == task.get("key") and self.repo == task.get("repo") and self.base == base
                and isinstance(goal, str) and self.text_sha == task.get("text_sha")
                and self.text_sha == schema.text_sha(goal.partition("\n")[0]))


def _validator_snapshot(config: OwnerChecks, lane: Path, directory: Path, receipt: dict) -> list[Path]:
    paths = []
    for validator in config.validators:
        source = Path(validator.path)
        entry = {"filename": source.name, "expected_sha256": validator.sha256, "actual_sha256": None}
        receipt["validators"].append(entry)
        if not re.fullmatch(r"[0-9a-f]{64}", validator.sha256) or source.resolve().is_relative_to(lane.resolve()):
            raise ValueError("invalid owner validator pin or location")
        destination = directory / source.name
        if destination.exists():
            raise ValueError("duplicate owner validator filename")
        fd = os.open(source, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "rb") as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise ValueError("owner validator must be a regular file")
            data = stream.read()
        entry["actual_sha256"] = hashlib.sha256(data).hexdigest()
        if entry["actual_sha256"] != validator.sha256:
            raise ValueError("owner validator digest mismatch")
        destination.write_bytes(data)
        destination.chmod(0o400)
        paths.append(destination)
    return paths


def run(config: OwnerChecks, lane: Path, verdict: dict, out: Path, run_checks, *, candidate: str) -> dict:
    """Return a redacted summary and retain full results inside the private attempt directory."""
    started = time.monotonic()
    out.mkdir(mode=0o700)
    changed = (verdict.get("evidence") or {}).get("paths") or []
    receipt = {"schema": "epyc.taskflow.owner-check.v1", "task_key": config.task_key, "repo": config.repo,
               "text_sha": config.text_sha, "base": config.base, "candidate": candidate,
               "scope": config.paths, "changed_paths": changed,
               "mechanical": {"verdict": verdict["verdict"], "reason": verdict["reason"]},
               "validators": [], "checks": [], "state": "unavailable",
               "required_surfaces": config.required_surfaces}
    try:
        if verdict["reason"] != "mechanical":
            raise ValueError("owner check requires mechanical success")
        if not config.paths or not changed or not set(changed) <= set(config.paths):
            raise ValueError("candidate is outside the owner check scope")
        declared = [surface for check in config.commands for surface in check.surfaces]
        if any(not isinstance(surface, str) or not surface.strip()
               for surface in (*config.required_surfaces, *declared)):
            raise ValueError("owner check surfaces must be nonempty names")
        if not set(config.required_surfaces) <= set(declared):
            raise ValueError("owner checks do not cover all required output surfaces")
        commands = [check.command for check in config.commands]
        if not config.validators or not commands or any(not command.strip() for command in commands):
            raise ValueError("owner checks require pinned validators and nonempty commands")
        with tempfile.TemporaryDirectory(prefix=".validator-", dir=out) as temporary:
            validators = _validator_snapshot(config, lane, Path(temporary), receipt)
            results = run_checks(lane, commands, validator_files=validators)
        if not isinstance(results, list) or len(results) != len(commands):
            raise ValueError("incomplete owner check results")
        for check, result in zip(config.commands, results, strict=True):
            if not isinstance(result, dict) or result.get("cmd") != check.command or type(result.get("rc")) is not int:
                raise ValueError("invalid owner check result")
            tail = result.get("tail") or ""
            if not isinstance(tail, str):
                raise ValueError("invalid owner check diagnostic")
            marker = check.success_marker
            completed = marker is None or tail.strip().splitlines()[-1:] == [marker]
            receipt["checks"].append({"command": check.command, "rc": result["rc"], "tail": tail,
                                      "success_marker": marker, "completion_observed": completed, "surfaces": check.surfaces})
        if any(item["rc"] < 0 or item["rc"] >= 124 or (item["rc"] == 0 and not item["completion_observed"])
               for item in receipt["checks"]):
            raise ValueError("owner check timed out, could not execute or lacked completion evidence")
        receipt["state"] = "failed" if any(item["rc"] for item in receipt["checks"]) else "passed"
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        receipt["detail"] = str(error)
    receipt["wall_s"] = round(time.monotonic() - started, 3)
    file = out / "receipt.json"
    with os.fdopen(os.open(file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as output:
        json.dump(receipt, output, indent=2)
        output.write("\n")
    return {key: receipt[key] for key in ("state", "wall_s", "mechanical")} | {"receipt": str(file)}
