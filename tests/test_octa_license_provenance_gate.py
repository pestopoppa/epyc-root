import hashlib
import json
import subprocess
import sys

import pytest

from scripts.validate.octa_license_provenance_gate import (
    DEFAULT_LEDGER,
    AdmissionError,
    assert_artifact_cleared,
    evaluate_gate_verdict,
    load_admission_ledger,
)

ROOT = DEFAULT_LEDGER.parents[2]
SCRIPT = ROOT / "scripts/validate/octa_license_provenance_gate.py"


@pytest.fixture
def ledger():
    return load_admission_ledger()


def test_record_provenance_and_evidence_hashes(ledger):
    for source in ledger["sources"].values():
        assert hashlib.sha256((ROOT / source["path"]).read_bytes()).hexdigest() == source["sha256"]
    for row in ledger["artifacts"].values():
        assert row["disposition"] in {"CLEARED", "HELD"}
        assert row["license"] and row["copyright_notice"] and row["rationale"]
        assert row["revision"] or row["artifact_digest"] or row["license_sha256"] or (
            ledger["sources"][row["evidence"]]["sha256"]
        )
        if row["disposition"] == "CLEARED":
            assert row["revision"] and row["artifact_digest"] and row["license_sha256"]
            assert row["kind"] == "license-notice"


def test_exact_published_inventory(ledger):
    artifacts = ledger["artifacts"].values()
    variants = {"e8p12", "fast_mix", "mix_e8p12_qtip30", "qtip25", "qtip30", "ultra", "ultra_lite"}
    gguf_variants = variants | {"e8p12_mtp25", "mix_e8p12_qtip30_mtp25", "qtip25_mtp25", "qtip30_mtp25"}
    gguf = {f"qwen4_v5_{v}/qwen4_v5_{v}-{part:05d}-of-00002.gguf"
            for v in gguf_variants for part in (1, 2)}
    model_paths = {
        row["path"] for row in artifacts if row["kind"] in {"gguf", "model-pack"}
    }
    assert model_paths == gguf | {f"qwen4_v5_{v}.strata" for v in variants} | {
        "Qwen4-35B-A3B-PLE-Q4_0.gguf", "Qwen4-35B-A3B-MTP.strata",
    }
    assert sum(row["kind"] == "gguf" for row in artifacts) == 23
    for row in artifacts:
        if row["kind"] in {"gguf", "model-pack", "runtime-file", "lookup", "unverified-scope"}:
            assert row["disposition"] == "HELD"


@pytest.mark.parametrize("artifact_id", ["intake-4838", "intake-4864", "intake-4881"])
def test_firewall_entries_are_held(ledger, artifact_id):
    row = ledger["artifacts"][artifact_id]
    assert row["disposition"] == "HELD"
    assert row["license"] == "LicenseRef-MITNC-1.0"
    assert len(row["license_sha256"]) == 64
    row.update(disposition="CLEARED", clearance="license-text-only")
    with pytest.raises(AdmissionError, match="restricted clearance"):
        evaluate_gate_verdict(ledger)


@pytest.mark.parametrize("artifact_id", ["llama-odce8-cu", "strata-ple", "llama-qtip25-pair-lut", "unknown"])
def test_assertion_refuses_held_and_unknown(artifact_id):
    with pytest.raises(AdmissionError, match="HELD|unknown"):
        assert_artifact_cleared(artifact_id)


def test_assertion_accepts_pinned_notice():
    assert_artifact_cleared("llama-license-release")


@pytest.mark.parametrize("field", ["copyright_notice", "artifact_digest", "revision", "rationale", "evidence"])
def test_missing_provenance_field_fails_closed(ledger, field):
    del ledger["artifacts"]["strata-ple"][field]
    with pytest.raises(AdmissionError, match="incomplete provenance"):
        evaluate_gate_verdict(ledger)


def test_unknown_upstream_identity_prevents_clearance(ledger):
    ledger["artifacts"]["llama-license-release"]["artifact_digest"] = None
    with pytest.raises(AdmissionError, match="lacks upstream identity"):
        evaluate_gate_verdict(ledger)


def test_duplicate_yaml_keys_fail_closed(tmp_path):
    path = tmp_path / "duplicate.yaml"
    path.write_text("schema: epyc.octa-admission.v1\nschema: epyc.octa-admission.v1\n")
    with pytest.raises(AdmissionError, match="Duplicate"):
        load_admission_ledger(path)


@pytest.mark.parametrize(("artifact_id", "exit_code"), [
    (None, 0), ("llama-license-release", 0), ("intake-4838", 1), ("unknown", 1),
])
def test_cli_summary_and_exit_codes(artifact_id, exit_code):
    command = [sys.executable, "-B", str(SCRIPT), "--ledger", str(DEFAULT_LEDGER), "--json"]
    if artifact_id:
        command.extend(["--check-artifact", artifact_id])
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    assert result.returncode == exit_code
    payload = json.loads(result.stdout)
    assert payload["verdict"] == "HOLD"
    assert payload["stages"] == {
        "S0": {"CLEARED": 1, "HELD": 50},
        "S1": {"CLEARED": 0, "HELD": 48},
        "S2": {"CLEARED": 0, "HELD": 48},
    }
    assert ("error" in payload) == bool(exit_code)
