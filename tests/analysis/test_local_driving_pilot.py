import gzip
import hashlib
import json
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts/autopilot_replay"))
import local_driving_pilot as pilot

PRIVATE = "private_never_export_marker"


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data))
    return path


def lines(path, *rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row) + "\n" for row in rows))
    return path


def request(*, at, slot=0, role=None, proposed=8, accepted=5, prompt=100, cache=20, generated=20):
    return {"seq": 1, "slot": slot, "digest": {"role": role}, "forwarded_at": at, "http_status": 200,
            "upstream_attempted": True, "wall_s": 4, "client_wall_s": 5, "ttft_s": 1, "delivered_ttft_s": 1.5,
            "queue_wait_s": 0.2, "body_ref": "worker-0001.json.gz", "generation_complete": True,
            "server_error": PRIVATE, "prompt_ms": 500, "prompt_n": prompt, "cache_n": cache,
            "predicted_ms": 2000, "predicted_n": generated, "draft_n": proposed, "draft_accepted": accepted}


def tool(name, command=None):
    return {"type": "tool", "tool": name, "state": {"status": "completed", "input": {"command": command} if command else {},
                                                       "metadata": {"exit": 0}, "content": PRIVATE}}


@pytest.fixture
def evidence(tmp_path):
    native, run = tmp_path / "native", tmp_path / "arm" / "dispatch"
    base = "b" * 40
    path = f"{PRIVATE}.py"
    command = f"python3 {PRIVATE}_check.py"
    original_sha = "a" * 64
    manifest = save(tmp_path / "manifest.json", {"case": "AP-FRESH-FIXTURE", "baseline_commit": base,
        "original_source_revision": base, "task_sha256": original_sha, "source_sensitivity": "private-local project source",
        "editable_paths": [path], "unreported": PRIVATE})
    packet = save(run.parent / "tasks.json", [{"acceptance": command, "goal": PRIVATE}])
    identity = save(run.parent / "identity.json", {"original_task_sha256": original_sha, "arm_packet_sha256": pilot.sha(packet)})
    worker, correction = run / "t00" / "worker", run / "t00" / "correction"
    original_receipt = save(worker / "receipt.json", {"model_requests": 1, "model_port": 23561, "status": "completed",
        "changed_paths": [path], "wall_budget_s": 3600, "wall_s": 5})
    prompt = f"{pilot.FEEDBACK}{PRIVATE}"
    save(correction / "receipt.json", {"model_requests": 1, "model_port": 23561, "status": "completed", "resumed": True,
        "prior_receipt_sha256": pilot.sha(original_receipt), "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(),
        "candidate_state": {}, "wall_s": 5, "wall_budget_s": 300})
    before = [{"type": "user", "text": PRIVATE, "time": {"created": 1000}},
              {"type": "assistant", "time": {"created": 2000, "completed": 2200},
               "content": [tool("shell", "git grep -n public")], "snapshot": {"files": []}}]
    after = [{"info": {"role": "user", "time": {"created": 8000}}, "parts": [{"type": "text", "text": prompt}]},
             {"info": {"role": "assistant", "time": {"created": 9000, "completed": 9100}},
              "parts": [tool("shell", f"echo {PRIVATE} > {path}")], "snapshot": {"files": [f"/case/{path}"]}},
             {"info": {"role": "assistant", "time": {"created": 9300, "completed": 9500}},
              "parts": [tool("shell", command)]}]
    save(worker / "session.json", {"messages": before})
    save(correction / "session.json", {"messages": before + after})
    lines(worker / "wire" / "requests.jsonl", request(at=1))
    lines(correction / "wire" / "requests.jsonl", request(at=8, proposed=None, accepted=None, prompt=50, cache=30, generated=10))
    with gzip.open(correction / "wire" / "worker-0001.json.gz", "wt") as archive:
        json.dump({"messages": [{"role": "user", "content": PRIVATE}, {"role": "user", "content": prompt}]}, archive)
    save(worker / "sandbox" / "CONTAINER.json", {"HostConfig": {"CpusetCpus": "0-2,4", "CpusetMems": "0-2"}, "Mounts": PRIVATE})
    lines(run / "ledger.jsonl", {"n": 0, "key": "FIXTURE", "family": "local", "verdict": "verified", "reason": "mechanical",
        "wall_s": 14, "checks": PRIVATE, "correction": "dispatched",
        "local_verification": [{"verdict": "rejected", "reason": "tests-fail"}, {"verdict": "verified", "reason": "mechanical"}],
        "paid_diagnostic": {"state": "timeout", "attempts": 1, "packet_bytes": 133,
                            "exported_fields": ["schema", "packet_id", "outcome", "expected_invariant", PRIVATE],
                            "expected_invariant": PRIVATE, "receipt": PRIVATE, "usage": {"input_tokens": 35, "output_tokens": None}}})
    save(native / "launch.json", {"kernel": {"source_sha": pilot.C22}, "binary_sha256": "c" * 64, "env": PRIVATE})
    save(native / "ready.json", {"port": 23561, "ts": 0.5, "cpus": [0, 1, 2], "threads": 72, "slot_ctx": 131072,
        "native_template_sha256": "c" * 64, "loaded_libraries": {PRIVATE: "d" * 64}})
    save(native / "spec.json", {"claim_cpus": "0-71"})
    lines(native / "resources.jsonl", {"at": 0, "allowed_cpus": [90], "kfd": True},
          {"at": 2, "allowed_cpus": [0, 1], "kfd": False, "native_threads": 70, "numa_pages": {"N0": 200}, "rss": "VmRSS: 100 kB"},
          {"at": 6, "allowed_cpus": [91], "kfd": True},
          {"at": 10, "allowed_cpus": [1, 2], "kfd": False, "native_threads": 72},
          {"at": 13, "allowed_cpus": [95], "kfd": True})
    return native, run, manifest, packet, identity


