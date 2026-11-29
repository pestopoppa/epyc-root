#!/usr/bin/env python3
"""Run the signed Q2 accuracy recipe with per-item custody and exact CPU placement."""

import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import sys
import time


ROW = Path(__file__).resolve().parent
sys.path.insert(0, str(ROW / "q2"))
import ak_gate as Q2
import ak_row_harness as H
from answer_scoring import score_response
import matrix_custody as custody
from v7_quality_gate_compare import compare


ARMS = ("INCUMBENT", "C22")
SUITES = ("mmlu_pro", "gpqa")
QUESTIONS = ROW / "inputs/promotion_quality_questions.json"
ENDPOINT = "/v1/chat/completions"
SAMPLING = {"temperature": 0.0, "seed": 42, "max_tokens": 4096, "enable_thinking": False}


def read(path):
    return json.loads(path.read_text())


def save(path, content):
    tmp = path.with_suffix(".tmp")
    with tmp.open("w") as stream:
        json.dump(content, stream, indent=2)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    tmp.replace(path)


def load_recipe(*, native=False):
    subprocess.run(["/usr/bin/sha256sum", "--check", "--status", "SOURCE.sha256"], cwd=ROW, check=True)
    binding = read(ROW / "binding.json")
    selected = custody.pinned_json(binding["selected"], binding["selected_sha256"])
    if custody.sha256(binding["config"]) != binding["config_sha256"]:
        raise ValueError("the selected configuration file changed")
    pins = custody.pinned_json(binding["input_pins"], binding["input_pins_sha256"])
    auth = custody.pinned_json(ROW / "authorization.json", binding["authorization_sha256"])
    boot = Path("/proc/sys/kernel/random/boot_id").read_text().strip()
    if (auth.get("operator_directed_current_boot_execution") is not True
            or hashlib.sha256(boot.encode()).hexdigest() != auth["boot_id_sha256"]):
        raise ValueError("the signed-accuracy packet belongs to a different boot")
    config = custody.load_config(binding["config"])
    server = next(s for s in config["servers"] if s["id"] == "q38fn_cpu")
    inputs = custody.verify_model_pins(pins, binding["config"], server, bind_content=native)
    role = selected["roles"]["q38fn_cpu"]
    if role["placement"]["cpus"] != "0-95" or role["placement"]["numactl_policy"] != "interleave=all":
        raise ValueError("unexpected architect_general placement")
    spec = runpy.run_path(str(ROW / "q2/job.py"))["SPEC"]
    spec["row_id"] = binding["row_id"]
    spec["server"]["argv"] = [*spec["server"]["argv"], "--no-kv-unified"]
    spec["server"]["env"].update(role["server_env"])
    spec["arm_env"]["C22"] = role["candidate_env"]
    for arm in ARMS:
        base = Path(server["arms"][arm]["store"])
        sums = base / "SHA256SUMS"
        if custody.sha256(sums) != server["arms"][arm]["manifest_sha256"]:
            raise ValueError(f"the bound {arm} kernel manifest changed")
        pins_by_name = {name.lstrip("*"): checksum for checksum, name in (line.split(maxsplit=1) for line in sums.read_text().splitlines())}
        spec["arm_stores"][arm].update(store=str(base), bin=str(base / "bin"), lib=str(base / "bin"), sha256=pins_by_name)
    evidence = {"candidate_commit": selected["candidate_commit"], "candidate_binding_sha256": binding["selected_sha256"],
                "boot_id": boot, "authorization_sha256": binding["authorization_sha256"],
                "standard_uptime_preflight_met": False, "uptime_seconds": float(Path("/proc/uptime").read_text().split()[0]),
                "questions_sha256": Q2.PROMOTION_SHA256, "input_pins_sha256": binding["input_pins_sha256"]}
    return binding, server, inputs, spec, evidence


def request_body(prompt):
    return {"model": "auto", "messages": [{"role": "user", "content": prompt}], "max_tokens": SAMPLING["max_tokens"],
            "temperature": SAMPLING["temperature"], "seed": SAMPLING["seed"], "stream": False,
            "chat_template_kwargs": {"enable_thinking": SAMPLING["enable_thinking"]}}


def outcome(item, response):
    choices = response.get("choices")
    if not isinstance(choices, list) or len(choices) != 1:
        raise ValueError("promotion response did not contain one choice")
    choice, = choices
    content, finish = choice.get("message", {}).get("content"), choice.get("finish_reason")
    if not isinstance(content, str) or not content or finish not in ("stop", "length"):
        raise ValueError("promotion response lacked content or a valid finish reason")
    return {"correct": score_response(content, item["expected"], item), "truncated": finish == "length",
            "finish_reason": finish, "error": None}


