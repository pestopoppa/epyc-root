"""Install and verify the qualified OpenCode and CPython 3.12 runtime on shared storage."""

import argparse
import hashlib
import json
import os
import shutil
import tempfile
from pathlib import Path

from .sandbox import EXE_SHA256, sha256

PACKAGES_SHA256 = "b1ab6e439e883a193e2ad54454054fc6192968bfafa4afc42c6027c9eb817f2a"
DEFAULT_ROOT = Path("/mnt/raid0/llm/harness/taskflow")


def _verify_packages(directory: Path) -> None:
    if not directory.is_dir():
        raise FileNotFoundError(f"missing Taskflow Python packages: {directory}")
    files = {}
    for path in directory.rglob("*"):
        if path.is_symlink():
            raise ValueError(f"unexpected symlink in Taskflow dependencies: {path}")
        if path.is_dir():
            continue
        if not path.is_file():
            raise ValueError(f"unexpected special file in Taskflow dependencies: {path}")
        files[path.relative_to(directory).as_posix()] = sha256(path)
    digest = hashlib.sha256(json.dumps(files, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    if digest != PACKAGES_SHA256:
        raise ValueError(f"Taskflow Python package contents do not match the qualified digest: {digest}")


def bundle_path() -> Path:
    root = Path(os.environ.get("TASKFLOW_ASSET_ROOT", DEFAULT_ROOT)).resolve()
    return root / f"opencode-2.2.5-{EXE_SHA256[:12]}-py312-{PACKAGES_SHA256[:12]}"


def asset_paths() -> tuple[Path, Path]:
    """Resolve the durable bundle; Sandbox also verifies the executable before launch."""
    bundle = bundle_path()
    executable = bundle / "opencode"
    if not executable.is_file():
        raise FileNotFoundError(f"Taskflow assets are missing at {bundle}; install with opencode_derived.assets")
    packages = bundle / "python-packages"
    _verify_packages(packages)
    return executable, packages


def install(executable: Path, packages: Path) -> Path:
    """Verify the staged bytes before publishing an immutable, versioned directory."""
    destination = bundle_path()
    destination.parent.mkdir(mode=0o755, parents=True, exist_ok=True)
    if not destination.exists():
        with tempfile.TemporaryDirectory(prefix=".install-", dir=destination.parent) as temp:
            staged = Path(temp) / "bundle"
            staged.mkdir(mode=0o755)
            binary = staged / "opencode"
            shutil.copyfile(executable, binary)
            binary.chmod(0o555)
            if sha256(binary) != EXE_SHA256:
                raise ValueError("OpenCode does not match the qualified executable digest")
            shutil.copytree(packages, staged / "python-packages", symlinks=True)
            _verify_packages(staged / "python-packages")
            try:
                staged.rename(destination)
            except OSError:
                if not destination.is_dir():
                    raise
    active, _ = asset_paths()
    if sha256(active) != EXE_SHA256:
        raise ValueError("installed Taskflow OpenCode digest mismatch")
    return destination


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--executable", type=Path, required=True)
    parser.add_argument("--python-packages", type=Path, required=True)
    args = parser.parse_args()
    print(install(args.executable, args.python_packages))
