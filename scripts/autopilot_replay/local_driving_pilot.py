#!/usr/bin/env python3
"""Project one private Taskflow pilot arm to receipts and numeric evidence."""

from __future__ import annotations

import argparse
from collections import Counter
import gzip
import hashlib
import json
import math
from pathlib import Path
import re
from statistics import median
import subprocess

if __package__:
    from . import w66_recovery
    from .w66_trace import union_seconds
else:
    import w66_recovery
    from w66_trace import union_seconds

C22 = "ce6fcbbde1ee58f165283fbfe74910f47bb2efba"
DETECTOR_REPO = Path("/workspace/repos/epyc-orchestrator")
FEEDBACK = "## LOCAL ACCEPTANCE FEEDBACK\n"
SAFE_ID = re.compile(r"[a-zA-Z0-9_.:-]{1,128}\Z")
DIGEST = re.compile(r"[a-f0-9]{64}\Z")
REVISION = re.compile(r"[a-f0-9]{40}\Z")
BLOB_REF = re.compile(r"worker-\d{4,}\.json\.gz\Z")
PAID_KEYS = ("input_tokens", "cached_input_tokens", "uncached_input_tokens", "output_tokens")
TIMERS = {"prefill": ("prompt_n", "prompt_ms"), "decode": ("predicted_n", "predicted_ms")}


def safe_string(value, pattern=SAFE_ID):
    return value if isinstance(value, str) and pattern.fullmatch(value) else None


def number(value, *, count=False):
    if count:
        return value if type(value) is int and value >= 0 else None
    return value if type(value) in (int, float) and 0 <= value < math.inf else None


def obj(value):
    return value if isinstance(value, dict) else {}


def read_json(path):
    try:
        return json.loads(path.read_bytes())
    except (OSError, ValueError):
        return None


def jsonl(path):
    try:
        lines = path.read_bytes().splitlines()
    except OSError:
        return [], None
    rows, bad = [], 0
    for line in lines:
        try:
            row = json.loads(line)
        except ValueError:
            row = None
        if isinstance(row, dict):
            rows.append(row)
        else:
            bad += 1
    return rows, bad


def sha(path):
    try:
        with path.open("rb") as data:
            return hashlib.file_digest(data, "sha256").hexdigest()
    except OSError:
        return None


def timed_span(windows):
    return max(end for _, end in windows) - min(start for start, _ in windows) if windows else None


def metric(values):
    known = [v for v in values if v is not None]
    return {"observed": len(known), "unknown": len(values) - len(known),
            "sum_observed": sum(known) if known else None, "median": median(known) if known else None}


def fraction(n, d):
    return round(n / d, 6) if n is not None and d else None


def time_window(wire):
    start, wall = number(wire.get("forwarded_at")), number(wire.get("wall_s"))
    return (start, start + wall) if start is not None and wall is not None else None


def wire_role(wire):
    digest = wire.get("digest")
    if isinstance(digest, dict) and "role" in digest:
        if digest["role"] is None:
            return "worker"
        if digest["role"] == "title":
            return "title"
    return "unknown"


def stream_record(wire):
    usage = obj(wire.get("usage"))
    cache = number(wire.get("cache_n"), count=True)
    if cache is None:
        cache = number(obj(usage.get("prompt_tokens_details")).get("cached_tokens"), count=True)
    inputs = number(usage.get("prompt_tokens"), count=True)
    prefill = number(wire.get("prompt_n"), count=True)
    if inputs is None and cache is not None and prefill is not None:
        inputs = cache + prefill
    record = {"seq": number(wire.get("seq"), count=True), "role": wire_role(wire),
              "slot": number(wire.get("slot"), count=True),
              "generation_complete": wire.get("generation_complete") if type(wire.get("generation_complete")) is bool else None,
              "http_status": number(wire.get("http_status"), count=True),
              "transport_error_observed": bool(wire["transport_error"]) if "transport_error" in wire else None,
              "server_error_observed": bool(wire["server_error"]) if "server_error" in wire else None,
              "cached_input_tokens": cache, "input_tokens": inputs,
              "uncached_input_tokens": inputs - cache if inputs is not None and cache is not None and cache <= inputs else None}
    for field in ("ttft_s", "delivered_ttft_s", "client_ttft_s", "first_body_s", "queue_wait_s", "wall_s", "client_wall_s"):
        record[field] = number(wire.get(field))
    for name, (tokens_key, ms_key) in TIMERS.items():
        tokens = number(wire.get(tokens_key), count=True)
        ms = number(wire.get(ms_key))
        record[name] = {"tokens": tokens, "native_ms": ms, "native_tok_s": fraction(tokens, ms / 1000) if ms else None}
    proposed = number(wire.get("draft_n"), count=True)
    accepted = number(wire.get("draft_accepted"), count=True)
    record["mtp"] = {"proposed": proposed, "accepted": accepted,
                     "acceptance_fraction": fraction(accepted, proposed) if proposed is not None and accepted is not None and accepted <= proposed else None}
    return record


