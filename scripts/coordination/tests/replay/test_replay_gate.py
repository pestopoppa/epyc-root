"""Replay gate tests - MUST pass before a rowflow deploy (scripts/coordination/rowflow/deploy_rowflow.sh).

The candidate is $ROWFLOW_CANDIDATE (a directory holding rowflow.py + siblings); default: this tree's rowflow/.
    ROWFLOW_CANDIDATE=/path/to/rowflow python3 -m pytest -q scripts/coordination/tests/replay
"""
import os
import sys
import tempfile

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import replay_allocator as RA  # noqa: E402
import replay_lib as RL  # noqa: E402
import scenarios as SC  # noqa: E402

CAND = os.path.abspath(os.environ.get("ROWFLOW_CANDIDATE", os.path.join(HERE, "..", "..", "rowflow")))


@pytest.fixture(scope="module")
def work():
    os.makedirs(RA.SCRATCH, exist_ok=True)
    return tempfile.mkdtemp(prefix="pytest-", dir=RA.SCRATCH)


# ------------------------------------------------------------------ harness self-tests (candidate-independent)
def test_trace_roundtrip(tmp_path):
    p = str(tmp_path / "t.jsonl.gz")
    w = RL.TraceWriter(p, "test")
    b = SC.row("a")
    w.tick(1.0, {"a": b}); w.tick(2.0, {"a": b})
    w.close()
    h, ticks = RL.read_trace(p)
    assert h["schema"] == RL.SCHEMA and len(ticks) == 2 and ticks[1]["rows"]["a"] == b
    assert sum(1 for l in __import__("gzip").open(p, "rt") if '"blob"' in l) == 1   # content-addressed


def test_oracle_resolves_python_thread_variable():
    p, text, files = SC.launcher("n", cls="cpu+gpu", claim="0-95", gpu_quiet="exclusive", role="bench")
    files["/x/job.py"] = SC.NPD1_JOB
    c = RL.contract_lite({"manifest": {"regions": "mi210_0,0-95"}, "launcher_text": text, "files": files})
    assert c["threads"] == 48 and c["evidence"] and c["timing"]


def test_oracle_workers1():
    b = SC.row("k", regions="0-95", claim="0-95", extra="gitnexus analyze --workers 1", man={"shape": "host"})
    c = RL.contract_lite(b)
    assert c["threads"] == 1 and not c["evidence"] and c["lock_ex_quarters"] == set(RL.QUARTERS)


def test_day_fixture_present():
    assert os.path.exists(RA.DAY_TRACE)
    _, ticks = RL.read_trace(RA.DAY_TRACE)
    assert len(ticks) > 100 and any(b["stopped"] for t in ticks for b in t["rows"].values())


# ------------------------------------------------------------------ deploy-blocking: scenarios
@pytest.mark.parametrize("name", list(SC.SCENARIOS))
def test_scenario(name, work):
    tpath, check = SC.SCENARIOS[name](os.path.join(work, name + ".trace.jsonl"))
    dec, err = RA.worker(CAND, tpath, os.path.join(work, "out", name))
    assert dec is not None, err
    _, ticks = RL.read_trace(tpath)
    inv = RL.check_invariants(ticks, dec)
    viol = list(check(dec))
    for k in SC.SUBJECT.get(name, []) + ["INV-NO-CRASH", "INV-STOP", "INV-1THREAD", "INV-EVIDENCE"]:
        viol += [f"{k}: {x}" for x in inv.get(k, [])]
    assert not viol, "\n".join(viol[:10])


def test_scenario_immune_to_real_host_disk_pressure(work, monkeypatch):
    """DISKPAUSE-LEAK 2026-11-21: the sandbox must not read the REAL disk. Pointing the disk probe at a 0-free fs makes the
    live host look 'under the floor'; the replay must still grant (the trace says 400 GiB free)."""
    monkeypatch.setenv("FILLER_DISK_PATH", "/proc")   # statvfs(/proc).free == 0: far under the default 150 GiB floor
    name = "cpu-quarter-prefers-q0-over-q3"
    tpath, check = SC.SCENARIOS[name](os.path.join(work, name + ".leak.trace.jsonl"))
    dec, err = RA.worker(CAND, tpath, os.path.join(work, "out", name + "-leak"))
    assert dec is not None, err
    viol = list(check(dec))
    assert not viol, "\n".join(viol[:10])


