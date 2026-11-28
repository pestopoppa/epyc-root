"""Bind an ordinary Taskflow correction to its private stock session and candidate."""
import hashlib
import json
import os
import stat
from pathlib import Path

from . import workspace

DATABASE = Path("data/opencode")
DATABASE_FILES = ("opencode.db", "opencode.db-wal")
MAX_DATABASE_BYTES = 128 * 1024 * 1024
PROFILE_KEYS = ("profile", "task", "task_packet_sha256", "model", "model_port", "thinking",
                "preserve_thinking", "slot", "context", "sampling", "executable_sha256",
                "image", "python_packages_sha256")


def task_identity(task):
    packet = {name: value for name, value in task.items() if name not in {"budget", "local_verification_feedback"}}
    return hashlib.sha256(json.dumps(packet, sort_keys=True, separators=(",", ":"), default=str).encode()).hexdigest()


def _bytes(path, maximum=MAX_DATABASE_BYTES):
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_size > maximum or info.st_nlink != 1:
        raise ValueError(f"invalid private continuation file: {path.name}")
    return workspace.metadata(path)[-1]


def _read(path, maximum=MAX_DATABASE_BYTES):
    _bytes(path, maximum)
    return json.loads(path.read_bytes())


def capture(session_root, run_dir):
    destination = run_dir / "checkpoint"
    destination.mkdir(mode=0o700)
    digests = {}
    for name in DATABASE_FILES:
        source = workspace.confined_path(session_root, (DATABASE / name).as_posix())
        if name.endswith("-wal") and not source.exists() and not source.is_symlink():
            continue
        digests[name] = _bytes(source)
        workspace.copy(source, destination / name)
        if _bytes(destination / name) != digests[name]:
            raise ValueError("OpenCode session database changed after teardown")
    return digests


def seal(run_dir):
    return {name: _bytes(run_dir / name) for name in ("receipt.json", "session.json", "prompt.md")}


def restore(prior, run_dir, box, receipt, lane):
    prior = Path(prior)
    if prior != run_dir.parent / "worker" or run_dir.name != "correction" or prior.is_symlink():
        raise ValueError("correction must use its own controller-selected worker checkpoint")
    observed_seal = seal(prior)
    if observed_seal != _read(prior / "checkpoint.json", 4096):
        raise ValueError("worker receipt, prompt or session export changed after the first attempt")
    first = _read(prior / "receipt.json")
    if first["status"] != "completed" or first.get("hard_stop") or not first.get("session"):
        raise ValueError("first attempt has no completed stock session")
    if any(first.get(key) != receipt.get(key) for key in PROFILE_KEYS):
        raise ValueError("correction changes the task or model profile")
    base_sha = first["base_sha"]
    head = receipt["base_sha"]
    parent_line = workspace.git(lane, "rev-list", "--parents", "-n", "1", head).decode().split()
    if head != base_sha and parent_line != [head, base_sha]:
        raise ValueError("correction lane is not the controller's first candidate commit")
    candidate = first["candidate_state"]
    patch = prior / "candidate.patch"
    if candidate and _bytes(patch) != first["candidate_patch_sha256"]:
        raise ValueError("initial candidate patch changed after the first attempt")
    paths = workspace.git(lane, "diff", "--name-only", "-z", "--no-renames", base_sha, head).split(b"\0")
    if {os.fsdecode(path) for path in paths if path} != set(candidate):
        raise ValueError("correction lane has different changes from the first worker candidate")
    if workspace.git(lane, "diff", "--name-only", "HEAD", "--"):
        raise ValueError("correction lane has uncommitted tracked changes")
    for name, expected in candidate.items():
        path = workspace.confined_path(lane, name)
        actual = list(workspace.metadata(path)) if path.exists() or path.is_symlink() else None
        if actual != expected:
            raise ValueError(f"correction candidate bytes changed: {name}")
    database = first["database_sha256"]
    if "opencode.db" not in database or set(database) - set(DATABASE_FILES):
        raise ValueError("invalid stock session database manifest")
    for name, digest in database.items():
        source = workspace.confined_path(prior, f"checkpoint/{name}")
        if _bytes(source) != digest:
            raise ValueError("saved stock session database differs from its sealed bytes")
        workspace.copy(source, box.session / DATABASE / name)
    return first["session"], _read(prior / "session.json"), observed_seal["receipt.json"]
