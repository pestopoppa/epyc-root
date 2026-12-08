"""Dry-run of the Qwen4 lineup-swap package on a scratch export of the orchestrator base.

The live checkout is only read (``git archive`` of the pinned base HEAD). The export uses the
committed bytes, not the working copy, which may carry uncommitted edits.
"""

from __future__ import annotations

import ast
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tarfile
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "artifacts/operator/stack-change-qwen4-35b-lineup-swap-20261208"
MANIFEST = json.loads((PKG / "manifest.json").read_text())
ORCH = Path(MANIFEST["orchestrator"]["repo"])
BASE = MANIFEST["orchestrator"]["base_head"]
FILES = MANIFEST["orchestrator"]["files"]
APPLY = PKG / "patches/apply_qwen4_lineup_swap.patch"
ROLLBACK = PKG / "patches/rollback_qwen4_lineup_swap.patch"
VENV_PY = ORCH / ".venv/bin/python"

pytestmark = pytest.mark.skipif(not (ORCH / ".git").exists(), reason="orchestrator checkout absent")


def _git(cwd: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-c", "safe.directory=*", *args], cwd=cwd, capture_output=True, check=True
    )


def _skip_external_links(member: tarfile.TarInfo, dest: str) -> tarfile.TarInfo | None:
    """The ``data`` filter, dropping (not following) tracked symlinks that leave the export."""
    try:
        return tarfile.data_filter(member, dest)
    except (tarfile.AbsoluteLinkError, tarfile.LinkOutsideDestinationError):
        return None


def _export(dest: Path) -> None:
    blob = _git(ORCH, "archive", BASE).stdout
    with tarfile.open(fileobj=io.BytesIO(blob)) as tar:
        tar.extractall(dest, filter=_skip_external_links)
    _git(dest, "init", "-q")  # keeps `git apply` from discovering an enclosing repository


def _hashes(tree: Path) -> dict[str, str]:
    return {f: hashlib.sha256((tree / f).read_bytes()).hexdigest() for f in FILES}


def _run(tree: Path, script: str) -> subprocess.CompletedProcess:
    python = str(VENV_PY) if VENV_PY.exists() else sys.executable
    env = {**os.environ, "PYTHONPATH": str(tree), "PYTHONDONTWRITEBYTECODE": "1"}
    return subprocess.run(
        [python, script], cwd=tree, env=env, capture_output=True, text=True, timeout=600
    )


@pytest.fixture(scope="module")
def patched(tmp_path_factory) -> Path:
    tree = tmp_path_factory.mktemp("patched")
    _export(tree)
    _git(tree, "apply", str(APPLY))
    return tree


def _yaml(tree: Path, rel: str) -> dict:
    return yaml.safe_load((tree / rel).read_text())


def test_patch_touches_exactly_the_14_files():
    assert len(FILES) == 14
    for patch in (APPLY, ROLLBACK):
        touched = re.findall(r"(?m)^diff --git a/(\S+) b/", patch.read_text())
        assert sorted(touched) == sorted(FILES), patch.name


def test_no_retired_model_references(patched):
    old = MANIFEST["old_model_id"].lower()
    left = {f: (patched / f).read_text().lower().count(old) for f in FILES}
    assert not {f: n for f, n in left.items() if n}


def test_files_parse(patched):
    for rel in FILES:
        text = (patched / rel).read_text()
        if rel.endswith(".py"):
            compile(ast.parse(text), rel, "exec")
        else:
            assert yaml.safe_load(text), rel


def test_frontdoor_points_at_files_on_disk(patched):
    target = MANIFEST["target"]
    row = _yaml(patched, "orchestration/model_registry.yaml")["server_mode"]["frontdoor"]
    assert row["model_role"] == target["catalogue_key"]
    assert row["model_path"] == target["gguf_shards"][0]["path"]
    assert row["draft_model"] == target["mtp_gguf"]["path"]
    for item in [*target["gguf_shards"], target["mtp_gguf"]]:
        path = Path(item["path"])
        if path.parent.exists():
            assert path.stat().st_size == item["bytes"], path


def test_orchestrator_validators(patched):
    # The role enums are derived; the package's swap steps regenerate them after applying.
    for script in (
        "scripts/registry/sync_procedure_role_enums.py",
        "scripts/validate/check_shared_with_derivations.py",
        "scripts/validate/default_template_topology_parity.py",
        "scripts/validate/stack_change_guard.py",
    ):
        proc = _run(patched, script)
        assert proc.returncode == 0, f"{script}\n{proc.stdout[-3000:]}\n{proc.stderr[-3000:]}"


