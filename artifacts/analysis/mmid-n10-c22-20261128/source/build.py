#!/usr/bin/python3
"""Rebuild ratified C22's tool/library configuration with the isolated N10 commit."""
import hashlib
import json
import os
from pathlib import Path
import subprocess as sp
import time

BUILD_ROOT = Path("/mnt/raid0/llm/kernels/builds")
SRC = Path("/mnt/raid0/llm/llama-worktrees/c22-n10-20261128")
RUST = Path("/mnt/raid0/llm/kernels/inputs/llguidance-v1.0.1-d795912")
HERE = Path(__file__).parent
VERIFY = Path("/workspace/repos/epyc-inference-research/scripts/utils/verify_ggml_linkage.sh")
COMMIT = "21dee95ae1136f2e797dba329c52358e511991e2"
TOOLS = ("llama-perplexity", "llama-bench", "test-backend-ops", "llama-server")

def git(*args):
    return sp.check_output(["git", "-C", str(SRC), *args], text=True).strip()

def digest(path):
    with path.open("rb") as src:
        return hashlib.file_digest(src, "sha256").hexdigest()

assert git("rev-parse", "HEAD") == COMMIT
assert not git("status", "--porcelain")
assert git("rev-parse", "HEAD^") == "b1e1864cb6e9f8a012b0be422e6c72ab477ded62"
assert git("rev-parse", "HEAD^^{tree}") == "260f90a4b83e1d113761b2302caeec32fb501333"
build_env = {**os.environ, "PATH": f"{RUST}/rust-1.99.1/bin:{os.environ['PATH']}",
             "CARGO_HOME": str(HERE / "cargo-home"), "LD_LIBRARY_PATH": "/opt/rocm/lib"}
jobs = len(os.sched_getaffinity(0))
assert jobs >= 8, jobs

for variant in ("gpu", "cpu"):
    t0 = time.monotonic()
    anchor = BUILD_ROOT / f"{variant}-20261126-ce6fcbbde-c22-composite"
    base = json.loads((anchor / "BUILD-IDENTITY.json").read_text())
    assert base["source_tree"] == git("rev-parse", "HEAD^^{tree}")
    dest = BUILD_ROOT / f"{variant}-20261128-21dee95ae-c22-n10"
    dest.mkdir(exist_ok=True)
    argv = [arg.replace(base["source"], str(SRC)).replace(str(anchor), str(dest))
            for arg in base["configure_argv"]]
    (HERE / f"{variant}-configure-argv.json").write_text(json.dumps(argv, indent=2) + "\n")
    with (HERE / f"{variant}-configure.log").open("wb") as log:
        sp.run(argv, stdout=log, stderr=sp.STDOUT, env=build_env, check=True)
    with (HERE / f"{variant}-build.log").open("wb") as log:
        sp.run(["/usr/bin/cmake", "--build", str(dest), "--parallel", str(jobs), "--target", *TOOLS],
               stdout=log, stderr=sp.STDOUT, env=build_env, check=True)
    tool_env = {**build_env, "LD_LIBRARY_PATH": f"{dest}/bin:/opt/rocm/lib", "HIP_VISIBLE_DEVICES": "-1"}
    for tool in TOOLS:
        with (HERE / f"{variant}-linkage-{tool}.log").open("wb") as log:
            sp.run(["/bin/bash", str(VERIFY), str(dest / "bin" / tool), str(dest / "bin")],
                   stdout=log, stderr=sp.STDOUT, env=tool_env, check=True)
    if variant == "gpu":
        hip = (dest / "bin/libggml-hip.so").read_bytes()
        assert b"mm_ids_helperILi10EE" in hip and b"GGML_HIP_MMID_READLANE" not in hip
    lib_files = [path for path in (dest / "bin").glob("*.so*") if not path.is_symlink()]
    keep = sorted({*lib_files, *(dest / "bin" / tool for tool in TOOLS)})
    (dest / "SHA256SUMS").write_text("".join(f"{digest(path)}  {path.relative_to(dest)}\n" for path in keep))
    identity = {
        "schema": base["schema"], "kind": variant, "output": str(dest), "source": str(SRC),
        "built_by": "codexni", "built_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "build_s": time.monotonic() - t0, "source_sha": COMMIT, "source_tree": git("rev-parse", "HEAD^{tree}"),
        "parent": git("rev-parse", "HEAD^"), "branch": git("branch", "--show-current"),
        "keep_list": [str(path.relative_to(dest)) for path in keep], "configure_argv": argv,
        "ratified_anchor": {"identity_sha256": digest(anchor / "BUILD-IDENTITY.json"),
                             "source_sha": base["source_sha"], "source_tree": base["source_tree"]},
    }
    (dest / "BUILD-IDENTITY.json").write_text(json.dumps(identity, indent=2) + "\n")
    version = sp.check_output([str(dest / "bin/llama-server"), "--version"], env=tool_env, text=True, stderr=sp.STDOUT)
    assert COMMIT[:9] in version, version
    (dest / "VERSION.txt").write_text(version)
    (dest / "PROVENANCE.md").write_text(f"C22 b1e1864cb plus N10 and its operator tests at {COMMIT}. See BUILD-IDENTITY.json and SHA256SUMS.\n")
    (dest / "BUILD-OK.json").write_text(json.dumps({"ok": True, "source_sha": COMMIT, "build_identity_sha256": digest(dest / "BUILD-IDENTITY.json")}) + "\n")
    print(f"BUILD_OK {variant} {dest} {identity['build_s']:.1f}s", flush=True)
