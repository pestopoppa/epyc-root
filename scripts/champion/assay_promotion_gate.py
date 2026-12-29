#!/usr/bin/env python3
"""Deterministic 6-stage kernel promotion gate (see docs/policy/kernel-promotion-ladder.md).

Receipt JSON (all numbers floats):
  stage1: {tbo_pass, parity_pass, kld, kld_ceiling, sha256sums_ok, linkage_ok, forbidden_models}
  stage2: {isolated_speedup_pct, kv_free_vram_baseline_mib, kv_free_vram_candidate_mib,
           max_kv_vram_regression_mib?=256, waiver?: {justification, net_e2e_gain_pct}}
  stage3: {quality_ok, max_regression_pct?=1.0, roles: {name: {baseline_tok_s, candidate_tok_s}}}
  stage4: {baseline_tok_s, candidate_tok_s, headroom_mib, min_headroom_mib?=0, max_regression_pct?=1.0}
  stage5: {g_base, g_fixed, tolerance_pct?=0}
  stage6: {g_fixed?, g_reopt, factorial?: {G_A,G_B,G_C,G_D} | {A,B,C,D: [per-task scores]}}
  independent_audit (optional; enforced whenever present or with --strict-audit):
    {runner_wall_s, self_reported_s, max_timer_skew_pct?=5,
     unseen: {baseline_tok_s, candidate_tok_s, n_prompts, min_prompts?=1, max_regression_pct?=1.0},
     rescore: {kld, kld_ceiling, timed_token_sha256, rescored_token_sha256, tokens_timed, tokens_rescored}}
  dependency_fingerprint (optional; enforced whenever present or with --strict-audit):
    {declared: {shape,cache,concurrency,dtype,graph}, current: {same keys},
     loo_revalidated?: [changed keys re-run leave-one-out]}
"""
from __future__ import annotations

import argparse
import json
import math
import random
import sys
from typing import Any

DEFAULT_KV_CEILING_MIB = 256.0
BOOT_N = 2000
BOOT_SEED = 20261229
VALID_MODES = ("pre_cutover", "full_thesis")
FP_KEYS = ("shape", "cache", "concurrency", "dtype", "graph")


def _finite(x: Any) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def _stage(code: str, ok: bool, sev: str, detail: dict[str, Any]) -> dict[str, Any]:
    return {"code": code, "pass": ok, "fail_severity": None if ok else sev, "detail": detail}


def _missing(code: str, keys: list[str]) -> dict[str, Any]:
    return _stage(code, False, "HOLD", {"missing": keys})


def _need(d: Any, keys: list[str]) -> list[str]:
    if not isinstance(d, dict):
        return keys
    return [k for k in keys if d.get(k) is None]


def stage1(r: dict | None) -> dict:
    code = "S1_CORRECTNESS"
    miss = _need(
        r,
        ["tbo_pass", "parity_pass", "kld", "kld_ceiling", "sha256sums_ok", "linkage_ok", "forbidden_models"],
    )
    if miss:
        return _missing(code, miss)
    fails = []
    if r["tbo_pass"] is not True:
        fails.append("tbo")
    if r["parity_pass"] is not True:
        fails.append("parity")
    if not (_finite(r["kld"]) and _finite(r["kld_ceiling"])) or r["kld"] < 0 or r["kld"] > r["kld_ceiling"]:
        fails.append("kld_over_ceiling")
    if r["sha256sums_ok"] is not True:
        fails.append("sha256sums")
    if r["linkage_ok"] is not True:
        fails.append("linkage")
    if isinstance(r["forbidden_models"], bool) or not isinstance(r["forbidden_models"], int) or r["forbidden_models"] != 0:
        fails.append("forbidden_models")
    return _stage(code, not fails, "REJECT", {"failures": fails, "kld": r["kld"], "kld_ceiling": r["kld_ceiling"]})


