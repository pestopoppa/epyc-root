#!/usr/bin/env python3
"""Measure a prospective matched-KLD repeat floor on the C22 analysis partition."""
import hashlib
from itertools import combinations
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import numpy as np

D = Path(__file__).parent
sys.path.insert(0, str(D))
sys.path.insert(0, "/mnt/raid0/llm/tmp/compute-flags/bin/rowflow")
import ak_row_harness as harness
import compare
from gpuproof import run_sampled

OUT = D / "out"
OUT_SMOKE = D / "out-smoke"
SMOKE = bool(os.environ.get("FILLER_DRYRUN") or os.environ.get("FILLER_SMOKE"))
WORK = OUT_SMOKE if SMOKE else OUT
BINDINGS = D / "inputs/FROZEN.json"
STORE = Path("/mnt/raid0/llm/kernels/builds/gpu-20261126-ce6fcbbde-c22-composite")
A3B_MODEL = "/mnt/raid0/llm/models/Qwen3.6-35B-A3B-MTP-Q8_0.gguf"
Q38FN_MODEL = "/mnt/raid0/llm/models/unsloth/Qwen3.8-Flash-Next-GGUF/UD-IQ4_XS/Qwen3.8-Flash-Next-UD-IQ4_XS-00001-of-00003.gguf"
MODELS = {"A3B": (A3B_MODEL, []), "Q38FN": (Q38FN_MODEL, ["-ncmoe", "999"])}
STOP = os.environ.get("FILLER_STOPFILE", str(D / "STOP"))
DEADLINE = int(os.environ.get("FILLER_DEADLINE", "0") or "0")
VISITS = ("ref", "repeat1", "repeat2", "repeat3", "repeat4")
BOOTSTRAP_COUNT = 10000
SEED = 20261128

def env():
    return {"PATH": "/usr/bin:/bin", "LD_LIBRARY_PATH": f"{STORE}/bin:/opt/rocm/lib", "HIP_VISIBLE_DEVICES": "0",
            "HSA_OVERRIDE_CPU_AFFINITY_DEBUG": "0", "OMP_NUM_THREADS": "8",
            "FILLER_ID": os.environ.get("FILLER_ID", D.name)}

def write_json(target, data):
    partial = target.with_suffix(target.suffix + ".partial")
    partial.write_text(json.dumps(data, indent=2) + "\n")
    partial.replace(target)

def check_frozen_models(frozen):
    for model, files in frozen["model_files"].items():
        assert files[0]["path"] == MODELS[model][0]
        for entry in files:
            stat = Path(entry["path"]).stat()
            assert [stat.st_size, stat.st_mtime_ns, stat.st_dev, stat.st_ino] == [
                entry["bytes"], entry["mtime_ns"], entry["device"], entry["inode"]], entry["path"]

def check_bindings(frozen):
    check_frozen_models(frozen)
    anchor = STORE / "BUILD-IDENTITY.json"
    anchor_sums = STORE / "SHA256SUMS"
    assert compare.digest(anchor) == "094423051b8904cce373ed2087391b7de17004c230d85c0e68bf5d8bc0e21cb6"
    assert compare.digest(anchor_sums) == "a04da4395f920e844cd78dffb3050b5033048283291ffc472864b58f3ed21e26"
    assert json.loads(anchor.read_text())["source_tree"] == "260f90a4b83e1d113761b2302caeec32fb501333"
    subprocess.run(["/usr/bin/sha256sum", "--check", "--status", str(anchor_sums)], cwd=STORE, check=True)
    with (WORK / "linkage.log").open("wb") as log:
        subprocess.run(["/usr/bin/ldd", str(D / "capture")], env=env(), stdout=log, check=True)
    assert all(str(STORE / "bin" / lib) in (WORK / "linkage.log").read_text()
               for lib in ("libllama-common.so.0", "libllama.so.0", "libggml-cpu.so.0", "libggml-hip.so.0"))
    partitions = frozen["partitions"]
    ids_by_partition = [{row["cluster"] for row in part["sources"]} for part in partitions.values()]
    assert [len(ids) for ids in ids_by_partition] == [24, 24]
    assert not ids_by_partition[0] & ids_by_partition[1]
    for entry in partitions["analysis"]["models"].values():
        assert compare.digest(Path(entry["path"])) == entry["tokens_sha256"]
    return {"source_sha": json.loads(anchor.read_text())["source_sha"], "identity_sha256": compare.digest(anchor),
            "store_sums_sha256": compare.digest(anchor_sums), "freeze_sha256": compare.digest(BINDINGS),
            "capture_source_sha256": compare.digest(D / "capture.cpp"), "capture_binary_sha256": compare.digest(D / "capture"),
            "compare_source_sha256": compare.digest(D / "compare.py")}

