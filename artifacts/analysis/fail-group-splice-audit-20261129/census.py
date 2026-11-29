#!/usr/bin/env python3
"""Census the pinned canary projections. Emit identifiers, digests and aggregate facts only."""
import argparse
import hashlib
import json
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

OLDER = "44eb2d9b59c8568565f0fb7ec5ce51831a96ce40"
CURRENT = "5fb88cf13d4115680370215ba539ea0dd346695f"
BUNDLE = "orchestration/local_canary_evidence.json"
PILOT = Path("artifacts/analysis/ap-local-driving-pilot")
A3B = Path("artifacts/analysis/taskflow-harness-revalidation-20261126/final-20261127")
MECHANICAL_PHASE = "a3b:gpu-PFXC-A3-on-coding-post-review-mechanical-3"
NOT_STARTED = "a3b:gpu-TU-GR-1-on-coding-v2-objective-1"
ROOT = Path(__file__).resolve().parents[3]
FIELDS_MISSING = (
    "exact_restorable_environment_and_checkpoint",
    "exact_toolchain_and_permission_policy",
    "declared_independent_rollout_group_and_sampling_protocol",
    "frozen_terminal_reward_contract",
)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def identity(obj):
    return digest(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode())


def git_json(repo, pin):
    raw = subprocess.check_output(["git", "-C", str(repo), "show", f"{pin}:{BUNDLE}"])
    return json.loads(raw), {"commit": pin, "path": BUNDLE, "sha256": digest(raw)}


def observed_key(row, phase, bundle):
    key = {name: row.get(name) for name in (
        "task", "brief", "model_id", "device", "build", "serving_context", "tool_profile",
    )}
    key["serving_context_sha256"] = identity(bundle["serving_contexts"][row["serving_context"]])
    key["tool_catalog_sha256"] = identity(bundle["tool_profiles"][row["tool_profile"]])
    key.update(phase_policy(phase))
    key["acceptance_scope"] = row.get("acceptance_scope")
    key["validator_sha256"] = (row.get("trusted_task_checks") or {}).get("validator_sha256")
    return key


def phase_policy(phase):
    key = {}
    for name in (
        "profile", "model_manifest_sha256", "task_spec_sha256", "prompt_sha256", "sampling",
        "thinking", "thinking_effort", "fresh_session", "warning_enabled", "wall_budget_s",
        "primary_token_cap", "chain_token_budget",
    ):
        key[name] = phase.get(name)
    key["guidance_sha256"] = identity(phase["guidance"]) if "guidance" in phase else None
    return key


def phase_status(phase):
    return {
        "censored": phase["censored"],
        "worker_status": phase["worker_status"],
        "checks": phase["checks"],
        "qualified_check": phase.get("qualified_check"),
    }


def row_status(row, final):
    known_infra = row["branch"] == "historical-false-pin"
    if known_infra:
        outcome = "checker_feedback_contaminated"
    elif final["censored"]:
        outcome = "censored"
    elif row["owner"] == "accepted":
        outcome = "owner_accepted"
    elif row["owner"] == "rejected":
        outcome = "owner_rejected"
    elif final["worker_status"] == "no_candidate":
        outcome = "no_candidate_cause_unresolved"
    else:
        outcome = "owner_unresolved"
    return {
        **final, "owner": row["owner"], "observation_disposition": outcome,
        "known_infra": "false_source_pin_checker_feedback" if known_infra else None,
    }


def project_groups(bundle):
    groups = {}
    phase_rows = defaultdict(list)
    for row_id, row in sorted(bundle["observations"].items()):
        head, *suffix = row["phases"]
        key = observed_key(row, bundle["phases"][head], bundle)
        group_id = identity(key)
        group = groups.setdefault(group_id, {
            "observed_key": key, "missing_freeze_bindings": FIELDS_MISSING,
            "exact_group_qualified": False, "recoverable": False,
            "held_out_model_continuation_verified": False, "rows": [],
        })
        final = phase_status(bundle["phases"][row["phases"][-1]])
        group["rows"].append({
            "id": row_id, "root_phase": head, "later_phases": suffix,
            "terminal": row_status(row, final),
            "owner_accepted_after_multiple_recorded_phases": bool(suffix) and row["owner"] == "accepted",
            "paid_roles": sorted(bundle["paid_calls"][ref]["role"] for ref in row["paid_calls"]),
        })
        for phase_id in row["phases"]:
            phase_rows[phase_id].append(row_id)
    for group in groups.values():
        group["distinct_observed_roots"] = len({row["root_phase"] for row in group["rows"]})
        group["membership_sha256"] = identity(group["rows"])
        group["row_dispositions"] = Counter(row["terminal"]["observation_disposition"] for row in group["rows"])
    phases = {
        phase_id: {
            **phase_status(phase), "observations": phase_rows[phase_id],
            "observed_policy": phase_policy(phase),
            "known_infra": "mechanical_harness_error" if phase_id == MECHANICAL_PHASE else None,
            "recorded_as_not_started": phase_id == NOT_STARTED,
        }
        for phase_id, phase in sorted(bundle["phases"].items())
    }
    return dict(sorted(groups.items())), phases