def stage2(r: dict | None) -> dict:
    code = "S2_KV_VRAM"
    miss = _need(r, ["kv_free_vram_baseline_mib", "kv_free_vram_candidate_mib"])
    if miss:
        return _missing(code, miss)
    ceiling = r.get("max_kv_vram_regression_mib", DEFAULT_KV_CEILING_MIB)
    base_vram, cand_vram = r["kv_free_vram_baseline_mib"], r["kv_free_vram_candidate_mib"]
    if not (_finite(base_vram) and _finite(cand_vram) and _finite(ceiling)) or ceiling < 0:
        return _stage(code, False, "REJECT", {"failures": ["non_finite_or_invalid_vram"]})
    shrink = base_vram - cand_vram
    detail = {"shrink_mib": shrink, "ceiling_mib": ceiling,
              "isolated_speedup_pct": r.get("isolated_speedup_pct"), "waived": False}
    if shrink <= ceiling:
        return _stage(code, True, "REJECT", detail)
    w = r.get("waiver")
    gain = w.get("net_e2e_gain_pct") if isinstance(w, dict) else None
    if isinstance(w, dict) and str(w.get("justification", "")).strip() and _finite(gain) and gain > 0:
        detail["waived"] = True
        return _stage(code, True, "REJECT", detail)
    return _stage(code, False, "REJECT", detail)


def _regress_pct(base: float, cand: float) -> float:
    if not (_finite(base) and _finite(cand)) or base <= 0 or cand < 0:
        return float("inf")
    return (base - cand) / base * 100.0


def stage3(r: dict | None) -> dict:
    code = "S3_MODEL"
    miss = _need(r, ["roles", "quality_ok"])
    if miss or not isinstance(r["roles"], dict) or not r["roles"]:
        return _missing(code, miss or ["roles"])
    lim = r.get("max_regression_pct", 1.0)
    if not _finite(lim) or lim < 0:
        return _stage(code, False, "REJECT", {"failures": ["invalid_limit"]})
    bad: dict[str, Any] = {}
    for n, v in sorted(r["roles"].items()):
        if not isinstance(v, dict) or v.get("baseline_tok_s") is None or v.get("candidate_tok_s") is None:
            bad[n] = "missing_metrics"
            continue
        reg = _regress_pct(v["baseline_tok_s"], v["candidate_tok_s"])
        if not math.isfinite(reg) or reg > lim:
            bad[n] = "non_finite" if not math.isfinite(reg) else round(reg, 4)
    fails = ([] if r["quality_ok"] is True else ["quality"]) + (["role_tok_s"] if bad else [])
    return _stage(code, not fails, "REJECT", {"failures": fails, "regressed_roles_pct": bad})


def stage4(r: dict | None) -> dict:
    code = "S4_CONTENTION"
    miss = _need(r, ["baseline_tok_s", "candidate_tok_s", "headroom_mib"])
    if miss:
        return _missing(code, miss)
    lim = r.get("max_regression_pct", 1.0)
    min_h = r.get("min_headroom_mib", 0)
    reg = _regress_pct(r["baseline_tok_s"], r["candidate_tok_s"])
    fails = []
    if not (_finite(lim) and _finite(min_h) and _finite(r["headroom_mib"])) or not math.isfinite(reg) or reg > lim:
        fails.append("np_throughput")
    if not _finite(r["headroom_mib"]) or not _finite(min_h) or r["headroom_mib"] < min_h:
        fails.append("headroom")
    return _stage(code, not fails, "HOLD", {"failures": fails, "regression_pct": reg if math.isfinite(reg) else "non_finite", "headroom_mib": r["headroom_mib"]})


def stage5(r: dict | None) -> dict:
    code = "S5_FIXED_GOODPUT"
    miss = _need(r, ["g_base", "g_fixed"])
    if miss:
        return _missing(code, miss)
    tol = r.get("tolerance_pct", 0.0)
    if not (_finite(r["g_base"]) and _finite(r["g_fixed"]) and _finite(tol)) or r["g_base"] < 0 or tol < 0:
        return _stage(code, False, "REJECT", {"failures": ["non_finite_or_invalid_goodput"]})
    ok = r["g_fixed"] >= r["g_base"] * (1 - tol / 100.0)
    return _stage(code, ok, "REJECT", {"g_base": r["g_base"], "g_fixed": r["g_fixed"], "tolerance_pct": tol})


