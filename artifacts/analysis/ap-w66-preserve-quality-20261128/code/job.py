"""Run natural OpenCode continuations on the sealed C22 fixture."""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import threading
import time
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))

from prepare import digest, json_read, json_write, tree
from grade_candidate import grade_patch
import gpu_grade
import replay_endpoint as replay
from summary_grade import strict_format

HERE = Path(__file__).resolve().parent
STOCK = HERE.parent / "ws58-a3b-frozen-revalidation-20261126/stock"
sys.path.insert(0, str(STOCK))
import drive
import sandbox
import transport

ARM_ORDER = (("w66-repair", 1, False), ("w66-repair", 1, True),
             ("pfxc-summary", 1, True), ("pfxc-summary", 1, False),
             ("w66-repair", 2, True), ("w66-repair", 2, False),
             ("pfxc-summary", 2, False), ("pfxc-summary", 2, True))
CPUS = "88-95"
WALL_S = 300
REQUEST_MAX = 8192
OUTPUT_MAX = 16000
SAMPLING = dict(temperature=.6, top_p=.95, top_k=20, min_p=0.0, presence_penalty=0.0,
                repeat_penalty=1.0, seed=223355)
TEST_PATH_PREFIX = "scripts/kernel_rnd/autokernel/loop"
TESTS = ("python3", "-B", "-m", "pytest", "-q", f"{TEST_PATH_PREFIX}/test_runtime_keep_source_continuity.py",
         f"{TEST_PATH_PREFIX}/test_serial_run.py::{gpu_grade.SERIAL_TEST}")
SCHEDULER = ("--prefill-budget-decoding", "0", "--prefill-budget-target-ms", "0")


def read_cases():
    cases = json_read(HERE / "cases.json")
    for name, item in cases.items():
        root = HERE / "frozen" / name
        files = json_read(root / "tree.json")
        assert item["worker_tree_sha256"] == digest(root / "tree.json")
        for sub in ("work", "session", "refs"):
            assert tree(root / sub, work=sub == "work") == files[sub]
        assert digest(root / "predecessor.json") == item["predecessor_sha256"]
        assert digest(root / "prompt.md") == item["prompt_sha256"]
    return cases


def setup_sandbox(app):
    sandbox.BRIDGE_DIR = HERE / "s"
    original = sandbox.docker

    def constrained_docker(*args, **kwargs):
        if args[0] == "create":
            worker_environment = {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "grep.threads",
                   "GIT_CONFIG_VALUE_0": "1", "OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1",
                   "PYTHONDONTWRITEBYTECODE": "1", "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
                   "PYTEST_ADDOPTS": "-p no:cacheprovider",
                   "EPYC_ORCHESTRATOR_REPO": "/case-app", "EPYC_ROOT_REPO": "/case-root"}
            extra = ["--cpuset-mems", "3"]
            for key, value in worker_environment.items():
                extra.extend(("--env", f"{key}={value}"))
            extra += sandbox.mount(app / "app", "/case-app")
            extra += sandbox.mount(app / "root", "/case-root")
            args = (args[0], *extra, *args[1:])
        return original(*args, **kwargs)

    def api(self, path, data=None, *, method=None):
        args = ["python3", "-B", "/bin/case-form.py", path, method or ("GET" if data is None else "POST")]
        if data is not None:
            args.append(json.dumps(data))
        result = self.command(args, text=True, capture_output=True)
        if result.returncode:
            raise RuntimeError(f"OpenCode case API failed at {path}: {result.stderr}")
        if not result.stdout:
            return None
        value = json.loads(result.stdout)
        return value.get("data", value) if isinstance(value, dict) else value

    sandbox.docker = constrained_docker
    sandbox.Sandbox.api = api


def app_scaffold(out):
    control = out / "worker-app"
    app = control / "app" / gpu_grade.APP_PATH
    app.parent.mkdir(parents=True)
    (control / "root/scripts/vidya/adapters").mkdir(parents=True)
    result = subprocess.check_output(
        ["git", "-C", "/workspace/repos/epyc-orchestrator", "show",
         f"{gpu_grade.APP_REV}:{gpu_grade.APP_PATH}"])
    assert hashlib.sha256(result).hexdigest() == gpu_grade.APP_SHA
    app.write_bytes(result)
    return control


