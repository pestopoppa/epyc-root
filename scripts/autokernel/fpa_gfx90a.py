"""AKX-FPA-GFX90A-1: offline deterministic gfx90a Formal Performance Analyzer.

Pure analytic launch-geometry model (no GPU). Equations:
  occupancy : waves/SIMD = min(slots_per_simd, floor(vgpr_file/vgpr_per_wave),
              floor(lds_per_cu/lds_per_wg)*waves_per_wg/simd_per_cu)
  slot bound: rounds = ceil(n_wg / (cu * wg_per_cu))   (wave-slot residency)
  memory    : t_mem = bytes / hbm_bw ; bytes = threads * bytes_per_thread
  MFMA      : t_mfma = flops / peak_fp16 ; overlap t = max(t_mem, t_mfma)+(1-ovl)*min(..)
Calibration scalars are fitted by the caller on TRAIN data only (see fit()).
Fail-closed: any missing/invalid spec or launch raises FPAError.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np

SPEC = {"cu": 104, "wave": 64, "simd_per_cu": 4, "slots_per_simd": 8,
        "lds_bytes": 65536, "vgpr_per_simd_lane": 512, "hbm_bps": 1.6e12,
        "fp16_mfma_flops": 181e12}


class FPAError(ValueError):
    pass


def validate_spec(spec: dict | None) -> dict:
    if not isinstance(spec, dict):
        raise FPAError("spec missing")
    for k in SPEC:
        x = spec.get(k)
        if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x) or x <= 0:
            raise FPAError(f"spec field {k!r} missing/invalid: {x!r}")
    if spec["wave"] != 64:
        raise FPAError("gfx90a is wave64")
    return spec


@dataclass(frozen=True)
class Launch:
    name: str
    wg: int          # threads per workgroup
    grid: int        # total threads (HSA grid size, x*y*z)
    lds: int = 0     # bytes per workgroup
    scratch: int = 0
    vgprs: int = 128  # per-lane; assumption when unprofiled
    mfma: bool = False


def _chk(l: Launch) -> None:
    if not isinstance(l, Launch):
        raise FPAError("launch missing")
    if not (0 < l.wg <= 1024) or l.grid <= 0 or l.lds < 0 or l.scratch < 0:
        raise FPAError(f"invalid launch {l.name!r}")
    if not (1 <= l.vgprs <= 512):
        raise FPAError(f"invalid vgprs {l.vgprs}")


def occupancy(l: Launch, spec: dict = SPEC) -> dict:
    validate_spec(spec)
    _chk(l)
    if l.lds > spec["lds_bytes"]:
        raise FPAError("LDS exceeds 64 KiB")
    wpw = math.ceil(l.wg / spec["wave"])
    by_slots = spec["slots_per_simd"]
    by_vgpr = spec["vgpr_per_simd_lane"] // l.vgprs
    wg_lds = spec["lds_bytes"] // l.lds if l.lds else 10**9
    by_lds = wg_lds * wpw / spec["simd_per_cu"]
    w_simd = min(by_slots, by_vgpr, by_lds)
    wg_per_cu = max(1, int(w_simd * spec["simd_per_cu"] // wpw))
    n_wg = math.ceil(l.grid / l.wg)
    rounds = math.ceil(n_wg / (spec["cu"] * wg_per_cu))
    return {"waves_per_wg": wpw, "waves_per_simd": w_simd, "wg_per_cu": wg_per_cu,
            "n_wg": n_wg, "rounds": rounds, "occ": w_simd / spec["slots_per_simd"]}


FEATS = ("one", "rounds", "mem_us", "mfma_us")


def features(l: Launch, bytes_per_thread: float, flops_per_thread: float,
             spec: dict = SPEC) -> list[float]:
    o = occupancy(l, spec)
    mem = l.grid * bytes_per_thread / spec["hbm_bps"] * 1e6
    mf = l.grid * flops_per_thread / spec["fp16_mfma_flops"] * 1e6 if l.mfma else 0.0
    return [1.0, float(o["rounds"]) / max(o["occ"], 1 / 8), mem, mf]


def fit(train: list[tuple[Launch, float]], bpt: float = 16.0, fpt: float = 4096.0):
    """Non-negative LS on TRAIN only -> coefficient vector (launch us, per-round us,
    memory scale, mfma scale)."""
    if len(train) < 4:
        raise FPAError("too few train rows")
    X = np.array([features(l, bpt, fpt) for l, _ in train])
    y = np.array([t for _, t in train])
    c = np.linalg.lstsq(X, y, rcond=None)[0]
    for _ in range(50):  # active-set clip to non-negative
        neg = c < 0
        if not neg.any():
            break
        keep = ~neg
        c = np.zeros(4)
        c[keep] = np.linalg.lstsq(X[:, keep], y, rcond=None)[0]
    return c


def predict(l: Launch, coef, bpt: float = 16.0, fpt: float = 4096.0) -> float:
    return float(np.dot(coef, features(l, bpt, fpt)))


def spearman(a, b):
    from scipy.stats import spearmanr
    r = spearmanr(a, b)
    return float(r.statistic), float(r.pvalue)


def _rows(p):
    with open(p, newline="") as fh:
        return list(csv.DictReader(fh))


def load_traces(paths):
    cfg = {}
    for p in paths:
        for r in _rows(p):
            if r["Kernel_Name"].startswith("__amd_rocclr"):
                continue
            wg = int(r["Workgroup_Size_X"]) * int(r["Workgroup_Size_Y"]) * int(r["Workgroup_Size_Z"])
            grid = int(r["Grid_Size_X"]) * int(r["Grid_Size_Y"]) * int(r["Grid_Size_Z"])
            key = (r["Kernel_Name"], wg, grid, int(r["Group_Segment_Size"]), int(r["Private_Segment_Size"]))
            cfg.setdefault(key, []).append((int(r["End_Timestamp"]) - int(r["Start_Timestamp"])) / 1e3)
    out = []
    for (n, wg, grid, lds, scr), v in sorted(cfg.items()):
        out.append((Launch(n, wg, grid, lds, scr, mfma=n.startswith("Cijk")), float(np.median(v))))
    return out


def split_by_kernel(rows):
    """Deterministic held-out split by kernel *name* hash (no family leakage)."""
    tr, te = [], []
    for l, t in rows:
        h = int(hashlib.sha256(l.name.encode()).hexdigest(), 16) % 2
        (te if h else tr).append((l, t))
    return tr, te


def main(argv=None):
    paths = sorted(Path("/mnt/raid0/llm/tmp").glob("rocprof_*/*_kernel_trace.csv"))
    rows = load_traces(paths)
    tr, te = split_by_kernel(rows)
    coef = fit(tr)
    rho, p = spearman([predict(l, coef) for l, _ in te], [t for _, t in te])
    rho_tr, _ = spearman([predict(l, coef) for l, _ in tr], [t for _, t in tr])
    verdict = "GO" if rho >= 0.85 else "DROP"
    rec = {"task": "AKX-FPA-GFX90A-1", "verdict": verdict, "heldout_spearman_rho": rho,
           "p_value": p, "train_rho": rho_tr, "n_train": len(tr), "n_test": len(te),
           "split": "sha256(kernel_name)%2, configs deduped by (name,wg,grid,lds,scratch), median latency",
           "calibration_coef_train_only": [float(x) for x in coef],
           "trace_paths": [str(x) for x in paths]}
    if verdict == "DROP":
        rec["diagnosis"] = ("traces lack per-dispatch bytes/FLOPs/VGPR counts; model sees only launch "
                            "geometry+LDS, so per-kernel arithmetic intensity is unobserved")
    out = Path("/mnt/raid0/llm/tmp/dec14_probes/akx_fpa_gfx90a_receipt.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rec, indent=1))
    print(json.dumps({k: rec[k] for k in ("verdict", "heldout_spearman_rho", "p_value", "n_train", "n_test")}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
