#!/usr/bin/env python3
"""WP-15 offline replay of dispatch.v1 joined to serving_call.v1. Read-only, no routing change.

Complements epyc-orchestrator ``scripts/analysis/wp15_kv_instance_replay.py`` with the
request_id join, per-instance timeline, incumbent baseline and arm (c).

Modelling assumptions (echoed in the report):
* every worker's records are merged globally; the replayed fleet state is fleet-wide;
* a replayed request holds its instance from ts_arrival to the RECORDED ts_end (service
  time is not re-simulated);
* incumbent = sticky session, else first idle instance in preference order, else fewest
  requests (a model of the live rule, not its code);
* arm (c) reads KV_tokens as reserved (prompt + budget) tokens in thousands, per unit speed;
* queue_wait_proxy = reserved tokens per unit speed already on the chosen instance at
  arrival. It is in TOKENS, not milliseconds.
"""
from __future__ import annotations

import argparse
import hashlib
import heapq
import json
import math
from collections import Counter
from datetime import datetime
from pathlib import Path

DISPATCH = "epyc.orchestrator.dispatch.v1"
SERVING = "epyc.orchestrator.serving_call.v1"
CHARS_PER_TOKEN = 3.576
THRESHOLD = 1.05
DEFAULT_PORTS = (8070, 8080, 8180)  # preference order: full, half, half
DEFAULT_SPEEDS = (1.0, 0.5, 0.5)  # assumed, not measured
WEIGHTS = ((1.0, 0.0), (0.75, 0.25), (0.5, 0.5), (0.25, 0.75), (0.0, 1.0))