def performance(wires, wall_s=None, *, coverage=None):
    records = [stream_record(wire) for wire in wires]
    windows = [window for wire in wires if (window := time_window(wire)) is not None]
    forwarded = [wire for wire in wires if number(wire.get("forwarded_at")) is not None]
    span = timed_span(windows)
    stats = {field: metric([stream[field] for stream in records]) for field in (
        "ttft_s", "delivered_ttft_s", "client_ttft_s", "first_body_s", "queue_wait_s", "wall_s", "client_wall_s",
        "input_tokens", "cached_input_tokens", "uncached_input_tokens")}
    paired_cache = [stream for stream in records if stream["uncached_input_tokens"] is not None]
    for name in TIMERS:
        phase = [stream[name] for stream in records]
        timed = [part for part in phase if part["native_tok_s"] is not None]
        stats[name] = {"tokens": metric([part["tokens"] for part in phase]),
                       "native_ms": metric([part["native_ms"] for part in phase]),
                       "native_tok_s": metric([part["native_tok_s"] for part in phase]),
                       "pooled_native_phase_tok_s": fraction(sum(part["tokens"] for part in timed),
                                                              sum(part["native_ms"] for part in timed) / 1000),
                       "request_span_tok_s": (fraction(sum(part["tokens"] for part in phase), span)
                                              if coverage is True and windows and len(windows) == len(forwarded) == len(phase)
                                              and all(part["tokens"] is not None for part in phase) else None),
                       "dispatch_wall_tok_s": (fraction(sum(part["tokens"] for part in phase), wall_s)
                                               if coverage is True and phase and all(part["tokens"] is not None for part in phase) else None)}
    paired = [stream["mtp"] for stream in records if stream["mtp"]["proposed"] is not None
              and stream["mtp"]["accepted"] is not None and stream["mtp"]["accepted"] <= stream["mtp"]["proposed"]]
    proposed = sum(pair["proposed"] for pair in paired) if paired else None
    accepted = sum(pair["accepted"] for pair in paired) if paired else None
    return {"streams": records, "receipt_coverage_complete": coverage,
            "roles": dict(Counter(record["role"] for record in records)),
            "complete": sum(record["generation_complete"] is True for record in records),
            "incomplete": sum(record["generation_complete"] is False for record in records),
            "completion_unknown": sum(record["generation_complete"] is None for record in records),
            "recorded_request_span_s": round(span, 6) if span is not None else None,
            "recorded_request_union_s": round(union_seconds(windows), 6) if windows else None,
            "request_windows": len(windows), "metrics": stats,
            "cache": {"paired": len(paired_cache), "unknown_pairs": len(wires) - len(paired_cache),
                      "cached_input_fraction": fraction(sum(stream["cached_input_tokens"] for stream in paired_cache),
                                                        sum(stream["input_tokens"] for stream in paired_cache))},
            "mtp": {"paired": len(paired), "unknown_pairs": len(wires) - len(paired),
                    "proposed": proposed, "accepted": accepted, "acceptance_fraction": fraction(accepted, proposed)}}


def session_messages(session):
    messages = obj(session).get("messages")
    return messages if isinstance(messages, list) and all(isinstance(message, dict) for message in messages) else None


def message_role(message):
    info = obj(message.get("info")) or message
    return info.get("role") or info.get("type")


