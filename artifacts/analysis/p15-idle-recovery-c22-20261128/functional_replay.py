#!/usr/bin/env python3
"""Exercise C22 prompt-cache pressure with a pinned small CPU model."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import re
import socket
import subprocess
import threading
import time
from urllib import request


def sha256(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def call(url, route, body=None, timeout=20):
    return request.urlopen(request.Request(
        url + route,
        data=None if body is None else json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    ), timeout=timeout)


def completion_body(prompt, count, stream):
    return {
        "prompt": prompt, "n_predict": count, "cache_prompt": True,
        "temperature": 0, "seed": 33177, "stream": stream, "ignore_eos": True,
        "return_tokens": True,
    }


def run_completion(url, prompt, count, first_token=None):
    events = []
    start = time.monotonic_ns()
    body = completion_body(prompt, count, first_token is not None)
    with call(url, "/completion", body) as response:
        if first_token is None:
            result = json.load(response)
            tokens = result["tokens"]
        else:
            tokens = []
            result = None
            for line in response:
                if line.startswith(b"data: ") and line.strip() != b"data: [DONE]":
                    row = json.loads(line.removeprefix(b"data: "))
                    if row.get("stop"):
                        result = row
                    if row.get("tokens"):
                        tokens.extend(row["tokens"])
                        events.append(time.monotonic_ns())
                        first_token.set()
            if result is None:
                raise RuntimeError("missing terminal peer event")
    return {
        "prompt_count": len(prompt),
        "prompt_sha256": hashlib.sha256(json.dumps(prompt).encode()).hexdigest(),
        "timings": result["timings"],
        "tokens": tokens,
        "events_monotonic_ns": events,
        "client_start_monotonic_ns": start,
        "ttft_ms": (events[0] - start) / 1e6 if events else None,
        "wall_ms": round((time.monotonic_ns() - start) / 1e6, 2),
        "server_task": result.get("id_task"),
        "slot": result.get("id_slot"),
    }


def replay(url, scenario, split, audit_affinity):
    old, busy, idle = (371, 411, 333) if scenario == "purge" else (380, 400, 300)
    if scenario == "heldout_retry":
        old, busy, idle = 362, 421, 298
    if split:
        old, busy, idle = 181, 140, 155
    prompts = {
        "first": list(range(1100, 1100 + old)),
        "peer": list(range(2100, 2100 + busy)),
        "idle": list(range(3100, 3100 + idle)),
    }
    prompts["return"] = prompts["first"] + [5900, 5901]
    if scenario != "purge":
        overlap = 75 if split else old * 41 // 100
        prompts["replace"] = prompts["first"][:overlap] + list(range(5200, 5220))
    receipts = {"first": run_completion(url, prompts["first"], 1)}
    if "replace" in prompts:
        # A short high-overlap replacement forces selected-victim RAM save.
        receipts["replace"] = run_completion(url, prompts["replace"], 1)
    first_token = threading.Event()
    with ThreadPoolExecutor(max_workers=1) as executor:
        peer = executor.submit(run_completion, url, prompts["peer"], 64 if split else 192, first_token)
        if not first_token.wait(12) or peer.done():
            raise RuntimeError("peer was not generating at the pressure checkpoint")
        audit_affinity("peer_generating")
        receipts["idle"] = run_completion(url, prompts["idle"], 1)
        if scenario != "purge" and peer.done():
            raise RuntimeError("peer finished before the returning request")
        if scenario == "purge":
            receipts["peer"] = peer.result()
        start = time.monotonic_ns()
        receipts["return"] = run_completion(url, prompts["return"], 12, threading.Event())
        end = time.monotonic_ns()
        audit_affinity("after_return")
        receipts["peer"] = peer.result()
        receipts["return_bounds_monotonic_ns"] = [start, end]
    return receipts


def run_arm(store, build, model, output, variant, layout, idle, ram, scenario):
    split = layout == "split"
    output.mkdir()
    port = free_port()
    url = f"http://127.0.0.1:{port}"
    binary = store / "bin/llama-server"
    impl = (build if variant == "candidate" else store / "bin") / "libllama-server-impl.so"
    argv = [
        str(binary), "--model", str(model), "--host", "127.0.0.1", "--port", str(port),
        "--ctx-size", "1024", "--parallel", "4", "--batch-size", "64", "--ubatch-size", "64",
        "--threads", "4", "--threads-batch", "4", "--device", "none", "-ngl", "0", "--no-webui",
        "--no-context-shift", "--slot-prompt-similarity", "0.45", "--verbosity", "5",
        "--override-kv", "llama.context_length=int:1024",
        "--no-kv-unified" if split else "--kv-unified",
        "--cache-idle-slots" if idle else "--no-cache-idle-slots",
        "--cache-ram", str(ram),
    ]
    env = {key: value for key, value in os.environ.items()
           if not key.startswith(("GGML_", "LLAMA_", "LD_", "OMP_", "GOMP_", "KMP_"))}
    env["LD_LIBRARY_PATH"] = f"{impl.parent}:{store / 'bin'}"
    result = {"argv": argv, "scenario": scenario, "variant": variant, "layout": layout,
              "eager_idle": idle, "ram_mib": ram}
    with (output / "server.log").open("w") as log:
        process = subprocess.Popen(argv, env=env, stderr=log, stdout=log, cwd=output)
        result["pid"] = process.pid
        try:
            start = time.monotonic()
            while True:
                if process.poll() is not None or time.monotonic() - start > 12:
                    raise RuntimeError("owned server never became healthy")
                try:
                    with call(url, "/health", timeout=1) as response:
                        if json.load(response).get("status") == "ok":
                            break
                except OSError:
                    time.sleep(0.05)
            proc = Path(f"/proc/{process.pid}")
            maps = (proc / "maps").read_text()
            mapped = sorted({line.split()[-1] for line in maps.splitlines() if "libllama-server-impl" in line})
            assert mapped == [str(impl.resolve())], mapped
            assert (proc / "exe").resolve() == binary.resolve()
            result["binary_sha256"] = sha256(binary)
            result["mapped_server_impl"] = {"path": mapped[0], "sha256": sha256(impl)}
            result["cpu_affinity"] = sorted(os.sched_getaffinity(process.pid))
            result["thread_affinity_samples"] = {}

            def audit_affinity(phase):
                masks = {}
                for task in (proc / "task").iterdir():
                    try:
                        masks[task.name] = sorted(os.sched_getaffinity(int(task.name)))
                    except ProcessLookupError:
                        continue
                result["thread_affinity_samples"][phase] = masks
                assert process.pid in map(int, masks)
                assert all(mask and set(mask) <= {24, 25, 26, 27} for mask in masks.values())

            audit_affinity("healthy")
            result["requests"] = replay(url, scenario, split, audit_affinity)
        except Exception as error:
            result["error"] = repr(error)
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=5)
            result["cleanup"] = {"returncode": process.returncode, "pid_absent": not Path(f"/proc/{process.pid}").exists()}
    text = (output / "server.log").read_text()
    patterns = {
        "purges": "purging slot",
        "pressure_saves": "idle pressure save:",
        "saved_before_purge": r"idle pressure save: .*saved = 1",
        "restore_retries": "retrying prompt cache restore",
        "load_failures": "failed to load prompt from cache",
        "capacity_restore_failures": r"failed to find \d+ available cells in kv cache",
        "eager_saves": "saving idle slot to prompt cache",
    }
    result["forward_log_counts"] = {key: len(re.findall(pattern, text)) for key, pattern in patterns.items()}
    result["launch_log"] = [line for line in text.splitlines() if
                            "initializing, n_slots =" in line or
                            "prompt cache is enabled" in line or
                            "idle slots will be saved to prompt cache" in line]
    result["pressure_save_ms"] = [float(value) for value in
                                  re.findall(r"idle pressure save: .*elapsed = ([\d.]+) ms", text)]
    (output / "receipt.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("store", type=Path)
    parser.add_argument("build", type=Path)
    parser.add_argument("model", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--scenario", choices=("retry", "purge", "heldout_retry", "replacement"), action="append")
    args = parser.parse_args()
    args.output.mkdir(exist_ok=False)
    rows = []
    for scenario in args.scenario or ("retry", "purge", "heldout_retry", "replacement"):
        ram_mib = 4 if scenario == "replacement" else 64
        exclusions = () if scenario in ("heldout_retry", "replacement") else (("split", False, 64), ("unified", False, 0))
        for layout, idle, ram in (("unified", False, ram_mib), ("unified", True, ram_mib), *exclusions):
            for variant in ("baseline", "candidate"):
                name = f"{scenario}-{variant}-{layout}-idle{int(idle)}-ram{ram}"
                row = run_arm(args.store, args.build, args.model, args.output / name,
                              variant, layout, idle, ram, scenario)
                rows.append(row)
                print(name, row.get("error") or row["requests"]["return"]["timings"],
                      row["forward_log_counts"], flush=True)
    (args.output / "result.json").write_text(json.dumps({
        "model": str(args.model), "model_sha256": sha256(args.model), "arms": rows,
    }, indent=2) + "\n")
    raise SystemExit(any("error" in row or not row["cleanup"]["pid_absent"] for row in rows))


if __name__ == "__main__":
    main()