def project(evidence, *, detectors=True, packet=None):
    native, run, manifest, original_packet, identity = evidence
    detector, pin = pilot.w66_recovery.load_detectors(pilot.DETECTOR_REPO) if detectors else (None, None)
    return pilot.project(native, run, manifest, packet or original_packet, None, arm="stock", identity=identity,
                         detectors=detector, detector_pin=pin)


def test_projection_binds_correction_and_exports_only_numeric_and_allowlisted_evidence(evidence):
    if not pilot.DETECTOR_REPO.exists():
        pytest.skip("orchestrator checkout required for detector replay")
    result = project(evidence)
    assert PRIVATE not in json.dumps(result)
    assert result["initial"] == {"verdict": "rejected", "reason": "tests-fail"}
    assert result["final"] == {"verdict": "verified", "reason": "mechanical"}
    assert all(result["source"][field] is True for field in ("arm_packet_matches_identity", "identity_matches_manifest_original"))
    correction = result["correction"]
    assert all(correction[field] is True for field in ("configured", "triggered", "delivered", "acted", "feedback_message_matches_receipt"))
    assert correction["accepted_wire_requests_with_feedback"] == 1
    assert correction["exact_check_tool_observed"] is True
    trace = result["phases"]["correction"]["recovery_trace"]
    assert trace["turns"] == 2 and trace["turns_without_file_snapshot"] == 1
    assert trace["shell_or_execute_associated_artifact_change"] is True
    assert trace["first_completed_edit_or_write"] is None
    assert trace["artifact_changes"] == [{"after_call": 1, "scoped_path_count": 1, "execution_tool_in_turn": True,
                                         "direct_edit_or_write_in_turn": False}]
    assert result["phases"]["worker"]["recovery_trace"]["completed_shell_grep_calls"] == 1
    paid = result["paid"]
    assert paid["dispatcher"]["disclosure_bytes"] == 133
    assert paid["dispatcher"]["exported_fields"] == ["schema", "packet_id", "outcome", "expected_invariant"]
    assert paid["dispatcher"]["usage"] == {"input_tokens": 35, "cached_input_tokens": None,
                                           "uncached_input_tokens": None, "output_tokens": None}
    assert paid["session_oversight"]["usage"] == dict.fromkeys(pilot.PAID_KEYS)


