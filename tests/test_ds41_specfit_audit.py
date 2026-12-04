"""DS41-VERIFY-0-SPECFIT-AUDIT-1 + DS41-CONF.1.

Covers:
  * fail-closed depth-keyed SpecFit cost validation (C++ header compiled with g++, plus the Python mirror)
  * full d=0..K renewal-rate search: depth 4 reachable and selected when optimal
  * explicit d=0 sunk DSpark draft latency
  * LLAMA_SPEC_EXACT mode parser (extracted from server-context.cpp and compiled) + exact/inexact contract
  * pinned chat-template date kwargs in scripts/emergency_serve.py
  * DS41-CONF.1 calibration harness: uncensored (Kaplan-Meier) survival, temperature scaling, entropy/ECE
"""
from __future__ import annotations

import dataclasses
import importlib.util
import json
import math
import random
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

import pytest

WT = Path("/mnt/raid0/llm/llama-worktrees/cpu-v12-ds41-verify-20261204")
HDR = WT / "src" / "llama-sync-plan.h"
SPEC_CPP = WT / "common" / "speculative.cpp"
SERVER_CPP = WT / "tools" / "server" / "server-context.cpp"
ES_PATH = Path(__file__).resolve().parents[1] / "scripts" / "emergency_serve.py"

needs_wt = pytest.mark.skipif(not HDR.is_file(), reason="v12 DS41 worktree not present")
needs_gxx = pytest.mark.skipif(shutil.which("g++") is None, reason="g++ not available")


def _load_es():
    spec = importlib.util.spec_from_file_location("emergency_serve", ES_PATH)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["emergency_serve"] = mod
    spec.loader.exec_module(mod)
    return mod


es = _load_es()

# ---------------------------------------------------------------------------
# C++ driver around src/llama-sync-plan.h
# ---------------------------------------------------------------------------
DRIVER = r"""
#include "llama-sync-plan.h"
#include <cstdio>
#include <string>
int main(int argc, char ** argv) {
    // argv: mode costs_str n_max n_min cum d0_sunk p0 p1 ...
    std::string mode = argv[1];
    std::vector<float> c = llama_specfit_parse_costs(argv[2]);
    if (mode == "parse") {
        printf("%zu", c.size());
        for (float v : c) printf(" %g", v);
        printf("\n");
        return 0;
    }
    int n_max = atoi(argv[3]), n_min = atoi(argv[4]), cum = atoi(argv[5]);
    float sunk = strtof(argv[6], nullptr);
    std::vector<float> p;
    for (int i = 7; i < argc; ++i) p.push_back(strtof(argv[i], nullptr));
    if (mode == "valid") {
        printf("%d\n", (int) llama_specfit_costs_valid(c.data(), (int) c.size(), n_max, sunk));
        return 0;
    }
    printf("%d\n", llama_specfit_select_depth(p.data(), n_max, n_min, c.data(), (int) c.size(), cum != 0, sunk));
    return 0;
}
"""


@pytest.fixture(scope="session")
def sf_bin(tmp_path_factory):
    if not HDR.is_file() or shutil.which("g++") is None:
        pytest.skip("worktree or g++ unavailable")
    d = tmp_path_factory.mktemp("sf")
    (d / "drv.cpp").write_text(DRIVER)
    exe = d / "drv"
    subprocess.run(["g++", "-std=c++17", "-O1", "-Wall", "-Werror", f"-I{HDR.parent}", str(d / "drv.cpp"),
                    "-o", str(exe)], check=True, capture_output=True, text=True)
    return exe


def _run(exe, *args) -> str:
    return subprocess.run([str(exe), *map(str, args)], check=True, capture_output=True, text=True).stdout.strip()


def cxx_select(exe, costs, n_max, probs, n_min=0, cum=1, sunk=0.0) -> int:
    return int(_run(exe, "select", costs, n_max, n_min, cum, sunk, *probs))


def cxx_valid(exe, costs, n_max, sunk=0.0) -> bool:
    return _run(exe, "valid", costs, n_max, 0, 1, sunk) == "1"