def bootstrap_ci(a, b, c, d, n=BOOT_N, seed=BOOT_SEED) -> tuple[float, float]:
    per = [dd - bb - cc + aa for aa, bb, cc, dd in zip(a, b, c, d)]
    rng = random.Random(seed)
    k = len(per)
    means = sorted(sum(per[rng.randrange(k)] for _ in range(k)) / k for _ in range(n))
    return means[int(0.025 * n)], means[min(n - 1, int(0.975 * n))]


def factorial(f: dict | None) -> dict | None:
    if not isinstance(f, dict):
        return None
    if all(k in f and _finite(f[k]) for k in ("G_A", "G_B", "G_C", "G_D")):
        out = {"I": f["G_D"] - f["G_B"] - f["G_C"] + f["G_A"]}
    elif (
        all(isinstance(f.get(k), list) and f[k] and all(_finite(x) for x in f[k]) for k in "ABCD")
        and len({len(f[k]) for k in "ABCD"}) == 1
    ):
        a, b, c, d = (f[k] for k in "ABCD")
        k = len(a)
        out = {"I": (sum(d) - sum(b) - sum(c) + sum(a)) / k, "n_tasks": k}
        lo, hi = bootstrap_ci(a, b, c, d)
        out.update(ci95=[lo, hi], significant=not (lo <= 0 <= hi), bootstrap_n=BOOT_N, seed=BOOT_SEED)
    else:
        return None
    return out


def stage6(r: dict | None, s5: dict | None) -> tuple[dict, dict]:
    code = "S6_REOPT_GOODPUT"
    extra: dict[str, Any] = {}
    if not isinstance(r, dict) or r.get("g_reopt") is None:
        return _missing(code, ["g_reopt"]), extra
    g_fixed = r.get("g_fixed", (s5 or {}).get("g_fixed"))
    if g_fixed is None:
        return _missing(code, ["g_fixed"]), extra
    if not (_finite(r["g_reopt"]) and _finite(g_fixed)):
        return _stage(code, False, "REJECT", {"failures": ["non_finite_goodput"]}), extra
    delta = r["g_reopt"] - g_fixed
    extra["delta_5_6"] = delta
    extra["factorial"] = factorial(r.get("factorial"))
    return _stage(code, delta >= 0, "HOLD", {"g_fixed": g_fixed, "g_reopt": r["g_reopt"], "delta_5_6": delta}), extra


def stage_audit(r: dict | None) -> dict:
    """Runner-owned timing, unseen-prompt throughput, and original-engine rescoring."""
    code = "S7_INDEPENDENT_AUDIT"
    miss = _need(r, ["runner_wall_s", "self_reported_s", "unseen", "rescore"])
    if miss:
        return _missing(code, miss)
    u, rs = r["unseen"], r["rescore"]
    miss = [f"unseen.{k}" for k in _need(u, ["baseline_tok_s", "candidate_tok_s", "n_prompts"])] + [
        f"rescore.{k}" for k in _need(rs, ["kld", "kld_ceiling", "timed_token_sha256",
                                           "rescored_token_sha256", "tokens_timed", "tokens_rescored"])]
    if miss:
        return _missing(code, miss)
    fails = []
    wall, selfr = r["runner_wall_s"], r["self_reported_s"]
    skew = r.get("max_timer_skew_pct", 5.0)
    if not (_finite(wall) and _finite(selfr) and _finite(skew)) or wall <= 0 or selfr <= 0 or skew < 0:
        fails.append("timer_invalid")
    elif selfr < wall * (1 - skew / 100.0):  # candidate claims less time than runner measured
        fails.append("timer_underreport")
    lim = u.get("max_regression_pct", 1.0)
    reg = _regress_pct(u["baseline_tok_s"], u["candidate_tok_s"])
    n, nmin = u["n_prompts"], u.get("min_prompts", 1)
    if not _finite(lim) or not math.isfinite(reg) or reg > lim:
        fails.append("unseen_throughput")
    if (isinstance(n, bool) or not isinstance(n, int) or isinstance(nmin, bool)
            or not isinstance(nmin, int) or n < max(nmin, 1)):
        fails.append("unseen_prompt_count")
    if not (_finite(rs["kld"]) and _finite(rs["kld_ceiling"])) or rs["kld"] < 0 or rs["kld"] > rs["kld_ceiling"]:
        fails.append("rescore_kld")
    sha_t, sha_r = rs["timed_token_sha256"], rs["rescored_token_sha256"]
    if (not isinstance(sha_t, str) or not sha_t or sha_t != sha_r
            or isinstance(rs["tokens_timed"], bool) or isinstance(rs["tokens_rescored"], bool)
            or rs["tokens_timed"] != rs["tokens_rescored"] or not isinstance(rs["tokens_timed"], int)
            or rs["tokens_timed"] <= 0):
        fails.append("timed_tokens_mismatch")
    return _stage(code, not fails, "REJECT", {"failures": fails, "unseen_regression_pct": reg if math.isfinite(reg) else "non_finite"})