# ------------------------------------------------------------------ negative control: the rule gpu-q1 NARROW replaces
OLD_GPU_Q1_LINE = 'GPU_Q1_TOKENS = frozenset({GPU, "q1"} | {f"t{k}" for k in range(136, 144)})   # OLD: whole q1\n'


def test_negative_control_old_gpu_q3_rule_refuses_timing_beside_q3_build(work):
    """NARROW (migrated to PCIe-local q1): a copy of the candidate with the pre-NARROW gpu-q1 option (gpu-quiet + ALL of
    q1 + 136-143) must fail the concurrency scenario - proving the scenario detects the refusal, not a tautology."""
    import re
    import shutil
    old = os.path.join(work, "old-gpu-q1-cand")
    shutil.copytree(CAND, old, ignore=shutil.ignore_patterns("__pycache__", "*.bak*"))
    src = os.path.join(old, "rowflow.py")
    text = open(src).read()
    text, n = re.subn(r"^GPU_Q1_TOKENS = .*\n", OLD_GPU_Q1_LINE, text, count=1, flags=re.M)
    assert n == 1, "GPU_Q1_TOKENS definition not found in the candidate"
    open(src, "w").write(text)
    name = "gpu-timing-narrow-q3-concurrent-with-8core-build"
    tpath, check = SC.SCENARIOS[name](os.path.join(work, name + ".neg.trace.jsonl"))
    dec, err = RA.worker(old, tpath, os.path.join(work, "out", name + "-old"))
    assert dec is not None, err
    viol = list(check(dec))
    assert viol and any("never granted beside" in v or "not concurrent" in v for v in viol), \
        f"the old whole-q1 rule should refuse the GPU timing row beside the 8-core q1 build; got {viol}"


# ------------------------------------------------------------------ deploy-blocking: the 2026-11-05 day replay
def test_day_replay_blocking_invariants(work):
    dec, err = RA.worker(CAND, RA.DAY_TRACE, os.path.join(work, "day"))
    assert dec is not None, err
    _, ticks = RL.read_trace(RA.DAY_TRACE)
    inv = RL.check_invariants(ticks, dec)
    bad = {k: v for k, v in inv.items() if v and k in RA.DAY_BLOCKING}
    print("idle metrics", RL.idle_metrics(dec))
    assert not bad, "\n".join(f"{k}: {v[0]}" for k, v in bad.items())


# ------------------------------------------------------------------ deploy-blocking: PUBLISH-path scenarios
@pytest.mark.parametrize("name", sorted(SC.PUBLISH_SCENARIOS))
def test_publish_scenario(name, tmp_path):
    import importlib.util
    spec_ = importlib.util.spec_from_file_location("rowflow_cand_publish", os.path.join(CAND, "rowflow.py"))
    sys.path.insert(0, CAND)
    try:
        rf = importlib.util.module_from_spec(spec_)
        spec_.loader.exec_module(rf)
    finally:
        sys.path.remove(CAND)
    root = str(tmp_path)
    flags = os.path.join(root, "compute-flags")
    os.makedirs(os.path.join(flags, "ready")); os.makedirs(os.path.join(flags, "grants"))
    rf.TMP = root + "/"
    spec, check = SC.PUBLISH_SCENARIOS[name](root)
    row, err = None, None
    try:
        row = rf.publish(spec, flags)
    except rf.Refused as e:
        err = str(e)
    import inspect
    v = check(row, err, rf) if len(inspect.signature(check).parameters) >= 3 else check(row, err)
    assert not v, "\n".join(v)


# ------------------------------------------------------------------ deploy-blocking: CLAIM-path scenarios
@pytest.mark.parametrize("name", sorted(SC.CLAIM_SCENARIOS))
def test_claim_scenario(name, tmp_path):
    import importlib.util
    spec_ = importlib.util.spec_from_file_location("rowflow_cand_claim", os.path.join(CAND, "rowflow.py"))
    sys.path.insert(0, CAND)
    try:
        rf = importlib.util.module_from_spec(spec_)
        spec_.loader.exec_module(rf)
    finally:
        sys.path.remove(CAND)
    v = SC.CLAIM_SCENARIOS[name](str(tmp_path), rf)
    assert not v, "\n".join(v)

