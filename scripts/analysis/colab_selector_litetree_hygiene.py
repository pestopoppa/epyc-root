"""Offline synthetic selector comparison; results are not a production port warrant."""
import hashlib
import json
import math
import random
import time
from collections import Counter
from itertools import pairwise
from pathlib import Path

LR_WIDE = 6e-5
LR_HEAD = 3e-4
STEP_BUDGET = 65_000


class SWA:
    """Average epoch-end scalar parameter snapshots, starting at epoch 2 (one-based)."""

    def __init__(self):
        self.count = 0
        self.average = None

    def update(self, epoch, weights):
        if epoch < 2:
            return
        if self.average is not None and len(weights) != len(self.average):
            raise ValueError("weight shape changed")
        self.count += 1
        if self.average is None:
            self.average = [float(x) for x in weights]
        else:
            self.average = [a + (x - a) / self.count for a, x in zip(self.average, weights)]


def parameter_groups(named_parameters):
    """Assign explicit head/adapter path components; all other parameters are wide."""
    groups = {"wide": [], "head": []}
    for name, parameter in named_parameters:
        parts = name.lower().replace("/", ".").split(".")
        group = "head" if any(p in {"head", "adapter", "candidate_selector"} for p in parts) else "wide"
        groups[group].append(parameter)
    return [{"name": "wide", "params": groups["wide"], "lr": LR_WIDE},
            {"name": "head", "params": groups["head"], "lr": LR_HEAD}]


def group_split(group_ids, salt):
    if not salt:
        raise ValueError("a nonempty split salt is required")
    splits = {"train": set(), "val": set(), "test": set()}
    for group in group_ids:
        key = json.dumps([salt, group], ensure_ascii=False, separators=(",", ":"))
        bucket = int.from_bytes(hashlib.sha256(key.encode()).digest()[:8], "big") % 100
        splits["train" if bucket < 80 else "val" if bucket < 90 else "test"].add(group)
    assert all(not splits[a] & splits[b] for a, b in (("train", "val"), ("train", "test"), ("val", "test")))
    return splits


class ReplayBuffer:
    """Byte-accounted encoded step records, bounded across all retained steps."""

    def __init__(self, max_steps, bytes_per_step=STEP_BUDGET):
        if max_steps <= 0 or bytes_per_step <= 0:
            raise ValueError("positive budget required")
        self.limit = max_steps * bytes_per_step
        self.step_limit = bytes_per_step
        self.records = []
        self.bytes_used = 0

    def append(self, record):
        data = json.dumps(record, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
        if len(data) > self.step_limit or self.bytes_used + len(data) > self.limit:
            raise ValueError("replay budget exceeded")
        self.records.append(data)
        self.bytes_used += len(data)


def replay_gate(expected, replayed):
    if not expected or len(expected) != len(replayed):
        return {"match_rate": 0.0, "passed": False}
    rate = sum(a == b for a, b in zip(expected, replayed)) / len(expected)
    return {"match_rate": rate, "passed": rate >= 0.999}


def tree_gate(delta_tau, latency_ms):
    return "GO" if math.isfinite(delta_tau) and math.isfinite(latency_ms) and delta_tau >= 0.15 and 0 <= latency_ms <= 0.5 else "HOLD"


def select_chain(candidates):
    return max(candidates, key=lambda c: c["score"])


def select_tree(candidates, bigrams, seed):
    rng = random.Random(seed)
    def score(candidate):
        u = max(rng.random(), 1e-12)
        hedge = -math.log(-math.log(u))
        tokens = candidate["tokens"]
        prior = sum(math.log1p(bigrams[(a, b)]) for a, b in pairwise(tokens))
        return candidate["score"] + 0.12 * prior + 0.03 * hedge
    return max(candidates, key=score)


def accepted(tokens, target):
    count = 0
    for a, b in zip(tokens, target):
        if a != b:
            break
        count += 1
    return count


def dry_run():
    rng = random.Random(3714)
    groups = group_split([f"prompt-{i}" for i in range(200)], "selector-20261215")
    traces = []
    for group in sorted(groups["train"] | groups["val"] | groups["test"]):
        target = [rng.randrange(8) for _ in range(8)]
        candidates = []
        for _ in range(16):
            prefix = rng.randrange(9)
            tokens = target[:prefix] + [rng.randrange(8) for _ in range(8 - prefix)]
            candidates.append({"tokens": tokens, "score": prefix + rng.gauss(0, 2)})
        traces.append({"group": group, "target": target, "candidates": candidates})
    bigrams = Counter((a, b) for t in traces if t["group"] in groups["train"]
                      for a, b in pairwise(t["target"]))
    heldout = [t for t in traces if t["group"] in groups["test"]]
    buffer = ReplayBuffer(len(heldout))
    primary, candidate = [], []
    elapsed = 0
    for i, trace in enumerate(heldout):
        buffer.append(trace)
        chain = select_chain(trace["candidates"])
        start = time.perf_counter_ns()
        tree = select_tree(trace["candidates"], bigrams, i)
        elapsed += time.perf_counter_ns() - start
        primary.append(accepted(chain["tokens"], trace["target"]))
        candidate.append(accepted(tree["tokens"], trace["target"]))
    replayed = [accepted(select_chain(json.loads(raw)["candidates"])["tokens"],
                         json.loads(raw)["target"]) for raw in buffer.records]
    base = sum(primary) / len(primary)
    tree_mean = sum(candidate) / len(candidate)
    latency = elapsed / len(heldout) / 1e6
    delta = tree_mean - base
    return {"trace_kind": "deterministic synthetic; not live or trained model evidence",
            "added_colab_g4_hours": 0, "heldout_rounds": len(heldout),
            "split_groups": {k: len(v) for k, v in groups.items()},
            "primary": {"name": "dflash.cpp top-16 rank-256 chain selector proxy", "tau_B": base},
            "candidate": {"name": "LiteTree 2-gram Gumbel-hedge tree-scoring proxy", "tau_B": tree_mean,
                          "delta_tau_B": delta, "scoring_latency_ms": latency},
            "replay": replay_gate(primary, replayed),
            "buffer": {"bytes_used": buffer.bytes_used, "bytes_per_step_ceiling": STEP_BUDGET},
            "synthetic_threshold_outcome": tree_gate(delta, latency),
            "cpp_treehead_port_outcome": "HOLD: synthetic proxies and Python latency cannot authorize a C++ port"}


if __name__ == "__main__":
    path = Path("docs/reports/colab_selector_litetree_hygiene_20261215.json")
    path.write_text(json.dumps(dry_run(), indent=2) + "\n")
    print(path.read_text(), end="")
