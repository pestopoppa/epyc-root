#!/usr/bin/python3
"""C22/MI210 attribution using paired plain and profiled role visits."""
import argparse
from concurrent.futures import ThreadPoolExecutor, wait
from datetime import datetime, timezone
import ctypes
from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
from tempfile import TemporaryDirectory
import threading
import time
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ak_row_harness as harness
from capture_guard import BudgetGuard, Custody
from exact_image_audit import hip_objects
from request_plan import requests_for, token_digest
from screen_bounds import summarize
from terminal import ROW, identity
from trace_analysis import align_requests, attention_accounting, classify, csv_events, slot_events


ROOT = Path(__file__).resolve().parent
SDK = Path("/mnt/raid0/llm/tools/rocprofiler-sdk-6.2.0-66/opt/rocm-6.2.0")
SUPPORT = "/mnt/raid0/llm/tools/rocm-profilers-6.2/opt/rocm-6.2.0/lib"
PROFILER = Path("/mnt/raid0/llm/tools/rocprofiler-sdk-6.2.0-66/opt/rocm-6.2.0/bin/rocprofv3")
PROFILER_SHA = "c753449eb635ecb4d8be794e8b66439b200b252c157555920d260df5cbac767a"
SDK_SHA = "44d8548b9e31c7ab4ecad3023878d9b9d8bcf62b69350ba3837c01270d45639c"
IMPL_SHA = "06c92442c44573714b12ee73f08d3c194619d64e97118afd0e524fc2b93a971d"
KV_LOG = re.compile(r"n_slots = (\d+), n_ctx_slot = (\d+), kv_unified = 'true'")
FILES_LIMIT = 8 << 30
MIN_VRAM = 20 << 30
STOP = ROOT / "STOP"


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    staging = path.with_suffix(".tmp")
    staging.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    staging.replace(path)


