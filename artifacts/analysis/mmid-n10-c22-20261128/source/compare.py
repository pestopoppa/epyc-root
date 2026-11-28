#!/usr/bin/env python3
"""Compare exact FP32 teacher-forced logits using FP64 full-vocabulary sums."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import struct
import tempfile

import numpy as np

HEADER = struct.Struct("<8sIIII")
MAGIC = b"N10LOG1\0"
NEGATIVE_TOLERANCE = 1e-10

def digest(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def bind(path: Path, expected_ids: bytes, expected_vocab: int):
    with path.open("rb") as f:
        magic, context, positions, vocab, count = HEADER.unpack(f.read(HEADER.size))
        if magic != MAGIC or context <= 2 or positions != context // 2 - 1 or vocab != expected_vocab or count <= 0:
            raise ValueError(f"invalid capture header: {path}")
        token_bytes = f.read(count * context * 4)
        offset = f.tell()
    if token_bytes != expected_ids or len(token_bytes) != count * context * 4:
        raise ValueError(f"missing or shifted tokens: {path}")
    if path.stat().st_size != offset + count * positions * vocab * 4:
        raise ValueError(f"logits payload size mismatch: {path}")
    ids = np.frombuffer(token_bytes, dtype="<i4").reshape(count, context)
    if (ids < 0).any() or (ids >= vocab).any():
        raise ValueError(f"token outside vocabulary: {path}")
    logits = np.memmap(path, dtype="<f4", mode="r", offset=offset, shape=(count, positions, vocab))
    return ids, logits

def log_softmax(values):
    logs = np.array(values, dtype=np.float64)
    if not np.isfinite(logs).all():
        raise ValueError("non-finite logits")
    logs -= np.max(logs, axis=1, keepdims=True)
    logs -= np.log(np.sum(np.exp(logs), axis=1, dtype=np.float64, keepdims=True))
    return logs

def sequence(index, cluster, reference, treatment, tokens):
    kl, js, same, logp_diff = [], [], [], []
    n_positions = len(reference)
    for start in range(0, n_positions, 12):
        end = min(start + 12, n_positions)
        p, q = log_softmax(reference[start:end]), log_softmax(treatment[start:end])
        target = tokens[start:end]
        weights_p, weights_q = np.exp(p), np.exp(q)
        log_m = np.logaddexp(p, q) - np.log(2)
        kl.extend(np.sum(weights_p * (p - q), axis=1, dtype=np.float64).tolist())
        js.extend((0.5 * np.sum(weights_p * (p - log_m) + weights_q * (q - log_m), axis=1, dtype=np.float64)).tolist())
        same.extend((np.argmax(p, axis=1) == np.argmax(q, axis=1)).tolist())
        rows = np.arange(end - start)
        logp_diff.extend((p[rows, target] - q[rows, target]).tolist())
    negative = int(np.sum(np.asarray(kl) < -NEGATIVE_TOLERANCE))
    if negative:
        raise ValueError(f"{negative} negative KLD beyond tolerance in cluster {cluster}")
    return {
        "source_cluster": cluster, "sequence": index, "positions": n_positions,
        "mean_kld_nats": float(np.mean(kl)), "mean_js_nats": float(np.mean(js)),
        "same_top_count": int(sum(same)), "ln_ppl_ratio": float(np.mean(logp_diff)),
        "negative_kld_beyond_tolerance": negative,
        "kl_by_position": kl, "js_by_position": js, "same_top_by_position": same, "ln_ppl_ratio_by_position": logp_diff,
    }

def compare(reference, treatment, ids_path, tokenizer, clusters):
    expected_ids = ids_path.read_bytes()
    expected_vocab = tokenizer["vocab"]
    token_hash = hashlib.sha256(expected_ids).hexdigest()
    ids, ref = bind(reference, expected_ids, expected_vocab)
    _, test = bind(treatment, expected_ids, expected_vocab)
    if ref.shape != test.shape or len(ids) != len(clusters) or len(set(clusters)) != len(clusters):
        raise ValueError("capture/cluster shape disagreement or duplicate cluster")
    records = [sequence(i, cluster, ref[i], test[i], ids[i, len(ids[i]) // 2 + 1:])
               for i, cluster in enumerate(clusters)]
    all_kld = [value for row in records for value in row["kl_by_position"]]
    positions = len(all_kld)
    return {
        "instrument": "exact-fullvocab", "estimand": "end-to-end", "route": "natural",
        "model_vocabulary": expected_vocab, "tokenizer_sha256": tokenizer["sha256"],
        "token_ids_sha256": token_hash, "source_clusters": len(clusters),
        "positions": positions, "score_positions": [len(ids[0]) // 2, len(ids[0]) - 2],
        "full_vocabulary": True, "negative_kld_tolerance": NEGATIVE_TOLERANCE,
        "mean_kld_nats": float(np.mean(all_kld)),
        "source_macro_mean_kld_nats": float(np.mean([r["mean_kld_nats"] for r in records])),
        "context_buckets_mean_kld_nats": {
            f"{len(ids[0]) // 2}-{len(ids[0]) - 2}": float(np.mean(all_kld))
        },
        "median_kld_nats": float(np.median(all_kld)), "maximum_kld_nats": float(np.max(all_kld)),
        "kld_percentiles_nats": {str(p): float(np.percentile(all_kld, p)) for p in (95, 99, 99.9)},
        "mean_js_nats": float(np.mean([r["mean_js_nats"] for r in records])),
        "same_top_pct": 100 * sum(r["same_top_count"] for r in records) / positions,
        "ln_ppl_ratio": float(np.mean([r["ln_ppl_ratio"] for r in records])),
        "negative_kld_beyond_tolerance": sum(r["negative_kld_beyond_tolerance"] for r in records),
        "records": records,
    }

def selftest():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        capture = root / "capture.logits"
        moved = root / "moved.logits"
        ids = root / "input.ids"
        ids.write_bytes(struct.pack("<iiii", 0, 1, 2, 0))
        pack = lambda values: HEADER.pack(MAGIC, 4, 1, 3, 1) + ids.read_bytes() + struct.pack("<fff", *values)
        capture.write_bytes(pack([1.0, 0.0, -1.0]))
        assert compare(capture, capture, ids, {"vocab": 3, "sha256": "test"}, ["doc"])["mean_kld_nats"] == 0
        moved.write_bytes(pack([0.0, 1.0, -1.0]))
        other = compare(capture, moved, ids, {"vocab": 3, "sha256": "test"}, ["doc"])
        assert abs(other["mean_kld_nats"] - (np.exp(1) - 1) / (np.exp(1) + 1 + np.exp(-1))) < 1e-12
        assert other["same_top_pct"] == 0 and other["mean_js_nats"] > 0
        for bad in (float("nan"), float("inf"), -float("inf")):
            moved.write_bytes(pack([bad, 0.0, -1.0]))
            try:
                compare(capture, moved, ids, {"vocab": 3, "sha256": "test"}, ["doc"])
            except ValueError:
                pass
            else:
                raise AssertionError("invalid logit accepted")
        moved.write_bytes(capture.read_bytes()[:HEADER.size] +
                          struct.pack("<iiii", 1, 0, 2, 0) + capture.read_bytes()[HEADER.size + 16:])
        for path, vocab in ((moved, 3), (capture, 4)):
            try:
                bind(path, ids.read_bytes(), vocab)
            except ValueError:
                pass
            else:
                raise AssertionError("token or vocabulary mismatch accepted")
        moved.write_bytes(capture.read_bytes()[:-1])
        try:
            bind(moved, ids.read_bytes(), 3)
        except ValueError:
            pass
        else:
            raise AssertionError("truncated capture accepted")
    print("SELFTEST PASS: identity, known full-vocabulary KL, top-token permutation, malformed inputs")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()
    if args.selftest:
        selftest()
    else:
        parser.error("the row runner calls compare() with frozen source identities")

if __name__ == "__main__":
    main()