def text_fragments(content):
    if isinstance(content, str):
        yield content
    elif isinstance(content, list):
        yield from (part["text"] for part in content if isinstance(part, dict) and isinstance(part.get("text"), str))


def user_texts(messages):
    return (text for message in messages if isinstance(message, dict) and message_role(message) == "user"
            for key in ("text", "parts", "content") for text in text_fragments(message.get(key)))


def wire_contains_prompt(directory, wire, prompt):
    name = safe_string(wire.get("body_ref"), BLOB_REF)
    if not name:
        return None
    path = directory / "wire" / name
    if path.is_symlink():
        return None
    try:
        with gzip.open(path, "rb") as archive:
            body = json.load(archive)
    except (OSError, ValueError, EOFError):
        return None
    messages = obj(body).get("messages")
    if not isinstance(messages, list):
        return None
    return any(prompt in text for text in user_texts(messages))


def repo_paths(files):
    if not isinstance(files, list) or not all(isinstance(path, str) for path in files):
        return None
    return [path.removeprefix("/case/").removeprefix("./") for path in files]


def trace(messages, files, wall, detectors):
    if messages is None or detectors is None:
        return None
    normalized = []
    raw_snapshots = 0
    shell_grep_calls = 0
    for message in messages:
        if message_role(message) != "assistant":
            continue
        info = obj(message.get("info")) or message
        time = obj(info.get("time"))
        if number(time.get("created")) is None:
            return None
        parts = message.get("parts", message.get("content", []))
        parts = parts if isinstance(parts, list) else []
        content = []
        for part in parts:
            if not isinstance(part, dict) or part.get("type") != "tool":
                continue
            name = safe_string(part.get("name") or part.get("tool"))
            state = obj(part.get("state"))
            args = obj(state.get("input"))
            if not isinstance(args.get("command", ""), str):
                args = {k: v for k, v in args.items() if k != "command"}
            if name in w66_recovery.EXECUTION and state.get("status") == "completed" and re.match(
                r"\s*(?:git\s+grep|grep|rg)(?:\s|$)", args.get("command", "")
            ):
                shell_grep_calls += 1
            if name:
                content.append({"type": "tool", "name": name, "state": {**state, "input": args,
                                "status": state.get("status", "unknown"), "metadata": obj(state.get("metadata"))}})
        resolved = repo_paths(obj(message.get("snapshot", info.get("snapshot"))).get("files"))
        raw_snapshots += resolved is not None
        snapshot = {"files": resolved} if resolved is not None and files is not None else None
        normalized.append({"type": "assistant", "time": time, "content": content, "snapshot": snapshot})
    if not normalized:
        return None
    times = [message["time"]["created"] / 1000 for message in normalized]
    turns = w66_recovery.session_turns({"messages": normalized}, min(times) - 0.001, max(times) + 0.001, files or set())
    start = min((stamp / 1000 for message in messages if message_role(message) == "user"
                 and (stamp := number(obj((obj(message.get("info")) or message).get("time")).get("created"))) is not None),
                default=min(times))
    inspected = w66_recovery.inspect_recovery_trace(turns, detectors, start, wall or 0)
    changes = inspected["observed_artifact_changes"]
    unknown = inspected["turns_without_file_snapshot"]
    shell_changes = [change for change in changes if change["execution_tool_in_turn"] and not change["direct_edit_or_write_in_turn"]]
    return {"turns": len(turns), "turns_without_file_snapshot": len(turns) - raw_snapshots,
            "turns_with_file_snapshot": raw_snapshots, "turns_with_scoped_snapshot": len(turns) - unknown,
            "artifact_changes": [{"after_call": r["after_call"], "scoped_path_count": len(r["paths"]),
                                  "execution_tool_in_turn": r["execution_tool_in_turn"],
                                  "direct_edit_or_write_in_turn": r["direct_edit_or_write_in_turn"]} for r in changes]
            if unknown < len(turns) else None,
            "shell_or_execute_associated_artifact_change": True if shell_changes else (None if unknown else False),
            "tool_calls": inspected["tool_calls"], "completed_grep_calls": inspected["completed_grep_calls"],
            "completed_shell_grep_calls": shell_grep_calls,
            "first_completed_edit_or_write": inspected["first_completed_edit_or_write"],
            "repeated_calls_after_exemption": inspected["repeated_calls_after_exemption"],
            "first_tools_period_call_regex_proxy": inspected["first_tools_period_call_regex_proxy"],
            "first_exact_qualifying_line": inspected["first_exact_qualifying_line"],
            "first_normalized_qualifying_line": inspected["first_normalized_qualifying_line"],
            "exported_warning_markers": inspected["exported_warning_markers"],
            "counterfactual_wall_basis": "elapsed-from-session-first-user-upper-bound" if wall is not None else None,
            "counterfactual_advisories": inspected["counterfactual_advisories"] if wall is not None and files is not None else None}