LIVE_POSITIONAL = "1.000,1.634,2.917,4.327"  # the shipped (buggy) table: measured at d=0/1/2/4
DS41_KEYED = es.DS41_SPECFIT_COSTS
HIGH_CONF = [0.99, 0.99, 0.99, 0.99]


# ---------- fail-closed validation --------------------------------------------------------------
@needs_wt
@needs_gxx
@pytest.mark.parametrize("costs,n_max,sunk", [
    (LIVE_POSITIONAL, 4, 0.0),                 # short: 4 entries cannot cover d=0..4 (the live bug)
    ("0:1.0,1:1.6,2:2.9,4:4.3", 4, 0.0),       # depth-keyed gap at d=3
    ("1.0,1.6,nan,3.6,4.3", 4, 0.0),           # NaN
    ("1.0,1.6,0,3.6,4.3", 4, 0.0),             # non-positive
    ("1.0,1.6,-2,3.6,4.3", 4, 0.0),            # negative
    ("0:1.0,1:1.6,1:1.7,2:2.9,3:3.6,4:4.3", 4, 0.0),  # duplicate depth
    ("", 4, 0.0),                              # missing
    ("1.0,1.6,2.9,3.6,4.3", 4, -0.1),          # negative sunk draft cost
    ("1.0,1.6,2.9,3.6,4.3", 4, float("nan")),  # NaN sunk draft cost
])
def test_cxx_rejects_bad_tables(sf_bin, costs, n_max, sunk):
    assert not cxx_valid(sf_bin, costs, n_max, sunk)
    assert cxx_select(sf_bin, costs, n_max, HIGH_CONF, sunk=sunk) == -1  # never silently "n_max"


@needs_wt
@needs_gxx
def test_cxx_parse_keyed_and_positional(sf_bin):
    assert _run(sf_bin, "parse", "1,2,3") == "3 1 2 3"
    out = _run(sf_bin, "parse", "0:1,1:2,3:4").split()
    assert out[0] == "4" and out[3] == "nan"       # gap kept as NaN so validation rejects it
    assert _run(sf_bin, "parse", "1,abc") == "0"
    assert cxx_valid(sf_bin, DS41_KEYED, 4)


@pytest.mark.parametrize("costs,n_max,sunk", [
    (LIVE_POSITIONAL, 4, 0.0), ("0:1.0,1:1.6,2:2.9,4:4.3", 4, 0.0), ("1,1.6,0,3,4", 4, 0.0),
    ("1,1.6,nan,3,4", 4, 0.0), ("1,2,3,4,5", 4, -1.0), ("1,2,3,4,5", 0, 0.0),
])
def test_python_mirror_rejects_bad_tables(costs, n_max, sunk):
    with pytest.raises(ValueError):
        es.validate_specfit_costs(es.parse_specfit_costs(costs), n_max, sunk)


def test_launcher_fails_closed_on_live_positional_table():
    env = {"LLAMA_DSPARK_SPECFIT": "1", "LLAMA_DSPARK_SPECFIT_COSTS": LIVE_POSITIONAL,
           "LLAMA_DSPARK_SPECFIT_D0_SUNK": "0.634"}
    with pytest.raises(ValueError, match="missing depth"):
        es.check_specfit_env(env, ("--spec-draft-n-max", "4"))
    with pytest.raises(ValueError):  # no explicit d0 sunk cost
        es.check_specfit_env({"LLAMA_DSPARK_SPECFIT": "1", "LLAMA_DSPARK_SPECFIT_COSTS": DS41_KEYED},
                             ("--spec-draft-n-max", "4"))
    es.check_specfit_env({"LLAMA_DSPARK_SPECFIT": "0"}, ())  # disabled: no-op