def adjacent_native(root, native_dir):
    hashes = {}

    def read(path):
        raw = (root / PILOT / path).read_bytes()
        hashes[path] = digest(raw)
        return json.loads(raw)

    arm = read("arms/report-patch-first.json")
    stop = read("controls/stop.json")
    recovery = read("controls/native-recovery.json")
    reconstructed = read("cases/trace-derived-correction.json")
    replay = read("cases/owner-check-replay-results.json")
    retained = {}
    for name, expected in sorted(recovery["private_receipt_hashes"].items()):
        if name not in {"events.jsonl", "receipt.json", "session.json", "wire/requests.jsonl"}:
            raise ValueError("unrecognized private receipt identifier")
        path = native_dir / "case2-recovery" / "resumed" / "correction" / name
        retained[name] = "missing"
        if path.is_file():
            if path.stat().st_size > 262_144:
                raise ValueError("private receipt exceeds the census I/O bound")
            retained[name] = "match" if digest(path.read_bytes()) == expected else "mismatch"

    return {
        "task": reconstructed["case"], "included_in_canonical_80": False,
        "initial": {
            "worker_local_verdict": arm["quality"]["dispatcher_verdict"],
            "owner_grade": arm["quality"]["owner_grade"],
            "checker_codes": arm["quality"]["check_codes"],
        },
        "unrun_stock_arm": stop["remaining_arm_status"] == "unrun",
        "bounded_repair_point": "after_independent_counts_table_failure",
        "same_session_correction": {
            "resumed": recovery["continued_same_session"],
            "prefix_preserved": recovery["session_prefix_preserved"],
            "same_loaded_libraries": recovery["same_loaded_libraries"],
            "declared_turn_cap": recovery["correction_budget"]["turns"],
            "accepted_requests_with_feedback": recovery["corrective_guidance"]["accepted_wire_requests_with_feedback"],
            "private_receipt_bindings": retained,
            "native_status": recovery["native_terminal_status"],
            "native_candidate_returned": recovery["returned_candidate"],
            "budget_censored": bool(recovery["budget_stop"]),
            "trace_replayed_transitions": len(reconstructed["fully_replayed_snapshots"]),
            "trace_replayed_edits": len(reconstructed["exact_scoped_edits"]),
            "controller_extra_edits": reconstructed["controller_edits_beyond_recorded_tools"],
            "independent_verdict": reconstructed["independent_grade_verdict"],
            "independent_replay_verdict": replay["trace-derived"]["terminal_verdict"],
            "verified_model_continuation": False,
        },
        "owner_fallback": {
            "independent_replay_verdict": replay["reference"]["terminal_verdict"],
            "model_continuation": False,
        },
        "source_sha256": hashes,
        "stock_stop_receipt_present": bool(stop),
    }


def historical_exceptions(root, phases):
    feedback = A3B / "audits/feedback-final-audit/REPORT.md"
    performance = A3B / "performance/REPORT.md"
    feedback_bytes = (root / feedback).read_bytes()
    performance_bytes = (root / performance).read_bytes()
    if b"false pin placement diagnosis" not in feedback_bytes:
        raise ValueError("checker-feedback source did not identify the false pin diagnosis")
    for phase_id, status in ((MECHANICAL_PHASE, "mechanical_harness_error"), (NOT_STARTED, "not_started")):
        name = phase_id.split(":", 1)[1]
        finding = f" / {name} | {status} |".encode()
        if finding not in performance_bytes:
            raise ValueError(f"historical status unbound: {phase_id}")
    if MECHANICAL_PHASE not in phases or NOT_STARTED not in phases:
        raise ValueError("unexpected mechanical and unstarted phase membership")
    return {
        "projected_unstarted_plan": {"id": NOT_STARTED, "status": "not_started", "counted_as_rollout": False},
        "source_sha256": {str(feedback): digest(feedback_bytes), str(performance): digest(performance_bytes)},
    }


def build_census(repo, native_dir, root=ROOT):
    old, old_ref = git_json(repo, OLDER)
    bundle, source = git_json(repo, CURRENT)
    assert (len(old["observations"]), len(old["phases"])) == (78, 109)
    assert (len(bundle["observations"]), len(bundle["phases"])) == (80, 111)
    for field in ("observations", "phases"):
        assert all(bundle[field][key] == value for key, value in old[field].items())
    groups, phases = project_groups(bundle)
    rows = [row for group in groups.values() for row in group["rows"]]
    return {
        "schema": "epyc.fail_group_splice_audit.v1",
        "sources": {"archived": old_ref, "current": source},
        "freeze": {
            "audited_tasks": sorted(bundle["tasks"]),
            "excluded_from_training": sorted([*bundle["tasks"], "AP-FRESH-BATCH-MARKDOWN-CELLS"]),
            "prospective_held_out_task_set": None,
            "membership_sha256": identity(groups),
            "trajectory_artifact_git_blob": "de8908e18c827a95958dc9cab7103a7c9b9bf481",
        },
        "counts": {
            "archived_observations": len(old["observations"]), "archived_phases": len(old["phases"]),
            "observations": len(rows), "phases": len(phases), "observed_buckets": len(groups),
            "distinct_observed_roots": len({row["root_phase"] for row in rows}),
            "buckets_with_multiple_roots": sum(group["distinct_observed_roots"] > 1 for group in groups.values()),
            "accepted_rows_with_multiple_phases": sum(row["owner_accepted_after_multiple_recorded_phases"] for row in rows),
            "rows_by_disposition": Counter(row["terminal"]["observation_disposition"] for row in rows),
            "phase_worker_statuses": Counter(row["worker_status"] for row in phases.values()),
            "censored_phases": sum(row["censored"] for row in phases.values()),
            "exact_same_policy_groups": sum(group["exact_group_qualified"] for group in groups.values()),
            "verified_all_fail_groups": 0,
            "recoverable_all_fail_groups": 0, "verified_held_out_model_continuations": 0,
        },
        "training_proposal": "not_supported",
        "observed_buckets": groups,
        "phase_inventory": phases,
        "historical_exceptions": historical_exceptions(root, phases),
        "adjacent_native_markdown": adjacent_native(root, native_dir),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--orchestrator", type=Path, required=True)
    parser.add_argument("--native-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    data = build_census(args.orchestrator, args.native_dir)
    args.output.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(data["counts"], sort_keys=True))


if __name__ == "__main__":
    main()
