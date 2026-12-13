from __future__ import annotations

import hashlib
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/session/verify_llama_cpp.sh"


def run_function(command: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["bash", "-c", f"source {SCRIPT!s}; {command}"],
        check=False,
        capture_output=True,
        text=True,
    )


def init_repo(path: Path) -> str:
    subprocess.run(["git", "init", "-q", "-b", "production-test", path], check=True)
    subprocess.run(["git", "-C", path, "config", "user.email", "test@example.invalid"], check=True)
    subprocess.run(["git", "-C", path, "config", "user.name", "Test"], check=True)
    (path / "tracked").write_text("clean\n", encoding="ascii")
    subprocess.run(["git", "-C", path, "add", "tracked"], check=True)
    subprocess.run(["git", "-C", path, "commit", "-q", "-m", "fixture"], check=True)
    return subprocess.run(
        ["git", "-C", path, "rev-parse", "HEAD"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


def test_commit_and_tracked_state_fail_closed(tmp_path: Path) -> None:
    head = init_repo(tmp_path)
    assert run_function(
        f"verify_branch {tmp_path} production-test fixture"
    ).returncode == 0
    assert run_function(
        f"verify_branch {tmp_path} production-wrong fixture"
    ).returncode == 1
    assert run_function(f"verify_commit {tmp_path} {head} fixture").returncode == 0
    assert run_function(f"verify_commit {tmp_path} {'0' * 40} fixture").returncode == 1
    assert run_function(f"verify_tracked_state {tmp_path} fixture").returncode == 0

    (tmp_path / "tracked").write_text("dirty\n", encoding="ascii")
    assert run_function(f"verify_tracked_state {tmp_path} fixture").returncode == 1


def test_server_identity_checks_hash_and_version(tmp_path: Path) -> None:
    server = tmp_path / "llama-server"
    server.write_text("#!/bin/bash\nprintf '%s\\n' 'version: 42 (abcdef123)'\n", encoding="ascii")
    server.chmod(0o755)
    digest = hashlib.sha256(server.read_bytes()).hexdigest()

    good = run_function(
        f"check_server_identity {server} {digest} 'version: 42 (abcdef123)' fixture"
    )
    assert good.returncode == 0, good.stdout + good.stderr
    assert run_function(
        f"check_server_identity {server} {'0' * 64} 'version: 42 (abcdef123)' fixture"
    ).returncode == 1
    assert run_function(
        f"check_server_identity {server} {digest} 'version: 43 (abcdef123)' fixture"
    ).returncode == 1


def iqk_env(tmp_path: Path, symbols: list[str], libs: bool = True) -> tuple[Path, str]:
    """Synthetic bin dir + nm shim: prints `<addr> T <sym>` per symbol."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    if libs:
        (bin_dir / "libggml-cpu.so").write_text("x", encoding="ascii")
    shim_dir = tmp_path / "shim"
    shim_dir.mkdir()
    lines = "".join(f"0000000000251b00 T {s}\n" for s in symbols)
    nm = shim_dir / "nm"
    nm.write_text(f"#!/bin/bash\nprintf '%s' '{lines}'\n", encoding="ascii")
    nm.chmod(0o755)
    return bin_dir, f"{shim_dir}:{os.environ['PATH']}"


def run_iqk(tmp_path: Path, symbols: list[str], libs: bool = True) -> subprocess.CompletedProcess[str]:
    bin_dir, path = iqk_env(tmp_path, symbols, libs)
    return subprocess.run(
        ["bash", "-c", f"source {SCRIPT!s}; check_cpu_iqk_symbols {bin_dir} fixture"],
        check=False,
        capture_output=True,
        text=True,
        env={**os.environ, "PATH": path},
    )


def test_iqk_symbols_pass(tmp_path: Path) -> None:
    r = run_iqk(tmp_path, ["iqk_flash_attn_noalibi", "iqk_fused_delta_net"])
    assert r.returncode == 0, r.stdout + r.stderr


def test_iqk_missing_flash_attn_fails(tmp_path: Path) -> None:
    r = run_iqk(tmp_path, ["iqk_fused_delta_net"])
    assert r.returncode == 1
    assert "iqk_flash_attn_noalibi" in r.stdout
    assert "-DGGML_IQK_FLASH_ATTENTION=ON" in r.stdout


def test_iqk_missing_delta_net_fails(tmp_path: Path) -> None:
    r = run_iqk(tmp_path, ["iqk_flash_attn_noalibi", "iqk_flash_attn_noalibi_extra"])
    assert r.returncode == 1
    assert "iqk_fused_delta_net" in r.stdout


def test_iqk_no_binaries_fails(tmp_path: Path) -> None:
    r = run_iqk(tmp_path, ["iqk_flash_attn_noalibi", "iqk_fused_delta_net"], libs=False)
    assert r.returncode == 1


LLG_SYM = "_RINvMs0_NtCs74S87camR4g_7toktrie7toktree7TokTrie14add_bias_inner10llguidance"


def run_llg(
    tmp_path: Path, *, blob: str = "ok", symbols: list[str] | None = None, libs: bool = True
) -> subprocess.CompletedProcess[str]:
    bin_dir, path = iqk_env(tmp_path, ["llama_sampler_init_llg"] if symbols is None else symbols, libs=False)
    if libs:
        (bin_dir / "libllama-common.so").write_text(blob, encoding="ascii")
    return subprocess.run(
        ["bash", "-c", f"source {SCRIPT!s}; check_llguidance_support {bin_dir} fixture"],
        check=False,
        capture_output=True,
        text=True,
        env={**os.environ, "PATH": path},
    )


def test_llguidance_pass(tmp_path: Path) -> None:
    r = run_llg(tmp_path, symbols=[LLG_SYM])
    assert r.returncode == 0, r.stdout + r.stderr
    assert "llguidance support enabled" in r.stdout


def test_llguidance_stub_string_fails(tmp_path: Path) -> None:
    r = run_llg(tmp_path, blob="xx no llguidance support xx", symbols=[LLG_SYM])
    assert r.returncode == 1
    assert "-DLLAMA_LLGUIDANCE=ON" in r.stdout


def test_llguidance_symbol_absent_fails(tmp_path: Path) -> None:
    r = run_llg(tmp_path, symbols=["llama_sampler_init_llg"])
    assert r.returncode == 1
    assert "-DLLAMA_LLGUIDANCE=ON" in r.stdout


def test_llguidance_no_binaries_fails(tmp_path: Path) -> None:
    r = run_llg(tmp_path, symbols=[LLG_SYM], libs=False)
    assert r.returncode == 1
