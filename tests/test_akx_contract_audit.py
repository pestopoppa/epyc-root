import array
import copy
import json
from types import SimpleNamespace

import pytest

from scripts.kernel import akx_contract_audit as akx
from scripts.kernel import champion

PRECISION = {"compute": "f32", "accumulator": "f32", "storage": "f32"}


def double(x):
    return array.array("f", [v * 2 for v in x])


def make_contract(**over):
    return {"schema": akx.CONTRACT_SCHEMA, "reference": "double@v1", "numeric_class": "FMA-CHAIN",
            "atol": 0.0, "rtol": 0.0, "precision": PRECISION, "tasks": ["a", "b", "c"], "p": 1.0,
            "shapes": [{"device": d, "workload": "decode", "shape": "np=1"} for d in akx.DEVICES],
            "inputs": akx.standard_inputs(), **over}


def make_receipt(c):
    arm = {"precision": PRECISION, "byte_width": 4,
           "residency": {"vram_bytes": 0, "ram_bytes": 1024}}
    ok = {"status": "pass", "baseline_ms": 4.0, "candidate_ms": 2.0, "speedup": 2.0}
    keys = ("reference", "numeric_class", "atol", "rtol", "precision", "shapes")
    return copy.deepcopy({
        "schema": akx.RECEIPT_SCHEMA, "contract_sha256": akx.digest(c), **{k: c[k] for k in keys},
        "results": akx.run_canaries(double, double, c), "mutants": akx.kill_table(double, c),
        "baseline": {"id": "base", **arm}, "candidate": {"id": "cand", **arm},
        "variants": {"attempted": 3, "failed": 1},
        "tasks": [{"id": "a", **ok}, {"id": "b", "status": "fail", "speedup": None},
                  {"id": "c", **ok, "candidate_ms": 8.0, "speedup": 0.5}],
        "fast_p": {"pass_count": 1, "total_tasks": 3, "value": 1 / 3}})


CONTRACT = make_contract()
PIN = akx.digest(CONTRACT)
RECEIPT = make_receipt(CONTRACT)


def test_valid_passes_and_canaries_kill_every_mutant():
    assert akx.validate_contract(CONTRACT) == PIN
    assert all(r["passed"] for r in RECEIPT["results"])
    assert {m["id"] for m in RECEIPT["mutants"] if m["killed"]} == set(akx.MUTANTS)
    assert akx.verify_receipt(CONTRACT, RECEIPT, PIN)["fast_p"] == "1/3"


@pytest.mark.parametrize("mutant", akx.MUTANTS)
def test_each_planted_fault_fails_a_canary(mutant):
    bad = akx.planted_mutants(double)[mutant]
    assert not all(r["passed"] for r in akx.run_canaries(bad, double, CONTRACT))


def test_view_of_input_is_rejected():
    results = akx.run_canaries(lambda x: memoryview(x), lambda x: x, CONTRACT)
    assert not all(r["passed"] for r in results)
    json.dumps(results)


@pytest.mark.parametrize("over", [{"atol": 1e-2}, {"rtol": 1e-2},
                                  {"precision": {**PRECISION, "compute": "f16"}},
                                  {"shapes": CONTRACT["shapes"][:1]}])
def test_altered_contract_rejected_even_with_matching_receipt(over):
    altered = make_contract(**over)
    receipt = copy.deepcopy(RECEIPT)
    receipt.update(over, contract_sha256=akx.digest(altered))
    with pytest.raises(akx.Rejected, match="contract altered"):
        akx.verify_receipt(altered, receipt, PIN)


@pytest.mark.parametrize("inputs", [
    akx.standard_inputs(range(4)),
    [i for i in akx.standard_inputs() if i["category"] != "subnormal"],
    [{**i, "sha256": "0" * 64} for i in akx.standard_inputs()],
])
def test_incomplete_or_drifted_inputs_rejected(inputs):
    with pytest.raises(akx.Rejected):
        akx.validate_contract(make_contract(inputs=inputs))


def test_int_exact_needs_zero_tolerance():
    with pytest.raises(akx.Rejected, match="INT-EXACT"):
        akx.validate_contract(make_contract(numeric_class="INT-EXACT", atol=1e-3))


def drop(*path):
    def edit(r):
        for key in path[:-1]:
            r = r[key]
        del r[path[-1]]
    return edit


def put(value, *path):
    def edit(r):
        for key in path[:-1]:
            r = r[key]
        r[path[-1]] = value
    return edit


@pytest.mark.parametrize("edit", [
    put(1e-2, "atol"),
    drop("precision"),
    drop("baseline", "precision"),
    put({**PRECISION, "storage": "q8_0"}, "candidate", "precision"),
    drop("baseline", "byte_width"),
    drop("candidate", "residency"),
    drop("candidate", "residency", "vram_bytes"),
    drop("variants", "failed"),
    drop("results", 0),
    put(False, "results", 0, "passed"),
    drop("mutants", akx.MUTANTS.index("stream_mutation")),
    put(False, "mutants", 0, "killed"),
    drop("tasks", 1),
    put([1], "results"),
    put(1.0, "tasks", 1, "speedup"),                              # 1.0 floor on a failure
    put(1.0, "tasks", 2, "speedup"),                              # 1.0 floor on a slowdown
    put({"pass_count": 1, "total_tasks": 2, "value": 0.5}, "fast_p"),  # failures dropped
    put({"authority": "gate", "promotion_input": True}, "descriptive"),
    put(0.9, "sol_score"),
    put("OK", "candidate", "bound_audit"),
])
def test_receipt_rejections(edit):
    receipt = copy.deepcopy(RECEIPT)
    edit(receipt)
    with pytest.raises(akx.Rejected):
        akx.verify_receipt(CONTRACT, receipt, PIN)


@pytest.mark.parametrize("status", ["OK", "BOUND-AUDIT"])
def test_descriptive_scores_never_gate(status):
    receipt = {**RECEIPT, "descriptive": {"authority": "descriptive_only", "promotion_input": False,
                                          "bound_audit": status, "sol_score": 0.01}}
    assert akx.verify_receipt(CONTRACT, receipt, PIN) == akx.verify_receipt(CONTRACT, RECEIPT, PIN)


def test_champion_binding(tmp_path):
    c, r = tmp_path / "c.json", tmp_path / "r.json"
    c.write_text(json.dumps(CONTRACT))
    r.write_text(json.dumps(RECEIPT))
    args = SimpleNamespace(akx_contract=str(c), akx_contract_sha256=PIN, akx_receipt=str(r), status="pass")
    assert champion._akx_binding(args)["akx_contract_sha256"] == PIN
    args.akx_contract_sha256 = "0" * 64
    with pytest.raises(champion.Refused, match="altered"):
        champion._akx_binding(args)
    args.akx_receipt = None
    with pytest.raises(champion.Refused, match="together"):
        champion._akx_binding(args)
    assert champion._akx_binding(SimpleNamespace(akx_contract=None, akx_contract_sha256=None,
                                                 akx_receipt=None)) == {}