def retired(pids):
    deadline = time.monotonic() + 10
    while any(Path("/sys/class/kfd/kfd/proc", pid).exists() for pid in pids):
        if time.monotonic() >= deadline:
            raise ValueError(f"own KFD paths did not retire: {pids}")
        time.sleep(0.2)

def run_capture(uid, model, ids, vocab, output):
    model_path, placement = MODELS[model]
    assert set(range(184, 192)).issubset(os.sched_getaffinity(0))
    argv = ["/usr/bin/numactl", "--membind=3", "--", "/usr/bin/taskset", "-c", "184-191",
            str(D / "capture"), "capture", str(ids), str(output), "-m", model_path,
            "-c", "512", "-b", "2048", "-ub", "512", "-ngl", "99", "-fa", "on",
            "-t", "8", "-tb", "8", "-lv", "4", *placement]
    log = WORK / (uid + ".log")
    t0 = time.monotonic()
    cap = min(DEADLINE - 20, time.time() + 230) if DEADLINE else time.time() + 230
    rc, err, gpu = run_sampled(argv, log, env=env(), stopfile=STOP, timeout_at=cap)
    if err == "stop" or (err == "deadline" and DEADLINE and time.time() >= DEADLINE - 21):
        raise InterruptedError(err)
    store_bin = str((STORE / "bin").resolve()) + "/"
    pids = [pid for pid, rec in gpu["maps"].items()
            if rec["exe"] == str(D / "capture") and gpu["kfd_pids_ours"].get(pid, 0) > 0
            and all(any(lib.startswith(store_bin) and name in lib for lib in rec["libs"])
                    for name in ("libggml-cpu", "libggml-hip", "libllama-common"))]
    if rc or err or len(pids) != 1 or gpu["kfd_foreign"]:
        raise ValueError(f"{uid} capture rc={rc} err={err} own={pids}, foreign={gpu['kfd_foreign']}; {log}")
    retired(pids)
    _tokens, scores = compare.bind(output, ids.read_bytes(), vocab)
    return {"unit_id": uid, "model": model, "argv": argv, "env": env(), "gpu": gpu,
            "elapsed_s": time.monotonic() - t0, "log": str(log), "logits_sha256": compare.digest(output),
            "logits_bytes": output.stat().st_size, "shape": list(scores.shape), "utc": harness.now()}

def bootstrap(values):
    v = np.asarray(values, dtype=np.float64)
    if len(v) < 20 or not np.isfinite(v).all():
        raise ValueError("insufficient cluster-supported finite values")
    gen = np.random.default_rng(SEED)
    means = np.mean(v[gen.integers(len(v), size=(BOOTSTRAP_COUNT, len(v)))], axis=1)
    return {"mean": float(v.mean()), "ci95": np.quantile(means, [0.025, 0.975]).tolist(),
            "abs95": float(np.quantile(np.abs(means), 0.95)), "source_clusters": len(v),
            "bootstrap_resamples": BOOTSTRAP_COUNT, "seed": SEED}

def floor(scores):
    baseline_order = [r["source_cluster"] for r in scores[0]["records"]]
    assert all([r["source_cluster"] for r in score["records"]] == baseline_order for score in scores)
    kld = np.asarray([[r["mean_kld_nats"] for r in score["records"]] for score in scores])
    top = np.asarray([[100 * r["same_top_count"] / r["positions"] for r in score["records"]] for score in scores])
    kld_pairs, top_pairs = {}, {}
    for i, j in combinations(range(len(scores)), 2):
        key = f"repeat{i+1}-repeat{j+1}"
        kld_pairs[key] = bootstrap(kld[i] - kld[j])
        top_pairs[key] = bootstrap(top[i] - top[j])
    return {"kld_abs_repeat_floor_nats": max(x["abs95"] for x in kld_pairs.values()),
            "same_top_abs_repeat_floor_pp": max(x["abs95"] for x in top_pairs.values()),
            "kld_repeat_contrasts": kld_pairs, "same_top_repeat_contrasts": top_pairs,
            "mean_aa_kld_nats": [s["mean_kld_nats"] for s in scores], "same_top_pct": [s["same_top_pct"] for s in scores]}

