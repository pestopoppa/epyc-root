"""Run an ordinary local Taskflow worker through the qualified stock sandbox."""
import hashlib
import json
import os
import re
import shutil
import signal
import stat
import subprocess
import tempfile
import threading
import time
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urlsplit

from . import continuation, drive, workspace
from .assets import PACKAGES_SHA256, asset_paths
from .sandbox import Assets, Sandbox, sha256
from .transport import DEFAULT_MODEL, Limits, Model, proxy

PROFILE = "opencode-stock-full-tools-v1"
RAID_TMP = Path("/mnt/raid0/llm/tmp")
ORCH_LAUNCHER = re.compile(r"(?<![\w/.-])(/(?:mnt/raid0/llm/tmp|tmp)/(?:[a-zA-Z0-9_.-]+/)*orch-py\.sh)(?![\w./-])")
WORKER_ERRORS = (OSError, RuntimeError, ValueError, subprocess.CalledProcessError, subprocess.TimeoutExpired)
QUARANTINE_PATCH = Path("quarantine/partial.patch")


def endpoint_port(base_url):
    route = urlsplit(base_url)
    if (route.scheme != "http" or route.hostname not in {"127.0.0.1", "localhost"}
            or route.username is not None or route.password is not None
            or route.path not in {"", "/", "/v1", "/v1/"} or route.query or route.fragment
            or not route.port):
        raise ValueError("local sandbox model endpoint requires an explicit HTTP loopback port")
    return route.port


def _cpu_list(cpus):
    values = set()
    for chunk in cpus.split(","):
        start, sep, stop = chunk.partition("-")
        lo, hi = int(start), int(stop) if sep else int(start)
        if not 0 <= lo <= hi <= 4095:
            raise ValueError("invalid sandbox CPU list")
        values.update(range(lo, hi + 1))
    return values


def _box(root, *, wall, cap, ctx=65536, model=DEFAULT_MODEL, validators=None, check=False, launchers=()):
    cpus = _cpu_list(os.environ.get("TASKFLOW_SANDBOX_CPUS", "0-71")) & os.sched_getaffinity(0)
    if not cpus:
        raise ValueError("no permitted Taskflow sandbox CPUs in dispatcher affinity")
    mems = os.environ.get("TASKFLOW_SANDBOX_MEMS", "0-2")
    _cpu_list(mems)
    executable, packages = asset_paths()
    if not check and (configured := os.environ.get("TASKFLOW_OPENCODE")):
        staged = root / "opencode"
        shutil.copyfile(configured, staged)
        staged.chmod(0o500)
        executable = staged
    return Sandbox(root, None, ",".join(map(str, sorted(cpus))), assets=Assets(
        executable=executable, python_packages=packages,
        socket_root=RAID_TMP / f"tf-sock-{os.getuid()}",
    ), ctx=ctx, cap=cap, transport_wall_s=wall, model=model, mems=mems, validators=validators, launchers=launchers)


def _private_run(path):
    path.mkdir(mode=0o700, parents=True, exist_ok=True)
    st = path.lstat()
    if not stat.S_ISDIR(st.st_mode) or st.st_uid != os.getuid() or st.st_mode & 0o077:
        raise ValueError(f"Taskflow sandbox receipts need an owner-only directory: {path}")


def _save(path, value):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


@contextmanager
def _interrupts():
    stop = threading.Event()
    if threading.current_thread() is not threading.main_thread():
        yield stop
        return
    signals = (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)
    old = {sig: signal.getsignal(sig) for sig in signals}
    for sig in signals:
        signal.signal(sig, lambda *_: stop.set())
    try:
        yield stop
    finally:
        for sig, handler in old.items():
            signal.signal(sig, handler)


def _events(transcript, path, *, first_message=0):
    with path.open("w", encoding="utf-8") as output:
        for message in transcript.get("messages", [])[first_message:]:
            info = message.get("info", message)
            if (info.get("role") or info.get("type")) != "assistant":
                continue
            if info.get("error"):
                output.write(json.dumps({"type": "error", "error": info["error"]}) + "\n")
            parts = message.get("parts", message.get("content", ()))
            if info.get("tokens") and not any(part.get("type") == "step-finish" for part in parts):
                usage = {"type": "step-finish", "part": {"tokens": info["tokens"]}}
                output.write(json.dumps(usage) + "\n")
            for part in parts:
                if part.get("type") in {"text", "step-finish", "tool"}:
                    if part["type"] == "tool":
                        part = dict(part, tool=part.get("tool") or part.get("name"))
                    output.write(json.dumps({"type": part["type"], "part": part}) + "\n")


def _copy_container_receipts(box, run_dir):
    receipt_dir = run_dir / "sandbox"
    receipt_dir.mkdir(mode=0o700, exist_ok=True)
    if box is not None:
        for name in ("CONTAINER.json", "FORM-SERVER.log"):
            source = box.root / name
            if source.is_file():
                shutil.copyfile(source, receipt_dir / name)


