#!/usr/bin/env python3
"""Validate the report-grounded OctaQuanta admission ledger."""

import argparse
import json
import re
from collections.abc import Mapping
from pathlib import Path

import yaml

DEFAULT_LEDGER = Path(__file__).resolve().parents[2] / "data/license_provenance/octa_admission_ledger.yaml"
STAGES = ("S0", "S1", "S2")
GGML_TYPES = {47: "E8P12", 48: "QTIP-2.5", 49: "QTIP-3.0", 50: "S4_K"}
STRATA_CODES = {9: "E8-2bit", 10: "E8-3bit", 11: "E8P12", 12: "QTIP-2.5", 13: "QTIP-3.0", 4: "S4_K"}
RESTRICTED = {"intake-4838", "intake-4864", "intake-4881"}
KINDS = {"license-notice", "lookup", "runtime-file", "unverified-scope", "restricted", "gguf", "model-pack"}
FIELDS = {
    "repository", "path", "kind", "revision", "artifact_digest", "license", "copyright_notice",
    "license_sha256", "snapshot_sha256", "evidence", "disposition", "clearance", "stages", "rationale",
}
SHA256 = r"[0-9a-f]{64}"
COMMIT = r"[0-9a-f]{40}"
DIGEST = rf"(?:sha256:{SHA256}|git-blob:{COMMIT})"


class AdmissionError(ValueError):
    """The ledger or requested artifact failed admission."""


class LedgerLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        mapping = super().construct_mapping(node, deep=deep)
        if len(mapping) != len(node.value):
            raise AdmissionError("Duplicate YAML mapping key")
        return mapping


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _matches(value, pattern):
    return isinstance(value, str) and re.fullmatch(pattern, value) is not None


def _validate(ledger):
    if not isinstance(ledger, Mapping) or ledger.get("schema") != "epyc.octa-admission.v1":
        raise AdmissionError("Invalid ledger schema")
    if ledger.get("ggml_types") != GGML_TYPES or ledger.get("strata_codes") != STRATA_CODES:
        raise AdmissionError("Missing or incorrect codec IDs")
    sources = ledger.get("sources")
    if not isinstance(sources, dict) or not sources:
        raise AdmissionError("Missing evidence sources")
    for source in sources.values():
        if not isinstance(source, dict) or not _text(source.get("path")) or not _matches(source.get("sha256"), SHA256):
            raise AdmissionError("Invalid evidence source")

    artifacts = ledger.get("artifacts")
    if not isinstance(artifacts, dict) or not RESTRICTED.issubset(artifacts):
        raise AdmissionError("Missing artifact inventory or restricted entries")
    for artifact_id, row in artifacts.items():
        if not _text(artifact_id) or not isinstance(row, dict) or set(row) != FIELDS:
            raise AdmissionError(f"{artifact_id}: incomplete provenance fields")
        for field in ("repository", "path", "kind", "license", "copyright_notice", "evidence", "rationale"):
            if not _text(row[field]):
                raise AdmissionError(f"{artifact_id}: invalid {field}")
        for field, pattern in (
            ("revision", COMMIT), ("artifact_digest", DIGEST),
            ("license_sha256", SHA256), ("snapshot_sha256", SHA256),
        ):
            if row[field] is not None and not _matches(row[field], pattern):
                raise AdmissionError(f"{artifact_id}: invalid {field}")
        if row["evidence"] not in sources or row["kind"] not in KINDS:
            raise AdmissionError(f"{artifact_id}: unknown evidence source or artifact kind")
        stages = row["stages"]
        expected_stages = ["S0"] if row["kind"] == "license-notice" else list(STAGES)
        if stages != expected_stages:
            raise AdmissionError(f"{artifact_id}: invalid stage coverage")

        license_name = row["license"].lower()
        restricted = (
            artifact_id in RESTRICTED or row["kind"] == "restricted" or "mitnc" in license_name
            or row["repository"].lower() in {
                "mhndayesh/octaquanta",
                "mhndayesh/atomodm-on-demand-construct", "mhndayesh/atomodc-on-demand-construct",
            }
        )
        if row["disposition"] == "HELD" and row["clearance"] is None:
            continue
        if row["disposition"] != "CLEARED" or restricted or row["kind"] == "unverified-scope":
            raise AdmissionError(f"{artifact_id}: invalid disposition or restricted clearance")
        if not all(row[field] for field in ("revision", "artifact_digest", "license_sha256")):
            raise AdmissionError(f"{artifact_id}: clearance lacks upstream identity or license digest")
        if license_name not in {"mit", "apache-2.0"}:
            raise AdmissionError(f"{artifact_id}: no compatible license for clearance")
        if row["kind"] == "license-notice":
            if row["clearance"] != "license-text-only" or row["artifact_digest"] != f"sha256:{row['license_sha256']}":
                raise AdmissionError(f"{artifact_id}: invalid documentary clearance")
        else:
            # The retained reports establish no executable clearance. A new review
            # and schema revision are needed to admit executable artifacts.
            raise AdmissionError(f"{artifact_id}: no executable clearance under this audit")


def load_admission_ledger(path=DEFAULT_LEDGER):
    """Load a structurally valid ledger, including explicitly held records."""
    try:
        with Path(path).open(encoding="utf-8") as stream:
            ledger = yaml.load(stream, Loader=LedgerLoader)
        _validate(ledger)
    except (OSError, UnicodeError, yaml.YAMLError) as exc:
        raise AdmissionError(f"Unable to read admission ledger: {exc}") from exc
    return ledger


def evaluate_gate_verdict(ledger):
    """Summarize records by stage and determine the downstream execution verdict."""
    _validate(ledger)
    artifacts = ledger["artifacts"].values()
    stages = {
        stage: {
            disposition: sum(
                stage in row["stages"] and row["disposition"] == disposition for row in artifacts
            )
            for disposition in ("CLEARED", "HELD")
        }
        for stage in STAGES
    }
    return {"verdict": "HOLD", "screen": "OCTA-QWEN4-GFX90A-ZEN5-INF80-SCREEN-1", "stages": stages}


def assert_artifact_cleared(artifact_id, ledger=None):
    """Raise AdmissionError unless the exact artifact ID has recorded clearance."""
    if ledger is None:
        ledger = load_admission_ledger()
    else:
        _validate(ledger)
    row = ledger["artifacts"].get(artifact_id)
    if row is None:
        raise AdmissionError(f"{artifact_id}: unknown artifact")
    if row["disposition"] != "CLEARED":
        raise AdmissionError(f"{artifact_id}: HELD. {row['rationale']}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", type=Path, default=DEFAULT_LEDGER)
    parser.add_argument("--check-artifact", help="Require clearance for one exact artifact ID")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable output")
    args = parser.parse_args(argv)
    result = {}
    try:
        ledger = load_admission_ledger(args.ledger)
        result = evaluate_gate_verdict(ledger)
        if args.check_artifact is not None:
            assert_artifact_cleared(args.check_artifact, ledger)
            result["artifact"] = {"id": args.check_artifact, "disposition": "CLEARED"}
    except AdmissionError as exc:
        result["error"] = str(exc)

    if args.json:
        print(json.dumps(result, sort_keys=True))
    else:
        if "stages" in result:
            for stage, counts in result["stages"].items():
                print(f"{stage} {counts['CLEARED']} CLEARED / {counts['HELD']} HELD")
            print(f"{result['screen']} {result['verdict']}")
        if "artifact" in result:
            print(f"{args.check_artifact} CLEARED")
        if "error" in result:
            print(result["error"])
    return int("error" in result)


if __name__ == "__main__":
    raise SystemExit(main())
