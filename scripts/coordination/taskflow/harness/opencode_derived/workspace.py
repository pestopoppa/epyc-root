"""Stage an isolated Taskflow checkout and admit only ordinary candidate files."""
import hashlib
import os
import shutil
import stat
import subprocess
from pathlib import Path, PurePosixPath


def git(root, *args, input=None, timeout=60, commit_date=None):
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1", GIT_LITERAL_PATHSPECS="1")
    if commit_date is not None:
        env.update(GIT_AUTHOR_DATE=commit_date, GIT_COMMITTER_DATE=commit_date)
    return subprocess.run(
        ["git", "-c", "core.hooksPath=/dev/null", "-c", "core.attributesFile=/dev/null",
         "-c", "user.name=Taskflow", "-c", "user.email=taskflow@localhost",
         "-C", str(root), *args],
        input=input, capture_output=True, check=True, env=env, timeout=timeout,
    ).stdout


def relative_path(name):
    path = PurePosixPath(name)
    if path.is_absolute() or not path.parts or str(path) != name or any(
        part in {"..", ".git"} for part in path.parts
    ) or any(ord(character) < 32 for character in name):
        raise ValueError(f"unsafe case path: {name!r}")
    return Path(*path.parts)


def confined_path(root, name):
    path = relative_path(name)
    parent = root
    for component in path.parts[:-1]:
        parent /= component
        if parent.is_symlink():
            raise ValueError(f"case path uses a symlink parent: {name}")
    return root / path


def metadata(path):
    info = path.lstat()
    if stat.S_ISLNK(info.st_mode):
        return ("symlink", os.readlink(path))
    if stat.S_ISREG(info.st_mode) and info.st_nlink == 1:
        with path.open("rb") as stream:
            return ("file", bool(info.st_mode & 0o111), hashlib.file_digest(stream, "sha256").hexdigest())
    raise ValueError(f"unsupported case file type or linked inode: {path}")


def copy(source, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target, follow_symlinks=False)


def stage(lane, sandbox, task, *, limits=None, stop=None):
    def remaining():
        wall = limits.seconds_left() if limits is not None else 60
        if wall <= 0 or (stop is not None and stop.is_set()):
            raise TimeoutError("Taskflow interrupted while staging sandbox workspace")
        return min(wall, 60)

    tracked = git(lane, "ls-files", "--cached", "-z", timeout=remaining()).split(b"\0")
    refs = sandbox.root / "refs"
    refs.mkdir()
    external = {entry["lane_path"]: entry["sha256"] for entry in task.get("external_readonly_inputs") or ()}
    baseline = {}
    for raw in tracked:
        remaining()
        if not raw:
            continue
        name = os.fsdecode(raw)
        path = confined_path(lane, name)
        if name.startswith(".taskflow-refs/") or name in external:
            raise ValueError(f"read-only input overlaps tracked source: {name}")
        if not path.exists() and not path.is_symlink():
            continue
        baseline[name] = metadata(path)
        copy(path, sandbox.workspace / name)
    for item in task.get("refs") or ():
        repo = item["repo"] + (f"@{item['rev']}" if item.get("rev") else "")
        name = f"{repo}/{item['path']}"
        source = confined_path(lane, f".taskflow-refs/{name}")
        if metadata(source)[0] != "file":
            raise ValueError(f"invalid reference input: {name}")
        copy(source, refs / relative_path(name))
    for name, digest in sorted(external.items()):
        source = confined_path(lane, name)
        location = relative_path(name).relative_to(".taskflow-refs")
        destination = refs / location
        if destination.exists() or metadata(source)[0] != "file":
            raise ValueError(f"invalid external input: {name}")
        copy(source, destination)
        if metadata(destination)[2] != digest:
            raise ValueError(f"external input digest changed: {name}")
    sandbox.refs = refs if any(refs.iterdir()) else None
    git(sandbox.workspace, "init", "-q", "--template=", timeout=remaining())
    # OpenCode assigns project identity from the Git root commit. This constant
    # empty commit keeps /case stable when a correction is regenerated.
    git(sandbox.workspace, "commit", "-qm", "Taskflow isolated project", "--allow-empty",
        timeout=remaining(), commit_date="2000-01-01T00:00:00Z")
    names = b"".join(os.fsencode(name) + b"\0" for name in baseline)
    if names:
        git(sandbox.workspace, "add", "-f", "--pathspec-from-file=-", "--pathspec-file-nul", input=names, timeout=remaining())
    git(sandbox.workspace, "commit", "-qm", "Taskflow isolated baseline", "--allow-empty", timeout=remaining())
    return baseline, external


