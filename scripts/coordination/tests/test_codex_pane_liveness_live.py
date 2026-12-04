"""Disposable tmux smoke test for the LOOP-38 probe and nudge."""
import os
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import codex_pane_liveness as cpl


def test_live_tmux_probe_and_nudge(tmp_path, monkeypatch):
    real_tmux = shutil.which("tmux", path=os.defpath)
    if real_tmux is None:
        pytest.skip("tmux is not installed")
    socket = "loop38-" + uuid.uuid4().hex
    wrapper_dir = tmp_path / "bin"
    wrapper_dir.mkdir()
    wrapper = wrapper_dir / "tmux"
    wrapper.write_text(f'#!/bin/sh\nexec "{real_tmux}" -L {socket} "$@"\n')
    wrapper.chmod(0o755)
    monkeypatch.setenv("PATH", str(wrapper_dir) + os.pathsep + os.environ["PATH"])
    rollout = tmp_path / "sessions" / "rollout-test.jsonl"
    rollout.parent.mkdir()
    rollout.write_text('{"payload":{"thread_source":"user"}}\n'
                       '{"payload":{"type":"task_complete"}}\n')
    received = tmp_path / "received"
    app = tmp_path / "app.py"
    app.write_text(
        "import subprocess\n"
        f"rollout = open({str(rollout)!r})\n"
        "print(\'› \', end=\'\', flush=True)\n"
        "subprocess.run([\'tmux\', \'wait-for\', \'-S\', \'ready\'], check=True)\n"
        "line = input()\n"
        f"open({str(received)!r}, \'w\').write(line)\n"
        "print(\'› \', end=\'\', flush=True)\n"
        "input()\n"
    )

    def tmux(*args):
        return subprocess.run([str(wrapper), *args], capture_output=True, text=True, timeout=15, check=False)

    try:
        start = tmux("new-session", "-d", "-s", "smoke", "bash", "-c",
                     f"exec -a codex {sys.executable} -u {app}")
        assert start.returncode == 0, start.stderr
        assert tmux("wait-for", "ready").returncode == 0
        rows, err = cpl.status("smoke", samples=1, poll_s=0)
        assert not err and len(rows) == 1 and rows[0]["state"] == cpl.IDLE
        rc, message = cpl.nudge(rows[0]["target"], "continue", session="smoke",
                                send=True, gap_s=0, samples=1, poll_s=0)
        assert rc == 0, message
        assert received.read_text() == "continue"
    finally:
        tmux("kill-server")