def _settings(task, timeout_s):
    from ... import schema
    from ..local_llm import PRESERVATION_MODELS

    budget = task["budget"]
    wall = min(float(budget["wall_s"]), float(timeout_s)) if timeout_s is not None else float(budget["wall_s"])
    if not 0 < wall <= 86400:
        raise ValueError("invalid Taskflow sandbox wall budget")
    tokens = int(budget.get("tokens", schema.DEFAULT_BUDGET["tokens"]))
    turns = int(budget["turns"])
    context = int(budget.get("ctx", 65536))
    options = task.get("local_model")
    model = Model(options["id"], options.get("name", options["id"])) if options else DEFAULT_MODEL
    thinking = task.get("thinking", False)
    preserve = task.get("preserve_thinking", True if model.id in PRESERVATION_MODELS else None)
    slot = task.get("slot")
    if type(thinking) is not bool or ("preserve_thinking" in task and type(preserve) is not bool):
        raise ValueError("thinking and preserve_thinking must be booleans")
    if slot is not None and (type(slot) is not int or slot < 0):
        raise ValueError("explicit slot must be a nonnegative integer")
    if min(tokens, turns, context) < 1:
        raise ValueError("invalid Taskflow sandbox budget")
    cap = min(tokens, schema.request_token_cap(task, thinking, wall))
    return wall, tokens, turns, context, cap, model, thinking, preserve, slot


def _scope_violations(task, baseline, changes):
    from ... import verify

    paths = list(changes)
    invalid = set(verify.forbidden_hits(paths, task))
    added = {path for path in paths if path not in baseline}
    modified = {path for path, value in changes.items() if path in baseline and value is not None}
    invalid.update(verify.outside_pathspec(paths, task, added, modified))
    invalid.update(path for path in paths if path.startswith(".taskflow-refs/"))
    if task.get("phase") == "brief":
        invalid.update(paths)
    return sorted(invalid)


def _quarantine(task, lane, work, baseline, external, run_dir, base):
    def same_base():
        return workspace.git(lane, "rev-parse", "HEAD").decode().strip() == base

    try:
        if not same_base():
            return {"state": "refused", "reason": "base-changed"}
        changes = workspace.changed_files(work, baseline, external)
        if not changes:
            return {"state": "empty"}
        if _scope_violations(task, baseline, changes) or any(
            info is not None and info[0] != "file" for path, after in changes.items()
            for info in (baseline.get(path), after)
        ):
            return {"state": "refused", "reason": "scope-or-file-type"}
        patch = workspace.candidate_patch(lane, work, baseline, changes, exact=True)
        if not patch or not same_base():
            return {"state": "refused", "reason": "base-or-patch-changed"}
        staged = json.dumps({"baseline": baseline, "external": external}, sort_keys=True, separators=(",", ":")).encode()
        artifact = run_dir / QUARANTINE_PATCH
        artifact.parent.mkdir(mode=0o700)
        with tempfile.NamedTemporaryFile(dir=artifact.parent, delete=False) as output:
            pending = Path(output.name)
            try:
                output.write(patch)
                output.close()
                pending.replace(artifact)
            finally:
                pending.unlink(missing_ok=True)
        return {"state": "retained", "artifact": QUARANTINE_PATCH.as_posix(), "sha256": hashlib.sha256(patch).hexdigest(),
                "bytes": len(patch), "path_count": len(changes), "base_sha": base,
                "staged_input_sha256": hashlib.sha256(staged).hexdigest()}
    except Exception as error:  # Quarantine is diagnostic and cannot change the terminal worker result.
        return {"state": "capture-error", "error_type": type(error).__name__}