def parse_ts(value):
    if not isinstance(value, str):
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def load_records(paths, schema, stats=None):
    """Records of one schema from many files, deduplicated and sorted by time."""
    stats = Counter() if stats is None else stats
    seen, out = set(), []
    time_key = "ts_arrival" if schema == DISPATCH else "ts_start"
    for path in paths:
        with open(path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if not line.strip():
                    continue
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    stats["malformed_lines"] += 1
                    continue
                if not isinstance(rec, dict) or rec.get("schema") != schema:
                    stats["other_schema"] += 1
                    continue
                if schema == DISPATCH and rec.get("kind") != "dispatch":
                    stats["non_dispatch_kind"] += 1
                    continue
                rid = rec.get("record_id")
                if rid is not None:
                    if rid in seen:
                        stats["duplicate_records"] += 1
                        continue
                    seen.add(rid)
                out.append(rec)

    def key(rec):
        ts = parse_ts(rec.get(time_key))
        return (ts is None, ts or 0.0, str(rec.get("record_id")))

    return sorted(out, key=key)


def join(dispatches, servings):
    """One-to-one (dispatch, serving_call|None) pairs on request_id.

    A request_id can carry several calls; each dispatch takes the unused call with the
    same port (when both report one) and then the nearest ts_end.
    """
    by_id = {}
    for call in servings:
        rid = (call.get("caller") or {}).get("request_id")
        if rid:
            by_id.setdefault(rid, []).append(call)
    pairs = []
    for rec in dispatches:
        candidates = by_id.get(rec.get("request_id")) or []
        match = None
        if candidates:
            port = (rec.get("instance") or {}).get("port")
            end = parse_ts(rec.get("ts_end"))

            def distance(i):
                call = candidates[i]
                other = (call.get("server") or {}).get("port")
                call_end = parse_ts(call.get("ts_end"))
                gap = abs(call_end - end) if call_end is not None and end is not None else math.inf
                return (bool(port and other and port != other), gap, i)

            match = candidates.pop(min(range(len(candidates)), key=distance))
        pairs.append((rec, match))
    return pairs


def to_requests(pairs, chars_per_token=CHARS_PER_TOKEN, stats=None):
    """Normalise dispatched pairs; undispatched or unsizable rows are counted and dropped."""
    stats = Counter() if stats is None else stats
    out = []
    for rec, call in pairs:
        result = (call or {}).get("result") or {}
        request = rec.get("request") or {}
        arrival, start, end = (parse_ts(rec.get(k)) for k in ("ts_arrival", "ts_dispatch", "ts_end"))
        port = (rec.get("instance") or {}).get("port")
        if arrival is None or start is None or end is None or port is None or end < start:
            stats["dropped_not_dispatched_or_bad_time"] += 1
            continue
        prompt, source = result.get("prompt_tokens"), "serving_call"
        if prompt is None:
            prompt, source = rec.get("prompt_tokens"), "dispatch"
        if prompt is None and request.get("prompt_chars") is not None:
            prompt, source = request["prompt_chars"] / chars_per_token, "chars_estimate"
        if prompt is None:
            stats["dropped_no_length"] += 1
            continue
        cached = result.get("cached_prompt_tokens")
        if cached is None:
            cached = rec.get("cached_prompt_tokens")
        stats[f"length_from_{source}"] += 1
        out.append({
            "id": rec.get("request_id") or rec.get("record_id"),
            "arrival": arrival, "start": start, "end": end, "port": port,
            "prompt": max(0, round(prompt)),
            "budget": max(0, request.get("n_tokens_budget") or 0),
            "cached": max(0, cached or 0),
            "session": (rec.get("session") or {}).get("key"),
            "joined": call is not None,
        })
    return sorted(out, key=lambda r: (r["arrival"], str(r["id"])))


def timeline(requests):
    """Observed per-instance step function over [ts_dispatch, ts_end); releases first on ties."""
    events = []
    for r in requests:
        if r["end"] > r["start"]:
            events.append((r["start"], 1, r["port"], r))
            events.append((r["end"], -1, r["port"], r))
    events.sort(key=lambda e: (e[0], e[1], e[2]))
    state, out = {}, []
    for ts, sign, port, r in events:
        slot = state.setdefault(port, {"requests": 0, "prompt_tokens": 0, "total_tokens": 0})
        slot["requests"] += sign
        slot["prompt_tokens"] += sign * r["prompt"]
        slot["total_tokens"] += sign * (r["prompt"] + r["budget"])
        out.append({"ts": ts, "port": port, **slot})
    return out


def incumbent(state, req, sticky):
    if sticky is not None:
        return sticky
    n = state["requests"]
    return next((i for i in range(len(n)) if n[i] == 0), min(range(len(n)), key=lambda i: (n[i], i)))


def token_balanced(load_key):
    """Arms (a) load_key='prompt' and (b) load_key='total'."""

    def select(state, req, sticky):
        speeds, load = state["speeds"], state[load_key]
        length = req["prompt"] + (req["budget"] if load_key == "total" else 0)
        # The mean includes the arriving request, so an empty fleet still has a usable cap.
        cap = THRESHOLD * (sum(load) + length) / sum(speeds)
        ids = range(len(speeds))
        under = [i for i in ids if (load[i] + length) / speeds[i] <= cap]
        if under:
            return min(under, key=lambda i: (state["requests"][i], load[i] / speeds[i], i))
        return min(ids, key=lambda i: ((load[i] + length) / speeds[i], i))

    return select


def weighted(a, b):
    """Arm (c): lowest a*KV_ktokens/speed + b*in_flight; ties go to preference order."""

    def select(state, req, sticky):
        speeds = state["speeds"]
        return min(range(len(speeds)), key=lambda i: (
            a * state["total"][i] / 1000.0 / speeds[i] + b * state["requests"][i], i))

    return select


def percentile(values, q):
    """Nearest-rank percentile, None when empty."""
    if not values:
        return None
    return sorted(values)[max(0, math.ceil(q * len(values)) - 1)]


def replay(requests, select, speeds):
    n = len(speeds)
    state = {"speeds": speeds, "requests": [0] * n, "prompt": [0] * n, "total": [0] * n}
    held, last = [], {}
    waits, imbalance, contended, placements = [], [], [], []
    returning = kept = cached_returning = cached_kept = 0

    def apply(i, req, sign):
        state["requests"][i] += sign
        state["prompt"][i] += sign * req["prompt"]
        state["total"][i] += sign * (req["prompt"] + req["budget"])

    for seq, req in enumerate(requests):
        while held and held[0][0] <= req["arrival"]:
            _, _, i, old = heapq.heappop(held)
            apply(i, old, -1)
        sticky = last.get(req["session"]) if req["session"] else None
        i = select(state, req, sticky)
        placements.append(i)
        waits.append(state["total"][i] / speeds[i])
        apply(i, req, 1)
        heapq.heappush(held, (req["end"], seq, i, req))
        mean = sum(state["total"]) / sum(speeds)
        if mean > 0:
            ratio = max(t / s for t, s in zip(state["total"], speeds)) / mean
            imbalance.append(ratio)
            if sum(state["requests"]) >= 2:
                contended.append(ratio)
        if sticky is not None:
            returning += 1
            kept += i == sticky
            cached_returning += req["cached"]
            cached_kept += req["cached"] if i == sticky else 0
        if req["session"]:
            last[req["session"]] = i
    return {
        "n": len(requests),
        "max_imbalance": max(imbalance, default=None),
        "max_imbalance_contended": max(contended, default=None),
        "n_contended": len(contended),
        "queue_wait_proxy_tokens_p50": percentile(waits, 0.50),
        "queue_wait_proxy_tokens_p95": percentile(waits, 0.95),
        "returning_requests": returning,
        "kv_hit_preservation_rate": kept / returning if returning else None,
        "cached_tokens_preserved_rate": cached_kept / cached_returning if cached_returning else None,
        "placements": dict(sorted(Counter(placements).items())),
    }


def build_arms():
    arms = {
        "incumbent": incumbent,
        "a_token_balanced": token_balanced("prompt"),
        "b_l_total": token_balanced("total"),
    }
    arms.update({f"c_weighted_a{a}_b{b}": weighted(a, b) for a, b in WEIGHTS})
    return arms


def build_report(dispatch_paths, serving_paths, ports=DEFAULT_PORTS, speeds=DEFAULT_SPEEDS,
                 all_ports=False, chars_per_token=CHARS_PER_TOKEN):
    if len(ports) != len(speeds) or not speeds or min(speeds) <= 0:
        raise ValueError("ports and speeds must be equal-length, with positive speeds")
    d_stats, s_stats, r_stats = Counter(), Counter(), Counter()
    dispatches = load_records(dispatch_paths, DISPATCH, d_stats)
    servings = load_records(serving_paths, SERVING, s_stats)
    pairs = join(dispatches, servings)
    requests = to_requests(pairs, chars_per_token, r_stats)
    population = requests if all_ports else [r for r in requests if r["port"] in ports]
    steps = timeline(requests)
    peaks = {}
    for step in steps:
        peak = peaks.setdefault(str(step["port"]), {"requests": 0, "total_tokens": 0})
        for key in peak:
            peak[key] = max(peak[key], step[key])
    arms = {name: replay(population, sel, list(speeds)) for name, sel in build_arms().items()}
    returning = sum(1 for count in Counter(r["session"] for r in population if r["session"]).values()
                    if count > 1)
    return {
        "inputs": {str(p): hashlib.sha256(Path(p).read_bytes()).hexdigest()
                   for p in [*dispatch_paths, *serving_paths]},
        "counts": {
            "dispatch_records": len(dispatches),
            "serving_call_records": len(servings),
            "joined_on_request_id": sum(call is not None for _, call in pairs),
            "dispatched_usable": len(requests),
            "replayed": len(population),
            "replayed_joined": sum(r["joined"] for r in population),
            "returning_sessions": returning,
            "dispatch_methods": dict(Counter(str(r.get("method")) for r in dispatches)),
            "records_with_fleet_state": sum(bool(r.get("fleet_at_arrival")) for r in dispatches),
            "dispatch_load": dict(d_stats), "serving_load": dict(s_stats), "normalise": dict(r_stats),
        },
        "population": "all_ports_synthetic_not_fleet" if all_ports else "recorded_on_fleet_ports",
        "judgeable": False,  # needs the predeclared two-window WP-15.3 rule; never set here
        "config": {"ports": list(ports), "speeds": list(speeds), "threshold": THRESHOLD,
                   "chars_per_token": chars_per_token, "assumptions": __doc__.split("\n\n", 2)[2]},
        "observed_peak_in_flight": peaks,
        "arms": arms,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dispatch", nargs="+", required=True, type=Path)
    ap.add_argument("--serving", nargs="+", required=True, type=Path)
    ap.add_argument("--ports", default=",".join(map(str, DEFAULT_PORTS)))
    ap.add_argument("--speeds", default=",".join(map(str, DEFAULT_SPEEDS)))
    ap.add_argument("--all-ports", action="store_true",
                    help="replay every dispatched row as if it were fleet traffic (mechanics check only)")
    ap.add_argument("--out", type=Path)
    args = ap.parse_args(argv)
    report = build_report(args.dispatch, args.serving, [int(p) for p in args.ports.split(",")],
                          [float(s) for s in args.speeds.split(",")], args.all_ports)
    text = json.dumps(report, indent=2)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
