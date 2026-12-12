"""LOOP-60 / RESUME-5: CI workflow hygiene + baseline failure-identity checks (offline)."""
import re
import shlex
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT / "repos" / "epyc-inference-research"
ORCH = ROOT / "repos" / "epyc-orchestrator"
BASELINE = ROOT / "research/refactor-audit-2026-10/data/orch_baseline_failing_ids.txt"
ID_RE = re.compile(r"^tests/[\w/.\-]+\.py::[\w\[\]:.\-/ ,=]+$")


def _workflows():
    out = []
    for repo in (ROOT, RESEARCH, ORCH):
        out += sorted((repo / ".github" / "workflows").glob("*.yml"))
    return out


def _on(doc):
    return doc.get("on", doc.get(True))  # PyYAML parses bare `on` as True


@pytest.mark.parametrize("wf", _workflows(), ids=lambda p: f"{p.parent.parent.parent.name}/{p.name}")
def test_workflow_parses_and_push_limited_to_main(wf):
    doc = yaml.safe_load(wf.read_text())
    assert doc.get("jobs"), "no jobs"
    on = _on(doc)
    assert on, "no triggers"
    if isinstance(on, dict) and "push" in on:
        assert (on["push"] or {}).get("branches") == ["main"], "push must be limited to main (branch CI spam)"


@pytest.mark.parametrize("wf", _workflows(), ids=lambda p: f"{p.parent.parent.parent.name}/{p.name}")
def test_pytest_jobs_install_pytest(wf):
    for name, job in yaml.safe_load(wf.read_text())["jobs"].items():
        runs = "\n".join(s.get("run", "") for s in job.get("steps", []))
        if "pytest" in runs:
            assert re.search(r"pip install[^\n]*pytest", runs), f"{wf.name}:{name} runs pytest without installing it"


def test_autokernel_guard_test_paths_exist():
    if not RESEARCH.is_dir():
        pytest.skip("research checkout absent; cross-repo guard paths require it")
    text = (RESEARCH / ".github/workflows/autokernel-guards.yml").read_text()
    paths = set(re.findall(r"scripts/[\w/]+\.py", text))
    assert paths
    assert [p for p in paths if not (RESEARCH / p).is_file()] == []


def test_baseline_failing_ids_are_unique_per_test_id():
    ids = [line.strip() for line in BASELINE.read_text().splitlines() if line.strip()]
    assert len(ids) == len(set(ids)), "duplicate failure identities"
    assert [i for i in ids if not ID_RE.match(i)] == []


RECEIPT = BASELINE.parent / "orch_baseline_reconciled_20261201.json"
_BUCKETS = ("pruned_file_deleted", "outside_collect_scope_file_present", "renamed_or_deselected_file_present")


def reconcile_baseline(ids, collected, file_exists):
    """Partition baseline failure ids by identity (not aggregate count). Deterministic."""
    out = {"retained_collected": [], **{b: [] for b in _BUCKETS}}
    for i in sorted(set(ids)):
        f = i.split("::")[0]
        if i in collected:
            out["retained_collected"].append(i)
        elif not file_exists(f):
            out["pruned_file_deleted"].append(i)
        elif not f.startswith(("tests/unit/", "tests/integration/")):
            out["outside_collect_scope_file_present"].append(i)
        else:
            out["renamed_or_deselected_file_present"].append(i)
    return out


def test_reconcile_helper_partitions_every_identity():
    r = reconcile_baseline(
        ["tests/unit/a.py::t", "tests/unit/b.py::t", "tests/x.py::t", "tests/unit/a.py::gone"],
        {"tests/unit/a.py::t"},
        lambda f: f != "tests/unit/b.py",
    )
    assert r["retained_collected"] == ["tests/unit/a.py::t"]
    assert r["pruned_file_deleted"] == ["tests/unit/b.py::t"]
    assert r["outside_collect_scope_file_present"] == ["tests/x.py::t"]
    assert r["renamed_or_deselected_file_present"] == ["tests/unit/a.py::gone"]


def test_baseline_reconciliation_receipt_matches_baseline_identities():
    import json

    rec = json.loads(RECEIPT.read_text())
    ids = {line.strip() for line in BASELINE.read_text().splitlines() if line.strip()}
    got = [i for b in _BUCKETS for i in rec[b]]
    assert len(got) == len(set(got)), "id in multiple buckets"
    assert set(got) <= ids and len(ids) == rec["baseline_count"]
    c = rec["counts"]
    assert c["retained_collected"] + len(got) == len(ids), "aggregate does not reconcile to identities"
    assert [c[k] for k in ("pruned_file_deleted", "outside_collect_scope_file_present", "renamed_or_deselected_file_present")] == [len(rec[b]) for b in _BUCKETS]


def test_pruned_ids_files_really_absent_in_orchestrator():
    import json

    if not (ORCH / "tests").is_dir():
        pytest.skip("orchestrator checkout absent")
    rec = json.loads(RECEIPT.read_text())
    assert [i for i in rec["pruned_file_deleted"] if (ORCH / i.split("::")[0]).is_file()] == []


def test_root_ci_command_paths_exist():
    """A renamed test or script must fail here before the hosted command runs."""
    workflow = yaml.safe_load((ROOT / ".github/workflows/tests.yml").read_text())
    paths = set()
    for job in workflow["jobs"].values():
        for step in job.get("steps", []):
            paths.update(re.findall(r"(?:tests|scripts)/[\w/.-]+\.py", step.get("run", "")))
    assert paths, "root CI has no explicit test/script paths"
    assert [path for path in sorted(paths) if not (ROOT / path).is_file()] == []


def test_root_ci_preserves_vidya_quarantine():
    workflow = yaml.safe_load((ROOT / ".github/workflows/tests.yml").read_text())
    vidya_jobs = []
    for name, job in workflow["jobs"].items():
        commands = [shlex.split(line) for step in job.get("steps", [])
                    for line in step.get("run", "").splitlines()]
        if any("pytest" in command and any(
                arg == "tests/vidya" or arg.startswith("tests/vidya/")
                for arg in command) for command in commands):
            vidya_jobs.append(name)
            assert job.get("if") == "github.event_name == 'workflow_dispatch'"
    assert vidya_jobs, "quarantined suite must retain its explicit manual job"