def item_key(arm, item):
    return f"{arm}-{item['id']}"


def load_items(path, items, evidence):
    if not path.exists():
        return {}
    expected = {item_key(arm, item): (arm, item) for arm in ARMS for item in items}
    rows = {}
    runtime_receipts = {}
    for line in path.read_text().splitlines():
        row = json.loads(line)
        key = row["unit_id"]
        if (key not in expected or key in rows or row["sampling"] != SAMPLING or row["experiment"] != evidence):
            raise ValueError(f"invalid resumed item custody: {key}")
        arm, item = expected[key]
        if row["arm"] != arm or row["suite"] != item["suite"] or row["request"] != request_body(item["prompt"]):
            raise ValueError(f"resumed record no longer matches its signed request: {key}")
        receipt = Path(row["runtime"])
        if not receipt.resolve().is_relative_to(path.parent.resolve()):
            raise ValueError(f"runtime receipt is outside the row output: {key}")
        if receipt not in runtime_receipts:
            runtime_receipts[receipt] = custody.sha256(receipt)
        if runtime_receipts[receipt] != row["runtime_sha256"]:
            raise ValueError(f"runtime receipt changed: {key}")
        rows[key] = row
    return rows


def aggregate(rows, items):
    scope = {arm: [] for arm in ARMS}
    common = {arm: {"suites": []} for arm in ARMS}
    for suite in SUITES:
        paired = [[rows[item_key(arm, item)] for arm in ARMS] for item in items if item["suite"] == suite]
        pairs = [pair for pair in paired if all(not r["truncated"] and not r["error"] for r in pair)]
        for index, arm in enumerate(ARMS):
            all_rows = [pair[index] for pair in paired]
            usable = [r for r in all_rows if not r["error"] and not r["truncated"]]
            errors = sum(bool(r["error"]) for r in all_rows)
            truncated = sum(r["truncated"] is True for r in all_rows)
            score = sum(r["correct"] is True for r in all_rows) / len(all_rows)
            scope[arm].append({"suite": suite, "n": len(all_rows), "errors": errors, "truncated": truncated,
                               "capped_accuracy_lower_bound" if truncated else "pooled_accuracy": score,
                               "untruncated_n": len(usable),
                               "untruncated_accuracy": sum(r["correct"] for r in usable) / len(usable) if usable else None})
            n = len(pairs)
            common[arm]["suites"].append({"suite": suite, "n": n,
                                         "accuracy": sum(pair[index]["correct"] for pair in pairs) / n if n else None})
    comparison, summary, verdict, text = compare(common["INCUMBENT"], common["C22"], regression_threshold=0.05)
    if any(suite["errors"] for suites in scope.values() for suite in suites):
        verdict, text = "out-of-coverage", "the signed comparison allows zero request or instrumentation errors"
    return {"verdict": verdict.upper().replace("-", "_"), "suites": scope, "compared_common_untruncated": comparison,
            "judge": summary, "reason": text}


