"""Same-image Q38FN long-context quality and conditional draft-feature diagnostics."""
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import threading
import time
import urllib.request

D = Path(__file__).resolve().parent
OUT = D / "out"
ROOT = D.parent
FLAGS = Path("/mnt/raid0/llm/tmp/compute-flags/bin/rowflow")
sys.path.insert(0, str(FLAGS))
import ak_row_harness as H

WINDOW = {"LLAMA_MTP_DRAFT_WINDOW": "4096", "LLAMA_MTP_DRAFT_SINK": "64", "LLAMA_MTP_DRAFT_WINDOW_MIN_POS": "40000"}
PRIMARY_ARMS = {"baseline", "joint", "baseline-repeat"}
DIAGNOSTICS = {"window-only", "vocab-only"}
WINDOW_LINE = "LLAMA_MTP_DRAFT_WINDOW=4096 LLAMA_MTP_DRAFT_SINK=64 LLAMA_MTP_DRAFT_WINDOW_MIN_POS=40000"
CLAIM = set(range(96))
SERVED_TEMPLATE_SHA256 = "12827f24b742ea4e80cdc12dbcf9622227056b9f797252a3149263d4f9aaadce"


def check(ok, why):
    if not ok:
        raise ValueError(why)


def read(path):
    return json.loads(Path(path).read_text())


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    stage = path.with_suffix(".partial")
    stage.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")
    stage.replace(path)


