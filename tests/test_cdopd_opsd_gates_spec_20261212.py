"""Offline validation of docs/reports/cdopd-opsd-gates-es-arm-spec-2026-12-12.yaml."""

from pathlib import Path

import yaml

SPEC = Path(__file__).resolve().parent.parent / "docs/reports/cdopd-opsd-gates-es-arm-spec-2026-12-12.yaml"


def _spec():
    return yaml.safe_load(SPEC.read_text())


def test_hold_and_zero_added_gpu_hours():
    s = _spec()
    assert s["status"] == "HOLD"
    assert s["parent"] == "COLAB-DISTILL-DWC-CDOPD-PILOT-1"
    assert s["colab"]["added_gpu_hours"] == 0
    assert s["colab"]["new_colab_jobs"] == 0


def test_gates_g1_to_g6_complete():
    gates = {g["id"]: g for g in _spec()["gates"]}
    assert list(gates) == ["G1", "G2", "G3", "G4", "G5", "G6"]
    assert "0.5 bits/token" in gates["G1"]["kill_when"]
    assert any("25%" in k for k in gates["G2"]["kill_when"])
    assert any("0.8" in k for k in gates["G2"]["kill_when"])
    assert gates["G3"]["kind"] == "diagnostic"
    assert "+3" in gates["G4"]["kill_when"]
    assert gates["G5"]["applies_to"] == ["tsuki_overlay"]
    assert "INF-89" in gates["G6"]["rule"]


def test_es_v3_arm_fixed_hp_optional_forward_only():
    es = _spec()["es_v3_arm"]
    assert es["optional"] is True and es["new_box"] is False
    assert es["population"] == 30 and es["hyperparams_fixed"]["N"] == 30
    assert es["hyperparams_fixed"]["sigma"] == 0.001
    assert es["hyperparams_fixed"]["alpha"] == 0.0005
    assert es["forward_only"] is True
    assert es["flops_per_sample"] == {"es": "2PL", "grpo": "8PL"}
    assert es["mandatory_gate"] == "G2"
    assert es["hold_with_parent"] is True
