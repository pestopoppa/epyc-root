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
    llg_src = tmp_path / "llguidance-fixture/src"
    llg_src.mkdir(parents=True)
    (llg_src / "Cargo.toml").write_text("[package]\nname = 'llguidance'\n")
    calls = tmp_path / "calls"
    env = os.environ.copy()
    env.pop("PREV_CHAMPION_UI_DIST", None)
    env.update(
        FOLD_SRC=str(src),
        FOLD_BUILD_DIR=str(out),
        FOLD_BUILD_CPUS="24-27",
        FOLD_JOBS="2",
        FOLD_LLGUIDANCE_DIR=str(llg_src),
        FOLD_TEST_CALLS=str(calls),
        PATH=f"{stub_bin}:{env['PATH']}",
    )
    return src, out, calls, env


def run_recipe(fold, *args):
    return subprocess.run([RECIPE, *args], check=False, env=fold[3], capture_output=True, text=True)


SHIM = RECIPE.parents[1] / "kernel_build/build_store.sh"


def test_shell_syntax():
    subprocess.run(["bash", "-n", RECIPE], check=True)
    subprocess.run(["bash", "-n", SHIM], check=True)


def test_shim_delegates_to_canonical():
    text = SHIM.read_text()
    assert 'exec "$(cd "$(dirname "$0")/.." && pwd)/build/build_store.sh" "$@"' in text
    assert os.access(SHIM, os.X_OK)


def dry(fold, script, *args):
    result = subprocess.run(
        [script, "--dry-run", *args], check=False, env=fold[3], capture_output=True, text=True
    )
    assert result.returncode == 0, result.stderr
    return result.stdout.splitlines()


@pytest.mark.parametrize("script", [RECIPE, SHIM])
def test_cli_flags_override_env(fold, script, tmp_path):
    src, _, calls, env = fold
    env.pop("FOLD_SRC")
    env.pop("FOLD_BUILD_DIR")
    cli_out = tmp_path / "cli out"
    previous = tmp_path / "prev"
    previous.mkdir()
    lines = dry(
        fold, script, "--src", str(src), "--build-dir", str(cli_out), "--cpuset", "20-23",
        "--jobs", "3", "--prev-ui-dist", str(previous), "cpu",
    )
    configure = shlex.split(lines[1])
    assert configure[7] == "20-23"
    assert configure[8:13] == ["cmake", "-S", str(src), "-B", str(cli_out)]
    assert shlex.split(lines[2])[-1] == "-j3"
    assert not calls.exists() and not cli_out.exists()


@pytest.mark.parametrize("script", [RECIPE, SHIM])
def test_out_alias_and_origin_rpath(fold, script, tmp_path):
    _, _, _, env = fold
    out = tmp_path / "alias"
    previous = tmp_path / "previous"
    previous.mkdir()
    env["PREV_CHAMPION_UI_DIST"] = str(previous)
    lines = dry(fold, script, "--out", str(out), "gpu")
    configure = shlex.split(next(line for line in lines if " -S " in line))
    assert str(out) in configure
    assert "-DCMAKE_INSTALL_RPATH=$ORIGIN;/opt/rocm/lib" in configure
    assert any(a.startswith("-DCMAKE_HIP_FLAGS=-ffile-prefix-map=") for a in configure)


@pytest.mark.parametrize("script", [RECIPE, SHIM])
def test_dirty_fails_closed_via_each_entry(fold, script):
    src, out, calls, env = fold
    (src / "untracked.txt").write_text("dirty")
    result = subprocess.run([script, "cpu"], check=False, env=env, capture_output=True, text=True)
    assert result.returncode != 0 and "dirty" in result.stderr
    assert not calls.exists() and not out.exists()


def test_bad_flags_rejected(fold):
    for args in (["--jobs", "x", "cpu"], ["--bogus", "cpu"], ["cpu", "gpu"], ["--cpuset"]):
        result = run_recipe(fold, *args)
        assert result.returncode != 0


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
    prefix_flags = (
        f"-ffile-prefix-map={src}=. -fmacro-prefix-map={src}=. -fdebug-prefix-map={src}=."
    )
    for language in ("C", "CXX"):
        assert f"-DCMAKE_{language}_FLAGS={prefix_flags}" in configure
    hip_flags = [arg for arg in configure if arg.startswith("-DCMAKE_HIP_FLAGS=")]
    assert hip_flags == ([f"-DCMAKE_HIP_FLAGS={prefix_flags}"] if target == "gpu" else [])
    rpath = "$ORIGIN;/opt/rocm/lib" if target == "gpu" else "$ORIGIN"
    assert f"-DCMAKE_INSTALL_RPATH={rpath}" in configure
    assert "-DCMAKE_BUILD_RPATH_USE_ORIGIN=ON" in configure
    assert "-DCMAKE_BUILD_WITH_INSTALL_RPATH=ON" in configure
    assert "-DLLAMA_BUILD_TESTS=OFF" in configure
    assert "-DLLAMA_BUILD_EXAMPLES=ON" in configure
    assert "-DGGML_CCACHE=OFF" in configure
    if target == "cpu":
        assert configure[configure.index("-G") + 1] == "Ninja"
    else:
        assert "-G" not in configure
    assert "-DLLAMA_LLGUIDANCE=ON" in configure
    assert f"-DLLAMA_LLGUIDANCE_SOURCE_DIR={env['FOLD_LLGUIDANCE_DIR']}" in configure
    assert ("-DGGML_IQK_FLASH_ATTENTION=ON" in configure) == (target == "cpu")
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


@pytest.mark.parametrize("args", [("cpu",), ("--dry-run", "cpu"), ("gpu",), ("--dry-run", "gpu")])
def test_missing_prev_ui_dist_fails_closed(fold, args):
    _, out, calls, _ = fold
    result = run_recipe(fold, *args)

    assert result.returncode != 0
    assert "--prev-ui-dist" in result.stderr
    assert not calls.exists()
    assert not out.exists()


def test_llguidance_dir_cli_override_accepts_bundle_root(fold, tmp_path):
    _, _, _, env = fold
    previous = tmp_path / "prev-ui"
    previous.mkdir()
    env["PREV_CHAMPION_UI_DIST"] = str(previous)
    bundle = tmp_path / "custom-llg"
    (bundle / "src").mkdir(parents=True)
    (bundle / "src/Cargo.toml").write_text("[package]\nname = 'llguidance'\n")
    lines = dry(fold, RECIPE, "--llguidance-dir", str(bundle), "cpu")
    configure = shlex.split(next(line for line in lines if " -S " in line))
    assert "-DLLAMA_LLGUIDANCE=ON" in configure
    assert f"-DLLAMA_LLGUIDANCE_SOURCE_DIR={bundle / 'src'}" in configure


@pytest.mark.parametrize("args", [("cpu",), ("--dry-run", "gpu")])
def test_missing_llguidance_fails_closed(fold, tmp_path, args):
    _, out, calls, env = fold
    previous = tmp_path / "prev-ui"
    previous.mkdir()
    env["PREV_CHAMPION_UI_DIST"] = str(previous)
    result = run_recipe(fold, "--llguidance-dir", str(tmp_path / "absent"), *args)
    assert result.returncode != 0
    assert "llguidance" in result.stderr
    assert not calls.exists()
    assert not out.exists()


def test_missing_src_fails_closed(fold):
    _, out, calls, env = fold
    env.pop("FOLD_SRC")
    result = run_recipe(fold, "--dry-run", "cpu")
    assert result.returncode != 0
    assert "missing --src" in result.stderr
    assert not calls.exists()
    assert not out.exists()