def digest(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def bound(meta, key):
    path = Path(meta[key]["path"])
    check(digest(path) == meta[key]["sha256"], f"bound {key} changed")
    return path


def packet():
    meta = read(D / "BINDINGS.json")
    config = read(bound(meta, "candidate_binding"))
    plan = read(D / "PLAN.json")
    check(config["candidate_commit"] == plan["candidate"], "candidate drift")
    role = config["roles"]["q38fn_cpu"]
    store = config["stores"]["cpu"]
    cpu_identity = Path(store["path"]) / "BUILD-IDENTITY.json"
    check(digest(cpu_identity) == store["build_identity_sha256"] and
          read(cpu_identity)["source_sha"] == plan["candidate"] and
          read(cpu_identity)["source_tree"] == config["candidate_tree"], "CPU source identity drift")
    check(digest(bound(meta, "argv")) == role["argv_sha256"], "signed argv mismatch")
    check(digest(bound(meta, "input_pins")) == config["q38fn_cpu_input_pins_sha256"], "input custody mismatch")
    auth = read(bound(meta, "authorization"))
    boot = Path("/proc/sys/kernel/random/boot_id").read_text().strip()
    check(hashlib.sha256(boot.encode()).hexdigest() == auth["boot_id_sha256"] and
          auth["operator_directed_current_boot_execution"] and auth["agent_reboot_prohibited"], "current boot unauthorized")
    spec = importlib.util.spec_from_file_location("matrix", bound(meta, "driver"))
    matrix = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(matrix)
    return meta, plan, role, store, matrix, boot


def listen_inodes(port):
    return {fields[9] for name in ("tcp", "tcp6") for line in (Path("/proc/net") / name).read_text().splitlines()[1:]
            if (fields := line.split())[3] == "0A" and int(fields[1].split(":")[-1], 16) == port}


def own_port(port, pid):
    listeners = listen_inodes(port)
    sockets = set()
    for entry in (Path("/proc") / str(pid) / "fd").iterdir():
        try:
            if match := re.fullmatch(r"socket:\[(\d+)\]", os.readlink(entry)):
                sockets.add(match[1])
        except FileNotFoundError:
            continue
    return bool(listeners) and listeners <= sockets


def stream(port, body, transcript, timeout):
    req = urllib.request.Request(f"http://127.0.0.1:{port}/completion",
                                 json.dumps(body).encode(), {"Content-Type": "application/json"})
    start = time.monotonic()
    with urllib.request.urlopen(req, timeout=timeout) as src, transcript.open("wb") as raw:
        def evidence():
            for line in src:
                raw.write(line)
                raw.flush()
                if line.startswith(b"data:"):
                    data = line[5:].strip()
                    if data and data != b"[DONE]":
                        yield time.monotonic() - start, json.loads(data)
        result = collect(evidence())
    return dict(result, wall_s=time.monotonic() - start)


def collect(events):
    result, ids, text, ttft = None, [], [], None
    for stamp, item in events:
        check(result is None and not item.get("error"), f"invalid stream after terminal or server error: {item}")
        if item.get("stop") is True:
            result = item
            continue
        if item.get("content"):
            text.append(item["content"])
            if ttft is None:
                ttft = stamp
        ids.extend(item.get("tokens", []))
    check(result is not None and ttft is not None and ids and
          all(type(x) is int and x >= 0 for x in ids), "incomplete content or generated token IDs")
    combined = "".join(text)
    final_text = result.get("content")
    check(final_text == "" and result.get("tokens") == [],
          "native SSE terminal must carry timings with empty content and token fields")
    return {"final": result, "content": combined, "output_ids": ids, "ttft_s": ttft,
            "output_ids_sha256": hashlib.sha256(json.dumps(ids, separators=(",", ":")).encode()).hexdigest()}


def arm_flags(arm, vocab):
    check(arm in PRIMARY_ARMS | DIAGNOSTICS, "unknown arm")
    return {**(WINDOW if arm in {"joint", "window-only"} else {}),
            **({"LLAMA_MTP_DRAFT_VOCAB": vocab} if arm in {"joint", "vocab-only"} else {})}


def witness(final, prompt_n, log, flags, smoke=False):
    t = final.get("timings", {})
    for field in ("prompt_ms", "predicted_ms"):
        check(isinstance(t.get(field), (int, float)) and math.isfinite(t[field]) and t[field] > 0,
              f"missing trustworthy {field}")
    check(final.get("truncated") is False, "server truncated the request")
    if not smoke:
        check(type(t.get("prompt_n")) is int and t["prompt_n"] > 40000 and
              t["prompt_n"] >= prompt_n - 1 and final.get("tokens_evaluated") == prompt_n and
              t.get("cache_n") == 0, "cold, full, actual >40000-token evaluated prompt unproven")
        drafts, accepted = t.get("draft_n"), t.get("draft_n_accepted")
        check(type(drafts) is int and drafts > 0 and type(accepted) is int and 0 <= accepted <= drafts,
              "MTP produced no positive draft witness")
    window = WINDOW_LINE in log
    active = re.findall(r"\[mtp-vocab\] INFO: LLAMA_MTP_DRAFT_VOCAB=(.+?) ACTIVE: K (\d+) of vocab (\d+)", log)
    expect_vocab = flags.get("LLAMA_MTP_DRAFT_VOCAB")
    check(window == ("LLAMA_MTP_DRAFT_WINDOW" in flags), "window/sink/minimum marker diverges from arm")
    check(bool(active) == bool(expect_vocab) and all(p == expect_vocab and int(k) == 32768 and int(v) > int(k)
                                                    for p, k, v in active), "draft vocabulary runtime marker diverges")
    return {"configured_window": window, "window_activated_by_position_and_positive_mtp": window and not smoke,
            "active_vocabulary": active, "prompt_eval": t.get("prompt_n"), "timings": t,
            "draft_acceptance": t["draft_n_accepted"] / t["draft_n"] if t.get("draft_n") else None}


def case_map(meta):
    base = bound(meta, "fixture").parent
    joint = read(base / "quality-inputs.json")["joint"]
    cases = {case["id"]: case for case in joint["cases"]}
    for item in cases.values():
        path = base / item["path"]
        check(digest(path) == item["sha256"] and path.stat().st_size == item["utf8_bytes"], "frozen task drift")
    return cases


def serving_scope(booked, allowed, smoke):
    scope = booked if smoke else CLAIM
    check(scope and scope <= booked and scope <= allowed, "CPU grant insufficient")
    return scope


def prepare_visit_image(matrix, cfg, role, store, grant, inputs, arm, smoke):
    port = grant["port"]
    exe, hashes = matrix.stored_artifacts({"store": store["path"],
                                           "manifest_sha256": store["manifest_sha256"]})
    vocab = role["candidate_env"]["LLAMA_MTP_DRAFT_VOCAB"]
    knobs = arm_flags(arm, vocab)
    common = {k: v for k, v in role["candidate_env"].items() if not k.startswith("LLAMA_MTP_DRAFT_")}
    env = matrix.runtime_env({"device": "cpu", "env": role["server_env"]},
                             {"store":store["path"], "env": {**common, **knobs}})
    argv = matrix.launch_argv({"argv_file": str(bound(cfg, "argv"))},
                              {"np":1, "c":4096 if smoke else 262144, "kv_mode":"split"}, env["LD_LIBRARY_PATH"], port)
    argv += ["-lv", "4"]
    if smoke:
        smoke_threads = min(len(grant["cpus"]), grant["threads"])
        check(smoke_threads > 0, "no threads in smoke grant")
        argv[argv.index("-t") + 1] = str(smoke_threads)
    else:
        argv = ["/usr/bin/numactl", "--interleave=all", "--", *argv]
    for path, identity in inputs.items():
        matrix.check_cached_input(path, identity)
    return exe, hashes, argv, env


def run_visit(matrix, cfg, plan, role, store, grant, inputs, key, arm, prompt, maximum, work, smoke):
    matrix.ensure_window(grant)
    port = grant["port"]
    check(not listen_inodes(port), "reserved local port is occupied")
    work.mkdir(parents=True, exist_ok=False)
    exe, hashes, argv, env = prepare_visit_image(matrix, cfg, role, store, grant, inputs, arm, smoke)
    prompt_limit = 4096 if smoke else 262144
    log_path = work / "server.log"
    srv = matrix.Server(argv, env, log_path)
    pid = srv.p.pid
    with open(os.environ["FILLER_PIDFILE"], "a") as pidfile:
        pidfile.write(f"{pid}\n")
    finish = threading.Event()
    ceiling = min(grant["start_deadline"], time.time() + plan["visit_cap_seconds"])

    def stop_if_due():
        while not finish.wait(1):
            if time.time() >= ceiling or Path(grant["stop_file"]).exists():
                if srv.p.poll() is None:
                    srv.p.terminate()
                return

    watch = threading.Thread(target=stop_if_due, daemon=True)
    watch.start()
    try:
        check(matrix.wait_healthy(port, srv.p, max(1, min(420, ceiling - time.time()))) and own_port(port, pid),
              "live health or owned port failed")
        start_image = matrix.live_image(pid, exe, hashes, grant)
        props = matrix.http(port, "/props", timeout=10)
        check(props.get("total_slots") == 1 and props["default_generation_settings"]["n_ctx"] == prompt_limit,
              "live slot count or context differs from arm recipe")
        template = props["chat_template"].encode()
        check(hashlib.sha256(template).hexdigest() == SERVED_TEMPLATE_SHA256,
              "live architect_general template differs from the signed registry pin")
        asked = {"messages":[{"role":"user","content":prompt}],
                 "chat_template_kwargs":{"enable_thinking":False},"add_generation_prompt":True}
        rendered = matrix.http(port, "/apply-template", asked, timeout=30)["prompt"]
        check(isinstance(rendered,str) and rendered and rendered != prompt, "template rendered no chat envelope")
        ids = matrix.http(port, "/tokenize", {"content":rendered,"add_special":True,"parse_special":True},
                          timeout=30)["tokens"]
        check(ids and (smoke or len(ids) > 40000), "live tokenizer depth is too short")
        check(len(ids) + maximum < prompt_limit, "prompt plus completion exceeds seat context")
        (work / "rendered-prompt.txt").write_bytes(rendered.encode())
        write(work / "request.json", {"prompt_sha256":hashlib.sha256(prompt.encode()).hexdigest(),
                                      "rendered_prompt_sha256":hashlib.sha256(rendered.encode()).hexdigest(),
                                      "chat_template_sha256":SERVED_TEMPLATE_SHA256,
                                      "render_options":{"enable_thinking":False,"add_generation_prompt":True,
                                                        "role":"user","add_special":True,"parse_special":True},
                                      "input_ids":ids,"seed":42,"temperature":0,"max_tokens":maximum})
        result = stream(port, {"prompt":ids,"seed":42,"temperature":0,"n_predict":maximum,
                               "cache_prompt":False,"stream":True,"return_tokens":True},
                        work / "stream.sse", max(1, ceiling-time.time()))
        flags = arm_flags(arm, role["candidate_env"]["LLAMA_MTP_DRAFT_VOCAB"])
        result.update(witness(result["final"], len(ids), log_path.read_text(errors="replace"), flags, smoke))
        stop_type = result["final"].get("stop_type")
        check(stop_type in {"eos","word","limit"}, f"unexpected natural stop {stop_type}")
        check(own_port(port, pid), "port ownership changed")
        result.update(unit_id=f"{key}-{arm}", case=key, arm=arm, pid=pid, argv=argv, env=env, props=props,
                      input_ids_sha256=hashlib.sha256(json.dumps(ids,separators=(",", ":")).encode()).hexdigest(),
                      request_sha256=digest(work / "request.json"), live_image_start=start_image,
                      live_image_end=matrix.live_image(pid, exe, hashes, grant), grant=grant)
        for path, identity in inputs.items():
            matrix.check_cached_input(path, identity)
    finally:
        finish.set()
        watch.join()
        check(srv.stop() and not Path(f"/proc/{pid}").exists() and not listen_inodes(port),
              "owned native server or listener did not retire")
        write(work / "retired.json", {"owned_pid":pid,"retired":True,"returncode":srv.p.returncode})
    result["retired"] = True
    write(work / "visit.json", result)
    return result


def saved_visits():
    visits = {}
    for path in sorted(OUT.glob("native/*/visit.json")):
        item = read(path)
        check(item["retired"] and item["unit_id"] not in visits, f"invalid existing visit {path}")
        visits[item["unit_id"]] = (path, item)
    return visits


def blind(phase, visits, cases):
    key, public = {}, {}
    for name, (path, item) in visits.items():
        if (item["arm"] in PRIMARY_ARMS) != (phase == "primary"):
            continue
        blind_id = hashlib.sha256((phase + ":" + digest(path)).encode()).hexdigest()[:24]
        key[blind_id] = {"unit": name, "case":item["case"], "visit_sha256":digest(path)}
        public[blind_id] = {"case":item["case"], "content":item["content"]}
    grade = {case: d["grading"] for case,d in cases.items()}
    write(OUT / f"private-{phase}.json", key)
    write(OUT / f"blind-{phase}.json", {"phase":phase,"rubrics":grade,"outputs":dict(sorted(public.items()))})


def grade(phase, answer):
    check(phase in {"primary", "diagnostic"}, "unknown grade phase")
    path = OUT / f"blind-{phase}.json"
    public = read(path)
    key = read(OUT / f"private-{phase}.json")
    mark = read(answer)
    meta, *_ = packet()
    cases = case_map(meta)
    visits = saved_visits()
    target = OUT / f"graded-{phase}.json"
    check(not target.exists(), "independent judgments already sealed")
    check(mark.get("blind_sha256") == digest(path) and isinstance(mark.get("grader"),str) and mark["grader"].strip(),
          "grading must name an independent assessor and bind the blind packet")
    expected = {k for k,item in public["outputs"].items()
                if cases[item["case"]]["grading"]["method"] != "trimmed exact match"}
    check(set(mark["decisions"]) == expected, "judgments must cover every and only the blind continuation IDs")
    results = {}
    for bid, item in public["outputs"].items():
        v = key[bid]
        check(v["visit_sha256"] == digest(visits[v["unit"]][0]), "visit changed after blinding")
        clean = visits[v["unit"]][1]["final"]["stop_type"] != "limit"
        rubric = cases[item["case"]]["grading"]
        if rubric["method"] == "trimmed exact match":
            passed = item["content"].strip() == rubric["answer"]
        else:
            review = mark["decisions"][bid]
            values = review.get("facts",{})
            check(set(values) == set(rubric["require_all"]) and all(type(x) is bool for x in values.values()) and
                  type(review.get("forbidden_invention")) is bool, f"malformed rubric judgment {bid}")
            passed = all(values.values()) and not review["forbidden_invention"]
        results[v["unit"]] = {"pass":clean and passed,"clean_stop":clean,"blind_id":bid}
    write(target, {"grade_input_sha256":digest(answer), "blind_sha256":digest(path), "grader":mark["grader"],"results":results})
    decide(cases)


def regressions(primary, cases):
    return [case for case in cases if all(primary[f"{case}-{a}"]["pass"] for a in ("baseline","baseline-repeat"))
            and not primary[f"{case}-joint"]["pass"]]


def decide(cases):
    path = OUT / "graded-primary.json"
    if not path.exists():
        return
    main = read(path)
    diagnostics = regressions(main["results"], cases)
    if diagnostics and not (OUT / "graded-diagnostic.json").exists():
        write(OUT / "STATUS.json", {"verdict":"DIAGNOSTICS_REQUIRED", "cases":diagnostics})
        return
    all_good = all(item["pass"] for item in main["results"].values())
    verdict = ("CARRY_ON_TESTED_CASES" if all_good else
               "RETAIN_BASELINE_JOINT_REGRESSION" if diagnostics else "INCONCLUSIVE_RETAIN_BASELINE")
    write(OUT / "RESULT.json", {"complete":True,"verdict":verdict,"primary_grades":main,
                               "diagnostic_cases":diagnostics,
                               "diagnostic_grades":read(OUT/"graded-diagnostic.json") if diagnostics else None,
                               "authority":"operator-directed current-boot observation; owner decides at apply time",
                               "standard_uptime_preflight_passed":False})


def selftest():
    meta, plan, role, store, matrix, _ = packet()
    cases = case_map(meta)
    check({(c,a) for c,a in plan["primary_order"]} == {(c,a) for c in cases for a in PRIMARY_ARMS},
          "primary schedule incomplete")
    check(set(plan["diagnostic_order"]) == DIAGNOSTICS, "diagnostic schedule changed")
    vocab = role["candidate_env"]["LLAMA_MTP_DRAFT_VOCAB"]
    check(arm_flags("joint",vocab) == {**WINDOW,"LLAMA_MTP_DRAFT_VOCAB":vocab} and arm_flags("baseline",vocab) == {},
          "sole treatment flags changed")
    fake = {"tokens_evaluated":41000,"truncated":False,"stop_type":"eos",
            "timings":{"prompt_n":41000,"cache_n":0,"prompt_ms":2,"predicted_ms":1,"draft_n":3,"draft_n_accepted":2}}
    log = WINDOW_LINE + f"\n[mtp-vocab] INFO: LLAMA_MTP_DRAFT_VOCAB={vocab} ACTIVE: K 32768 of vocab 248320"
    assert witness(fake,41000,log,arm_flags("joint",vocab))["window_activated_by_position_and_positive_mtp"]
    assert collect([(1,{"tokens":[123],"content":"example"}),(2,{"stop":True,"content":"","tokens":[]})])["output_ids"] == [123]
    for bad in ({**fake,"truncated":True},{**fake,"tokens_evaluated":40000},
                {**fake,"timings":{**fake["timings"],"draft_n":0}}):
        try:
            witness(bad,41000,log,arm_flags("joint",vocab))
        except ValueError:
            pass
        else:
            raise AssertionError("invalid native witness accepted")
    try:
        witness(fake,41000,WINDOW_LINE,arm_flags("joint",vocab))
    except ValueError:
        pass
    else:
        raise AssertionError("missing vocabulary witness accepted")
    paired = {f"{case}-{a}":{"pass":True} for case in cases for a in PRIMARY_ARMS}
    assert regressions(paired,cases) == []
    paired["archive-retrieval-joint"]["pass"] = False
    assert regressions(paired,cases) == ["archive-retrieval"]
    print("PASS: seals, fixtures, arm isolation, SSE IDs, depth/cache/draft guards, vocabulary and conditional diagnostics")


def main():
    if sys.argv[1:] in (["--selftest"], ["--dry-run"]):
        selftest()
        return 0
    if len(sys.argv) == 4 and sys.argv[1] == "--grade":
        grade(sys.argv[2], Path(sys.argv[3]))
        return 0
    H.require_grant()
    meta, plan, role, store, matrix, boot = packet()
    smoke = any(os.getenv(k) == "1" for k in ("FILLER_SMOKE","FILLER_DRYRUN"))
    OUT.mkdir(exist_ok=True)
    try:
        booked = matrix.parse_cpus(os.environ["FILLER_CPUS"])
        scope = serving_scope(booked, os.sched_getaffinity(0), smoke)
        os.sched_setaffinity(0, scope)
        grant = matrix.grant_contract("cpu",plan["port"], serving_cpus=",".join(map(str,sorted(scope))))
        if not smoke:
            check(grant["threads"] == 96, "full host 96-thread grant required")
            health_paths = ("/proc/uptime", "/proc/sys/kernel/numa_balancing",
                            "/sys/kernel/mm/transparent_hugepage/enabled",
                            "/sys/kernel/mm/transparent_hugepage/defrag")
            governors = sorted({p.read_text().strip() for p in Path("/sys/devices/system/cpu/cpufreq").glob("policy*/scaling_governor")})
            write(OUT / "LIVE-HEALTH.json", {"boot_id":boot,"utc":H.now(),
                  "standard_uptime_preflight_passed":False,"operator_authorization_sha256":meta["authorization"]["sha256"],
                  "governors":governors,"values":{p:Path(p).read_text().strip() for p in health_paths},
                  "rowflow_grant":grant})
        pin_doc = read(bound(meta,"input_pins"))
        inputs = {p:pin_doc["files"][p] for p in pin_doc["arm_paths"]["C22"]}
        proof_path = OUT / "CONTENT-PINS.json"
        proof = {"boot_id":boot, "pin_file_sha256":meta["input_pins"]["sha256"],
                 "source_sha256":digest(D/"SOURCE.sha256"), "checked":list(inputs)}
        for path, rec in inputs.items():
            matrix.ensure_window(grant)
            matrix.check_cached_input(path,rec, bind_content=(not smoke and not proof_path.exists()))
        if not smoke:
            if proof_path.exists():
                check(read(proof_path) == proof, "retained content proof belongs to another frame")
            else:
                write(proof_path,proof)
        if smoke:
            work = D / "out-smoke" / str(time.time_ns())
            started = time.monotonic()
            run_visit(matrix,meta,plan,role,store,grant,inputs,"synthetic-health","joint",
                      "Explain in two lines why an archive needs a checksum. Check each copy before declaring it good. " * 18,
                      26,work,True)
            H.write_smoke_measure(D/"out-smoke", time.monotonic()-started,1,0,"short native Q38FN joint launch")
            return H.end_smoke("PASS",0,f"synthetic setup evidence at {work}",OUT)
        cases = case_map(meta)
        if (OUT/"RESULT.json").exists():
            return 0
        primary_file = OUT / "graded-primary.json"
        if not primary_file.exists():
            phase, schedule = "primary", plan["primary_order"]
        else:
            failed = regressions(read(primary_file)["results"], cases)
            phase, schedule = "diagnostic", [(case,a) for case in failed for a in plan["diagnostic_order"]]
        visits = saved_visits()
        for case, arm in schedule:
            unit = f"{case}-{arm}"
            if unit in visits:
                continue
            spec = cases[case]
            prompt = (bound(meta,"fixture").parent/spec["path"]).read_text()
            live = run_visit(matrix,meta,plan,role,store,grant,inputs,case,arm,prompt,spec["max_tokens"],
                             OUT/"native"/f"{unit}-{time.time_ns()}",False)
            candidates = list((OUT/"native").glob(f"{unit}-*/visit.json"))
            check(len(candidates)==1, f"ambiguous visit {unit}")
            receipt = candidates[0]
            prior = [v["input_ids_sha256"] for _,v in visits.values() if v["case"]==case]
            check(not prior or set(prior)=={live["input_ids_sha256"]},"tokenized fixture drift across arms")
            visits[unit] = receipt, live
            H.append_unit({"unit_id":unit,"result":str(receipt),"sha256":digest(receipt)},OUT)
            print(f"UNIT {unit} complete",flush=True)
        if schedule and not (OUT/f"blind-{phase}.json").exists():
            blind(phase,visits,cases)
        write(OUT/"STATUS.json",{"verdict":"AWAITING_BLIND_GRADING","phase":phase})
        return 75
    except Exception as error:
        print(f"INVALID/PARTIAL: {error}", file=sys.stderr, flush=True)
        if smoke:
            return H.end_smoke("FAIL",3,str(error),OUT)
        return 75 if isinstance(error,matrix.WindowClosed) or Path(os.getenv("FILLER_STOPFILE","STOP")).exists() else 3


if __name__ == "__main__":
    sys.exit(main())
