import os
import shlex
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/build/build_cpu_dev.sh"


@pytest.fixture
def src(tmp_path):
    root = tmp_path / "llama worktree"
    root.mkdir()
    subprocess.run(["git", "-C", str(root), "init", "--quiet"], check=True)
    subprocess.run(["git", "-C", str(root), "config", "user.email", "test@example.invalid"], check=True)
    subprocess.run(["git", "-C", str(root), "config", "user.name", "Test"], check=True)
    (root / "README.md").write_text("fixture\n")
    subprocess.run(["git", "-C", str(root), "add", "README.md"], check=True)
    subprocess.run(["git", "-C", str(root), "commit", "-qm", "fixture"], check=True)
    return root


def run_dev(args, *, env=None):
    full = os.environ.copy()
    full.pop("DEV_SRC", None)
    full.pop("DEV_BUILD_DIR", None)
    full.pop("PREV_UI_DIST", None)
    full.pop("CCACHE_DIR", None)
    if env:
        full.update(env)
    return subprocess.run(
        ["bash", str(SCRIPT), *args],
        check=False, env=full, capture_output=True, text=True,
    )


def test_shell_syntax():
    subprocess.run(["bash", "-n", str(SCRIPT)], check=True)


def test_dry_run_ninja_ccache_and_ui_off(src, tmp_path):
    out = tmp_path / "build-dev"
    result = run_dev(["--src", str(src), "--build-dir", str(out), "--jobs", "8", "--dry-run"])
    assert result.returncode == 0, result.stderr
    lines = result.stdout.splitlines()
    header = next(i for i, line in enumerate(lines) if line.startswith("CCACHE_DIR="))
    assert "CCACHE_NOHASHDIR=1" in lines[header]
    configure = shlex.split(lines[header + 1])
    build = shlex.split(lines[header + 2])
    assert configure[configure.index("-G") + 1] == "Ninja"
    assert "-DGGML_CCACHE=ON" in configure
    assert "-DLLAMA_BUILD_UI=OFF" in configure
    assert "-DLLAMA_USE_PREBUILT_UI=OFF" in configure
    assert "-DGGML_HIP=OFF" in configure
    assert "-fuse-ld=lld" not in " ".join(configure)
    # Sibling build dir -> rc workspace relative map is `../llama worktree`.
    assert any(a.startswith("-DCMAKE_C_FLAGS=") and "-ffile-prefix-map=../llama worktree=." in a
               for a in configure)
    assert build[0] == "cmake"
    assert build[-4:] == ["--build", str(out), "-j", "8"]


def test_dry_run_pinned_ui_and_lld(src, tmp_path):
    out = src / "build-dev"
    previous = tmp_path / "ui-dist"
    previous.mkdir()
    (previous / "index.html").write_text("pinned")
    result = run_dev([
        "--src", str(src), "--build-dir", str(out),
        "--prev-ui-dist", str(previous), "--lld", "--dry-run",
    ])
    assert result.returncode == 0, result.stderr
    lines = result.stdout.splitlines()
    assert lines[0].startswith("Replace UI dist ")
    header = next(i for i, line in enumerate(lines) if line.startswith("CCACHE_DIR="))
    configure = shlex.split(lines[header + 1])
    assert "-DLLAMA_BUILD_UI=OFF" not in configure
    assert "-DCMAKE_EXE_LINKER_FLAGS=-fuse-ld=lld" in configure
    # Build dir inside the worktree -> relative source map is `..`.
    assert any(a.startswith("-DCMAKE_C_FLAGS=") and "-ffile-prefix-map=..=." in a
               for a in configure)