def test_shipped_ds41_spec_is_valid_and_reaches_depth4():
    ds41 = next(m for m in es.MODELS if m.key == "deepseek-v41-flash")
    n_max = es.spec_draft_n_max(ds41.hybrid_spec_flags)
    assert n_max == 4
    es.check_specfit_env(ds41.hybrid_env, ds41.hybrid_spec_flags)
    dense = es.validate_specfit_costs(es.parse_specfit_costs(ds41.hybrid_env["LLAMA_DSPARK_SPECFIT_COSTS"]), 4)
    assert dense[4] == pytest.approx(4.327)  # measured d=4 is keyed to d=4, not d=3
    # AUDIT FINDING: d=4 is now reachable, but under the measured DS41 cost curve it is never optimal
    # even at P=1 (rate d1 = 2/1.634 = 1.224 > d4 = 5/4.327 = 1.156), so SpecFit caps at d<=1 here.
    assert es.specfit_select_depth([1.0] * 4, 4, 0, dense, True, 0.634) == 1
    assert es.specfit_select_depth([1.0] * 4, 4, 4, dense, True, 0.634) == 4  # reachable (n_min=4)


# ---------- depth-4 winner / full d=0..K search -------------------------------------------------
CONCAVE = "0:1.0,1:1.2,2:1.4,3:1.6,4:1.8"


@needs_wt
@needs_gxx
def test_cxx_depth4_selected_when_optimal(sf_bin):
    assert cxx_select(sf_bin, CONCAVE, 4, HIGH_CONF) == 4
    # Old K=min(n_max, n_costs-1) would cap at 3 with a 4-entry table; now that table is rejected.
    assert cxx_select(sf_bin, LIVE_POSITIONAL, 4, HIGH_CONF) == -1
    # Interior optimum still found (confidence collapses after position 2).
    assert cxx_select(sf_bin, CONCAVE, 4, [0.95, 0.95, 0.01, 0.01]) == 2
    # n_min honoured.
    assert cxx_select(sf_bin, CONCAVE, 4, [0.0] * 4, n_min=3) == 3


@needs_wt
@needs_gxx
def test_cxx_matches_python_mirror_bruteforce(sf_bin):
    rng = random.Random(41)
    for _ in range(60):
        k = rng.randint(1, 6)
        costs = [1.0]
        for _ in range(k):
            costs.append(costs[-1] + rng.uniform(0.05, 1.5))
        probs = [round(rng.random(), 3) for _ in range(k)]
        sunk = round(rng.uniform(0, 0.8), 3)
        cum = rng.randint(0, 1)
        n_min = rng.randint(0, k)
        cstr = ",".join(f"{d}:{c:.4f}" for d, c in enumerate(costs))
        dense = es.validate_specfit_costs(es.parse_specfit_costs(cstr), k)
        py = es.specfit_select_depth(probs, k, n_min, dense, bool(cum), sunk)
        # brute force over the renewal rate
        rates = []
        surv, et = 1.0, 1.0
        for d in range(k + 1):
            if d:
                surv = surv * probs[d - 1] if cum else probs[d - 1]
                et += surv
            rates.append(et / (dense[d] + (sunk if d == 0 else 0.0)) if d >= n_min else -1.0)
        assert rates[py] == pytest.approx(max(rates), rel=1e-6)
        assert cxx_select(sf_bin, cstr, k, probs, n_min=n_min, cum=cum, sunk=sunk) == py


# ---------- explicit d=0 sunk draft latency -----------------------------------------------------
@needs_wt
@needs_gxx
def test_cxx_d0_sunk_draft_latency_flips_choice(sf_bin):
    costs = "0:1.0,1:1.634,2:2.917,3:3.622,4:4.327"
    probs = [0.5, 0.1, 0.1, 0.1]
    # Ignoring the sunk draft: d=0 rate 1/1.0 = 1.0 > d=1 rate 1.5/1.634 = 0.918 -> d=0
    assert cxx_select(sf_bin, costs, 4, probs, sunk=0.0) == 0
    # Charging the already-paid draft (0.634) to d=0: 1/1.634 < 1.5/1.634 -> d=1
    assert cxx_select(sf_bin, costs, 4, probs, sunk=0.634) == 1
    assert es.specfit_select_depth(probs, 4, 0, es.validate_specfit_costs(es.parse_specfit_costs(costs), 4),
                                   True, 0.634) == 1