# ------------------------------------------------------------------ negative controls: friction pass-4 fixes (2026-11-06)
# A fix still guarded by a module flag: a copy of the candidate with the flag OFF (the pre-fix keeper) must FAIL the
# scenario that the fix is deployed for - proving the scenario detects the incident class, not a tautology. The
# always-on switches were deleted 2026-11-10 (pipeline audit #9) together with their controls; their scenarios still run.
P4_CONTROLS = [
    ("COMPLETE_BEFORE_RC14", "p4-completed-row-not-rc14", ("got a FAIL record",)),
]


def _candidate_with_flag_off(work, flag):
    import re
    import shutil
    old = os.path.join(work, f"old-{flag.lower()}-cand")
    if not os.path.isdir(old):
        shutil.copytree(CAND, old, ignore=shutil.ignore_patterns("__pycache__", "*.bak*"))
        src = os.path.join(old, "rowflow.py")
        text = open(src).read()
        text, n = re.subn(rf"^{flag} = True\b", f"{flag} = False", text, count=1, flags=re.M)
        assert n == 1, f"{flag} = True not found in the candidate"
        open(src, "w").write(text)
    return old


@pytest.mark.parametrize("flag,name,expect", P4_CONTROLS, ids=[f"{f}:{n}" for f, n, _ in P4_CONTROLS])
def test_negative_control_pass4_old_rule_fails_scenario(flag, name, expect, work):
    old = _candidate_with_flag_off(work, flag)
    tpath, check = SC.SCENARIOS[name](os.path.join(work, name + f".neg-{flag}.trace.jsonl"))
    dec, err = RA.worker(old, tpath, os.path.join(work, "out", name + f"-old-{flag}"))
    assert dec is not None, err
    viol = list(check(dec))
    assert viol and any(e in v for v in viol for e in expect), \
        f"with {flag} off the old keeper should fail {name} ({expect}); got {viol}"


def test_negative_control_multiquarter_q3_rule_off_grants_q1_q3(work):
    """With the clean-quarter-only rule removed, the same trace grants q1+q3 (touching the MI210 host quarter q1)."""
    import re
    import shutil
    old = os.path.join(work, "old-mq-q1-cand")
    shutil.copytree(CAND, old, ignore=shutil.ignore_patterns("__pycache__", "*.bak*"))
    src = os.path.join(old, "rowflow.py")
    text, n = re.subn(r'if shape\.startswith\("multi-quarter\("\) and not gpu_tok:', "if False:", open(src).read(), count=1)
    assert n == 1, "the multi-quarter clean-quarter-only rule was not found in the candidate"
    open(src, "w").write(text)
    name = "multiquarter-never-q3"
    tpath, check = SC.SCENARIOS[name](os.path.join(work, name + ".neg.trace.jsonl"))
    dec, err = RA.worker(old, tpath, os.path.join(work, "out", name + "-old"))
    assert dec is not None, err
    viol = list(check(dec))
    assert viol and any("q1" in v for v in viol), f"without the rule the row should be granted q1+q3; got {viol}"


def test_negative_control_strict_reserve_fails_backfill_incident(work):
    """operator 2026-11-07 (backfill-if-fits; mirrors rowflow2's "fit check removed" control): a copy of the candidate whose
    drain lets NO lower row take the wide row's regions, fit or not, must FAIL the LSA / whole-host incident scenario -
    proving it detects q2/q3/GPU idling behind a waiting whole-host row."""
    import re
    import shutil
    old = os.path.join(work, "strict-reserve-cand")
    shutil.copytree(CAND, old, ignore=shutil.ignore_patterns("__pycache__", "*.bak*"))
    src = os.path.join(old, "rowflow.py")
    text, n = re.subn(r"late = over and not cap_ok\(c, now, T\)\n",
                      "late = drain is not None and c is not drain\n", open(src).read(), count=1)
    assert n == 1, "the drain fit check (late = ...) was not found in the candidate"
    open(src, "w").write(text)
    name = "backfill-if-fits-lsa-whole-host"
    tpath, check = SC.SCENARIOS[name](os.path.join(work, name + ".neg.trace.jsonl"))
    dec, err = RA.worker(old, tpath, os.path.join(work, "out", name + "-strict"))
    assert dec is not None, err
    viol = list(check(dec))
    assert viol and any("idled behind the whole-host row" in v for v in viol), \
        f"a strict reservation should keep q2/q3/gpu idle behind the whole-host row; got {viol}"
