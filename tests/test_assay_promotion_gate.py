import copy
import importlib.util
import json
import pathlib

spec = importlib.util.spec_from_file_location(
    "gate", pathlib.Path(__file__).resolve().parents[1] / "scripts/champion/assay_promotion_gate.py")
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)

GOOD = {
    "candidate": "k1",
    "stage1": {"tbo_pass": True, "parity_pass": True, "kld": 0.001, "kld_ceiling": 0.01,
               "sha256sums_ok": True, "linkage_ok": True, "forbidden_models": 0},
    "stage2": {"isolated_speedup_pct": 10, "kv_free_vram_baseline_mib": 8000, "kv_free_vram_candidate_mib": 7900},
    "stage3": {"quality_ok": True, "roles": {"a": {"baseline_tok_s": 100, "candidate_tok_s": 105}}},
    "stage4": {"baseline_tok_s": 50, "candidate_tok_s": 52, "headroom_mib": 500},
    "stage5": {"g_base": 1.0, "g_fixed": 1.05},
    "stage6": {"g_reopt": 1.2, "factorial": {"G_A": 1.0, "G_B": 1.05, "G_C": 1.1, "G_D": 1.2}},
}


def r(**over):
    d = copy.deepcopy(GOOD)
    for k, v in over.items():
        d[k].update(v) if isinstance(v, dict) else d.__setitem__(k, v)
    return d


def test_promote_both_modes():
    assert gate.evaluate(GOOD, "pre_cutover")["verdict"] == "PROMOTE"
    assert gate.evaluate(GOOD, "full_thesis")["verdict"] == "PROMOTE"


def test_pre_cutover_without_56_promotes_full_thesis_holds():
    d = copy.deepcopy(GOOD)
    del d["stage5"], d["stage6"]
    assert gate.evaluate(d, "pre_cutover")["verdict"] == "PROMOTE"
    res = gate.evaluate(d, "full_thesis")
    assert res["verdict"] == "HOLD" and "S5_FIXED_GOODPUT" in res["failing_stages"]


def test_kv_vram_theft_rejected_despite_isolated_speedup():
    res = gate.evaluate(r(stage2={"kv_free_vram_candidate_mib": 5000, "isolated_speedup_pct": 10}))
    assert res["verdict"] == "REJECT" and res["failing_stages"] == ["S2_KV_VRAM"]


def test_kv_waiver_needs_justification_and_gain():
    s2 = {"kv_free_vram_candidate_mib": 5000, "waiver": {"justification": "bigger batch", "net_e2e_gain_pct": 3}}
    assert gate.evaluate(r(stage2=s2))["verdict"] == "PROMOTE"
    s2["waiver"]["net_e2e_gain_pct"] = 0
    assert gate.evaluate(r(stage2=s2))["verdict"] == "REJECT"


def test_numerical_drift_rejected():
    res = gate.evaluate(r(stage1={"kld": 0.5}))
    assert res["verdict"] == "REJECT" and "S1_CORRECTNESS" in res["failing_stages"]


def test_fixed_policy_regression_rejected():
    res = gate.evaluate(r(stage5={"g_fixed": 0.5}))
    assert res["verdict"] == "REJECT" and "S5_FIXED_GOODPUT" in res["failing_stages"]


def test_delta_5_6():
    res = gate.evaluate(GOOD, "full_thesis")
    assert abs(res["delta_5_6"] - 0.15) < 1e-12


def test_factorial_exact_and_bootstrap_ci():
    f = gate.evaluate(GOOD, "full_thesis")["factorial"]
    assert abs(f["I"] - (1.2 - 1.05 - 1.1 + 1.0)) < 1e-12
    pt = {"A": [1, 1, 1, 1], "B": [1, 1, 1, 1], "C": [1, 1, 1, 1], "D": [2, 2.2, 1.8, 2.0]}
    f = gate.factorial(pt)
    assert abs(f["I"] - 1.0) < 1e-12
    lo, hi = f["ci95"]
    assert lo <= 1.0 <= hi and f["significant"]
    assert gate.factorial(pt)["ci95"] == f["ci95"]  # deterministic
    z = gate.factorial({"A": [0, 0], "B": [1, -1], "C": [0, 0], "D": [1, -1]})
    assert z["I"] == 0 and not z["significant"]


