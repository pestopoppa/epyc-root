#!/usr/bin/env python3
"""Offline, fixed-mask contamination audit for same-byte BPB comparisons."""
from __future__ import annotations

import argparse
import hashlib
import json
import random
from collections import defaultdict
from pathlib import Path
from typing import Any


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def byte_span_record(data: bytes, start: int, end: int) -> dict[str, Any]:
    if start < 0 or end < start or end > len(data):
        raise ValueError("byte span is outside source bytes")
    return {"start": start, "end": end, "sha256": sha256_bytes(data[start:end])}


def ngrams(data: bytes, n: int) -> set[bytes]:
    if n <= 0:
        raise ValueError("n must be positive")
    return {data[i : i + n] for i in range(max(0, len(data) - n + 1))}


def overlap_mask(document: bytes, corpus: bytes | None, *, n: int = 8) -> dict[str, Any]:
    if corpus is None:
        return {"state": "unknown_exposure", "exact": False, "partial": False}
    exact = document in corpus
    partial = bool(ngrams(document, n) & ngrams(corpus, n))
    return {"state": "known", "exact": exact, "partial": partial}


def make_manifest(items: list[dict[str, Any]], *, published_at: str | None,
                  collected_at: str, corpora: dict[str, bytes | None], n: int = 8) -> dict[str, Any]:
    records = []
    for item in items:
        data = item["bytes"]
        masks = {name: overlap_mask(data, corpus, n=n) for name, corpus in corpora.items()}
        records.append({"id": item["id"], "repository": item["repository"],
                        "published_at": item.get("published_at", published_at),
                        "collected_at": collected_at,
                        "byte_span": byte_span_record(data, item.get("start", 0), item.get("end", len(data))),
                        "overlap": masks,
                        "exclude": any(m["exact"] or m["partial"] for m in masks.values())})
    return {"schema": "frozen-manifest-contamination-audit-v1", "ngram_n": n,
            "published_at": published_at, "collected_at": collected_at, "items": records}


def validate_masks(arms: dict[str, list[dict[str, Any]]], clean_ids: set[str] | None = None) -> list[dict[str, Any]]:
    if not arms:
        raise ValueError("at least one model arm is required")
    reference_name, reference = next(iter(arms.items()))
    ref = {x["id"]: bool(x["exclude"]) for x in reference}
    if len(ref) != len(reference):
        raise ValueError("duplicate item id in arm " + reference_name)
    for arm, rows in arms.items():
        mask = {x["id"]: bool(x["exclude"]) for x in rows}
        if mask != ref:
            raise ValueError(f"exclusion mask differs for arm {arm}")
    if clean_ids:
        bad = sorted(i for i in clean_ids if ref.get(i, False))
        if bad:
            raise ValueError("clean controls wrongly excluded: " + ", ".join(bad))
    return reference


def clustered_bootstrap(rows: list[dict[str, Any]], *, replicates: int = 2000,
                        seed: int = 0) -> dict[str, float]:
    """Mean loss difference (arm_a - arm_b), resampling repositories as clusters."""
    clusters: dict[str, list[float]] = defaultdict(list)
    for row in rows:
        clusters[row["repository"]].append(float(row["arm_a_nll"]) - float(row["arm_b_nll"]))
    if not clusters:
        raise ValueError("no included byte spans")
    keys = sorted(clusters)
    estimate = sum(v for vals in clusters.values() for v in vals) / sum(map(len, clusters.values()))
    rng = random.Random(seed)
    samples = []
    for _ in range(replicates):
        chosen = [rng.choice(keys) for _ in keys]
        vals = [v for k in chosen for v in clusters[k]]
        samples.append(sum(vals) / len(vals))
    samples.sort()
    return {"estimate": estimate, "ci95_low": samples[int(.025 * (replicates - 1))],
            "ci95_high": samples[int(.975 * (replicates - 1))], "replicates": replicates}


def evaluate(payload: dict[str, Any], *, replicates: int = 2000, seed: int = 0) -> dict[str, Any]:
    arms = payload["arms"]
    mask = validate_masks(arms, set(payload.get("clean_control_ids", [])))
    rows_by_arm = {name: {r["id"]: r for r in rows} for name, rows in arms.items()}
    names = list(arms)
    if len(names) != 2:
        raise ValueError("exactly two model arms are required for paired BPB")
    left, right = names
    pairs = []
    for item_id, excluded in mask.items():
        if excluded:
            continue
        a, b = rows_by_arm[left][item_id], rows_by_arm[right][item_id]
        if a["byte_sha256"] != b["byte_sha256"] or int(a["byte_count"]) != int(b["byte_count"]):
            raise ValueError(f"same-byte mismatch for item {item_id}")
        if int(a["byte_count"]) <= 0:
            raise ValueError(f"empty byte span for item {item_id}")
        pairs.append({"repository": a["repository"], "arm_a_nll": a["nll_bits"], "arm_b_nll": b["nll_bits"]})
    interval = clustered_bootstrap(pairs, replicates=replicates, seed=seed)
    total_bytes = sum(int(rows_by_arm[left][i]["byte_count"]) for i, ex in mask.items() if not ex)
    return {"arms": [left, right], "included": len(pairs), "excluded": sum(mask.values()),
            "same_byte_bpb_difference": interval["estimate"] / total_bytes,
            "repository_clustered_bootstrap": {**interval, "scale": "total_nll_bits_difference",
                                                "bpb_ci95_low": interval["ci95_low"] / total_bytes,
                                                "bpb_ci95_high": interval["ci95_high"] / total_bytes}}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="JSON arm-comparison payload")
    parser.add_argument("--replicates", type=int, default=2000)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()
    if args.replicates < 1:
        parser.error("--replicates must be positive")
    try:
        result = evaluate(json.loads(args.input.read_text()), replicates=args.replicates, seed=args.seed)
    except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
        parser.exit(2, f"audit refused: {exc}\n")
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
