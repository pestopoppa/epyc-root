#!/usr/bin/env python3
"""Build measured ``chain_timeline`` (amd-ai-lab.chain_timeline.v1) from a preserved .xz trace pair.

Only measured kernel durations (End-Start of KERNEL_DISPATCH rows) are used. No gap/prologue
segments are emitted (not observable on gfx90a). span_us == sum of measured kernel durations,
so saved_us == before.span_us - after.span_us == measured GPU-ms delta * 1000.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import lzma
import re
from collections import Counter
from pathlib import Path

RETAINED = Path("/mnt/raid0/llm/state/retained-traces/amd-ai-lab-20261206/c26-campaign-20261130")
SCOREBOARD = Path(__file__).resolve().parents[2] / "data" / "serving_scoreboard.json"
TOP_N = 10
WAVE5 = {
    "step": "Wave 5 (Ink2+35g)",
    "commit": "cc512e8cd",
    "before": "w5_ink2_trace_off/3124826_kernel_trace.csv.xz",
    "after": "w5_ink2_trace_on/3125102_kernel_trace.csv.xz",
}


def short_name(name: str) -> str:
    name = re.sub(r"^void\s+", "", name)
    name = re.sub(r"\(.*$", "", name) if not name.startswith("Cijk") else name[:48]
    return name[:72]


def load(path: Path) -> tuple[Counter, Counter, str]:
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    dur: Counter = Counter()
    cnt: Counter = Counter()
    with lzma.open(path, "rt") as fh:
        for r in csv.DictReader(fh):
            if r["Kind"] != "KERNEL_DISPATCH":
                continue
            k = short_name(r["Kernel_Name"])
            dur[k] += int(r["End_Timestamp"]) - int(r["Start_Timestamp"])
            cnt[k] += 1
    return dur, cnt, sha


def lane(dur: Counter, cnt: Counter, names: list[str], commit: str) -> dict:
    kernels, t = [], 0.0
    for n in names:
        us = dur[n] / 1000.0
        kernels.append({"name": n, "start_us": round(t, 3), "dur_us": round(us, 3), "launches": cnt[n]})
        t += us
    rest = [n for n in dur if n not in names]
    if rest:
        us = sum(dur[n] for n in rest) / 1000.0
        kernels.append({"name": f"other kernels ({len(rest)} names)", "start_us": round(t, 3),
                        "dur_us": round(us, 3), "launches": sum(cnt[n] for n in rest)})
        t += us
    return {"commit": commit, "launches": sum(cnt.values()), "span_us": round(sum(dur.values()) / 1000.0, 3),
            "kernels": kernels}


def build(spec: dict = WAVE5, root: Path = RETAINED) -> dict:
    bp, ap = root / spec["before"], root / spec["after"]
    bd, bc, bs = load(bp)
    ad, ac, as_ = load(ap)
    tot = bd + ad
    names = [n for n, _ in tot.most_common(TOP_N)]
    before = lane(bd, bc, names, spec["commit"])
    after = lane(ad, ac, names, spec["commit"])
    return {
        "schema": "amd-ai-lab.chain_timeline.v1",
        "unit": "us",
        "window": "capture_total",
        "n_windows": 1,
        "basis": "measured kernel durations summed per kernel name over the whole ABBA capture; "
                 "no gap/prologue segments (not observable on gfx90a)",
        "before": before,
        "after": after,
        "saved_us": round(before["span_us"] - after["span_us"], 3),
        "internal": {"before_trace": str(bp), "after_trace": str(ap),
                     "before_sha256": bs, "after_sha256": as_},
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true", help="attach to data/serving_scoreboard.json")
    a = ap.parse_args()
    ct = build()
    if a.write:
        sb = json.loads(SCOREBOARD.read_text())
        hit = [lv for lv in sb["levers"] if lv["step"] == WAVE5["step"]]
        assert len(hit) == 1
        hit[0]["chain_timeline"] = ct
        SCOREBOARD.write_text(json.dumps(sb, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({k: v for k, v in ct.items() if k not in ("before", "after", "internal")}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