def spawn(task, cwd, run_dir, base_url, family="local", timeout_s=None, *, prior_run=None):
    """Return the normal Taskflow worker receipt, with private stock session evidence."""
    from .. import local_llm

    if family != "local":
        raise ValueError("stock sandbox only runs the local model family")
    port = endpoint_port(base_url)
    wall, tokens, turns, context, cap, model, thinking, preserve, slot = _settings(task, timeout_s)
    cwd, run_dir = Path(cwd), Path(run_dir)
    _private_run(run_dir)
    if prior_run is not None:
        _private_run(Path(prior_run))
    limits = Limits(wall_s=wall, output_cap=cap, cumulative_output=tokens, turns=turns)
    task_id = str(task.get("id") or task.get("text_sha") or "worker")
    prompt = ""
    receipt = {"profile": PROFILE, "source_profile_commit": "06b010e1361768b7d1d65b83cb4428df28a0d1c3", "task": task_id,
               "task_packet_sha256": continuation.task_identity(task), "sampling": task.get("sampling"),
               "phase": task.get("phase"), "base_sha": workspace.git(cwd, "rev-parse", "HEAD").decode().strip(),
               "model": model.id, "model_port": port,
               "native_model_identity": "dispatcher endpoint; server build and template unverified here",
               "thinking": thinking, "preserve_thinking": preserve, "slot": slot, "context": context,
               "wall_budget_s": wall, "generated_ceiling": tokens, "request_cap": cap, "turn_limit": turns,
               "network": "container loopback to one metered chat endpoint", "status": "starting"}
    _save(run_dir / "receipt.json", receipt)
    transcript, answers, box = {}, [], None
    first_message = 0
    timed_out = hard_stop = False
    container_entered = quiesced = assistant_error = False
    terminal_error = None
    with _interrupts() as stop, tempfile.TemporaryDirectory(prefix="tf-stock-", dir=RAID_TMP) as directory:
        try:
            launchers = {path for cmd in local_llm.allowed_commands(task) for path in ORCH_LAUNCHER.findall(cmd)}
            box = _box(Path(directory), wall=wall, cap=cap, ctx=context, model=model, launchers=launchers)
            receipt.update(image=box.assets.image, executable_sha256=box.assets.executable_sha256,
                           python_packages_sha256=PACKAGES_SHA256,
                           provider_config_sha256=sha256(box.config_path))
            baseline, external = workspace.stage(cwd, box, task, limits=limits, stop=stop)
            if prior_run is None:
                excerpts = local_llm.excerpts_for(task, box.workspace)
                prompt = ("Work on this Taskflow task in the private /case checkout. Use the stock tools to "
                          "inspect, edit and test in scope. Only reviewed candidate changes can leave the checkout. "
                          "External network access is disabled. Finish with the requested Taskflow result line.\n\n"
                          + local_llm.task_suffix(task, excerpts, full_tools=True))
            else:
                feedback = task.get("local_verification_feedback")
                if not isinstance(feedback, str) or not feedback.strip():
                    raise ValueError("stock continuation requires a local verifier diagnostic")
                prompt = ("Continue the original task using the saved candidate in /case. "
                          "Use the verifier diagnostic as test output. Correct the problem in scope, "
                          "run the relevant checks, and finish with the original TASKFLOW-RESULT line.\n\n"
                          "## LOCAL ACCEPTANCE FEEDBACK\n" + feedback[:2400] + "\n")
            receipt["prompt_sha256"] = hashlib.sha256(prompt.encode()).hexdigest()
            (run_dir / "prompt.md").write_text(prompt, encoding="utf-8")
            session, original = None, None
            if prior_run is not None:
                session, original, prior_digest = continuation.restore(prior_run, run_dir, box, receipt, cwd)
                receipt["prior_receipt_sha256"] = prior_digest
                receipt["resumed"] = True
                first_message = len(original["messages"])
            if stop.is_set():
                raise TimeoutError("Taskflow dispatcher interrupted before stock startup")
            with proxy(port, run_dir / "wire", limits=limits, backend="local", slot=slot,
                       task=task_id, label="worker", thinking=thinking, preserve_resume=preserve,
                       sampling=task.get("sampling"), model=model) as transport:
                box.upstream_port = transport.server_port
                worker_error = None
                with box.running(limits=limits):
                    container_entered = True
                    try:
                        if session is None:
                            session = box.new_session()
                        elif box.export(session)["messages"] != original["messages"]:
                            raise ValueError("stock OpenCode resume did not restore the sealed message history")
                        receipt["session"] = session
                        try:
                            _, transcript, answers = drive.run(box, limits, transport.rows, prompt,
                                                              session=session, stop=stop)
                        except drive.RunInterrupted as error:
                            timed_out = True
                            terminal_error = type(error).__name__
                            receipt["interrupt"] = error.receipt
                            answers = error.answers
                            try:
                                transcript = box.export(session)
                            except (RuntimeError, subprocess.TimeoutExpired) as export_error:
                                receipt["export_error"] = str(export_error)
                    except WORKER_ERRORS as error:
                        worker_error = error
                quiesced = True
                if worker_error is not None:
                    raise worker_error
            assistant_error = any(message.get("info", message).get("error")
                                  for message in transcript.get("messages", ())[first_message:])
            timed_out |= stop.is_set() or limits.seconds_left() <= 0
            hard_stop = timed_out or limits.exhausted or assistant_error
            if hard_stop:
                receipt["status"] = "interrupted" if timed_out else "worker_error"
            else:
                changes = workspace.changed_files(box.workspace, baseline, external)
                paths = list(changes)
                invalid = _scope_violations(task, baseline, changes)
                receipt.update(changed_paths=paths, scope_violations=invalid)
                if invalid:
                    hard_stop = True
                    receipt["status"] = "scope_violation"
                else:
                    if prior_run is None and task.get("phase") != "brief":
                        receipt["database_sha256"] = continuation.capture(box.session, run_dir)
                    candidate_patch = run_dir / "candidate.patch"
                    workspace.publish(cwd, box.workspace, baseline, changes, candidate_patch)
                    receipt["candidate_state"] = changes
                    if changes:
                        receipt["candidate_patch_sha256"] = sha256(candidate_patch)
                    receipt["status"] = "completed"
        except (TimeoutError, subprocess.TimeoutExpired) as error:
            timed_out = hard_stop = True
            terminal_error = type(error).__name__
            receipt.update(status="interrupted", error=str(error))
        except (OSError, RuntimeError, ValueError, subprocess.CalledProcessError) as error:
            hard_stop = True
            terminal_error = type(error).__name__
            receipt.update(status="harness_or_environment_error", error=f"{type(error).__name__}: {error}")
        finally:
            _copy_container_receipts(box, run_dir)
            receipt.update(wall_s=round(time.monotonic() - limits.started, 3),
                           output_observed=limits.observed, output_charged=limits.charged,
                           generation_unknown=limits.unknown, pending_output=limits.pending,
                           model_requests=limits.primary_requests, timed_out=timed_out, hard_stop=hard_stop)
            if hard_stop and receipt["status"] != "scope_violation" and container_entered:
                retained = (_quarantine(task, cwd, box.workspace, baseline, external, run_dir, receipt["base_sha"])
                            if quiesced else {"state": "refused", "reason": "sandbox-not-confirmed-stopped"})
                receipt["quarantine"] = dict(retained, budget_exhausted=limits.exhausted,
                                             assistant_error=bool(assistant_error), terminal_error_type=terminal_error)
            _save(run_dir / "receipt.json", receipt)
            _save(run_dir / "questions.json", answers)
            _save(run_dir / "session.json", transcript)
            _events(transcript, run_dir / "events.jsonl", first_message=first_message)
            if receipt["status"] == "completed" and "database_sha256" in receipt:
                _save(run_dir / "checkpoint.json", continuation.seal(run_dir))
    ev = local_llm.parse_events(run_dir / "events.jsonl")
    if receipt.get("error"):
        ev["errors"].append(receipt["error"])
    if receipt["status"] == "scope_violation":
        ev["errors"].append(f"out-of-scope candidate: {receipt['scope_violations']}")
    return dict(ev, rc=int(hard_stop), timed_out=timed_out, wall_s=receipt["wall_s"], family=family,
                tier=task.get("tier"), model=model.id, prompt_chars=len(prompt), nudged=False,
                uncached_input=ev["usage"]["input"], hard_stop=hard_stop, profile=PROFILE,
                generated_charged=limits.charged, model_requests=limits.primary_requests,
                receipt=str(run_dir / "receipt.json"))