def run_arm(gate, arm, server, inputs, grant, output, items, provenance, smoke):
    arm_store = server["arms"][arm]
    executable, store_pins = custody.stored_artifacts(arm_store)
    argv = gate.llama_argv(gate.spec["server"]["argv"], arm, grant["port"])
    if smoke:
        argv[argv.index("-t") + 1] = str(grant["threads"])
        argv.remove("--no-mmap")
    command = ["/usr/bin/numactl", "--interleave=all", "--", *argv]
    env = gate.proc_env(arm, argv[0])
    if os.environ.get("FILLER_GPU_FENCE") == "1" and os.environ.get("LD_PRELOAD"):
        env["LD_PRELOAD"] = os.environ["LD_PRELOAD"]
    for item in inputs:
        custody.check_cached_input(item["path"], item)
    attempt = str(time.time_ns())
    log = output / f"{arm}-{attempt}.log"
    loading = time.monotonic()
    process = gate.start_server(command, env, log)
    try:
        why = gate.wait_ready(grant["port"], process, 900)
        if why:
            custody.ensure_window(grant)
            raise ValueError(why)
        load_s = time.monotonic() - loading
        image = custody.live_image(process.pid, executable, store_pins, grant)
        line = log.read_text(errors="replace")
        draft = argv[argv.index("-md") + 1]
        if (not re.search(rf"system_info: n_threads\s*=\s*{grant['threads']}\b", line)
                or "n_slots = 1, n_ctx_slot = 262144, kv_unified = 'false'" not in line
                or f"loading draft model '{draft}'" not in line):
            raise ValueError(f"missing exact thread, split-KV or draft witness: {log}")
        receipt = output / f"{arm}-{attempt}.runtime.json"
        save(receipt, {"arm": arm, "argv": command, "env": env, "grant": grant, "live_image": image,
                       "store_manifest_sha256": arm_store["manifest_sha256"], "inputs": inputs, "log": str(log),
                       "load_seconds": load_s})
        runtime_sha = custody.sha256(receipt)
        for item in items:
            custody.ensure_window(grant)
            body = request_body(item["prompt"])
            row = {"unit_id": item_key(arm, item), "arm": arm, "suite": item["suite"], "item_id": item["id"],
                   "sampling": SAMPLING, "endpoint": ENDPOINT, "request": body, "experiment": provenance,
                   "runtime": str(receipt), "runtime_sha256": runtime_sha}
            timeout = max(1, min(1800, grant["hard_end"] - time.time() - 20))
            try:
                timing, response = gate.request(grant["port"], body, timeout, ENDPOINT)
                for entry in inputs:
                    custody.check_cached_input(entry["path"], entry)
                row.update(outcome(item, response), response=response, timing=timing)
            except (OSError, ValueError, TypeError, KeyError) as exc:
                custody.ensure_window(grant)
                row.update(correct=None, truncated=None, error=f"{type(exc).__name__}: {exc}")
                H.append_unit(row, output, name="requests.jsonl")
                raise ValueError(f"recorded request/custody error for {row['unit_id']}") from exc
            H.append_unit(row, output, name="requests.jsonl")
            print(f"{row['unit_id']} persisted", flush=True)
        custody.live_image(process.pid, executable, store_pins, grant)
    finally:
        gate.stop_server(process)
        if process.poll() is None:
            raise RuntimeError(f"captured PID {process.pid} did not exit")