def warm(endpoint, case, preserve, label):
    endpoint.erase(0)
    body = json_read(case / "predecessor.json")
    body.update(SAMPLING)
    body.update(id_slot=0, stream=True, cache_prompt=True, timings_per_token=True)
    for key in ("max_tokens", "max_completion_tokens", "n_predict"):
        body.pop(key, None)
    body["max_completion_tokens"] = 1
    mode = body["chat_template_kwargs"]
    mode.update(enable_thinking=False, preserve_thinking=preserve, preserve_reasoning=preserve)
    rendered = render(endpoint, body)
    record = endpoint.stream(f"warm-{label}", label, body)
    if record.get("finish_reason") is None or not record["native"]["prompt_n"]:
        raise RuntimeError(f"Predecessor did not establish native state: {record}")
    return {"native": record["native"], "rendered": rendered, "native_warm_s": record["wall_s"],
            "warm_wire_sha256": record["request_body_sha256"]}


def render(endpoint, body):
    payload = endpoint.json("/apply-template", body)
    ids = endpoint.json("/tokenize", {"content": payload["prompt"], "add_special": True,
                                     "parse_special": True})["tokens"]
    native = endpoint.json("/v1/chat/completions/input_tokens", body)["input_tokens"]
    if len(ids) != native:
        raise RuntimeError(f"Rendered/native input token mismatch {len(ids)} / {native}")
    return {"count": native, "ids_sha256": replay.digest(replay.canonical(ids))}


def setup_case(out, proxy, root, etc, cpus=CPUS):
    box = sandbox.Sandbox(out / "sandbox", proxy.server_port, cpus=cpus, ctx=131072,
                          cap=REQUEST_MAX, refs=root / "refs", form_api=True)
    for name, path in (("work", box.workspace), ("session", box.session)):
        shutil.copytree(root / name, path, dirs_exist_ok=True, symlinks=True)
        assert tree(path, work=name == "work") == etc[name]
    return box


def final_answer(before, after, prompt):
    older = {item["id"] for item in before["messages"]}
    items = [item for item in after["messages"] if item["id"] not in older]
    users = [index for index, item in enumerate(items) if item["type"] == "user" and item["text"] == prompt]
    if len(users) != 1:
        raise RuntimeError(f"Expected exactly one attributable user turn, got {len(users)}")
    outputs = items[users[0] + 1:]
    content = [part["text"] for item in outputs if item["type"] == "assistant"
               for part in item.get("content", ()) if part["type"] == "text"]
    return "\n".join(content), outputs[-1]["outcome"] if outputs and outputs[-1]["type"] == "idle" else None


def ledger_read(endpoint, output):
    wire_dir = output / "wire"
    path = wire_dir / "requests.jsonl"
    if not path.is_file():
        return []
    records = sorted((json.loads(line) for line in path.read_text().splitlines()), key=lambda r: r["seq"])
    for row in records:
        raw = gzip.decompress((wire_dir / row["body_ref"]).read_bytes())
        body = json.loads(raw)
        row["wire_body_sha256"] = replay.digest(raw)
        row["rendered"] = render(endpoint, body)
        kwargs = body["chat_template_kwargs"]
        for key in ("preserve_thinking", "preserve_reasoning"):
            kwargs.pop(key, None)
        row["normalized_body_sha256"] = replay.digest(replay.canonical(body))
        row["tool_schema_sha256"] = replay.digest(replay.canonical(body.get("tools", [])))
        row["input_messages_sha256"] = replay.digest(replay.canonical(body["messages"]))
    return records