def case_stats(row, number_names):
    return {key: metric([number(sample.get(key), count=True) for sample in row]) for key in number_names}


def cpu_mask(value):
    if isinstance(value, list) and all(type(core) is int and 0 <= core <= 4095 for core in value):
        return sorted(set(value)) if value else None
    if not isinstance(value, str) or not re.fullmatch(r"\d{1,4}(?:-\d{1,4})?(?:,\d{1,4}(?:-\d{1,4})?)*", value):
        return None
    bounds = [tuple(map(int, part.split("-"))) for part in value.split(",")]
    if any(part[-1] > 4095 or part[-1] < part[0] for part in bounds):
        return None
    return sorted({i for part in bounds for i in range(part[0], part[-1] + 1)})


def resources(case_dir, wires):
    rows, invalid = jsonl(case_dir / "resources.jsonl")
    windows = [window for wire in wires if (window := time_window(wire)) is not None]
    selected = [row for row in rows if (stamp := number(row.get("at"))) is not None
                and any(start <= stamp <= end for start, end in windows)]
    cpu_sets = [cpu_mask(row.get("allowed_cpus")) for row in selected]
    observed = sorted({core for cpus in cpu_sets if cpus is not None for core in cpus}) or None
    placement = (False if any(core > 71 for core in observed) else True if all(cpu_sets) and invalid == 0 else None) if observed else None
    kfd = [row.get("kfd") for row in selected]
    rss = [re.fullmatch(r"VmRSS:\s+(\d+) kB\s*", row["rss"]) if isinstance(row.get("rss"), str) else None for row in selected]
    mem_nodes = {f"N{i}": metric([number(obj(row.get("numa_pages")).get(f"N{i}"), count=True) for row in selected]) for i in range(4)}
    return {"records": len(rows) if invalid is not None else None, "malformed_records": invalid,
            "in_request_samples": len(selected) if invalid is not None and windows else None,
            "cpu_union": observed, "q0_q2_only_in_observed_samples": placement,
            "kfd_observed": True if any(value is True for value in kfd) else (False if kfd and all(value is False for value in kfd) else None),
            **case_stats(selected, ("native_threads",)), "rss_kib": metric([int(value[1]) if value else None for value in rss]),
            "numa_pages": mem_nodes}


VERDICTS = {"verified", "rejected", "unchecked", "error", "skipped", "needs-brief"}
REASONS = {"mechanical", "tests-fail", "worker-stopped", "worker-refused", "budget-exhausted", "no-change",
           "no-machine-done-when", "stale-packet", "verification-unavailable", "contract-unavailable", "syntax-fail",
           "forbidden-path", "outside-pathspec", "vacuous-acceptance", "contract-fail", "done-when-fail", "lane",
           "lane-destroyed-by-worker", "external-input-changed", "reviewer-done", "reviewer-not_done",
           "reviewer-drift", "reviewer-unparseable"}
CORRECTION_VALUES = {"dispatched", "no-correctable-partial-patch", "test-environment-failure", "check-timeout", "budget-exhausted"}


def known(value, options):
    return value if isinstance(value, str) and value in options else None


def verdict(data):
    if not data:
        return None
    return {"verdict": known(data.get("verdict"), VERDICTS), "reason": known(data.get("reason"), REASONS)}


def phase_directory(dispatch_dir, row, index):
    outer = dispatch_dir / f"t{index:02d}"
    name = row.get("receipt_dir")
    if not isinstance(name, str):
        return outer
    saved = Path(name)
    if saved.parent.resolve() != outer.resolve() or not re.fullmatch(r"attempt-[A-Za-z0-9_-]+", saved.name):
        return outer
    return outer / saved.name


