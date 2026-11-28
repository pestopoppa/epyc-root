#!/usr/bin/env python3
"""Extract historical restore and launch evidence without publishing request content."""

import argparse
from collections import Counter
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import subprocess


INIT = re.compile(r"initializing, n_slots = (\d+), n_ctx_slot = (\d+), kv_unified = '(true|false)'")
TASK = re.compile(r"\bid\s+(\d+) \| task (-?\d+) \|")
LAUNCH = "processing task, is_child = 0"
FAILURE = "failed to load prompt from cache"
RESTORE = "failed to restore state with size"
PURGE = "purging slot"
PRESSURE = "failed to find free space in the KV cache"
MODEL = re.compile(r"loading model '([^']+)'")


def snapshot(path):
    data = path.read_bytes()
    return data.decode(errors="replace").splitlines(), {
        "path": str(path), "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
    }


def selected_evidence(lines, start, end, markers):
    return [{"line": index + 1, "event": lines[index]} for index in range(start, end)
            if any(marker in lines[index] for marker in markers)]


def native(path):
    lines, identity = snapshot(path)
    identity["lines"] = len(lines)
    counts = Counter()
    windows = []
    failures = []
    purges = []
    model = None
    window = None
    selected = {}
    for i, line in enumerate(lines):
        if match := MODEL.search(line):
            model = Path(match[1]).name
        if match := INIT.search(line):
            window = {"line": i + 1, "slots": int(match[1]), "slot_context": int(match[2]),
                      "unified": match[3] == "true", "model": model, "counts": Counter()}
            windows.append(window)
            selected = {}
        match = TASK.search(line)
        if match and any(word in line for word in (LAUNCH, "stop processing:", "clearing prompt with")):
            selected[int(match[1])] = {"line": i + 1, "task": int(match[2]),
                                      "state": line.split("|")[-1].strip()}
        for event, marker in (("requests", LAUNCH), ("failure", FAILURE), ("purge", PURGE),
                              ("decode_pressure", PRESSURE), ("verbose_candidates", "found better prompt"),
                              ("selection_lru", "selected slot by LRU"), ("selection_lcp", "selected slot by LCP"),
                              ("eager_operations", "saving idle slot to prompt cache"),
                              ("cache_evictions", "making room for prompt cache entry"),
                              ("prefill_completed", "prompt eval time =")):
            if marker in line:
                counts[event] += 1
                if window is not None:
                    window["counts"][event] += 1
        if window is not None:
            if match_cache := re.search(r"prompt cache is enabled, size limit: (\d+) MiB", line):
                window["ram_mib_logged"] = int(match_cache[1])
            if "prompt cache is disabled" in line:
                window["ram_mib_logged"] = 0
            if "idle slots will be saved to prompt cache" in line:
                window["eager_idle_logged"] = True
        if PURGE in line:
            purges.extend(selected_evidence(lines, i, i + 1, (PURGE,)))
        if FAILURE not in line:
            continue
        context = selected_evidence(lines, max(0, i - 12), min(len(lines), i + 75),
                                    (RESTORE, FAILURE, "failed to find", "found better prompt",
                                     LAUNCH, "cache state:", "making room for prompt cache", "prompt_clear"))
        failure_slot = int(TASK.search(line)[1])
        next_request = next((entry for entry in context if entry["line"] > i + 1
                             and LAUNCH in entry["event"]
                             and int(TASK.search(entry["event"])[1]) == failure_slot), None)
        assert window is not None and next_request is not None
        task_match = TASK.search(next_request["event"])
        assert task_match is not None
        task_id = int(task_match[2])
        nearby = selected_evidence(lines, next_request["line"] - 1,
                                   min(len(lines), next_request["line"] + 2500),
                                   ("new prompt", "prompt eval time =", "stop processing:", "prompt processing,"))
        observations = [entry for entry in nearby
                        if (observed := TASK.search(entry["event"])) and int(observed[2]) == task_id]
        measurements = ([o for o in observations if "prompt processing," in o["event"]][:1]
                        + [o for o in observations if "prompt processing," not in o["event"]])
        failures.append({"failure_line": i + 1, "startup_line": window["line"], "slot": int(task_match[1]),
                         "native_task": task_id, "last_visible_slot_state": dict(selected),
                         "restore_events": [e for e in context
                                            if e["line"] <= next_request["line"]
                                            or e["line"] <= next_request["line"] + 8 and "making room" in e["event"]],
                         "request_observations": measurements})
    return {"log": identity, "counts": counts, "observed_launch_windows": windows,
            "failure_events": failures, "purge_events": purges}