def run_case(endpoint, case, number, trial, label, preserve, out):
    endpoint.check(WALL_S + 45)
    started = time.monotonic()
    start_wall = time.time()
    root = HERE / "frozen" / case
    manifest = json_read(root / "tree.json")
    slot = warm(endpoint, root, preserve, label)
    output = out / "trials" / label
    output.mkdir()
    prompt = (root / "prompt.md").read_text()
    limits = transport.Limits(wall_s=WALL_S, output_cap=REQUEST_MAX, cumulative_output=OUTPUT_MAX)
    status = "returned"
    answers = []
    worker_tests = None
    with transport.proxy(endpoint.port, output / "wire", limits=limits, backend="gpu", slot=0,
                         task=case, label=label, thinking=False, sampling=SAMPLING) as proxy:
        proxy.preserve_resume = preserve
        box = setup_case(output, proxy, root, manifest)
        with box.running():
            saved = box.export(trial["session"])
            json_write(output / "restored-session.json", saved)
            worker_started = time.monotonic()
            if limits.seq:
                raise RuntimeError("Unexpected model request before user turn")
            limits.started = worker_started
            limits.deadline = worker_started + WALL_S
            try:
                _, result, answers = drive.run(box, limits, proxy.rows, prompt,
                                               session=trial["session"], stop=endpoint.stop)
            except TimeoutError:
                status = "timed-out-or-stopped"
                result = box.export(trial["session"])
            worker_elapsed = time.monotonic() - worker_started
            for _ in range(48):
                if not box.active():
                    break
                time.sleep(.25)
            else:
                raise RuntimeError("OpenCode session remains active after the interrupt")
            result = box.export(trial["session"])
            if case == "w66-repair":
                check = box.command(TESTS, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=30)
                worker_tests = check.returncode
                (output / "worker-tests.log").write_bytes(check.stdout)
                patch = box.command(["git", "--no-pager", "diff", "--no-ext-diff", "--binary",
                                     trial["git_head"], "--"], capture_output=True, timeout=15)
                patch.check_returncode()
                (output / "candidate.patch").write_bytes(patch.stdout)
        retired = subprocess.run(["docker", "inspect", box.container], capture_output=True, text=True, timeout=10)
        if retired.returncode != 1 or "no such object" not in retired.stderr.lower():
            raise RuntimeError(f"Owned OpenCode container not confirmed removed: {box.container}")
    if limits.pending:
        raise RuntimeError("OpenCode proxy retained unsettled requests after container exit")
    json_write(output / "natural-session.json", result)
    text, idle = final_answer(saved, result, prompt)
    after = tree(box.workspace, work=True)
    changed = sorted(key for key in manifest["work"].keys() | after.keys()
                     if manifest["work"].get(key) != after.get(key))
    packet = out / "blind" / label
    packet.mkdir()
    (packet / "answer.md").write_text(text)
    actual_rows = sorted(proxy.rows, key=lambda row: row["seq"])
    terminal = [row["finish_reason"] for row in actual_rows]
    natural = status == "returned" and idle == "succeeded" and any(r == "stop" for r in terminal)
    natural = natural and not any(r == "length" for r in terminal)
    if case == "w66-repair":
        verdict = grade_patch(output / "candidate.patch", packet / "independent", gpu_grade)
        expected = after.get(gpu_grade.SOURCE, {}).get("sha256")
        graded = (verdict.get("source") or {}).get("sha256")
        verified_identity = expected == graded
        scoped = changed == [gpu_grade.SOURCE]
        accepted = natural and verdict["accepted"] and verified_identity and scoped
        verdict.update(scoped_worker_edits=scoped, candidate_matches_worker_bytes=verified_identity,
                       artifact_is_accepted=verdict["accepted"] and verified_identity and scoped,
                       accepted=accepted)
    else:
        verdict = strict_format(text, tools=sum(row["tool_calls"] for row in actual_rows))
        verdict.update(scoped_worker_edits=not changed, accepted=None)
    terminal_wall = time.time()
    elapsed = time.monotonic() - started
    json_write(packet / "grade-input.json", {"case": case, "natural_completion": natural,
               "status": status, "idle": idle, "terminal_reasons": terminal, "grades": verdict})
    rows = ledger_read(endpoint, output)
    samples = [row for row in endpoint.samples if start_wall <= row["unix_s"] <= terminal_wall]
    if not samples or any(not row["pid_in_kfd"] or not row["vram_b"] or not row["store_hip"] for row in samples):
        raise RuntimeError("Host-side GPU residency proof missing during arm")
    summary = {"opaque_id": label, "case": case, "trial": number, "preserve_thinking": preserve,
               "status": status, "idle": idle, "natural_completion": natural,
               "observed_output_tokens": limits.observed, "unknown_requests": limits.unknown,
               "worker_s": worker_elapsed, "elapsed_s": elapsed, "elapsed_start_unix": start_wall,
               "elapsed_end_unix": terminal_wall, "warm": slot, "worker_tests_exit": worker_tests,
               "changed": changed, "requests": rows, "interactive_answers": answers,
               "isolated_container": box.container, "container_removed": True, "residency_samples": len(samples)}
    json_write(output / "RESULT.json", summary)
    print(f"{label} {case} terminal {status}; {elapsed:.1f}s", flush=True)
    return summary