def container_placement(directory):
    host = obj(obj(read_json(directory / "sandbox" / "CONTAINER.json")).get("HostConfig"))
    cpus, nodes = cpu_mask(host.get("CpusetCpus")), cpu_mask(host.get("CpusetMems"))
    return {"configured_cpus": cpus, "configured_memory_nodes": nodes,
            "q0_q2_only": all(core <= 71 for core in cpus) if cpus is not None else None}


def wire_coverage(receipt, wires, invalid):
    requested = number(receipt.get("model_requests"), count=True)
    if invalid or (invalid is None and requested):
        return False
    if requested is None or invalid is None:
        return None
    sequence = [number(wire.get("seq"), count=True) for wire in wires]
    return (None not in sequence and sorted(sequence) == list(range(1, len(sequence) + 1))
            and sum(wire_role(wire) == "worker" for wire in wires) == requested)


def phase_projection(directory, receipt, wires, invalid, messages, files, detectors):
    if not receipt and invalid is None and messages is None:
        return None
    status = known(receipt.get("status"), {"starting", "completed", "interrupted", "worker_error",
                                           "scope_violation", "harness_or_environment_error"})
    observed = repo_paths(receipt.get("changed_paths"))
    return {"status": status, "model_alias": safe_string(receipt.get("model")),
            "thinking": receipt.get("thinking") if type(receipt.get("thinking")) is bool else None,
            "preserve_thinking": receipt.get("preserve_thinking") if type(receipt.get("preserve_thinking")) is bool else None,
            "model_requests": number(receipt.get("model_requests"), count=True),
            "output_observed": number(receipt.get("output_observed"), count=True),
            "output_charged": number(receipt.get("output_charged"), count=True),
            "generation_unknown": number(receipt.get("generation_unknown"), count=True),
            "receipt_changed_path_count": len(observed) if observed is not None else None,
            "wall_budget_s": number(receipt.get("wall_budget_s")), "wall_s": number(receipt.get("wall_s")),
            "placement": container_placement(directory), "wire_records": len(wires) if invalid is not None else None,
            "wire_malformed_records": invalid, "performance": performance(
                wires, coverage=wire_coverage(receipt, wires, invalid)) if invalid is not None else None,
            "recovery_trace": trace(messages, files, number(receipt.get("wall_budget_s")), detectors)}


def exact_check_call(messages, command):
    if not isinstance(command, str) or not messages:
        return None
    call = 0
    for msg in messages:
        if message_role(msg) != "assistant":
            continue
        parts = msg.get("parts", msg.get("content", []))
        for part in parts if isinstance(parts, list) else []:
            part = obj(part)
            if part.get("type") != "tool":
                continue
            call += 1
            state = obj(part.get("state"))
            value = obj(state.get("input")).get("command")
            if (part.get("name", part.get("tool")) in w66_recovery.EXECUTION
                    and state.get("status") in ("completed", "error") and isinstance(value, str)
                    and value.strip() == command.strip()):
                return call
    return None


def matched_prompt(receipt, messages, marker):
    digest = safe_string(receipt.get("prompt_sha256"), DIGEST)
    if digest is None or messages is None:
        return None
    return next((text for text in user_texts(messages)
                 if marker in text and hashlib.sha256(text.encode()).hexdigest() == digest), None)


def accepted_worker_wires(wires):
    return [wire for wire in wires if wire_role(wire) == "worker" and wire.get("upstream_attempted") is True
            and (status := number(wire.get("http_status"), count=True)) is not None and 200 <= status < 300]


