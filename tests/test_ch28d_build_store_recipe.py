import os
import shlex
import subprocess
from pathlib import Path

import pytest

RECIPE = Path(__file__).resolve().parents[1] / "scripts/build/build_store.sh"


@pytest.fixture
def fold(tmp_path):
    src = tmp_path / "source with spaces"
    src.mkdir()

    def git(*args, input=None):
        return subprocess.check_output(
            ["git", "-C", str(src), *args], input=input, text=True
        ).strip()

    git("init", "--quiet")
    tree = git("mktree", input="")
    head = git(
        "hash-object", "-w", "-t", "commit", "--stdin",
        input=(
            f"tree {tree}\n"
            "author Test <test@example.invalid> 0 +0000\n"
            "committer Test <test@example.invalid> 0 +0000\n\n"
            "Empty fixture\n"
        ),
    )
    git("update-ref", "HEAD", head)
    git("config", "core.excludesFile", os.devnull)
    (src / ".git/info/exclude").write_text("/tools/ui/dist/\n")

    out = tmp_path / "output"
    stub_bin = tmp_path / "bin"
    stub_bin.mkdir()
    cmake = stub_bin / "cmake"
    cmake.write_text(
        """#!/bin/bash
set -euo pipefail
printf '%s\n' "$1" >> "$FOLD_TEST_CALLS"
case "$1" in
    -S)
        dist="$2/tools/ui/dist"
        test "$(cat "$dist/assets/app.js")" = champion
        test "$(cat "$dist/.stamp")" = pinned
        test ! -e "$dist/stale.js"
        mkdir -p "$4/bin"
        ;;
    --build)
        test "$3" = -j2
        printf 'stub\n' > "$2/bin/binary with spaces"
        ;;
    *) exit 99 ;;
esac
"""
    )
    cmake.chmod(0o755)
    calls = tmp_path / "calls"
    env = os.environ.copy()
    env.pop("PREV_CHAMPION_UI_DIST", None)
    env.update(
        FOLD_SRC=str(src),
        FOLD_BUILD_DIR=str(out),
        FOLD_BUILD_CPUS="24-27",
        FOLD_JOBS="2",
        FOLD_TEST_CALLS=str(calls),
        PATH=f"{stub_bin}:{env['PATH']}",
    )
    return src, out, calls, env


def run_recipe(fold, *args):
    return subprocess.run([RECIPE, *args], env=fold[3], capture_output=True, text=True)


def test_shell_syntax():
    subprocess.run(["bash", "-n", RECIPE], check=True)


@pytest.mark.parametrize("target", ["gpu", "cpu"])
def test_dry_run_flags(fold, target):
    src, out, calls, env = fold
    previous = out.parent / "previous"
    previous.mkdir()
    env["PREV_CHAMPION_UI_DIST"] = str(previous)

    result = run_recipe(fold, "--dry-run", target)

    assert result.returncode == 0, result.stderr
    actions = result.stdout.splitlines()
    assert actions[0].startswith("Replace UI dist ")
    configure = shlex.split(actions[1])
    assert configure[:8] == ["nice", "-n", "19", "ionice", "-c3", "taskset", "-c", "24-27"]
    assert configure[8:13] == ["cmake", "-S", str(src), "-B", str(out)]
    prefix_flags = f"-ffile-prefix-map={src}=. -fmacro-prefix-map={src}=."
    for language in ("C", "CXX"):
        assert f"-DCMAKE_{language}_FLAGS={prefix_flags}" in configure
    hip_flags = [arg for arg in configure if arg.startswith("-DCMAKE_HIP_FLAGS=")]
    assert hip_flags == ([f"-DCMAKE_HIP_FLAGS={prefix_flags}"] if target == "gpu" else [])
    rpath = "$ORIGIN;/opt/rocm/lib" if target == "gpu" else "$ORIGIN"
    assert f"-DCMAKE_INSTALL_RPATH={rpath}" in configure
    assert "-DCMAKE_BUILD_RPATH_USE_ORIGIN=ON" in configure
    assert "-DCMAKE_BUILD_WITH_INSTALL_RPATH=ON" in configure
    assert shlex.split(actions[2])[-4:] == ["cmake", "--build", str(out), "-j2"]
    assert not calls.exists()
    assert not out.exists()
    assert not (src / "tools").exists()


def test_ui_pin_replaces_dist_before_configure(fold, tmp_path):
    src, out, calls, env = fold
    dist = src / "tools/ui/dist"
    dist.mkdir(parents=True)
    (dist / "stale.js").write_text("stale")
    previous = tmp_path / "previous dist"
    (previous / "assets").mkdir(parents=True)
    (previous / "assets/app.js").write_text("champion")
    (previous / ".stamp").write_text("pinned")
    env["PREV_CHAMPION_UI_DIST"] = str(previous)

    result = run_recipe(fold, "cpu")

    assert result.returncode == 0, result.stderr
    assert calls.read_text().splitlines() == ["-S", "--build"]
    assert "binary with spaces" in (out / "SHA256SUMS").read_text()


@pytest.mark.parametrize("args", [("cpu",), ("--dry-run", "cpu")])
def test_missing_ui_dist_fails_closed(fold, args):
    src, out, calls, env = fold
    env["PREV_CHAMPION_UI_DIST"] = str(out.parent / "missing")

    result = run_recipe(fold, *args)

    assert result.returncode != 0
    assert "missing UI dist" in result.stderr
    assert not calls.exists()
    assert not (src / "tools").exists()
    assert not out.exists()


def test_dirty_worktree_fails_closed(fold):
    src, out, calls, _ = fold
    (src / "untracked.txt").write_text("dirty")

    result = run_recipe(fold, "cpu")

    assert result.returncode != 0
    assert "dirty" in result.stderr
    assert not calls.exists()
    assert not out.exists()