@needs_wt
def test_speculative_cpp_wires_validation_and_sunk_cost():
    src = SPEC_CPP.read_text()
    assert "std::min<size_t>(4, specfit_costs.size() - 1)" not in src     # clamped c4 log gone
    assert "LLAMA_DSPARK_SPECFIT_D0_SUNK" in src
    assert "llama_specfit_costs_valid(" in src and 'GGML_ABORT("DS41-VERIFY-0' in src
    assert "specfit_cumulative, specfit_d0_sunk)" in src
    # draft forward precedes the depth decision (why d=0 pays the draft)
    assert src.index("int ret = llama_decode(ctx_dft, batch);") < src.index("d_limit = llama_specfit_select_depth(")
    hdr = HDR.read_text()
    assert "std::min(n_max, n_costs - 1)" not in hdr


# ---------------------------------------------------------------------------
# LLAMA_SPEC_EXACT audit
# ---------------------------------------------------------------------------
# Exactness contract for temp<=0 (greedy) on a batch-inexact target (see server-context.cpp L43-70):
EXACT_CONTRACT = {
    "off": "serial on RS/DSpark (exact); batched elsewhere (inexact on non-row-exact targets)",
    "drop": "exact only with speculative checkpoint and -np 1; else warns once and uses stock bonus row",
    "redecode": "exact only with speculative checkpoint and -np 1; else warns once and uses stock bonus row",
    "serial": "exact by construction (single-token verify for every drafter at temp 0)",
    "row": "exact via row-exact CPU kernels; hard-fails unless GGML_ROWEXACT_N>0, -np 1, -ngl 0",
    "batched-greedy-inexact": "NOT exact; measurement instrument only",
}


def _extract(src: str, start: str) -> str:
    i = src.index(start)
    j = src.index("\n}\n", i) + 3
    return src[i:j]


@pytest.fixture(scope="session")
def spec_exact_bin(tmp_path_factory):
    if not SERVER_CPP.is_file() or shutil.which("g++") is None:
        pytest.skip("worktree or g++ unavailable")
    src = SERVER_CPP.read_text()
    enum = src[src.index("enum spec_exact_mode {"):src.index("};", src.index("enum spec_exact_mode {")) + 2]
    prog = "\n".join([
        "#include <cstdio>\n#include <cstdlib>\n#include <cstring>",
        '#define LOG_WRN(...) fprintf(stderr, __VA_ARGS__)',
        enum,
        _extract(src, "static const char * spec_exact_mode_name("),
        _extract(src, "static spec_exact_mode spec_exact_mode_from_env("),
        'int main(){ spec_exact_mode m = spec_exact_mode_from_env(); printf("%d %s\\n", (int) m, spec_exact_mode_name(m)); }',
    ])
    d = tmp_path_factory.mktemp("se")
    (d / "se.cpp").write_text(prog)
    subprocess.run(["g++", "-std=c++17", str(d / "se.cpp"), "-o", str(d / "se")], check=True,
                   capture_output=True, text=True)
    return d / "se"


@needs_wt
@needs_gxx
@pytest.mark.parametrize("val,expect", [
    (None, "off"), ("", "off"), ("off", "off"), ("drop", "drop"), ("redecode", "redecode"),
    ("serial", "serial"), ("row", "row"), ("batched-greedy-inexact", "batched-greedy-inexact"),
    # fail-safe: typos/aliases/case variants never reach the inexact mode
    ("batched", "off"), ("BATCHED-GREEDY-INEXACT", "off"), ("Serial", "off"), (" row", "off"),
    ("batched-greedy-inexact ", "off"), ("1", "off"),
])
def test_spec_exact_env_parser(spec_exact_bin, val, expect):
    env = {"PATH": "/usr/bin:/bin"}
    if val is not None:
        env["LLAMA_SPEC_EXACT"] = val
    out = subprocess.run([str(spec_exact_bin)], env=env, check=True, capture_output=True, text=True)
    assert out.stdout.split()[1] == expect
    if val not in (None, "", "off", *EXACT_CONTRACT):
        assert "unknown LLAMA_SPEC_EXACT" in out.stderr