def paired_integrity(results):
    pairs = []
    for case in ("w66-repair", "pfxc-summary"):
        for number in (1, 2):
            arms = [r for r in results if r["case"] == case and r["trial"] == number]
            if len(arms) < 2:
                continue
            if not all(a["requests"] for a in arms):
                raise RuntimeError(f"No natural inference receipt in a {case} pair")
            a, b = (arm["requests"][0] for arm in arms)
            keys = ("normalized_body_sha256", "tool_schema_sha256", "input_messages_sha256")
            same = all(a[key] == b[key] for key in keys)
            pairs.append({"case": case, "repeat": number, "ids": [r["opaque_id"] for r in arms],
                          "first_request_identity_except_preservation": same})
            if not same:
                raise RuntimeError(f"First request identity diverged for {case} repeat {number}")
    return pairs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pair", choices=sorted({f"{name}-{seq}" for name, seq, _ in ARM_ORDER}), required=True)
    cli = parser.parse_args()
    schedule = [(index, item) for index, item in enumerate(ARM_ORDER) if f"{item[0]}-{item[1]}" == cli.pair]
    cases = read_cases()
    inputs = SimpleNamespace(trace=json_read(HERE / "c22-trace.json"), identities={})
    inputs.trace["historical_runtime"]["argv"].extend(SCHEDULER)
    os.environ.pop("LLAMA_ARG_PREFILL_BUDGET_DECODING", None)
    os.environ.pop("LLAMA_ARG_PREFILL_BUDGET_TARGET_MS", None)
    smoke = os.environ.get("FILLER_SMOKE") == "1" or os.environ.get("FILLER_DRYRUN") == "1"
    out = HERE / "out" / cli.pair / ("smoke" if smoke else "run")
    out.mkdir(parents=True)
    endpoint = replay.Endpoint(out, inputs)
    signal.signal(signal.SIGTERM, lambda *_: endpoint.stop.set())
    signal.signal(signal.SIGINT, lambda *_: endpoint.stop.set())

    def notice_stop():
        while not endpoint.stop.wait(.2):
            if endpoint.stopfile.is_file() or time.time() >= endpoint.deadline - 20:
                endpoint.stop.set()
                return

    threading.Thread(target=notice_stop, daemon=True).start()
    started = time.monotonic()
    result = {"status": "incomplete", "smoke": smoke, "completed_arms": [], "pairs": []}
    try:
        endpoint.start()
        load_seconds = time.monotonic() - started
        if smoke:
            value = warm(endpoint, HERE / "frozen/w66-repair", False, "load-probe")
            assert value["rendered"]["count"] >= 1000
            result.update(status="pass", proof=value)
            sys.path.insert(0, replay.ROWFLOW_SUPPORT)
            import ak_row_harness
            ak_row_harness.write_smoke_measure(out, value["native_warm_s"], 1, load_seconds,
                                               "C22 launch and one frozen predecessor preload",
                                               {"quality_scored": False, "full_pair_time_measured": False})
        else:
            setup_sandbox(app_scaffold(out))
            for name in ("trials", "blind"):
                (out / name).mkdir()
            ids = json_read(HERE / "blind-map.json")["schedule_ids"]
            for index, (case, number, preserve) in schedule:
                label = ids[index]
                run_case(endpoint, case, number, cases[case], label, preserve, out)
                result["completed_arms"].append(label)
                previous = [json_read(out / "trials" / member / "RESULT.json")
                            for member in result["completed_arms"]]
                result["pairs"] = paired_integrity(previous)
                json_write(out / "RESULT.json", result)
            result.update(status="awaiting_blind_substantive_review")
    except Exception as error:
        result["error"] = f"{type(error).__name__}: {error}"
        raise
    finally:
        try:
            endpoint.close()
        finally:
            result["row_wall_s"] = time.monotonic() - started
            json_write(out / "RESULT.json", result)
    if smoke:
        ak_row_harness.end_smoke("PASS", 0, "C22 scheduler 0/0 and one frozen predecessor preload",
                                 out.parent, {"quality_scored": False})


if __name__ == "__main__":
    main()
