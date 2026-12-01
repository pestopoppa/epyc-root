"""scripts/session/context_budget.py — hook mode, CLI modes and transcript parsing."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "session" / "context_budget.py"


def turn(read: int, sidechain: bool = False) -> str:
    return json.dumps({
        "type": "assistant", "isSidechain": sidechain,
        "message": {"usage": {"input_tokens": 5, "cache_creation_input_tokens": 100,
                              "cache_read_input_tokens": read, "output_tokens": 50}},
    })


def run(args: list[str], stdin: str = "", env: dict | None = None) -> subprocess.CompletedProcess:
    import os
    full = dict(os.environ)
    full.pop("EPYC_CONTEXT_BUDGET", None)
    full.update(env or {})
    return subprocess.run([sys.executable, str(SCRIPT), *args], input=stdin, env=full,
                          capture_output=True, text=True)


def transcript(tmp_path: Path, *lines: str) -> Path:
    p = tmp_path / "t.jsonl"
    p.write_text("\n".join(lines) + "\n")
    return p


def test_hook_silent_under_budget(tmp_path: Path) -> None:
    t = transcript(tmp_path, turn(40_000))
    res = run([], stdin=json.dumps({"transcript_path": str(t)}))
    assert res.returncode == 0 and res.stdout == ""


def test_hook_prints_one_line_over_budget(tmp_path: Path) -> None:
    t = transcript(tmp_path, turn(40_000), turn(400_000))
    res = run([], stdin=json.dumps({"transcript_path": str(t)}))
    assert res.returncode == 0
    assert res.stdout.count("\n") == 1 and "400k" in res.stdout and "250k" in res.stdout


def test_latest_main_turn_wins_and_sidechain_is_ignored(tmp_path: Path) -> None:
    t = transcript(tmp_path, turn(400_000), turn(30_000), turn(900_000, sidechain=True))
    res = run(["--transcript", str(t)])
    assert res.returncode == 0
    assert json.loads(res.stdout)["context_tokens"] == 30_105


def test_cli_tokens_exit_code_and_env_budget() -> None:
    assert run(["--tokens", "100000"]).returncode == 0
    assert run(["--tokens", "300000"]).returncode == 3
    res = run(["--tokens", "100000"], env={"EPYC_CONTEXT_BUDGET": "50000"})
    assert res.returncode == 3 and json.loads(res.stdout)["budget"] == 50_000


def test_hook_never_fails_on_garbage(tmp_path: Path) -> None:
    assert run([], stdin="not json").returncode == 0
    assert run([], stdin=json.dumps({"transcript_path": str(tmp_path / "missing.jsonl")})).returncode == 0
    t = transcript(tmp_path, "{broken", turn(10))
    assert run([], stdin=json.dumps({"transcript_path": str(t)})).stdout == ""