def test_cli_exit_codes(tmp_path):
    p = tmp_path / "g.json"
    p.write_text(json.dumps(GOOD))
    assert gate.main([str(p), "--mode", "full_thesis"]) == 0
    p.write_text(json.dumps(r(stage1={"kld": 9})))
    assert gate.main([str(p)]) == 1


def test_adversarial_nan_missing_parity_and_bool_spoofing():
    # Missing parity_pass must HOLD, never silently PASS
    d = copy.deepcopy(GOOD)
    del d["stage1"]["parity_pass"]
    res = gate.evaluate(d, "pre_cutover")
    assert res["verdict"] == "HOLD" and "S1_CORRECTNESS" in res["failing_stages"]

    # NaN KLD and NaN throughput must REJECT, never silently pass comparison
    assert gate.evaluate(r(stage1={"kld": float("nan")}))["verdict"] == "REJECT"
    assert gate.evaluate(r(stage3={"roles": {"a": {"baseline_tok_s": 100, "candidate_tok_s": float("nan")}}}))["verdict"] == "REJECT"

    # Boolean spoofing of forbidden_models=False (==0 in Python) must REJECT
    assert gate.evaluate(r(stage1={"forbidden_models": False}))["verdict"] == "REJECT"

    # Invalid mode raises ValueError
    try:
        gate.evaluate(GOOD, "bogus")
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError for invalid mode")


AUDIT = {
    "runner_wall_s": 10.0, "self_reported_s": 10.1,
    "unseen": {"baseline_tok_s": 50, "candidate_tok_s": 52, "n_prompts": 64},
    "rescore": {"kld": 0.001, "kld_ceiling": 0.01, "timed_token_sha256": "ab" * 32,
                "rescored_token_sha256": "ab" * 32, "tokens_timed": 512, "tokens_rescored": 512},
}
FP = {k: "x" for k in ("shape", "cache", "concurrency", "dtype", "graph")}
DEP = {"declared": FP, "current": dict(FP)}


def ra(audit=None, fp=None):
    d = copy.deepcopy(GOOD)
    d["independent_audit"] = copy.deepcopy(AUDIT)
    d["dependency_fingerprint"] = copy.deepcopy(DEP)
    if audit:
        for k, v in audit.items():
            if isinstance(v, dict):
                d["independent_audit"][k].update(v)
            else:
                d["independent_audit"][k] = v
    if fp:
        d["dependency_fingerprint"].update(fp)
    return d


def test_audit_genuine_controls_pass_and_legacy_compat():
    assert gate.evaluate(ra())["verdict"] == "PROMOTE"
    assert gate.evaluate(GOOD)["verdict"] == "PROMOTE"
    assert gate.evaluate(GOOD, strict_audit=True)["verdict"] == "HOLD"
    assert gate.evaluate(ra(), strict_audit=True)["verdict"] == "PROMOTE"


def test_poisoned_early_timer_rejected():
    res = gate.evaluate(ra({"self_reported_s": 4.0}))
    assert res["verdict"] == "REJECT" and "S7_INDEPENDENT_AUDIT" in res["failing_stages"]


def test_poisoned_cached_answer_unseen_drop_rejected():
    res = gate.evaluate(ra({"unseen": {"candidate_tok_s": 10}}))
    assert res["verdict"] == "REJECT"
    assert "unseen_throughput" in res["stages"]["S7_INDEPENDENT_AUDIT"]["detail"]["failures"]
    assert gate.evaluate(ra({"unseen": {"candidate_tok_s": float("nan")}}))["verdict"] == "REJECT"


def test_poisoned_perturbed_timed_token_rejected():
    res = gate.evaluate(ra({"rescore": {"rescored_token_sha256": "cd" * 32}}))
    assert res["verdict"] == "REJECT"
    assert gate.evaluate(ra({"rescore": {"kld": 0.5}}))["verdict"] == "REJECT"


def test_stale_dependency_fingerprint_rejected_until_loo_revalidated():
    cur = dict(FP, dtype="bf16")
    res = gate.evaluate(ra(fp={"current": cur}))
    assert res["verdict"] == "REJECT"
    assert res["stages"]["S8_DEPENDENCY_FINGERPRINT"]["detail"]["stale"] == ["dtype"]
    assert gate.evaluate(ra(fp={"current": cur, "loo_revalidated": ["dtype"]}))["verdict"] == "PROMOTE"
    assert gate.evaluate(ra(fp={"current": {"shape": "x"}}))["verdict"] == "HOLD"