def correction_projection(row, phases, worker, fix, messages, fix_dir, fix_wires, task, patch):
    reason = known(row.get("correction"), CORRECTION_VALUES)
    configured = True if row.get("family") == "local" else None
    triggered = reason == "dispatched" if reason or known(row.get("verdict"), VERDICTS) else None
    if triggered is not True:
        return {"configured": configured, "triggered": triggered, "controller_state": reason,
                "delivered": False if triggered is False else None, "acted": False if triggered is False else None}
    prior_sha = sha(worker / "receipt.json")
    sealed = fix.get("resumed") is True and prior_sha is not None and prior_sha == fix.get("prior_receipt_sha256")
    candidates = [text for text in user_texts(messages or []) if FEEDBACK in text]
    marker = bool(candidates) if messages is not None else None
    prompt_digest = safe_string(fix.get("prompt_sha256"), DIGEST)
    prompt = matched_prompt(fix, messages, FEEDBACK)
    successful = accepted_worker_wires(fix_wires)
    observed_wires = [wire_contains_prompt(fix_dir, wire, prompt) if prompt else None for wire in successful]
    delivered = True if sealed and True in observed_wires else None
    if delivered is None and sealed and messages is not None and not marker:
        delivered = False
    recovery = obj(obj(phases["correction"]).get("recovery_trace"))
    paths = obj(fix["candidate_state"]) if isinstance(fix.get("candidate_state"), dict) else None
    check = exact_check_call(messages, task.get("acceptance")) is not None if messages and isinstance(task.get("acceptance"), str) else None
    artifacts = bool(recovery.get("artifact_changes")) or bool(paths and patch is True)
    snapshots_complete = recovery.get("turns") is not None and recovery.get("turns_with_scoped_snapshot") == recovery["turns"]
    acted = True if delivered and (artifacts or check is True) else None
    if delivered and acted is None and check is False and paths == {} and snapshots_complete:
        acted = False
    return {"configured": configured, "triggered": triggered, "controller_state": reason, "delivered": delivered,
            "acted": acted, "sealed_worker_receipt_match": sealed if fix else None, "new_feedback_user_message": marker,
            "feedback_message_matches_receipt": prompt is not None if messages is not None and prompt_digest else None,
            "accepted_wire_requests_with_feedback": sum(value is True for value in observed_wires) if observed_wires else None,
            "accepted_wire_requests_without_body_evidence": sum(value is None for value in observed_wires) if successful else None,
            "observed_artifact_change": True if artifacts else (False if paths == {} and snapshots_complete else None),
            "exact_check_tool_observed": check}


def arm_guidance(identity, packet_bound, task, worker, worker_dir, messages, wires, phase):
    if "extra_instruction" not in identity:
        return {"configured": None, "triggered": None, "delivered": None, "acted": None}
    instruction = identity["extra_instruction"]
    if instruction is None:
        return {"configured": False, "triggered": False, "delivered": False, "acted": False}
    if not isinstance(instruction, str) or not instruction.strip():
        return {"configured": None, "triggered": None, "delivered": None, "acted": None}
    approach = task.get("approach")
    in_bound_packet = instruction in approach if packet_bound and isinstance(approach, str) else None
    prompt = matched_prompt(worker, messages, instruction) if in_bound_packet else None
    delivered = True if prompt and any(wire_contains_prompt(worker_dir, wire, prompt)
                                       for wire in accepted_worker_wires(wires)) else None
    changes = obj(obj(phase).get("recovery_trace")).get("artifact_changes") or []
    check = exact_check_call(messages, task.get("acceptance"))
    first_change = next((row["after_call"] for row in changes), None)
    following = check > first_change if check is not None and first_change is not None else None
    return {"configured": True, "instruction_in_bound_packet": in_bound_packet,
            "triggered": True if prompt else None, "delivered": delivered,
            "acted": True if delivered and following else None,
            "first_scoped_change_after_tool_call": first_change, "first_exact_check_tool_call": check,
            "change_then_exact_check_observed": following}


def paid_projection(row):
    record = obj(row.get("paid_diagnostic"))
    evidence_fields = record.get("exported_fields")
    fields = {"schema", "packet_id", "outcome", "expected_invariant"}
    return {"dispatcher": {
        "state": known(record.get("state"), {"not-requested", "request-started", "completed", "timeout", "request-error",
                                               "invalid-response", "receipt-error"}),
        "attempts": number(record.get("attempts"), count=True),
        "disclosure_bytes": number(record.get("packet_bytes"), count=True),
        "exported_fields": [value for value in evidence_fields if isinstance(value, str) and value in fields]
        if isinstance(evidence_fields, list) else None,
        "usage": {key: number(obj(record.get("usage")).get(key), count=True) for key in PAID_KEYS}},
        "session_oversight": {"usage": dict.fromkeys(PAID_KEYS), "disclosure_bytes": None}}