@needs_wt
def test_spec_exact_mode_contract_matches_source():
    src = SERVER_CPP.read_text()
    names = set(re.findall(r'case SPEC_EXACT_\w+:\s+return "([^"]+)";', src)) | {"off"}
    assert names == set(EXACT_CONTRACT)
    # inexact mode overrides serial and is announced every launch
    usv = _extract(src, "    bool use_serial_speculative_verify(")
    assert usv.index("SPEC_EXACT_BATCHED_UNSAFE") < usv.index("SPEC_EXACT_SERIAL")
    assert "GREEDY OUTPUT IS NOT EXACT" in src
    # row mode hard-fails on unsupported topologies (fail-closed)
    for msg in ("requires GGML_ROWEXACT_N > 0", "requires -np 1", "requires a CPU-only target"):
        assert f"LLAMA_SPEC_EXACT=row {msg}" in src or msg in src
    # drop/redecode degrade (warn once) instead of failing closed: documented, not silently exact
    assert "using the stock bonus row" in src


# ---------------------------------------------------------------------------
# Pinned chat-template dates
# ---------------------------------------------------------------------------
def test_pinned_chat_template_kwargs_formats_match_chat_cpp():
    kw = json.loads(es.pinned_chat_template_kwargs("2026-12-04"))
    assert kw == {"date_string": "04 Dec 2026", "datetime": "Dec 04 2026"}
    assert es.pinned_chat_template_kwargs("2026-12-04") == es.pinned_chat_template_kwargs("2026-12-04")
    for bad in ("2026-13-01", "04/12/2026", "2026-12-4", "", "20261204"):
        with pytest.raises(ValueError):
            es.pinned_chat_template_kwargs(bad)


@needs_wt
def test_chat_cpp_kwargs_override_wallclock_date():
    src = (WT / "common" / "chat.cpp").read_text()
    body = _extract(src, "static json common_chat_extra_context(")
    assert '"%d %b %Y"' in body and '"%b %d %Y"' in body
    i = src.index("params.extra_context = common_chat_extra_context();")
    assert src.index("params.extra_context[el.first] = json::parse(el.second);", i) > i  # kwargs win


def test_build_command_injects_pinned_date(monkeypatch, tmp_path):
    fake = tmp_path / "f"
    fake.write_text("")
    monkeypatch.setattr(es, "PROD_GPU_SERVER", fake)
    monkeypatch.setattr(es, "PROD_CPU_SERVER", fake)
    spec = dataclasses.replace(next(m for m in es.MODELS if m.key == "deepseek-v41-flash"), model_path=str(fake))
    cmd, env = es.build_command_and_env(spec, "hybrid", "127.0.0.1", 8080, 4096, 1, "2026-12-04")
    i = cmd.index("--chat-template-kwargs")
    assert json.loads(cmd[i + 1])["date_string"] == "04 Dec 2026"
    assert env["LLAMA_DSPARK_SPECFIT_COSTS"] == es.DS41_SPECFIT_COSTS
    cmd2, _ = es.build_command_and_env(spec, "hybrid", "127.0.0.1", 8080, 4096, 1)
    assert "--chat-template-kwargs" not in cmd2
    bad = dataclasses.replace(spec, hybrid_env={**spec.hybrid_env, "LLAMA_DSPARK_SPECFIT_COSTS": LIVE_POSITIONAL})
    with pytest.raises(ValueError):
        es.build_command_and_env(bad, "hybrid", "127.0.0.1", 8080, 4096, 1)


# ---------------------------------------------------------------------------
# DS41-CONF.1 calibration harness
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Cycle:
    """One DSpark verify cycle: per-position confidences, depth actually drafted, tokens accepted."""
    conf: tuple[float, ...]
    drafted: int
    accepted: int