def test_projection_measures_native_rates_and_selects_only_in_request_samples(evidence):
    result = project(evidence, detectors=False)
    performance = result["performance"]
    assert performance["receipt_coverage_complete"] is True
    assert performance["metrics"]["ttft_s"]["median"] == 1
    assert performance["metrics"]["delivered_ttft_s"]["median"] == 1.5
    assert performance["metrics"]["client_wall_s"]["median"] == 5
    assert performance["recorded_request_union_s"] == 8
    assert performance["recorded_request_span_s"] == 11
    assert performance["metrics"]["prefill"]["pooled_native_phase_tok_s"] == 150
    assert performance["metrics"]["decode"]["native_tok_s"]["median"] == 7.5
    assert performance["metrics"]["decode"]["request_span_tok_s"] == round(30 / 11, 6)
    assert performance["metrics"]["decode"]["dispatch_wall_tok_s"] == round(30 / 14, 6)
    assert performance["cache"]["cached_input_fraction"] == 0.25
    assert performance["mtp"] == {"paired": 1, "unknown_pairs": 1, "proposed": 8, "accepted": 5, "acceptance_fraction": 0.625}
    native = result["native"]
    assert native["is_c22_source"] is True and native["recorded_worker_ports_match_ready_port"] is True
    samples = native["resource_observations"]
    assert samples["in_request_samples"] == 2
    assert samples["cpu_union"] == [0, 1, 2] and samples["q0_q2_only_in_observed_samples"] is True
    assert samples["native_threads"]["median"] == 71 and samples["rss_kib"]["median"] == 100
    assert samples["kfd_observed"] is False


def test_missing_wire_preserves_unknown_delivery_and_wall_totals(evidence):
    native, run, _, _, _ = evidence
    (run / "t00/correction/wire/requests.jsonl").unlink()
    (native / "resources.jsonl").unlink()
    result = project(evidence, detectors=False)
    correction = result["correction"]
    assert correction["triggered"] is True
    assert correction["delivered"] is None and correction["acted"] is None
    assert result["performance"]["receipt_coverage_complete"] is False
    assert result["performance"]["metrics"]["decode"]["request_span_tok_s"] is None
    assert result["performance"]["metrics"]["decode"]["dispatch_wall_tok_s"] is None
    assert result["native"]["resource_observations"]["kfd_observed"] is None


def test_rejects_old_feedback_marker_as_delivery_proof(evidence):
    _, run, _, _, _ = evidence
    path = run / "t00/correction/wire/worker-0001.json.gz"
    with gzip.open(path, "wt") as archive:
        json.dump({"messages": [{"role": "user", "content": f"{pilot.FEEDBACK}old unrelated feedback"}]}, archive)
    result = project(evidence, detectors=False)
    assert result["correction"]["triggered"] is True
    assert result["correction"]["feedback_message_matches_receipt"] is True
    assert result["correction"]["delivered"] is None


def test_arm_guidance_delivery_is_independent_of_correction(evidence):
    _, run, _, packet, identity = evidence
    instruction = f"Check the result after editing. {PRIVATE}"
    prompt = f"Patch-first pilot fixture\n{instruction}"
    task = json.loads(packet.read_text())
    task[0]["approach"] = instruction
    save(packet, task)
    binding = json.loads(identity.read_text())
    save(identity, dict(binding, extra_instruction=instruction, arm_packet_sha256=pilot.sha(packet)))
    worker = run / "t00/worker"
    receipt = json.loads((worker / "receipt.json").read_text())
    save(worker / "receipt.json", dict(receipt, prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest()))
    save(worker / "session.json", {"messages": [{"type": "user", "text": prompt}]})
    with gzip.open(worker / "wire/worker-0001.json.gz", "wt") as archive:
        json.dump({"messages": [{"role": "user", "content": prompt}]}, archive)
    result = project(evidence, detectors=False)
    assert result["arm_guidance"]["triggered"] is True
    assert result["arm_guidance"]["delivered"] is True
    assert result["arm_guidance"]["acted"] is None
    assert result["correction"]["triggered"] is True and result["correction"]["delivered"] is None
    assert PRIVATE not in json.dumps(result)


def test_empty_historical_evidence_keeps_unknowns(tmp_path):
    result = pilot.project(tmp_path, tmp_path, None, None, None, arm="historical")
    assert result["initial"] is None and result["final"] is None and result["performance"] is None
    assert result["correction"]["configured"] is None and result["correction"]["triggered"] is None
    assert result["native"]["is_c22_source"] is None and result["native"]["resource_observations"]["in_request_samples"] is None
    assert result["paid"]["dispatcher"]["attempts"] is None