def main():
    if sys.argv[1:] in (["--selftest"], ["--dry-run"]):
        compare.selftest()
        z = bootstrap([0] * 24)
        assert z["ci95"] == [0.0, 0.0]
        assert bootstrap([1] * 24)["ci95"] == [1.0, 1.0]
        return 0
    harness.require_grant()
    WORK.mkdir(exist_ok=True)
    try:
        frozen = json.loads(BINDINGS.read_text())
        bindings = check_bindings(frozen)
        analysis = frozen["partitions"]["analysis"]
        clusters = [row["cluster"] for row in analysis["sources"]]
        if SMOKE:
            model = "Q38FN"
            model_inputs = analysis["models"][model]
            ids = WORK / "smoke.ids"
            ids.write_bytes(Path(model_inputs["path"]).read_bytes()[:4 * 4 * 512])
            path = WORK / "self.logits"
            unit = run_capture("smoke-Q38FN", model, ids, model_inputs["tokenizer"]["vocab"], path)
            scores = compare.compare(path, path, ids, model_inputs["tokenizer"], clusters[:4])
            assert scores["mean_kld_nats"] == 0 and scores["same_top_pct"] == 100
            write_json(WORK / "smoke.json", {"capture": unit, "bindings": bindings,
                                            "mean_kld_nats": scores["mean_kld_nats"], "same_top_pct": scores["same_top_pct"]})
            path.unlink()
            harness.write_smoke_measure(OUT_SMOKE, unit["elapsed_s"], 1, 0, "Q38FN 4-sequence exact-logit capture")
            return harness.end_smoke("PASS", 0, "C22 exact teacher-forced probe and self-comparison verified", OUT)
        calibrated = {}
        for model, entry in analysis["models"].items():
            ids = Path(entry["path"])
            tokenizer = entry["tokenizer"]
            reference = OUT / (model + "-ref.logits")
            ref_receipt = OUT / (model + "-ref.json")
            if ref_receipt.exists() and reference.exists():
                ref = json.loads(ref_receipt.read_text())
                if compare.digest(reference) != ref["logits_sha256"]:
                    raise ValueError("stored reference hash does not match native capture")
            else:
                ref = run_capture(f"{model}-ref", model, ids, tokenizer["vocab"], reference)
                write_json(ref_receipt, ref)
                print(f"UNIT {model}-ref completed in {ref['elapsed_s']:.1f}s", flush=True)
            scores = []
            for visit in VISITS[1:]:
                if os.path.exists(STOP) or (DEADLINE and time.time() >= DEADLINE - 30):
                    return 75
                uid = f"{model}-{visit}"
                score_file = OUT / (uid + ".json")
                if score_file.exists():
                    saved = json.loads(score_file.read_text())
                    if saved["ref_sha256"] != ref["logits_sha256"]:
                        raise ValueError("resumed score belongs to a different reference")
                else:
                    path = OUT / (model + "-current.logits")
                    check_frozen_models(frozen)
                    unit = run_capture(uid, model, ids, tokenizer["vocab"], path)
                    scores_one = compare.compare(reference, path, ids, tokenizer, clusters)
                    saved = {"capture": unit, "score": scores_one, "ref_sha256": ref["logits_sha256"]}
                    write_json(score_file, saved)
                    path.unlink()
                    harness.append_unit({"unit_id": uid, "result": str(score_file), "source_sha": bindings["source_sha"],
                                         "mean_kld_nats": scores_one["mean_kld_nats"], "score_sha256": compare.digest(score_file)}, OUT)
                    print(f"UNIT {uid} exact KLD {scores_one['mean_kld_nats']:.6f}", flush=True)
                scores.append(saved["score"])
            calibrated[model] = floor(scores)
        write_json(OUT / "RESULT.json", {
            "row": D.name, "complete": True, "verdict": "EXACT_AA_CHARACTERIZED", "polar": None,
            "instrument": "exact-fullvocab", "estimand": "end-to-end", "route": "natural",
            "partition": "analysis", "candidate_reads": 0, "qualification_reads": 0,
            "floor_definition": "maximum across all six fresh C22-repeat contrasts of the 95th percentile of absolute paired source-cluster bootstrap mean",
            "runtime_bindings": bindings, "per_model": calibrated, "utc": harness.now(),
        })
        return 0
    except InterruptedError:
        return 75
    except Exception as error:
        if SMOKE:
            return harness.end_smoke("FAIL", 3, str(error), OUT)
        print(f"RUNNER FAILURE: {type(error).__name__}: {error}", file=sys.stderr, flush=True)
        return 3

if __name__ == "__main__":
    sys.exit(main())