def _logit(p: float) -> float:
    p = min(max(p, 1e-6), 1 - 1e-6)
    return math.log(p / (1 - p))


def _sigmoid(x: float) -> float:
    return 1.0 / (1.0 + math.exp(-x))


def at_risk_observations(cycles):
    """Conditional acceptance observations (position j, conf_j, accepted?) for positions actually at risk.

    Position j is at risk only if it was drafted AND every earlier position was accepted. Positions
    beyond a SpecFit early stop are censored, never counted as rejections (the uncensoring step)."""
    obs = []
    for c in cycles:
        for j in range(c.drafted):
            if j > c.accepted:
                break
            obs.append((j, c.conf[j], 1 if j < c.accepted else 0))
    return obs


def km_survival(cycles, k: int) -> list[float]:
    """Kaplan-Meier S(j) = P(first j drafts all accepted), right-censored at the drafted depth."""
    s, out = 1.0, []
    for j in range(k):
        at_risk = sum(1 for c in cycles if c.drafted > j and c.accepted >= j)
        events = sum(1 for c in cycles if c.drafted > j and c.accepted == j)
        if at_risk:
            s *= 1.0 - events / at_risk
        out.append(s)
    return out


def naive_survival(cycles, k: int) -> list[float]:
    """Censoring-blind estimator (treats un-drafted positions as rejected) -- biased low."""
    n = len(cycles)
    return [sum(1 for c in cycles if c.accepted > j) / n for j in range(k)]


def fit_temperature(obs, lo: float = 0.05, hi: float = 20.0, iters: int = 80) -> float:
    """Golden-section search on log T minimising Bernoulli NLL of sigmoid(logit(conf)/T)."""
    def nll(log_t):
        t = math.exp(log_t)
        tot = 0.0
        for _, c, y in obs:
            q = min(max(_sigmoid(_logit(c) / t), 1e-9), 1 - 1e-9)
            tot -= y * math.log(q) + (1 - y) * math.log(1 - q)
        return tot
    a, b = math.log(lo), math.log(hi)
    g = (math.sqrt(5) - 1) / 2
    x1, x2 = b - g * (b - a), a + g * (b - a)
    f1, f2 = nll(x1), nll(x2)
    for _ in range(iters):
        if f1 < f2:
            b, x2, f2 = x2, x1, f1
            x1 = b - g * (b - a)
            f1 = nll(x1)
        else:
            a, x1, f1 = x1, x2, f2
            x2 = a + g * (b - a)
            f2 = nll(x2)
    return math.exp((a + b) / 2)


def binary_entropy(p: float) -> float:
    p = min(max(p, 1e-12), 1 - 1e-12)
    return -(p * math.log2(p) + (1 - p) * math.log2(1 - p))


def calibration_report(obs, t: float = 1.0, n_bins: int = 10) -> dict:
    """ECE, mean predicted entropy, empirical outcome entropy, NLL (bits) at temperature t."""
    bins = [[0, 0.0, 0.0] for _ in range(n_bins)]
    nll = ent = 0.0
    for _, c, y in obs:
        q = _sigmoid(_logit(c) / t)
        b = bins[min(int(q * n_bins), n_bins - 1)]
        b[0] += 1
        b[1] += q
        b[2] += y
        qq = min(max(q, 1e-12), 1 - 1e-12)
        nll -= (y * math.log2(qq) + (1 - y) * math.log2(1 - qq))
        ent += binary_entropy(q)
    n = len(obs)
    ece = sum(abs(b[1] - b[2]) for b in bins if b[0]) / n
    rate = sum(y for _, _, y in obs) / n
    return {"n": n, "ece": ece, "mean_pred_entropy": ent / n, "outcome_entropy": binary_entropy(rate),
            "nll_bits": nll / n}