def test_citations_are_p3_only(patched):
    receipts = MANIFEST["p3_receipts"].values()
    allowed = {f"repos/{MANIFEST['receipts_repo']}/{r['path']}@{r['commit']}" for r in receipts}
    names = {Path(r["path"]).name for r in receipts}
    new_id = MANIFEST["target"]["model_id"]

    ceilings = _yaml(patched, "orchestration/autopilot_speed_ceilings.yaml")
    entries = [v[new_id] for v in ceilings.values() if isinstance(v, dict) and new_id in v]
    assert len(entries) == 2
    for entry in entries:
        cited = {c.strip() for c in entry["source_artifact"].split(";")}
        assert cited and cited <= allowed
        assert entry["ceiling_tps"] == pytest.approx(entry["roofline_tps"] * entry["slots"] * 1.1)

    bench = _yaml(patched, "orchestration/public_benchmarks.yaml")["models"][new_id]
    assert bench["benchmarks"] == {} and "local_benchmarks" not in bench

    for rel in (
        "orchestration/public_benchmarks.yaml",
        "orchestration/gpu_shadow_lane_np_ceiling.yaml",
        "orchestration/model_registry.yaml",
    ):
        added = "\n".join(
            line for line in _added_lines(rel) if "qwen4" in line.lower() and "data/" in line
        )
        for cited in re.findall(r"repos/[^\s;'\]]+@[0-9a-f]+", added):
            assert cited in allowed, f"{rel}: {cited}"

    admission = (patched / "src/routing/gpu_concurrency_admission.py").read_text()
    surface = admission[admission.index("frontdoor_mi210_vram = GpuServingSurface(") :]
    surface = surface[: surface.index("cpu_fallback_role")]
    sources = re.findall(r'"(QWEN4[^":]*):([^"]+)"', surface)
    assert sources and "WAVE8" not in surface
    assert all(box == MANIFEST["box"].replace("LINEUP-SWAP-PACKAGE-1", "MI210-CPU-BRINGUP-AND-KLD-1")
               and name in names for box, name in sources)


def _added_lines(rel: str) -> list[str]:
    section = APPLY.read_text().split(f"diff --git a/{rel} b/{rel}\n", 1)[1]
    section = section.split("\ndiff --git ", 1)[0]
    return [line[1:] for line in section.splitlines() if line.startswith("+")]


def test_manifest_numbers_match_receipts():
    repo = ORCH.parent / MANIFEST["receipts_repo"]
    if not (repo / ".git").exists():
        pytest.skip("research checkout absent")

    def load(name: str) -> dict:
        ref = MANIFEST["p3_receipts"][name]
        return json.loads(_git(repo, "show", f"{ref['commit']}:{ref['path']}").stdout)

    cpu, want = load("cpu_matrix"), MANIFEST["p3_measurements"]["cpu"]
    assert cpu["qwen4_mtp_depth_sweep_48t"]["d3"]["tg_tps"] == want["mtp_d3_tg_tps"]
    assert cpu["concurrency_d1k_48t"]["qwen4_np4"]["agg_ts"] == want["np4_d1k_agg_tg_tps"]
    gpu = MANIFEST["p3_measurements"]["mi210"]
    for key, name in (("d1k", "mi210_d1k_matrix"), ("d32k", "mi210_d32k_matrix")):
        for cell in load(name)["matrix"]:
            rates = [r["sum_slot_tg_tps"] for r in cell["replicates"]]
            assert gpu[key][f"np{cell['np']}_sum"] == pytest.approx(
                sum(rates) / len(rates), abs=0.01
            )
    summary = load("mi210_d1k_summary_and_mtp")["p3_server_d1k"]
    assert summary["qwen4_mtp_d2"] == gpu["d1k"]["mtp_d2_tg_tps"]


def test_template_pin(patched):
    sys.path.insert(0, str(ROOT))
    from scripts.utils.qwen4_token_parser_gate import (
        SANITIZED_QWEN4_TEMPLATE_SHA256,
        verify_served_template_pin,
    )

    assert MANIFEST["template"]["sha256"] == SANITIZED_QWEN4_TEMPLATE_SHA256
    verify_served_template_pin((PKG / MANIFEST["template"]["package_copy"]).read_bytes())
    row = _yaml(patched, "orchestration/model_registry.yaml")["server_mode"]["frontdoor"]
    assert row["chat_template"]["served_template_sha256"] == SANITIZED_QWEN4_TEMPLATE_SHA256
    assert row["chat_template_file"] == MANIFEST["template"]["install_path"]


def test_rollback_is_byte_identical(tmp_path):
    _export(tmp_path)
    before = _hashes(tmp_path)
    _git(tmp_path, "apply", str(APPLY))
    after = _hashes(tmp_path)
    assert all(before[f] != after[f] for f in FILES)
    _git(tmp_path, "apply", str(ROLLBACK))
    assert _hashes(tmp_path) == before