def checked_run(smoke):
    launch_port = read(ROW / "binding.json")["port"]
    available = custody.parse_cpus(os.environ["FILLER_CPUS"])
    serving = None if smoke else "0-95"
    target = available if smoke else set(range(96))
    if not target <= available or not os.environ.get("FILLER_ID"):
        raise ValueError("the actual Rowflow grant does not cover architect_general")
    os.sched_setaffinity(0, target)
    grant = custody.grant_contract("cpu", launch_port, serving_cpus=serving)
    if not smoke and grant["threads"] != 96:
        raise ValueError("native accuracy requires the declared 96 threads")
    numa = Path("/proc/sys/kernel/numa_balancing").read_text().strip()
    governors = {Path(f"/sys/devices/system/cpu/cpu{cpu}/cpufreq/scaling_governor").read_text().strip() for cpu in target}
    thp = {name: Path("/sys/kernel/mm/transparent_hugepage", name).read_text().strip() for name in ("enabled", "defrag")}
    active_gpu = sorted(path.name for path in Path("/sys/class/kfd/kfd/proc").iterdir() if path.name.isdecimal())
    if numa != "0" or governors != {"performance"} or any("[always]" not in value for value in thp.values()) or (active_gpu and not smoke):
        raise ValueError("required NUMA, governor, THP or CPU-exclusive host observation failed")
    _, server, inputs, spec, evidence = load_recipe(native=not smoke)
    custody.ensure_window(grant)
    output = ROW / "out-smoke" / str(time.time_ns()) if smoke else ROW / "out"
    output.mkdir(parents=True, exist_ok=True)
    # Boot and immutable launch identities remain constant across windows. Uptime is per-attempt evidence.
    identity = {key: value for key, value in evidence.items() if key != "uptime_seconds"}
    save(output / f"preflight-{time.time_ns()}.json", dict(evidence, grant=grant, numa_balancing=numa,
         governors=sorted(governors), thp=thp, preflight_kfd_pids=active_gpu, global_cache_drop_performed=False))
    items = Q2.load_promotion_items(str(QUESTIONS))
    if smoke:
        items = [next(item for item in items if item["suite"] == suite) for suite in SUITES]
    gate = Q2.Gate(spec, str(ROW))
    gate.install_traps()
    with (output / ".capture.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        ledger = output / "requests.jsonl"
        records = load_items(ledger, items, identity)
        if any(row["error"] for row in records.values()):
            raise ValueError("a retained request error prevents the signed decision")
        for arm in ARMS:
            pending = [item for item in items if item_key(arm, item) not in records]
            if pending:
                run_arm(gate, arm, server, inputs[arm], grant, output, pending, identity, smoke)
        records = load_items(ledger, items, identity)
        if len(records) != len(ARMS) * len(items):
            raise ValueError("incomplete item custody")
        if smoke:
            loads = sum(read(path)["load_seconds"] for path in {Path(row["runtime"]) for row in records.values()})
            wall = max(row["timing"]["wall_s"] for row in records.values())
            H.write_smoke_measure(ROW / "out-smoke", wall, len(records), loads, unit_name="signed smoke item")
            return H.end_smoke("PASS", 0, "both pinned arms served one item per suite", ROW / "out")
        result = aggregate(records, items)
        save(output / "RESULT.json", dict(result, complete=True, items_per_arm=len(items), experiment=identity))
        return {"PASS": 0, "FAIL": 1, "OUT_OF_COVERAGE": 2}[result["verdict"]]


def selftest():
    _, _, _, _, _ = load_recipe()
    items = Q2.load_promotion_items(str(QUESTIONS))
    assert len(items) == 395
    expected = {"model": "auto", "messages": [{"role": "user", "content": "fixture"}], "max_tokens": 4096,
                "temperature": 0.0, "seed": 42, "stream": False, "chat_template_kwargs": {"enable_thinking": False}}
    assert request_body("fixture") == expected
    records = {item_key(arm, item): {"correct": True, "truncated": False, "error": None} for arm in ARMS for item in items}
    assert aggregate(records, items)["verdict"] == "PASS"
    records[item_key("C22", items[0])]["truncated"] = True
    paired = aggregate(records, items)["compared_common_untruncated"]
    assert next(row for row in paired if row["suite"] == "mmlu_pro")["candidate_n"] == 199
    records[item_key("C22", items[1])]["error"] = "fixture timeout"
    assert aggregate(records, items)["verdict"] == "OUT_OF_COVERAGE"
    print("Q38FN accuracy selftest passed")
    return 0


def replay(path):
    ledger = path / "requests.jsonl"
    if not ledger.exists():
        # Q2 r2 left two publisher smoke units and no scored accuracy items.
        former = [u for u in Q2.load_units(str(path)) if u.get("kind") == "smoke"]
        proof = sum(bool(unit.get("witness")) and not unit.get("error") for unit in former)
        record = {"n_units": len(former), "n_witnessed": proof, "correctness_kind": "served_quality",
                  "observed": {"verdict": "OUT_OF_COVERAGE", "reason": "predecessor smoke provides no native accuracy items"}}
    else:
        _, _, _, _, evidence = load_recipe()
        identity = {key: value for key, value in evidence.items() if key != "uptime_seconds"}
        items = Q2.load_promotion_items(str(QUESTIONS))
        records = load_items(ledger, items, identity)
        full = len(records) == len(items) * len(ARMS)
        record = {"n_units": len(records), "n_witnessed": len(records), "correctness_kind": "served_quality",
                  "observed": aggregate(records, items) if full else {"verdict": "OUT_OF_COVERAGE", "reason": "signed item set incomplete"}}
    print("DECIDE " + json.dumps(record))
    return 0


def main():
    if sys.argv[1:] == ["--selftest"]:
        return selftest()
    if sys.argv[1:] == ["--complete"]:
        path = ROW / "out/RESULT.json"
        return 0 if path.is_file() and read(path).get("verdict") in ("PASS", "FAIL", "OUT_OF_COVERAGE") else 1
    if len(sys.argv) == 3 and sys.argv[1] == "--decide-from":
        return replay(Path(sys.argv[2]))
    if not (os.environ.get("FILLER_ID") and os.environ.get("FILLER_CPUS")):
        raise ValueError("accuracy launch requires an active Rowflow grant")
    smoke = os.environ.get("FILLER_SMOKE") == "1" or os.environ.get("FILLER_DRYRUN") == "1"
    try:
        return checked_run(smoke)
    except custody.WindowClosed:
        return 75
    except (OSError, ValueError, RuntimeError, KeyError, subprocess.SubprocessError) as exc:
        if smoke:
            return H.end_smoke("FAIL", 3, str(exc), ROW / "out")
        output = ROW / "out"
        output.mkdir(exist_ok=True)
        save(output / "RESULT.json", {"verdict": "OUT_OF_COVERAGE", "complete": False, "reason": str(exc)})
        return 2


if __name__ == "__main__":
    sys.exit(main())