def stage_fingerprint(r: dict | None) -> dict:
    """Dependency-tuple drift => selective leave-one-out revalidation required."""
    code = "S8_DEPENDENCY_FINGERPRINT"
    miss = _need(r, ["declared", "current"])
    if miss:
        return _missing(code, miss)
    d, c = r["declared"], r["current"]
    if not isinstance(d, dict) or not isinstance(c, dict):
        return _missing(code, ["declared", "current"])
    absent = [k for k in FP_KEYS if d.get(k) is None or c.get(k) is None]
    if absent:
        return _missing(code, absent)
    changed = [k for k in FP_KEYS if d[k] != c[k]]
    done = r.get("loo_revalidated") or []
    done = set(done) if isinstance(done, list) and all(isinstance(x, str) for x in done) else set()
    stale = [k for k in changed if k not in done]
    return _stage(code, not stale, "REJECT", {"changed": changed, "stale": stale, "revalidate_loo": changed})


def evaluate(receipt: dict, mode: str = "pre_cutover", strict_audit: bool = False) -> dict:
    if mode not in VALID_MODES:
        raise ValueError(f"Unsupported mode {mode!r}; expected one of {VALID_MODES}")
    stages = [stage1(receipt.get("stage1")), stage2(receipt.get("stage2")),
              stage3(receipt.get("stage3")), stage4(receipt.get("stage4"))]
    s5r = receipt.get("stage5")
    run56 = mode == "full_thesis" or s5r is not None or receipt.get("stage6") is not None
    extra: dict[str, Any] = {}
    if run56:
        stages.append(stage5(s5r))
        s6, extra = stage6(receipt.get("stage6"), s5r)
        if mode == "full_thesis":
            stages.append(s6)
        elif receipt.get("stage6") is not None:
            s6["advisory"] = True
            stages.append(s6)
    for key, fn in (("independent_audit", stage_audit), ("dependency_fingerprint", stage_fingerprint)):
        if key in receipt or strict_audit:
            stages.append(fn(receipt.get(key)))
    failing = [s for s in stages if not s["pass"] and not s.get("advisory")]
    if any(s["fail_severity"] == "REJECT" for s in failing):
        verdict = "REJECT"
    elif failing:
        verdict = "HOLD"
    else:
        verdict = "PROMOTE"
    return {"candidate": receipt.get("candidate"), "mode": mode, "verdict": verdict,
            "failing_stages": [s["code"] for s in failing],
            "stages": {s["code"]: s for s in stages},
            "delta_5_6": extra.get("delta_5_6"), "factorial": extra.get("factorial")}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("receipt")
    p.add_argument("--mode", choices=["pre_cutover", "full_thesis"], default="pre_cutover")
    p.add_argument("--strict-audit", action="store_true",
                   help="require independent_audit and dependency_fingerprint (HOLD if absent)")
    args = p.parse_args(argv)
    with open(args.receipt, encoding="utf-8") as fh:
        res = evaluate(json.load(fh), args.mode, args.strict_audit)
    print(json.dumps(res, indent=2, sort_keys=True))
    return 0 if res["verdict"] == "PROMOTE" else 1


if __name__ == "__main__":
    sys.exit(main())
