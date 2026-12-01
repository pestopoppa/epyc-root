"""Unit tests for scripts/checks/dhm8_glob_rm_guard_proposal.py (DHM-8)."""
from __future__ import annotations

import io
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "checks"))

import dhm8_glob_rm_guard_proposal as guard  # noqa: E402


@pytest.mark.parametrize(
    "cmd,expected_kind",
    [
        ("rm -rf receipt-ab/paired-*", "rm_rf_glob"),
        ("rm -fr build/cache-*", "rm_rf_glob"),
        ("rm -r -f logs/run-?", "rm_rf_glob"),
        ("rm -R --force artifacts/part-[0-9]", "rm_rf_glob"),
        ("rm --recursive --force -- logs/*.jsonl", "rm_rf_glob"),
        ("rm logs/*.jsonl -rf", "rm_rf_glob"),
        ("rm -f out/*.log", "rm_f_glob"),
        ("rm -f /var/cache/run-?.pid", "rm_f_glob"),
        ('rm -rf "$RUN_DIR"/*.tmp', "rm_rf_glob"),
        ("sudo rm -rf /var/scratch/old-*", "rm_rf_glob"),
        ("env FOO=1 nice -n 19 rm -rf /mnt/raid0/llm/tmp/run-*", "rm_rf_glob"),
        ("for f in a b; do rm -f $f/*.bak; done", "rm_f_glob"),
        ("rm -f /mnt/raid0/llm/tmp/file_{a,b}.txt", "rm_brace"),
        ("rm -rf /mnt/raid0/llm/tmp/run-{1..5}", "rm_brace"),
        ("ls /mnt/raid0/llm/tmp/ | xargs rm -rf", "xargs_rm_rf"),
        ("find build-* -delete", "find_glob_start_delete"),
        ("find /mnt/raid0/llm/tmp/run-* -exec rm -rf {} +", "find_glob_start_delete"),
        ('bash -c "rm -rf /mnt/raid0/llm/tmp/sub-*"', "rm_rf_glob"),
    ],
)
def test_glob_rm_blocks_true_positives(cmd: str, expected_kind: str) -> None:
    hits = guard.find_glob_rm_hits(cmd, mode="strict")
    assert hits, f"expected glob_rm hit for {cmd!r}"
    assert hits[0].kind == expected_kind
    assert guard.scan_command(cmd, mode="strict") is not None


@pytest.mark.parametrize(
    "cmd",
    [
        "rm build/a.o",
        "rm -f /mnt/raid0/llm/tmp/exact_file.txt",
        "rm -rf /mnt/raid0/llm/tmp/exact_dir",
        "rm -rf -- /mnt/raid0/llm/tmp/exact_dir",
        "rm -rf 'receipt-ab/paired-*'",
        'rm -rf "receipt-ab/paired-*"',
        'echo "rm -rf * is forbidden"',
        "# rm -rf *.tmp",
        "cat > /workspace/notes.md <<'EOF'\nrm -rf /workspace/*\nEOF",
        "git rm -rf tests/old_*.py",
        "git rm --cached -q -- *.pyc",
        "docker rm -f worker-*",
        "rm -f /mnt/raid0/llm/tmp/exact.pid 2>/dev/null",
        "rm -f /mnt/raid0/llm/tmp/exact.pid > /mnt/raid0/llm/tmp/out[1].log",
        "find . -name '__pycache__' -exec rm -rf {} +",
        "find /workspace -name '*.pyc' -delete",
        'rm -rf "$TMPDIR"',
        "rm *.log",
        "ls -la *.py",
    ],
)
def test_glob_rm_allows_safe_commands(cmd: str) -> None:
    assert guard.find_glob_rm_hits(cmd, mode="strict") == []
    assert guard.scan_command(cmd, mode="strict") is None


def test_mode_recursive_or_protected() -> None:
    tmp_f = "rm -f /tmp/bench_*.log"
    tmp_rf = "rm -rf /tmp/bench_*"
    llm_tmp_f = "rm -f /mnt/raid0/llm/tmp/bench_*.log"

    assert guard.scan_command(tmp_f, mode="strict") is not None
    assert guard.scan_command(tmp_f, mode="recursive_or_protected") is None
    assert guard.scan_command(tmp_rf, mode="recursive_or_protected") is not None
    assert guard.scan_command(llm_tmp_f, mode="recursive_or_protected") is not None


def test_cli_main_exit_codes(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.delenv("EPYC_ALLOW_GLOB_RM_BYPASS", raising=False)
    monkeypatch.delenv("EPYC_GLOB_RM_MODE", raising=False)

    bad_payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": "rm -rf receipt-ab/paired-*"}})
    monkeypatch.setattr(sys, "stdin", io.StringIO(bad_payload))
    assert guard.main() == 2
    assert "BLOCKED: glob/pattern `rm`" in capsys.readouterr().err

    ok_payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": "rm -rf receipt-ab/paired-20261004"}})
    monkeypatch.setattr(sys, "stdin", io.StringIO(ok_payload))
    assert guard.main() == 0

    non_bash = json.dumps({"tool_name": "Read", "tool_input": {"file_path": "/workspace/README.md"}})
    monkeypatch.setattr(sys, "stdin", io.StringIO(non_bash))
    assert guard.main() == 0