def native_identity(case_dir, receipts, wires, arm_identity):
    launched = obj(read_json(case_dir / "launch.json"))
    ready = obj(read_json(case_dir / "ready.json"))
    spec = obj(read_json(case_dir / "spec.json"))
    kernel = obj(launched.get("kernel"))
    source = safe_string(kernel.get("source_sha"), REVISION)
    binary_digest = safe_string(launched.get("binary_sha256"), DIGEST)
    port = number(ready.get("port"), count=True)
    old_ports = [number(receipt.get("model_port"), count=True) for receipt in receipts if receipt]
    ready_at = number(ready.get("ts"))
    ready_pin = number(arm_identity.get("cold_server"))
    first_forwarded = min((start for wire in wires if (start := number(wire.get("forwarded_at"))) is not None), default=None)
    loaded = obj(ready.get("loaded_libraries"))
    libraries = [value for item in loaded.values() if (value := safe_string(item, DIGEST))]
    return {"source_commit": source, "is_c22_source": source == C22 if source else None,
            "binary_sha256": binary_digest, "loaded_library_sha256": sorted(libraries) if loaded else None,
            "template_sha256": safe_string(ready.get("native_template_sha256"), DIGEST),
            "ready_model_alias": safe_string(ready.get("model")),
            "arm_native_ready_matches_identity": ready_at == ready_pin if ready_at is not None and ready_pin is not None else None,
            "context_per_slot": number(ready.get("slot_ctx"), count=True),
            "recorded_worker_ports_match_ready_port": all(value == port for value in old_ports)
            if port is not None and old_ports and all(value is not None for value in old_ports) else None,
            "first_forwarded_after_ready": first_forwarded >= ready_at if first_forwarded is not None and ready_at is not None else None,
            "claim_cpus": cpu_mask(spec.get("claim_cpus")), "ready_cpus": cpu_mask(ready.get("cpus")),
            "ready_threads": number(ready.get("threads"), count=True), "resource_observations": resources(case_dir, wires)}


def owner_revision(repo):
    if repo is None:
        return None
    try:
        result = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return safe_string(result.stdout.strip(), REVISION) if result.returncode == 0 else None


