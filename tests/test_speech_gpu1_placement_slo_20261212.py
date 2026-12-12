"""Offline placement-policy check for SPEECH-GPU1-PLACEMENT-SLO-CHECK-1.

Reads orch origin/main via ``git show`` (the on-disk working tree is stale);
skipped if the repo/ref is unavailable.
"""

import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
RECEIPT = ROOT / "docs/reports/speech-gpu1-placement-slo-check-2026-12-12.md"
ORCH = "/mnt/raid0/llm/epyc-orchestrator"
GPU_LANES = (
    set(range(40, 48))
    | set(range(136, 144))
    | set(range(64, 72))
    | set(range(160, 168))
)


def _show(path: str) -> str:
    try:
        return subprocess.run(
            ["git", "-C", ORCH, "show", f"origin/main:{path}"],
            check=True,
            capture_output=True,
            text=True,
            timeout=60,
        ).stdout
    except (subprocess.SubprocessError, OSError):
        pytest.skip(f"origin/main:{path} unavailable")


def _cpus(spec: str) -> set[int]:
    out: set[int] = set()
    for part in spec.split(","):
        lo, _, hi = part.partition("-")
        out.update(range(int(lo), int(hi or lo) + 1))
    return out


def _node(core: int) -> int:
    return (core % 96) // 24


@pytest.fixture(scope="module")
def topo():
    return yaml.safe_load(_show("orchestration/stack_topology.yaml"))


@pytest.fixture(scope="module")
def speech():
    data = yaml.safe_load(_show("orchestration/launch_manifest.yaml"))
    found = {}

    def walk(n):
        if isinstance(n, dict):
            if n.get("name") in ("whisper", "tts") and "cpuset" in n and "port" in n:
                found[n["name"]] = n
            for v in n.values():
                walk(v)
        elif isinstance(n, list):
            for v in n:
                walk(v)

    walk(data)
    assert set(found) == {"whisper", "tts"}
    return found


def test_frontdoor_owns_rocm0_exclusively(topo):
    slots = topo["gpu_slots"]
    assert slots["mi210_0"]["gpu_device"] == 0
    assert slots["mi210_0"]["resident"] == ["frontdoor"]
    assert slots["mi210_1"]["gpu_device"] == 1
    assert slots["mi210_1"]["policy"] == "exclusive_on_demand"
    fd = topo["roles"]["frontdoor"] if "roles" in topo else None
    if fd:
        assert fd["gpu_device"] == 0
    # GPU-mode speech tenants are pinned to ROCm1, never ROCm0.
    for t in ("voice_server", "tts_server"):
        launch = slots["mi210_1"]["tenants"][t]["launch"]
        assert "HIP_VISIBLE_DEVICES=1" in launch
        assert "HIP_VISIBLE_DEVICES=0" not in launch
    assert "voice_server" not in slots["mi210_0"].get("tenants", {})


def test_default_speech_cpu_hidden_never_rocm0(speech):
    for name, s in speech.items():
        assert s["env"]["HIP_VISIBLE_DEVICES"] == "-1", name
        assert s["port"] not in (8070, 8083)
    assert "-ng" in speech["whisper"]["argv"]
    assert speech["tts"]["env"]["GGML_BACKEND"] == "CPU"


def test_speech_cpusets_disjoint_from_gpu_lanes_and_each_other(speech):
    w, t = _cpus(speech["whisper"]["cpuset"]), _cpus(speech["tts"]["cpuset"])
    assert not (w & t)
    assert not ((w | t) & GPU_LANES)


def test_node01_discrepancy_is_recorded_not_hidden(speech):
    nodes = {_node(c) for s in speech.values() for c in _cpus(s["cpuset"])}
    text = RECEIPT.read_text()
    if nodes & {0, 1}:
        assert "thermal_node01_avoidance: not_satisfied_open_discrepancy" in text
    else:
        assert "thermal_node01_avoidance: satisfied" in text


def test_edro_gated_behind_reproduced_breach():
    text = RECEIPT.read_text()
    assert "edro_hip_throttle: CLOSED_UNNECESSARY" in text
    assert "edro_reopen_trigger: reproduced_single_gpu_colocation_slo_breach" in text
    assert "live_replay_required_to_close: false" in text
    assert "positive_p95_slo_pass_claimed: false" in text
    assert "orch@15f627f1" in text and "EIR@16e5ba57b" in text
