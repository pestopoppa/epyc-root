"""Check terminal provenance for the single C22 diagnostic row."""
import hashlib
import json
from pathlib import Path


ROW = "perf20-c22-gpu-attribution-20261129"
REQUIRED_PROOF = {
    "hip": "hip_sha256", "server": "server_sha256", "target": "target_sha256",
    "draft": "draft_sha256", "template": "template_sha256",
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def identity(root, plan):
    approved_bytes = (root / "spec.approved.json").read_bytes()
    approved = json.loads(approved_bytes)
    if approved.get("id") != ROW or approved.get("ports") != [plan["booker_port"]]:
        raise ValueError("approved row identity/port does not match the plan")
    return {
        "row": ROW, "plan_sha256": hashlib.sha256((root / "plan.json").read_bytes()).hexdigest(),
        "approved_spec_sha256": hashlib.sha256(approved_bytes).hexdigest(),
        "compiled_commit": plan["source"]["compiled_commit"], "tree": plan["source"]["tree"],
    }


def proof_valid(root, plan, expected):
    proof = read_json(root / "out/native/input-proof.json")
    artifacts = proof["artifacts"]
    return (
        proof["identity"] == expected
        and all(artifacts[key]["sha256"] == plan["source"][source] for key, source in REQUIRED_PROOF.items())
        and artifacts["corpus"]["sha256"] == plan["corpus"]["sha256"]
        and all(artifacts[key]["path"] and artifacts[key]["size"] > 0
                for key in REQUIRED_PROOF.keys() | {"corpus", "profiler", "sdk", "server_impl"})
    )


def terminal(root):
    try:
        plan = read_json(root / "plan.json")
        expected = identity(root, plan)
        row = read_json(root / "out/RESULT.json")
        if row.get("identity") != expected or row.get("row") != ROW:
            return False
        if row.get("complete") is not True or row.get("diagnostic_only") is not True:
            return False
        native = root / "out/native"
        if row.get("verdict") == "INVALID_CAPTURE":
            failure = read_json(native / "failure.json")
            if (row.get("status") != "invalid" or failure.get("identity") != expected or
                    failure.get("reason") != row.get("reason") or not failure.get("reason") or
                    not failure.get("started_utc") or not failure.get("stage") or not failure.get("error_type")):
                return False
            for name, size in failure["partial_state"].items():
                path = native / name
                if not path.resolve().is_relative_to(native.resolve()) or path.stat().st_size != size:
                    return False
            return (not (native / "input-proof.json").exists()) or proof_valid(root, plan, expected)
        if row.get("verdict") != "ATTRIBUTION_COMPLETE" or row.get("status") != "complete":
            return False
        if not proof_valid(root, plan, expected):
            return False
        analysis = read_json(native / "analysis.json")
        if analysis != row.get("analysis") or analysis.get("unresolved_panels") or analysis.get("invalid_panels"):
            return False
        panels = analysis["panels"]
        required = [(panel["id"], panel["phase"]) for panel in plan["panels"]]
        if [(panel["panel"], panel["phase"]) for panel in panels] != required or len(required) != 5:
            return False
        if any(panel.get("state") != "CAPTURED" for panel in panels):
            return False
        for panel, phase in required:
            events = read_json(native / f"{panel}-events.json")
            if (events.get("panel"), events.get("phase")) != (panel, phase) or not events.get("events"):
                return False
            if not all(events["validity"].get(key) is True for key in (
                "exact_image", "tuned_route", "residency", "complete_timeline", "matched_panel",
            )):
                return False
        if not all((native / visit / file).is_file() for visit in ("plain", "trace") for file in (
            "command.json", "budget.json", "custody.json", "progress.json", "tokens.json",
        )):
            return False
        return bool(analysis["raw_trace"]) and all(
            Path(path).resolve().is_relative_to(native.resolve()) and Path(path).stat().st_size == meta["bytes"] > 0
            for path, meta in analysis["raw_trace"].items()
        )
    except (OSError, TypeError, ValueError, KeyError, AttributeError):
        return False