def run_checks(lane, commands, timeout_s, *, run_dir, task=None, validator_files=()):
    """Execute independent assertions in a fresh networkless case without a model bridge."""
    from ...verify import ra_lines

    if not commands:
        return []
    run_dir = Path(run_dir)
    _private_run(run_dir)
    limits = Limits(wall_s=timeout_s, output_cap=1, cumulative_output=1)
    box = None
    records = []
    with tempfile.TemporaryDirectory(prefix="tf-check-", dir=RAID_TMP) as directory:
        root = Path(directory)
        validators = root / "validators"
        validators.mkdir()
        for source in validator_files:
            source = Path(source).resolve(strict=True)
            target = validators / source.name
            if target.exists():
                raise ValueError(f"duplicate Taskflow validator filename: {source.name}")
            workspace.copy(source, target)
        try:
            box = _box(root, wall=timeout_s, cap=1, validators=validators if validator_files else None,
                       check=True, launchers={path for cmd in commands for path in ORCH_LAUNCHER.findall(cmd)})
            workspace.stage(Path(lane), box, task or {}, limits=limits)
            with box.running(model=False, limits=limits):
                for index, cmd in enumerate(commands):
                    if not limits.seconds_left():
                        raise TimeoutError("Taskflow isolated check deadline expired")
                    logs = run_dir / f"check-{index:02d}.log"
                    with logs.open("wb") as out:
                        result = box.command(["/bin/bash", "-c", cmd], stdout=out,
                                             stderr=subprocess.STDOUT, timeout=limits.seconds_left())
                    with logs.open("rb") as out:
                        out.seek(max(0, logs.stat().st_size - 16384))
                        text = out.read().decode("utf-8", errors="replace")
                    records.append({"cmd": cmd, "rc": result.returncode, "tail": text[-3000:], "ra": ra_lines(text)})
        finally:
            _copy_container_receipts(box, run_dir)
            _save(run_dir / "checks.json", records)
    return records