def changed_files(work, baseline, external):
    """Ignore only known runtime caches. Host Git never reads worker Git metadata."""
    observed = {}
    for directory, dirs, names in os.walk(work, followlinks=False):
        parent = Path(directory)
        if parent == work:
            dirs[:] = [name for name in dirs if name not in (".git", ".taskflow-refs")]
            names = [name for name in names if name not in (".git", ".taskflow-refs")]
        for name in dirs.copy():
            if (parent / name).is_symlink():
                dirs.remove(name)
                names.append(name)
        for name in names:
            source = parent / name
            key = source.relative_to(work).as_posix()
            relative_path(key)
            if key in external:
                continue
            if key not in baseline and (
                (source.parent.name == "__pycache__" and source.suffix == ".pyc")
                or (".pytest_cache" in source.relative_to(work).parts[:-1] and source.name in {
                    ".gitignore", "CACHEDIR.TAG", "README.md", "lastfailed", "nodeids", "stepwise",
                })
            ):
                continue
            info = metadata(source)
            if info[0] == "symlink" and baseline.get(key) != info:
                raise ValueError(f"candidate created or changed symlink: {key}")
            observed[key] = info
    return {name: observed.get(name) for name in sorted(baseline.keys() | observed.keys())
            if baseline.get(name) != observed.get(name)}


def candidate_patch(lane, work, baseline, changes, *, exact=False):
    """Materialize a patch in a separate Git workspace without writing to the lane."""
    import tempfile

    if not changes:
        return b""
    with tempfile.TemporaryDirectory(prefix="patch-", dir=work.parent) as directory:
        clean = Path(directory)
        git(clean, "init", "-q", "--template=")
        for name in changes:
            source = confined_path(lane, name)
            before = metadata(source) if source.exists() or source.is_symlink() else None
            if before != baseline.get(name):
                raise ValueError(f"lane changed during sandbox run: {name}")
            if before:
                target = confined_path(clean, name)
                copy(source, target)
                if metadata(target) != before:
                    raise ValueError(f"lane bytes changed during transfer: {name}")
        git(clean, "add", "-f", "--all")
        if exact:
            _check_staged_bytes(clean, {name: baseline.get(name) for name in changes})
        git(clean, "commit", "-qm", "Independent candidate baseline", "--allow-empty")
        for name, info in changes.items():
            target = confined_path(clean, name)
            if info is None:
                target.unlink()
            else:
                if target.is_symlink():
                    target.unlink()
                copy(confined_path(work, name), target)
                if metadata(target) != info:
                    raise ValueError(f"candidate bytes changed during transfer: {name}")
        git(clean, "add", "-f", "--all")
        if exact:
            _check_staged_bytes(clean, changes)
        return git(clean, "diff", "--no-ext-diff", "--no-textconv", "--cached", "--binary", "HEAD", "--")


def _check_staged_bytes(clean, states):
    for name, info in states.items():
        if info is None:
            continue
        mode = b"100755" if info[1] else b"100644"
        entry = git(clean, "ls-files", "-s", "--", name).split(maxsplit=1)
        if (entry[:1] != [mode] or info[0] != "file"
                or hashlib.sha256(git(clean, "show", f":{name}")).hexdigest() != info[2]):
            raise ValueError(f"Git staging changed candidate bytes or mode: {name}")


def publish(lane, work, baseline, changes, artifact):
    """Materialize a trusted patch, then apply all changes together to the lane."""
    patch = candidate_patch(lane, work, baseline, changes)
    if patch:
        artifact.write_bytes(patch)
        git(lane, "apply", "--binary", "--whitespace=nowarn", "-", input=patch)
