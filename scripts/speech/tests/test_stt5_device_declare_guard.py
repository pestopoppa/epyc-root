"""Model-free closure checks for the four local STT5 device audit targets."""
import datetime as dt
import importlib
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[2]
ROWFLOW = SCRIPTS / "coordination/rowflow"
ENGINE = ROWFLOW / "filler_run15.sh"


@pytest.fixture
def modules(monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPTS / "speech"))
    monkeypatch.syspath_prepend(str(ROWFLOW))
    return tuple(importlib.import_module(name) for name in
                 ("run_direct", "stt5_crisp_runtime_probe", "stt5_voxtral_parity"))


@pytest.fixture
def bad_fence(tmp_path, monkeypatch):
    cache = tmp_path / "not-a-directory"
    cache.touch()
    monkeypatch.setenv("FILLER_FENCE_DIR", str(cache))
    monkeypatch.setenv("FILLER_GPU_FENCE", "1")
    monkeypatch.setenv("HIP_VISIBLE_DEVICES", "-1")
    monkeypatch.setenv("ROCR_VISIBLE_DEVICES", "-1")
    return dict(os.environ)


def test_device_contract(modules):
    _, crisp, voxtral = modules
    cfg = {"runner": "whisper-cli", "model": "model", "audio": "audio"}
    whisper = crisp.command(cfg, "r0", "auto", Path("result.txt"))
    assert "-ng" in whisper and "-ngl" not in whisper
    legacy = crisp.command(dict(cfg, runner="legacy"), "r0", "auto", Path("result.txt"))
    assert legacy == ["legacy", "model", "audio", "1", "auto", "3", "result.txt"]
    cli = crisp.command(dict(cfg, runner="transcribe-cli", runner_kind="transcribe"),
                        "r0", "auto", Path("result.txt"))
    assert cli[cli.index("--backend") + 1] == "cpu"
    parity = voxtral.command(dict(cfg, variants={"480": cfg}), "480")
    assert parity[parity.index("--gpu-backend") + 1] == "cpu" and "--no-gpu" in parity


def test_fence_loaded_and_corrupt_cache_rejected(tmp_path, monkeypatch, modules):
    _, crisp, _ = modules
    monkeypatch.setenv("FILLER_FENCE_DIR", str(tmp_path))
    env = crisp.cpu_child_environment(dict(os.environ, HIP_VISIBLE_DEVICES="0", ROCR_VISIBLE_DEVICES="0"))
    assert env["HIP_VISIBLE_DEVICES"] == env["ROCR_VISIBLE_DEVICES"] == "-1"
    assert env["FILLER_GPU_FENCE"] == "1"
    shim, = tmp_path.glob("gpu_fence-*.so")
    assert env["LD_PRELOAD"].split()[0] == str(shim)
    shim.write_text("invalid ELF")
    marker = tmp_path / "started"
    proc = subprocess.run(["nice", "-n", "19", "taskset", "-c", "26-31", "/bin/bash",
                           str(ENGINE), "--cpu-fence-exec", "touch", str(marker)],
                          check=False, capture_output=True, text=True, timeout=15)
    assert proc.returncode == 77 and "shim was not loaded" in proc.stderr
    assert not marker.exists()


def test_keeper_fence_failure_is_terminal(tmp_path, bad_fence):
    grants = tmp_path / "grants"
    grants.mkdir()
    now = dt.datetime.now(dt.UTC)
    start = (now - dt.timedelta(seconds=5)).isoformat()
    end = (now + dt.timedelta(minutes=5)).isoformat()
    (grants / "row.grant").write_text(f"regions=q1 start={start} end={end}\n")
    marker = tmp_path / "started"
    env = dict(bad_fence, FILLER_FLAGS_DIR=str(tmp_path), FILLER_GRANTS_DIR=str(grants),
               FILLER_STATE_DIR=str(tmp_path / "state"), FILLER_DISK_FLOOR_GIB="0", FILLER_STUB_CMD=f"touch {marker}")
    proc = subprocess.run(["nice", "-n", "19", "taskset", "-c", "26-31", "/bin/bash",
                           str(ENGINE), "--id", "row", "--class", "cpu", "--cmd", "true",
                           "--complete-cmd", "false", "--workdir", str(tmp_path),
                           "--stop", str(tmp_path / "STOP")], check=False, env=env, timeout=15)
    assert proc.returncode == 77
    assert "reason=gpu-fence-unavailable" in (grants / "row.ended").read_text()
    assert not marker.exists()
    assert not (grants / "row.grant").exists()


@pytest.mark.parametrize(("needgpu", "mode", "rc"),
                         [("0", "none", 77), ("1", "none", 0), ("0", "shared", 0)])
def test_direct_fence_matches_gpu_token(tmp_path, bad_fence, modules, needgpu, mode, rc):
    direct, _, _ = modules
    (tmp_path / "grants").mkdir()
    marker = tmp_path / "started"
    spec = tmp_path / "DIRECT.json"
    spec.write_text(json.dumps({"flags": str(tmp_path), "id": "direct", "state": str(tmp_path / "state"),
                                   "cwd": str(tmp_path), "out": str(tmp_path / "out"), "regions": "q1",
                                   "cpus": "26-31", "gpu_quiet": mode, "argv": ["touch", str(marker)],
                                   "started_marker": str(marker), "env": {"FILLER_NEEDGPU": needgpu}}))
    assert direct.supervise(str(spec)) == rc
    assert marker.exists() == (rc == 0)
    assert (tmp_path / "grants/direct.ended").read_text().startswith(f"rc={rc} ")


@pytest.mark.parametrize("kind", ["legacy", "transcribe", "voxtral"])
def test_speech_refuses_unverified_fence_before_exposure(tmp_path, monkeypatch, bad_fence, modules, kind):
    _, crisp, voxtral = modules
    output = tmp_path / "out"
    config = tmp_path / "config.json"
    monkeypatch.setattr(sys, "argv", [kind, str(config)])
    monkeypatch.setenv("FILLER_SMOKE", "0")
    monkeypatch.setenv("FILLER_STOPFILE", str(tmp_path / "STOP"))
    monkeypatch.delenv("FILLER_DEADLINE", raising=False)
    if kind == "voxtral":
        monkeypatch.setattr(voxtral, "verify", lambda _: None)
        cfg = {"output": str(output), "variants": {"480": {"library_path": ""}}}
        main = voxtral.main
    else:
        model = tmp_path / "model"
        model.touch()
        st = model.stat()
        parser = tmp_path / "parser.py"
        parser.touch()
        cfg = {"output": str(output), "model": str(model), "parser": str(parser),
                   "model_stat": [st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns],
                   "runner_kind": kind, "pins": {}, "library_path": "", "expected_maps": [], "cases": [["r0", "auto"]]}
        main = crisp.main
    config.write_text(json.dumps(cfg))
    monkeypatch.setattr("signal.signal", lambda *_: None)
    with pytest.raises(subprocess.CalledProcessError) as error:
        main()
    assert error.value.returncode == 77
    assert list(output.iterdir()) == []