def flags(argv, option, default=None):
    return argv[argv.index(option) + 1] if option in argv else default


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("orchestrator", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    log = args.orchestrator / "logs"
    backends = {
        8070: "llama-server-8070.log", 8080: "llama-server-8080.log", 8180: "llama-server-8180.log",
        8074: "llama-server-8074.log", 8083: "llama-server-8083.log",
        8086: "vision-worker-8086.log", 9003: "ocr_pdf_lighton.log", 8099: "embedder_gpu.log",
        18070: "eval-batch-frontdoor-18070.log",
        **{port: f"embedder-{port}.log" for port in range(8090, 8099)},
    }
    backend_rows = {}
    for port, name in backends.items():
        path = log / name
        backend_rows[port] = native(path) if path.exists() else {"status": "missing log", "path": str(path)}
    launches, launch_identity = snapshot(log / "server_launches/launches.jsonl")
    receipts = []
    for line in launches:
        row = json.loads(line)
        argv = row["argv"]
        receipts.append({
            "launch_id": row["launch_id"], "port": row["port"], "roles": row["roles"],
            "model": Path(row["model_path"]).name, "binary_realpath": row["binary_realpath"],
            "argv_sha256": row["argv_sha256"], "launched_at": row["launched_at"], "stack_commit": row["stack_commit"],
            "slots": int(flags(argv, "-np")), "unified": "--kv-unified" in argv,
            "ram_mib": int(flags(argv, "--cache-ram")),
            "eager_policy": "off" if "--no-cache-idle-slots" in argv else "default-on",
            "batch": int(flags(argv, "-b", 2048)), "ubatch": int(flags(argv, "-ub", 2048)),
        })
    ledger = {}
    for name in ("serving_calls/serving_calls.jsonl", "serving_calls/usage_provenance.jsonl", "dispatch/dispatch.jsonl"):
        rows, identity = snapshot(log / name)
        rows = [json.loads(row) for row in rows]
        if name.startswith("serving_calls/serving_calls"):
            port_rows = [row for row in rows if row["server"]["port"] == 8083]
            identity["port_8083"] = [{
                "record_id": row["record_id"], "record_sha256": row["record_sha256"],
                "request_id": row["caller"].get("request_id"), "start": row["ts_start"], "end": row["ts_end"],
                "launch_id": row["server"].get("launch_id"), "role": row["role"], "outcome": row["outcome"],
                "cache_n": (row.get("timings") or {}).get("cache_n"),
                "prompt_n": (row.get("timings") or {}).get("prompt_n"),
                "native_server_slot": (row.get("notes") or {}).get("server_slot"),
            } for row in port_rows]
            identity["first_ts"], identity["last_ts"] = (
                min(row["ts_start"] for row in rows), max(row["ts_end"] for row in rows))
        elif name.startswith("dispatch"):
            dispatch = [row for row in rows if row["kind"] == "dispatch"]
            identity["dispatch_rows"] = len(dispatch)
            identity["port_8083_rows"] = [{
                "request_id": row["request_id"], "record_id": row["record_id"],
                "session_key": row["session"]["key"], "role": row["role"], "outcome": row["outcome"],
                "dispatched": row["ts_dispatch"],
            } for row in dispatch if (row.get("instance") or {}).get("port") == 8083]
        else:
            identity["first_ts"], identity["last_ts"] = (datetime.fromtimestamp(
                f, tz=datetime.now().astimezone().tzinfo).isoformat()
                for f in (min(row["ts_epoch"] for row in rows), max(row["ts_epoch"] for row in rows)))
        identity["rows"] = len(rows)
        ledger[name] = identity
    result = {
        "app_origin_main": subprocess.check_output(["git", "-C", args.orchestrator, "rev-parse", "origin/main"],
                                                   text=True).strip(),
        "native": backend_rows, "launch_ledger": launch_identity, "launches": receipts, "request_ledgers": ledger,
    }
    args.output.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