def project(case_dir, dispatch_dir, manifest, packet, owner, *, arm, index=0, identity=None, detectors=None, detector_pin=None):
    ledger, ledger_invalid = jsonl(dispatch_dir / "ledger.jsonl")
    rows = [row for row in ledger if row.get("n") == index and "verdict" in row]
    row = rows[0] if len(rows) == 1 else {}
    task_dir = phase_directory(dispatch_dir, row, index)
    worker, correction = task_dir / "worker", task_dir / "correction"
    first, second = [obj(read_json(path / "receipt.json")) for path in (worker, correction)]
    first_wire, first_invalid = jsonl(worker / "wire" / "requests.jsonl")
    second_wire, second_invalid = jsonl(correction / "wire" / "requests.jsonl")
    first_messages, resumed_messages = [session_messages(read_json(path / "session.json")) for path in (worker, correction)]
    continued = resumed_messages[len(first_messages):] if (first_messages is not None and resumed_messages is not None
                  and resumed_messages[:len(first_messages)] == first_messages) else None
    first_manifest = obj(read_json(manifest)) if manifest else {}
    packet_doc = read_json(packet) if packet else None
    arm_identity = obj(read_json(identity)) if identity else {}
    packet_sha = sha(packet) if packet else None
    original_sha = safe_string(first_manifest.get("task_sha256"), DIGEST)
    arm_sha = safe_string(arm_identity.get("arm_packet_sha256"), DIGEST)
    packet_bound = packet_sha == arm_sha if packet_sha and arm_sha else None
    declared_original_sha = safe_string(arm_identity.get("original_task_sha256"), DIGEST)
    task = obj(packet_doc[index]) if isinstance(packet_doc, list) and index < len(packet_doc) else obj(packet_doc)
    editable = repo_paths(first_manifest.get("editable_paths"))
    paths = set(editable) if editable is not None else None
    phases = {"worker": phase_projection(worker, first, first_wire, first_invalid, first_messages, paths, detectors),
              "correction": phase_projection(correction, second, second_wire, second_invalid, continued, paths, detectors)}
    local_checks = row.get("local_verification")
    wall = number(row.get("wall_s"))
    patch_sha = safe_string(second.get("candidate_patch_sha256"), DIGEST)
    patch_match = sha(correction / "candidate.patch") == patch_sha if patch_sha is not None else None
    correction_evidence = correction_projection(row, phases, worker, second, continued, correction, second_wire, task, patch_match)
    initial = verdict(obj(local_checks[0])) if isinstance(local_checks, list) and local_checks else None
    all_wires = [*first_wire, *second_wire]
    coverage = wire_coverage(first, first_wire, first_invalid)
    triggered = correction_evidence["triggered"]
    if triggered is True:
        resumed_coverage = wire_coverage(second, second_wire, second_invalid)
        if coverage is not False:
            coverage = resumed_coverage if coverage is True or resumed_coverage is False else None
    elif triggered is None and coverage is True:
        coverage = None
    return {"schema": "epyc.autopilot.local-driving-pilot.v1", "arm": safe_string(arm), "task_index": index,
            "task": safe_string(first_manifest.get("case") or row.get("key")),
            "source": {"manifest_sha256": sha(manifest) if manifest else None, "arm_packet_sha256": packet_sha,
                       "arm_packet_matches_identity": packet_bound,
                       "identity_matches_manifest_original": declared_original_sha == original_sha if declared_original_sha and original_sha else None,
                       "baseline_commit": safe_string(first_manifest.get("baseline_commit"), REVISION),
                       "original_source_commit": safe_string(first_manifest.get("original_source_revision"), REVISION),
                       "owner_worktree_head": owner_revision(owner), "scoped_path_count": len(paths) if paths is not None else None,
                       "source_sensitivity": "private-local" if first_manifest.get("source_sensitivity") == "private-local project source" else None,
                       "detector_commit": safe_string(obj(detector_pin).get("commit"), REVISION),
                       "detector_sha256": safe_string(obj(detector_pin).get("sha256"), DIGEST)},
            "ledger_matching_task_rows": len(rows) if ledger_invalid is not None else None,
            "ledger_malformed_records": ledger_invalid, "initial": initial, "final": verdict(row), "wall_s": wall,
            "local_deadline_s": number(arm_identity.get("local_deadline_s")),
            "operational_deadline_s": number(arm_identity.get("operational_deadline_s")),
            "arm_guidance": arm_guidance(arm_identity, packet_bound, task, first, worker, first_messages, first_wire, phases["worker"]),
            "held": bool(row.get("held")) if row else None, "correction": correction_evidence,
            "phases": phases, "performance": performance(all_wires, wall, coverage=coverage)
            if first_invalid is not None or second_invalid is not None else None,
            "native": native_identity(case_dir, (first, second), all_wires, arm_identity), "paid": paid_projection(row)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case-dir", type=Path, required=True, help="Private native row directory")
    parser.add_argument("--dispatch-dir", type=Path, required=True, help="One arm's private dispatcher output")
    parser.add_argument("--manifest", type=Path, help="Original owner-scoped case manifest")
    parser.add_argument("--task-packet", type=Path, help="Arm-specific task packet")
    parser.add_argument("--identity", type=Path, help="Arm-specific task binding, defaults next to the task packet")
    parser.add_argument("--owner-worktree", type=Path)
    parser.add_argument("--detector-repo", type=Path, default=DETECTOR_REPO)
    parser.add_argument("--arm", required=True)
    parser.add_argument("--task-index", type=int, default=0)
    args = parser.parse_args(argv)
    if args.task_index < 0 or not safe_string(args.arm):
        parser.error("supply a nonnegative task index and an arm identifier")
    identity = args.identity or (args.task_packet.parent / "identity.json" if args.task_packet else None)
    try:
        detectors, pin = w66_recovery.load_detectors(args.detector_repo)
    except (OSError, ImportError, subprocess.SubprocessError):
        detectors, pin = None, None
    print(json.dumps(project(args.case_dir, args.dispatch_dir, args.manifest, args.task_packet, args.owner_worktree,
                             arm=args.arm, index=args.task_index, identity=identity, detectors=detectors, detector_pin=pin),
                     indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