def digest(path):
    with open(path, "rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def validate_plan(plan):
    if plan["booker_port"] != harness.expected_ports(ROW, 1)[0]:
        raise ValueError("plan port does not match rowflow's deterministic allocation")
    args = plan["argv"]
    expected = {
        "-np": "4", "-c": "393216", "-b": "512", "-ub": "512", "-ctk": "q8_0", "-ctv": "q8_0",
        "--spec-draft-n-max": "7", "--spec-type": "draft-dflash", "--port": "{PORT}",
        "--slot-save-path": "{SLOTDIR}", "-lv": "4",
    }
    for flag, value in expected.items():
        if args.count(flag) != 1 or args[args.index(flag) + 1] != value:
            raise ValueError(f"incorrect C22 role flag {flag}")
    if "--kv-unified" not in args or "--no-cache-idle-slots" not in args:
        raise ValueError("unified private role requires exact KV/cache flags")
    env = plan["base_env"]
    if any(key in env for key in plan["unset_for_both_visits"]):
        raise ValueError("treatment variable entered base environment")
    if (env["GGML_HIP_Q8_MF"], env["GGML_HIP_Q8_MF_INPLACE"], env["GGML_HIP_I8PC"]) != ("6", "1", "1"):
        raise ValueError("V5I/I8PC baseline missing")


def booking(env, now, affinity=None):
    if env.get("FILLER_ID") != ROW or env.get("FILLER_GPU_FENCE") != "0" or env.get("FILLER_SMOKE") == "1":
        raise ValueError("existing GPU row grant and cleared fence are required")
    ports = env.get("FILLER_PORTS", "").split(",")
    if ports != [str(harness.expected_ports(ROW, 1)[0])]:
        raise ValueError("exact booked FILLER_PORTS entry required")
    cpus = list(range(184, 192))
    affinity = os.sched_getaffinity(0) if affinity is None else affinity
    if not set(cpus) <= (set(harness.grant_cpus(env)) & set(affinity)):
        raise ValueError("missing the retained MI210 host allocation of CPUs 184–191")
    deadline = int(env.get("FILLER_DEADLINE", "0"))
    if deadline - now < 2700:
        raise ValueError("remaining booker deadline is shorter than the 2700 s frozen hard window")
    return int(ports[0]), harness.cpu_str(cpus), deadline


def smoke_booking(env, affinity=None):
    if (env.get("FILLER_ID") != ROW or env.get("FILLER_GPU_FENCE") != "0"
            or env.get("FILLER_DRYRUN") != "1" or env.get("FILLER_SMOKE") != "1"):
        raise ValueError("existing rowflow GPU smoke grant and cleared fence required")
    port = harness.expected_ports(ROW, 1)[0]
    if env.get("FILLER_PORTS") != str(port):
        raise ValueError("exact booked smoke port required")
    affinity = os.sched_getaffinity(0) if affinity is None else affinity
    host = {*range(88, 96), *range(184, 192)}
    cpus = sorted(host & set(harness.grant_cpus(env)) & set(affinity))
    threads = min(8, len(cpus), int(env.get("FILLER_THREADS") or len(cpus)))
    if threads < 1:
        raise ValueError("GPU smoke grant has no eligible MI210 host CPUs")
    if int(env.get("FILLER_DEADLINE", "0")) <= time.time():
        raise ValueError("missing live GPU smoke deadline")
    return port, harness.cpu_str(cpus), threads


def command(plan, port, cpus, output, trace):
    if port != plan["booker_port"] or not output.is_absolute():
        raise ValueError("invalid private port/output")
    slots = output / "slots"
    replacements = {"{PORT}": str(port), "{SLOTDIR}": str(slots)}
    server = [replacements.get(arg, arg) for arg in plan["argv"]]
    pinned = ["/usr/bin/numactl", "--membind=3", "--", "/usr/bin/taskset", "-c", cpus, *server]
    env = dict(plan["base_env"], HOME=os.environ.get("HOME", "/tmp"), FILLER_ID=ROW)
    if not trace:
        return pinned, env
    env["LD_LIBRARY_PATH"] = ":".join((str(Path(plan["source"]["store"]) / "bin"), str(SDK / "lib"),
                                      str(SDK / "lib/rocprofiler-sdk"), SUPPORT, "/opt/rocm/lib"))
    env["LLAMA_TRACE"] = "1"
    env["TMPDIR"] = str(output / "prof-tmp")
    return [
        "/usr/bin/prlimit", f"--fsize={FILES_LIMIT}:{FILES_LIMIT}", "--", str(PROFILER), "-M", "--output-format", "csv", "-d", str(output / "profile"), "-o", "c22",
        "--kernel-trace", "--hip-runtime-trace", "--memory-copy-trace", "--", *pinned,
    ], env


def exact_inputs(plan):
    source = plan["source"]
    store = Path(source["store"])
    identity = json.loads((store / "BUILD-IDENTITY.json").read_text(encoding="utf-8"))
    if (identity["source_sha"], identity["source_tree"]) != (source["compiled_commit"], source["tree"]):
        raise ValueError("C22 store source/tree mismatch")
    args = plan["argv"]
    files = {
        "hip": (store / "bin/libggml-hip.so", source["hip_sha256"]),
        "server": (Path(args[0]), source["server_sha256"]),
        "server_impl": (store / "bin/libllama-server-impl.so", IMPL_SHA),
        "profiler": (PROFILER, PROFILER_SHA),
        "sdk": (SDK / "lib/librocprofiler-sdk.so", SDK_SHA),
        "template": (Path(args[args.index("--chat-template-file") + 1]), source["template_sha256"]),
        "corpus": (Path(plan["corpus"]["path"]), plan["corpus"]["sha256"]),
    }
    for name, flag in (("target", "-m"), ("draft", "-md")):
        files[name] = (Path(args[args.index(flag) + 1]), source[f"{name}_sha256"])
    verified = {}
    for name, (path, expected) in files.items():
        actual = digest(path)
        if actual != expected:
            raise ValueError(f"{name} artifact digest mismatch")
        verified[name] = {"path": str(path.resolve()), "sha256": actual, "size": path.stat().st_size}
    impl = Path(verified["server_impl"]["path"]).read_bytes()
    for marker in (b"LLAMA_TRACE", b"accepted %2zu/%2zu draft tokens"):
        if marker not in impl:
            raise ValueError(f"compiled trace flag/witness missing: {marker!r}")
    return verified


def sdk_clock_probe():
    lib = ctypes.CDLL(str(SDK / "lib/librocprofiler-sdk.so"))
    read_timestamp = lib.rocprofiler_get_timestamp
    read_timestamp.argtypes = [ctypes.POINTER(ctypes.c_uint64)]
    read_timestamp.restype = ctypes.c_int
    value = ctypes.c_uint64()
    before = time.monotonic_ns()
    rc = read_timestamp(ctypes.byref(value))
    after = time.monotonic_ns()
    if rc or not before - 1_000_000 <= value.value <= after + 1_000_000:
        raise ValueError("SDK timestamp does not share the monotonic client domain")
    return {"before_ns": before, "sdk_ns": value.value, "after_ns": after,
            "realtime_minus_monotonic_ns": time.time_ns() - time.monotonic_ns()}


def clock_with_env(env):
    return json.loads(subprocess.check_output(
        [sys.executable, "-I", "-B", str(ROOT / "job.py"), "--clock-probe"], env=env, timeout=15, text=True,
    ))


def invalid_capacity(panel, slot_limit, pool):
    required = [len(item["completion"]["prompt"]) + item["completion"]["n_predict"] for item in panel["requests"]]
    if max(required) <= slot_limit and sum(required) <= pool:
        return None
    return {"id": panel["id"], "phase": panel["phase"], "state": "INVALID_CAPACITY",
            "slot_limit": slot_limit, "unified_pool": pool, "required_cells": required}


class Visit:
    def __init__(self, plan, port, cpus, directory, trace, total_deadline):
        self.plan, self.port, self.directory = plan, port, directory
        self.trace = trace
        self.end = min(time.monotonic() + 1200, total_deadline)
        self.argv, self.env = command(plan, port, cpus, directory, trace)
        self.log = directory / "server.log"
        self.process = None
        self.custody = None
        self.guard = None
        self.observed_slots = []

    def remaining(self, reserve=40):
        if self.guard:
            self.guard.check()
        left = self.end - time.monotonic() - reserve
        if left <= 0 or STOP.exists() or harness.should_stop():
            raise TimeoutError("visit deadline or row stop")
        return left

    def api(self, path, body=None, timeout=None):
        data = None if body is None else json.dumps(body, separators=(",", ":")).encode()
        request = Request(f"http://127.0.0.1:{self.port}{path}", data=data,
                          headers={"Content-Type": "application/json"})
        left = self.remaining()
        try:
            with urlopen(request, timeout=min(left, timeout or left)) as response:
                result = json.load(response)
        finally:
            if self.guard:
                self.guard.check()
        return result

    def ready(self):
        until = min(time.monotonic() + 120, self.end - 35)
        while time.monotonic() < until:
            if self.process.poll() is not None:
                raise ValueError("server exited before readiness")
            try:
                self.api("/health", timeout=2)
                server = self.custody.locate_server()
                if server is not None:
                    if server["pid"] != self.process.pid:
                        with open(os.environ["FILLER_PIDFILE"], "a", encoding="utf-8") as pids:
                            pids.write(f"{server['pid']}\n")
                    return
            except TimeoutError:
                if self.guard and self.guard.violated.is_set():
                    raise
            except OSError:
                pass
            time.sleep(1)
        raise TimeoutError("server did not reach readiness")

    def witness(self):
        server = self.custody.locate_server()
        if server is None:
            raise ValueError("exact llama-server missing from owned process subtree")
        pid = server["pid"]
        files = Path(f"/sys/class/kfd/kfd/proc/{pid}")
        bytes_used = sum(int(path.read_text().strip()) for path in files.glob("vram_*"))
        maps = Path(f"/proc/{pid}/maps").read_text(encoding="utf-8")
        loaded = {line.split()[-1] for line in maps.splitlines() if "libggml-hip" in line}
        expected = (Path(self.plan["source"]["store"]) / "bin/libggml-hip.so").resolve()
        if bytes_used < MIN_VRAM or not loaded or {Path(path).resolve() for path in loaded} != {expected}:
            raise ValueError("own-process MI210 residency or exact resolved HIP missing")
        return {"sample_ns": time.monotonic_ns(), "vram_bytes": bytes_used, "hip": str(expected),
                "server": server, "wrapper": self.custody.wrapper,
                "mapped_math_libraries": sorted({line.split()[-1] for line in maps.splitlines()
                                                 if re.search(r"lib(hipblas|rocblas|hipblaslt|llama-server)", line)})}

    def completion(self, item, phase, barrier=None):
        if barrier is not None:
            barrier.wait(timeout=min(10, self.remaining()))
        begin = time.monotonic_ns()
        response = self.api("/completion", item["completion"])
        end = time.monotonic_ns()
        tokens = response["tokens"]
        timings = response["timings"]
        slot = response["id_slot"]
        count = item["completion"]["n_predict"]
        if response.get("truncated") is not False or slot != item["slot"] or len(tokens) != count or timings["predicted_n"] != count:
            raise ValueError(f"{item['request_id']}: slot, output count or truncation mismatch")
        prompt_len = len(item["completion"]["prompt"])
        if phase == "decode":
            prefix = len(item["prime"]["prompt"])
            if not prefix - 1 <= timings["cache_n"] <= prompt_len or timings["prompt_n"] > 9:
                raise ValueError(f"{item['request_id']}: warm occupancy missing")
        elif timings["cache_n"] != 0 or timings["prompt_n"] != prompt_len:
            raise ValueError(f"{item['request_id']}: cold prompt-eval mismatch")
        return {"request_id": item["request_id"], "slot": slot, "provided_n": prompt_len,
                "prompt_sha256": item["prompt_sha256"], "tokens": tokens, "tokens_sha256": token_digest(tokens),
                "emitted_n": count, "begin_ns": begin, "end_ns": end, "timings": timings}

    def panel(self, panel, slot_limit, pool):
        time.sleep(self.plan["handoff_gap_seconds"])
        for slot in range(4):
            erase = self.api(f"/slots/{slot}?action=erase", {})
            if erase.get("id_slot") != slot:
                raise ValueError(f"slot-erase receipt mismatch for {slot}")
        requests = panel["requests"]
        cells = [len(item["completion"]["prompt"]) + item["completion"]["n_predict"] for item in requests]
        if max(cells) > slot_limit or sum(cells) > pool:
            raise ValueError(f"{panel['id']}: would exceed exact slot or unified pool capacity")
        for item in requests:
            if "prime" in item:
                prime = self.api("/completion", item["prime"])
                if prime.get("truncated") is not False or prime["id_slot"] != item["slot"]:
                    raise ValueError(f"{item['request_id']}: prime truncated or wrong slot")
        time.sleep(self.plan["handoff_gap_seconds"])
        # Keep an in-window sample. /slots is also observed after barrier release on the same visit.
        samples = []
        with ThreadPoolExecutor(max_workers=len(requests)) as executor:
            barrier = threading.Barrier(len(requests)) if len(requests) > 1 else None
            futures = [executor.submit(self.completion, item, panel["phase"], barrier) for item in requests]
            pending = futures
            next_slots = 0
            while pending:
                completed, pending = wait(pending, timeout=min(.1, self.remaining()))
                for future in completed:
                    if future.exception() is not None:
                        future.result()
                if pending and time.monotonic() >= next_slots:
                    samples.append(self.witness())
                    if len(requests) > 1:
                        now = time.monotonic_ns()
                        slots = self.api("/slots", timeout=3)
                        self.observed_slots.append({"panel": panel["id"], "before_ns": now, "after_ns": time.monotonic_ns(),
                                                    "active_slots": [slot["id"] for slot in slots if slot["is_processing"]]})
                    next_slots = time.monotonic() + 1
            result = [future.result() for future in futures]
        if not samples:
            raise ValueError(f"{panel['id']}: no in-window own-process residency sample")
        return {"id": panel["id"], "phase": panel["phase"], "requests": result, "residency": samples}

    def run(self, tokenized=None, frozen_slot_limit=None):
        self.directory.mkdir(parents=True)
        (self.directory / "slots").mkdir()
        if self.trace:
            (self.directory / "prof-tmp").mkdir()
        write_json(self.directory / "command.json", {"argv": self.argv, "env": self.env})
        before = clock_with_env(self.env) if self.trace else None
        files = []
        with self.log.open("xb") as stream:
            self.process = subprocess.Popen(self.argv, stdout=stream, stderr=subprocess.STDOUT, env=self.env)
            try:
                self.custody = Custody(self.process, self.plan["argv"][0])
                paths = [self.directory / "profile", self.directory / "prof-tmp"] if self.trace else []
                self.guard = BudgetGuard(
                    self.directory, paths, self.end - 40, FILES_LIMIT,
                    int(os.environ.get("FILLER_DISK_EMERGENCY_GIB", "50")) << 30,
                    lambda: STOP.exists() or harness.should_stop(), self.custody.interrupt,
                    observe=self.custody.observe,
                )
                with self.guard:
                    try:
                        self.capture_panels(files, tokenized, frozen_slot_limit)
                    finally:
                        custody_receipt = self.custody.retire()
                        write_json(self.directory / "custody.json", custody_receipt)
                        if custody_receipt["left"] or custody_receipt["wrapper_rc"] is None:
                            raise RuntimeError("owned profiler/server subtree did not retire")
            finally:
                if self.custody is None:
                    if self.process.poll() is None:
                        self.process.terminate()
                    self.process.wait(timeout=5)
                if self.guard:
                    write_json(self.directory / "budget.json", {
                        "stop_reason": self.guard.reason, "peak_observed_bytes": self.guard.max_bytes,
                        "min_observed_disk_free_bytes": self.guard.min_free,
                    })
        tokenized = json.loads((self.directory / "tokens.json").read_text(encoding="utf-8"))["tokens"]
        after = clock_with_env(self.env) if self.trace else None
        if time.monotonic() > self.end:
            raise TimeoutError("visit including shutdown exceeded 1200 s")
        log = self.log.read_text(encoding="utf-8", errors="replace")
        for marker in ("in-place Q8_0 stage-contiguous repack", "ggml_cuda_q8pc: requantized",
                       "I8PC per-channel int8 packed path ran"):
            if marker not in log:
                raise ValueError(f"missing tuned route witness: {marker}")
        if self.trace and "LLAMA_TRACE = 1" not in log:
            raise ValueError("compiled trace switch did not activate at runtime")
        if "q8wp ran on" in log or "q8wp repacked" in log or "wave-stream launch ran" in log:
            raise ValueError("treatment route ran in baseline")
        return tokenized, {"panels": files, "slot_samples": self.observed_slots, "sdk_clock": [before, after],
                           "server_log": str(self.log), "process_custody": str(self.directory / "custody.json"),
                           "slot_limit": self.slot_limit}

    def capture_panels(self, files, tokenized, frozen_slot_limit):
        with open(os.environ["FILLER_PIDFILE"], "a", encoding="utf-8") as pids:
            pids.write(f"{self.process.pid}\n")
        self.ready()
        text = Path(self.plan["corpus"]["path"]).read_text(encoding="utf-8")
        token_response = self.api("/tokenize", {"content": "\n".join([text] * 4),
                                               "add_special": False, "parse_special": False})
        if tokenized is not None and token_response["tokens"] != tokenized:
            raise ValueError("plain versus traced tokenization changed")
        tokenized = token_response["tokens"]
        requests = requests_for(self.plan, tokenized)
        write_json(self.directory / "tokens.json", {"tokens": tokenized, "sha256": requests["corpus_tokens_sha256"]})
        self.api("/completion", {**self.plan["request_defaults"], "prompt": tokenized[:16], "id_slot": 3,
                                  "cache_prompt": False, "n_predict": 1})
        boot = self.log.read_text(encoding="utf-8", errors="replace")
        slot = KV_LOG.search(boot)
        if not slot or int(slot[1]) != 4 or "n_ctx         = 393216" not in boot:
            raise ValueError("exact runtime slot/unified pool proof missing")
        self.slot_limit = int(slot[2])
        if not 0 < self.slot_limit <= 393216:
            raise ValueError("invalid runtime slot limit under unchanged role")
        if frozen_slot_limit is not None and self.slot_limit != frozen_slot_limit:
            raise ValueError("runtime slot ceiling differs from matched plain visit")
        for panel in requests["panels"]:
            result = invalid_capacity(panel, self.slot_limit, 393216)
            if result is None:
                try:
                    result = {**self.panel(panel, self.slot_limit, 393216), "state": "CAPTURED"}
                except ValueError as error:
                    result = {"id": panel["id"], "phase": panel["phase"], "state": "INVALID_PANEL",
                              "reason": str(error)}
            files.append(result)
            write_json(self.directory / "progress.json", {"panels": files, "slot_samples": self.observed_slots})


def matching_requests(plain, trace):
    keys = ("request_id", "slot", "prompt_sha256", "tokens_sha256", "emitted_n")
    timing_keys = ("prompt_n", "cache_n", "draft_n", "draft_n_accepted")
    if len(plain["requests"]) != len(trace["requests"]):
        raise ValueError("matched panel request counts differ")
    perturbation = []
    for p, t in zip(plain["requests"], trace["requests"], strict=True):
        if any(p[k] != t[k] for k in keys) or any(p["timings"].get(k) != t["timings"].get(k) for k in timing_keys):
            raise ValueError(f"{t['request_id']}: outcome/prompt/acceptance differs across visits")
        perturbation.append({
            "request_id": t["request_id"],
            "prompt_ratio": t["timings"]["prompt_ms"] / p["timings"]["prompt_ms"],
            "decode_ratio": (t["timings"]["predicted_ms"] / p["timings"]["predicted_ms"]
                             if trace["phase"] == "decode" else None),
        })
    return perturbation


def phase_panel(panel, joined, offsets, slot_samples):
    """Use the source-linked timing end, retaining the clock bracket as uncertainty."""
    lo, hi = offsets
    anchors = []
    count = 0
    for request in joined:
        log = request["log"]
        timing = request["timings"]
        elapsed = round(timing["predicted_ms"] * 1e6)
        prompt = round(timing["prompt_ms"] * 1e6)
        # The eval-end log follows t_token_generation's final sampling update.
        # Keep a boundary guard and disclose that this is an anchored diagnostic window.
        end = log["end"]
        if panel["phase"] == "decode":
            start = end - elapsed
            draft = timing.get("draft_n", 0)
            accepted = timing.get("draft_n_accepted", 0)
            observed = log["draft_rounds"]
            if not observed or sum(row[2] for row in observed) != draft or sum(row[1] for row in observed) != accepted:
                raise ValueError(f"{request['request_id']}: speculative-round log cannot reconcile totals")
            count += len(observed)
        else:
            start, end = end - elapsed - prompt, end - elapsed
        anchors.append((start, end))
    first = min(value[0] for value in anchors)
    last = max(value[1] for value in anchors)
    boundary_guard = 2_000_000
    outer = [first + lo - boundary_guard, last + hi + boundary_guard]
    inner = [first + hi + boundary_guard, last + lo - boundary_guard]
    if inner[1] <= inner[0]:
        raise ValueError("uncertainty consumes phase window")
    slots = [row for row in slot_samples if row["panel"] == panel["id"]
             and inner[0] <= row["before_ns"] <= row["after_ns"] <= inner[1]]
    concurrent = max((len(sample["active_slots"]) for sample in slots), default=1)
    if len(joined) > 1:
        phase_overlap = max(0, min(end for _, end in anchors) - max(start for start, _ in anchors) - (hi - lo))
        if not phase_overlap:
            concurrent = 1
    return {
        "outer_ns": outer, "inner_ns": inner, "wall_lower_ns": inner[1] - inner[0],
        "wall_upper_ns": outer[1] - outer[0], "request_target_rounds": count or None,
        "target_rounds": count if count and len(joined) == 1 else None,
        "observed_active_slots": concurrent,
        "declared_active_slots": len(joined),
        "round_scope": "witnessed speculative rounds; grouped physical forward count unavailable"
                       if len(joined) > 1 else "witnessed single-request speculative rounds",
    }


@lru_cache(maxsize=1)
def embedded_objects(hip):
    return tuple((offset, data, hashlib.sha256(data).hexdigest())
                 for offset, data in hip_objects(str(hip), hip.read_bytes()))


def object_matches(hip, events):
    relevant = {row["raw_symbol"].removesuffix(".kd") for row in events
                if row["family"] == "attention" or row["kind"] != "other"}
    relevant = {symbol for symbol in relevant if symbol.startswith("_Z")}
    matches = {}
    with TemporaryDirectory(prefix="C22-device-notes-") as directory:
        code = Path(directory) / "image.hsaco"
        for offset, data, sha in embedded_objects(hip):
            candidates = {symbol for symbol in relevant if symbol.encode() + b"\0" in data}
            if not candidates:
                continue
            code.write_bytes(data)
            symbols = subprocess.check_output(["/usr/bin/readelf", "--wide", "--symbols", str(code)],
                                              timeout=10, text=True)
            declared = {row.split()[-1] for row in symbols.splitlines()
                        if re.match(r"\s*\d+:\s*[0-9a-f]+\s+\d+\s+", row)}
            for symbol in candidates:
                if symbol in declared or f"{symbol}.kd" in declared:
                    matches.setdefault(symbol, []).append({"offset": offset, "sha256": sha,
                                                           "proof": "exact ELF symbol table"})
    return matches


def analyze(plan, plain, trace, raw_dir, output):
    clocks = trace["sdk_clock"]
    if len(clocks) != 2 or abs(clocks[0]["realtime_minus_monotonic_ns"] - clocks[1]["realtime_minus_monotonic_ns"]) > 1_000_000:
        raise ValueError("realtime moved relative to verified profiler/client monotonic clock")
    with open(trace["server_log"], encoding="utf-8", errors="replace") as stream:
        tasks = slot_events(stream)
    panels, invalid, request_joins = [], {}, []
    for p, t in zip(plain["panels"], trace["panels"], strict=True):
        if p["id"] != t["id"]:
            raise ValueError("panel sequence drift")
        panel_id = t["id"]
        if p["state"] != "CAPTURED" or t["state"] != "CAPTURED":
            invalid[panel_id] = {
                "panel": panel_id, "phase": t["phase"], "state": "INVALID_CAPACITY"
                if p["state"] == t["state"] == "INVALID_CAPACITY" else "INVALID_PANEL",
                "plain": p, "trace": t,
            }
            continue
        try:
            joined, offsets = align_requests(t["requests"], tasks)
            spans = phase_panel(t, joined, offsets, trace["slot_samples"])
            if spans["declared_active_slots"] > 1:
                plain_slots = [row for row in plain["slot_samples"] if row["panel"] == p["id"]]
                plain_active = max((len(row["active_slots"]) for row in plain_slots), default=1)
                if spans["observed_active_slots"] != plain_active or plain_active != spans["declared_active_slots"]:
                    raise ValueError("grouped panel lacks matched observed active concurrency")
            panels.append({**spans, "id": panel_id, "phase": t["phase"],
                           "emitted_tokens": sum(request["emitted_n"] for request in t["requests"]),
                           "clock_offset_ns_bracket": offsets, "perturbation": matching_requests(p, t)})
            request_joins.extend(joined)
        except (ValueError, ArithmeticError, KeyError) as error:
            invalid[panel_id] = {"panel": panel_id, "phase": t["phase"], "state": "INVALID_PANEL",
                                 "reason": str(error)}
    csvs = list(raw_dir.rglob("*kernel_trace.csv"))
    api_csvs = list(raw_dir.rglob("*hip_api_trace.csv"))
    copy_csvs = list(raw_dir.rglob("*memory_copy_trace.csv"))
    if len(csvs) != 1 or any(not paths or sum(path.stat().st_size for path in paths) == 0
                             for paths in (api_csvs, copy_csvs)):
        raise ValueError("complete kernel, HIP API and memory-copy CSV set is required")
    archives = csvs + api_csvs + copy_csvs
    if sum(path.stat().st_size for path in archives) > FILES_LIMIT:
        raise ValueError("8 GiB trace cap")
    selected = list(csv_events(csvs[0], [panel["outer_ns"] for panel in panels]))
    results = {}
    for panel in panels:
        left, right = panel["outer_ns"]
        events = []
        for row in selected:
            start, end = row["interval_ns"]
            if start < right and end > left:
                events.append({**row, "raw_interval_ns": [start, end],
                               "interval_ns": [max(start, left), min(end, right)]})
        if not events:
            invalid[panel["id"]] = {"panel": panel["id"], "phase": panel["phase"], "state": "INVALID_PANEL",
                                     "reason": "no matching dispatch window"}
            continue
        classify(events, panel["phase"])
        hip = Path(plan["source"]["store"]) / "bin/libggml-hip.so"
        object_error = None
        try:
            joins = object_matches(hip, events)
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            joins, object_error = {}, str(error)
        for event in events:
            matches = joins.get(event["raw_symbol"].removesuffix(".kd"), [])
            event["code_object_status"] = "unique" if len(matches) == 1 else "ambiguous" if matches else "unknown"
            if matches:
                event["code_objects"] = matches
        analytic = {
            "panel": panel["id"], "phase": panel["phase"], "phase_ns": panel["outer_ns"],
            "emitted_tokens": panel["emitted_tokens"], "target_rounds": panel["target_rounds"],
            "request_target_rounds": panel["request_target_rounds"],
            "validity": dict.fromkeys(("exact_image", "tuned_route", "residency", "complete_timeline", "matched_panel"), True),
            "events": events,
        }
        summary = summarize(analytic)
        attention = attention_accounting(events)
        summary.update(attention)
        for group in summary["families"].values():
            upper_fraction = min(1.0, group["union_gpu_ns"] / panel["wall_lower_ns"])
            group["optimistic_removable_wall_fraction"] = upper_fraction
            group["elimination_can_reach_1_20"] = upper_fraction >= 1 / 6
        summary["attention_wall_upper_fraction"] = min(1.0, attention["attention_union_ns"] / panel["wall_lower_ns"])
        summary["attention_gpu_busy_fraction"] = attention["attention_union_ns"] / summary["gpu_busy_union_ns"]
        write_json(output / f"{panel['id']}-events.json", analytic)
        if panel["phase"] == "decode":
            families = ("rf7", "q8pc_decode", "v5i_decode")
        else:
            families = ("prefill_conversion",)
        unresolved = [name for name in families if summary["families"][name]["elimination_can_reach_1_20"]]
        results[panel["id"]] = {**panel, **summary, "state": "CAPTURED", "unresolved_eligibility": unresolved,
                                "code_object_diagnostic": object_error}
    ordered = [{**invalid, **results}[panel["id"]] for panel in plan["panels"]]
    return {"panels": ordered, "valid_panels": list(results), "invalid_panels": list(invalid),
            "unresolved_panels": [panel["panel"] for panel in results.values() if panel["unresolved_eligibility"]],
            "request_joins": request_joins,
            "raw_trace": {str(path): {"bytes": path.stat().st_size} for path in archives}}


def readiness_plan(plan, threads):
    panels = [panel for panel in plan["panels"] if panel["id"] == "P0256"]
    if len(panels) != 1 or (
        panels[0]["prompt_tokens"], panels[0]["emitted_tokens"], panels[0]["active"], panels[0]["cache"]
    ) != (256, 1, 1, "cold"):
        raise ValueError("GPU readiness requires the frozen cold scientific P0256/predict1 source panel")
    argv = list(plan["argv"])
    argv[argv.index("-t") + 1] = str(threads)
    # Predict one can sample the final prefill logits without invoking packed target decode.
    return {**plan, "argv": argv, "panels": [{**panels[0], "emitted_tokens": 8}],
            "request_defaults": {**plan["request_defaults"], "ignore_eos": True}}


def startup_readiness(plan, provenance):
    """One unscored P0256 request under rowflow's GPU dry-run custody."""
    begin = time.monotonic()
    output = ROOT / "out-smoke"
    payload = {"identity": provenance, "native": True, "scope": "startup_readiness", "scored": False,
               "readiness_output_tokens": 8, "scientific_p0256_output_tokens": 1, "ignore_eos": True}
    status, rc, reason = "FAIL", 3, "uninitialized readiness"
    def expired(*_):
        raise TimeoutError("180 s GPU readiness deadline")
    signal.signal(signal.SIGALRM, expired)
    try:
        port, cpus, threads = smoke_booking(os.environ)
        deadline = min(begin + 180, begin + int(os.environ["FILLER_DEADLINE"]) - time.time())
        if deadline - begin < 45:
            raise TimeoutError("smoke grant cannot cover startup and retirement")
        signal.setitimer(signal.ITIMER_REAL, deadline - time.monotonic())
        output.mkdir(parents=True, exist_ok=True)
        with (output / "attempt.json").open("x", encoding="utf-8") as attempt:
            json.dump({"identity": provenance, "utc": datetime.now(timezone.utc).isoformat(),
                       "scope": "startup_readiness", "max_seconds": 180, "readiness_output_tokens": 8}, attempt)
        smoke_plan = readiness_plan(plan, threads)
        proof = exact_inputs(plan)
        write_json(output / "input-proof.json", {"identity": provenance, "artifacts": proof})
        visit = Visit(smoke_plan, port, cpus, output, False, deadline)
        (output / "slots").mkdir(exist_ok=True)
        write_json(output / "command.json", {"argv": visit.argv, "env": visit.env, "smoke_threads": threads,
                                              "offered_cpus": cpus, "unscored": True, "readiness_output_tokens": 8,
                                              "scientific_p0256_output_tokens": 1, "ignore_eos": True})
        with visit.log.open("xb") as stream:
            load_start = time.monotonic()
            visit.process = subprocess.Popen(visit.argv, stdout=stream, stderr=subprocess.STDOUT, env=visit.env)
            try:
                visit.custody = Custody(visit.process, plan["argv"][0])
                visit.guard = BudgetGuard(output, [], deadline - 35, FILES_LIMIT, 20 << 30,
                                          harness.should_stop, visit.custody.interrupt, observe=visit.custody.observe)
                with visit.guard:
                    try:
                        with open(os.environ["FILLER_PIDFILE"], "a", encoding="utf-8") as pids:
                            pids.write(f"{visit.process.pid}\n")
                        visit.ready()
                        loads_s = time.monotonic() - load_start
                        boot = visit.log.read_text(encoding="utf-8", errors="replace")
                        slot = KV_LOG.search(boot)
                        if not slot or int(slot[1]) != 4 or "n_ctx         = 393216" not in boot:
                            raise ValueError("readiness boot missed exact four-slot unified context witness")
                        text = Path(plan["corpus"]["path"]).read_text(encoding="utf-8")
                        tokenized = visit.api("/tokenize", {"content": "\n".join([text] * 4),
                                                           "add_special": False, "parse_special": False})
                        panels = requests_for(smoke_plan, tokenized["tokens"])["panels"]
                        if len(panels) != 1 or len(panels[0]["requests"]) != 1:
                            raise ValueError("readiness must run exactly one cold P0256/predict8 request")
                        result = visit.panel(panels[0], int(slot[2]), 393216)
                        write_json(output / "P0256.json", result)
                    finally:
                        receipt = visit.custody.retire(grace_seconds=12)
                        write_json(output / "custody.json", receipt)
                        if receipt["left"] or receipt["wrapper_rc"] is None:
                            raise RuntimeError("smoke server did not retire")
            finally:
                if visit.custody is None:
                    if visit.process.poll() is None:
                        visit.process.terminate()
                    visit.process.wait(timeout=5)
                if visit.guard:
                    write_json(output / "budget.json", {"stop_reason": visit.guard.reason,
                                                         "min_observed_disk_free_bytes": visit.guard.min_free})
        log = visit.log.read_text(encoding="utf-8", errors="replace")
        for marker in ("in-place Q8_0 stage-contiguous repack", "ggml_cuda_q8pc: requantized",
                       "I8PC per-channel int8 packed path ran"):
            if marker not in log:
                raise ValueError(f"readiness missing tuned route witness: {marker}")
        if "q8wp ran on" in log or "q8wp repacked" in log or "wave-stream launch ran" in log:
            raise ValueError("unexpected treatment route in readiness")
        if time.monotonic() >= deadline:
            raise TimeoutError("readiness including retirement exceeded its deadline")
        request = result["requests"][0]
        unit = (request["end_ns"] - request["begin_ns"]) / 1e9
        harness.write_smoke_measure(str(output), unit, 1, loads_s, "startup_readiness",
                                    {"scope": "cold P0256 plus eight output tokens, startup/readiness lower bound, not full native ETA",
                                     "emitted_n": request["emitted_n"], "readiness_output_tokens": 8,
                                     "scored": False, "native_hard_cap_s": 2700, "smoke_threads": threads})
        status, rc, reason = "PASS", 0, "exact tuned C22 resident P0256/predict8 decode readiness completed and retired"
    except (ValueError, OSError, KeyError, RuntimeError, subprocess.SubprocessError) as error:
        reason = str(error) or type(error).__name__
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
    return harness.end_smoke(status, rc, reason, str(ROOT / "out"), extra=payload)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--selftest", action="store_true")
    parser.add_argument("--clock-probe", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if args.clock_probe:
        print(json.dumps(sdk_clock_probe()))
        return 0
    plan = json.loads((ROOT / "plan.json").read_text(encoding="utf-8"))
    validate_plan(plan)
    provenance = identity(ROOT, plan)
    if args.selftest:
        from unittest import defaultTestLoader, TextTestRunner
        suite = defaultTestLoader.discover(str(ROOT), pattern="test_*.py")
        return 0 if TextTestRunner(verbosity=2).run(suite).wasSuccessful() else 1
    if os.environ.get("FILLER_SMOKE") == "1":
        return startup_readiness(plan, provenance)

    port, cpus, book_deadline = booking(os.environ, time.time())
    start = time.monotonic()
    deadline = min(start + 2700, start + book_deadline - time.time())
    output = ROOT / "out/native"
    output.mkdir(parents=True)
    def stop_signal(*_):
        raise TimeoutError("booker terminated the diagnostic")

    def local_deadline(*_):
        raise TimeoutError("local input-proof/analysis or hard row deadline")

    signal.signal(signal.SIGTERM, stop_signal)
    signal.signal(signal.SIGALRM, local_deadline)
    started_utc = datetime.now(timezone.utc).isoformat()
    stage = "input-proof"
    try:
        signal.setitimer(signal.ITIMER_REAL, 300)
        verified = exact_inputs(plan)
        write_json(output / "input-proof.json", {"artifacts": verified, "identity": provenance})
        signal.setitimer(signal.ITIMER_REAL, 0)
        setup_elapsed = time.monotonic() - start
        if setup_elapsed > 300:
            raise TimeoutError("input identity setup exceeded 300 s")
        tokens = None
        frozen_slot_limit = None
        records = []
        for label in ("plain", "trace"):
            stage = label
            visit = Visit(plan, port, cpus, output / label, label == "trace", deadline)
            tokens, result = visit.run(tokens, frozen_slot_limit)
            frozen_slot_limit = result["slot_limit"]
            records.append(result)
            write_json(output / f"{label}.json", result)
        stage = "analysis"
        begin_analysis = time.monotonic()
        allowance = min(300 - setup_elapsed, deadline - begin_analysis)
        if allowance <= 0:
            raise TimeoutError("insufficient combined setup/analysis budget")
        signal.setitimer(signal.ITIMER_REAL, allowance)
        analysis = analyze(plan, *records, output / "trace/profile", output)
        write_json(output / "analysis.json", analysis)
        signal.setitimer(signal.ITIMER_REAL, 0)
        if time.monotonic() > deadline or time.monotonic() - begin_analysis + setup_elapsed > 300:
            raise TimeoutError("the 2700 s hard window or 300 s combined setup/analysis budget was exceeded")
        if analysis["unresolved_panels"] or analysis["invalid_panels"]:
            raise ValueError(f"partial scope; invalid={analysis['invalid_panels']}; "
                             f"eligibility uncertainty at 1.20 bound={analysis['unresolved_panels']}")
        write_json(ROOT / "out/RESULT.json", {
            "row": ROW, "identity": provenance, "status": "complete", "complete": True,
            "verdict": "ATTRIBUTION_COMPLETE", "polar": None, "diagnostic_only": True, "analysis": analysis,
        })
        return 0
    except (ValueError, OSError, KeyError, ArithmeticError, RuntimeError, subprocess.SubprocessError) as error:
        signal.setitimer(signal.ITIMER_REAL, 0)
        reason = str(error) or type(error).__name__
        partial = {str(path.relative_to(output)): path.stat().st_size for path in output.rglob("*")
                   if path.is_file() and path.name != "failure.json" and path.suffix in (".json", ".csv", ".log")}
        write_json(output / "failure.json", {
            "identity": provenance, "stage": stage, "started_utc": started_utc,
            "error_type": type(error).__name__, "reason": reason, "partial_state": partial,
        })
        write_json(ROOT / "out/RESULT.json", {
            "row": ROW, "identity": provenance, "status": "invalid", "complete": True, "verdict": "INVALID_CAPTURE",
            "polar": None, "diagnostic_only": True, "reason": reason,
        })
        print(f"INVALID_CAPTURE: {error}", file=sys.stderr)
        return 0  # terminal result closes the row; the INVALID_CAPTURE receipt carries the outcome


if __name__ == "__main__":
    sys.exit(main())
