#!/usr/bin/env python3
"""Verify cache, identity and timings in two C22 functional replays."""

import argparse
import gzip
import json
import math
from pathlib import Path
from statistics import median


def gap_overlap(row):
    result = row["requests"]
    start, end = result["return_bounds_monotonic_ns"]
    events = result["peer"]["events_monotonic_ns"]
    return [(right - left) / 1e6 for left, right in zip(events, events[1:])
            if right >= start and left <= end]


def p99(values):
    return sorted(values)[math.ceil(len(values) * .99) - 1] if values else None


def key(row):
    return {k: row[k] for k in ("scenario", "layout", "eager_idle", "ram_mib")}


def first_difference(a, b):
    for i, (x, y) in enumerate(zip(a, b), 1):
        if x != y:
            return i
    return min(len(a), len(b)) + 1 if len(a) != len(b) else None


def read_json(path):
    if path.suffix == ".gz":
        with gzip.open(path, "rt") as stream:
            return json.load(stream)
    return json.loads(path.read_text())


def compact(row):
    ret = row["requests"]["return"]
    peer = row["requests"]["peer"]
    gaps = gap_overlap(row)
    return {
        "cache_n": ret["timings"]["cache_n"],
        "prompt_n": ret["timings"]["prompt_n"],
        "return_ttft_ms": ret["ttft_ms"],
        "return_wall_ms": ret["wall_ms"],
        "peer_wall_ms": peer["wall_ms"],
        "max_elapsed_from_peer_start_ms": max(peer["wall_ms"],
            (row["requests"]["return_bounds_monotonic_ns"][1] - peer["client_start_monotonic_ns"]) / 1e6),
        "peer_overlapping_event_gaps": len(gaps),
        "peer_overlapping_gap_p99_ms": p99(gaps),
        "pressure_save_elapsed_ms": row["pressure_save_ms"],
        "events": row["forward_log_counts"],
    }


def compare(run, build):
    arms = run["arms"]
    pairs = []
    for a, b in zip(arms[::2], arms[1::2]):
        assert key(a) == key(b)
        assert (a["variant"], b["variant"]) == ("baseline", "candidate")
        for row in a, b:
            assert "error" not in row and row["cleanup"]["pid_absent"]
            assert row["cpu_affinity"] == [24, 25, 26, 27]
            assert set(row["thread_affinity_samples"]) == {"healthy", "peer_generating", "after_return"}
            assert all(len(sample) > 1 and all(mask and set(mask) <= {24, 25, 26, 27}
                                                for mask in sample.values())
                       for sample in row["thread_affinity_samples"].values())
            assert row["binary_sha256"] == build["binary_sha256"]
            assert row["mapped_server_impl"]["sha256"] == build[f'{row["variant"]}_impl_sha256']
            response = row["requests"]["return"]
            assert len(response["tokens"]) == 12 and response["ttft_ms"] > 0
            assert response["timings"]["cache_n"] + response["timings"]["prompt_n"] == response["prompt_count"]
        assert all(a["requests"][label]["prompt_sha256"] == b["requests"][label]["prompt_sha256"]
                   for label in a["requests"] if label != "return_bounds_monotonic_ns")
        original, candidate = compact(a), compact(b)
        assert a["requests"]["return"]["tokens"] == b["requests"]["return"]["tokens"]
        if a["layout"] == "split" or a["ram_mib"] == 0:
            assert original["cache_n"] == candidate["cache_n"]
            assert not candidate["events"]["pressure_saves"] and not candidate["events"]["restore_retries"]
        elif a["ram_mib"] == 64:
            assert original["cache_n"] == 0 and candidate["prompt_n"] == 2
            assert candidate["events"]["restore_retries"] >= 1 and candidate["events"]["saved_before_purge"] >= 1
        peer_difference = first_difference(a["requests"]["peer"]["tokens"], b["requests"]["peer"]["tokens"])
        pairs.append({**key(a), "baseline": original, "candidate": candidate,
                      "return_tokens_equal": True, "first_peer_token_difference_1_indexed": peer_difference})
    return pairs


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("build", type=Path)
    parser.add_argument("first", type=Path)
    parser.add_argument("repeat", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    build, first, repeat = [read_json(path) for path in (args.build, args.first, args.repeat)]
    primary, second = compare(first, build), compare(repeat, build)
    repeatability = []
    for a, b in zip(first["arms"], repeat["arms"]):
        assert key(a) == key(b) and a["variant"] == b["variant"]
        ret_diff = first_difference(a["requests"]["return"]["tokens"], b["requests"]["return"]["tokens"])
        peer_diff = first_difference(a["requests"]["peer"]["tokens"], b["requests"]["peer"]["tokens"])
        repeatability.append({**key(a), "variant": a["variant"], "first_return_difference": ret_diff,
                              "first_peer_difference": peer_diff})
    ttft = {}
    for label, run, pairs in (("first", first, primary), ("repeat", repeat, second)):
        ttft[label] = {}
        for policy in False, True:
            selected = [p for p in pairs if p["layout"] == "unified" and p["ram_mib"] == 64 and p["eager_idle"] == policy]
            ttft[label][str(policy)] = {v: {"return_ttft_p50_ms": median(p[v]["return_ttft_ms"] for p in selected),
                                           "n": len(selected)} for v in ("baseline", "candidate")}
            for variant in "baseline", "candidate":
                all_gaps = [g for arm in run["arms"] if arm["layout"] == "unified" and arm["ram_mib"] == 64
                            and arm["eager_idle"] == policy and arm["variant"] == variant for g in gap_overlap(arm)]
                ttft[label][str(policy)][variant]["peer_overlap_gap_p99_ms"] = p99(all_gaps)
                ttft[label][str(policy)][variant]["peer_overlap_gap_n"] = len(all_gaps)
    args.output.write_text(json.dumps({
        "first": primary, "repeat": second, "same_variant_repeatability": repeatability,
        "descriptive_only": ttft, "cpu_cleanup_verified": len(first["arms"]) + len(repeat["arms"]),
    }, indent=2) + "\n")


if __name__ == "__main__":
    main()