def synth_cycles(n: int, true_t: float, k: int = 4, seed: int = 41, specfit_costs=None, sunk: float = 0.0):
    """Synthetic DS41 cycles: reported conf is over/under-confident by true_t; optional SpecFit truncation."""
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        conf = tuple(_sigmoid(rng.gauss(1.0, 1.5)) for _ in range(k))
        drafted = k
        if specfit_costs is not None:
            drafted = es.specfit_select_depth(list(conf), k, 0, specfit_costs, True, sunk)
        acc = 0
        while acc < drafted and rng.random() < _sigmoid(_logit(conf[acc]) / true_t):
            acc += 1
        out.append(Cycle(conf, drafted, acc))
    return out


def test_conf1_at_risk_never_counts_censored_positions():
    cyc = [Cycle((0.9, 0.9, 0.9, 0.9), drafted=2, accepted=2),   # fully accepted, censored at 2
           Cycle((0.9, 0.9, 0.9, 0.9), drafted=4, accepted=1)]   # rejected at position 1
    obs = at_risk_observations(cyc)
    assert obs == [(0, 0.9, 1), (1, 0.9, 1), (0, 0.9, 1), (1, 0.9, 0)]


def test_conf1_km_uncensors_random_truncation():
    """Non-informative censoring (random depth): KM recovers the uncensored survival, naive does not."""
    full = synth_cycles(6000, 1.0, seed=1)
    rng = random.Random(2)
    trunc = []
    for c in full:
        d = rng.randint(1, 4)
        trunc.append(Cycle(c.conf, d, min(c.accepted, d)))
    ref = naive_survival(full, 4)
    km = km_survival(trunc, 4)
    for j in range(4):
        assert km[j] == pytest.approx(ref[j], abs=0.03)
    assert naive_survival(trunc, 4)[3] < ref[3] - 0.05


def test_conf1_specfit_censoring_is_informative_use_conditional_model():
    """SpecFit truncates on confidence, so censoring is informative and marginal KM is biased.
    The at-risk conditional likelihood stays valid: fit T there, then integrate the model."""
    true_t = 1.5
    full = synth_cycles(6000, true_t, seed=3)
    costs = es.validate_specfit_costs(es.parse_specfit_costs(CONCAVE), 4)
    trunc = synth_cycles(6000, true_t, seed=3, specfit_costs=costs, sunk=0.2)
    assert any(c.drafted < 4 for c in trunc)
    ref = naive_survival(full, 4)
    t = fit_temperature(at_risk_observations(trunc))
    assert t == pytest.approx(true_t, rel=0.15)
    model = [sum(math.prod(_sigmoid(_logit(c.conf[m]) / t) for m in range(j + 1)) for c in trunc) / len(trunc)
             for j in range(4)]
    for j in range(4):
        assert model[j] == pytest.approx(ref[j], abs=0.03)


@pytest.mark.parametrize("true_t", [0.5, 1.0, 2.0])
def test_conf1_temperature_scaling_recovers_t(true_t):
    obs = at_risk_observations(synth_cycles(4000, true_t, seed=7))
    assert fit_temperature(obs) == pytest.approx(true_t, rel=0.12)


def test_conf1_temperature_scaling_reduces_ece_and_nll():
    obs = at_risk_observations(synth_cycles(4000, 2.5, seed=9))
    t = fit_temperature(obs)
    raw, cal = calibration_report(obs, 1.0), calibration_report(obs, t)
    assert cal["ece"] < raw["ece"] and cal["ece"] < 0.03
    assert cal["nll_bits"] < raw["nll_bits"]
    # over-confident raw head (true_t > 1) has too-low predictive entropy; scaling raises it
    assert raw["mean_pred_entropy"] < cal["mean_pred_entropy"] <= cal["outcome_entropy"] + 1e-9


def test_conf1_entropy_fixture_values():
    assert binary_entropy(0.5) == pytest.approx(1.0)
    assert binary_entropy(0.0) == pytest.approx(0.0, abs=1e-9)
    rep = calibration_report([(0, 0.5, 1), (0, 0.5, 0)])
    assert rep["ece"] == pytest.approx(0.0) and rep["nll_bits"] == pytest.approx(1.0)
