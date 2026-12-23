"""Regression tests for JSON seed numeric allowlist in pii_precommit.sh."""

import re
import subprocess
from pathlib import Path

import pytest

HOOK = Path(__file__).resolve().parents[1] / "pii_precommit.sh"

_SEED_18 = "834850350" + "388190061"
_SEED_16 = "12345678" + "90123456"
_CARD_16 = "4111" + "1111" * 3


@pytest.mark.parametrize(
    ("line", "must_block"),
    [
        (f'"seed": {_SEED_18},', False),
        (f'"audit_seed": {_SEED_16}', False),
        (f'"account_seed": {_CARD_16}', True),
        (f'"card_number": {_CARD_16}', True),
        (f'"account": {_SEED_18}', True),
    ],
)
def test_seed_numeric_allowlist_preserves_identifier_guard(tmp_path, line, must_block):
    def run(*args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            args, check=False, cwd=tmp_path, text=True, capture_output=True, timeout=30
        )

    assert run("git", "init", "-q").returncode == 0
    sample = tmp_path / "sample.json"
    sample.write_text(f"{{\n  {line}\n}}\n", encoding="utf-8")
    assert run("git", "add", "sample.json").returncode == 0
    result = run("bash", str(HOOK))
    assert result.returncode in (0, 1), result.stderr
    blocked = bool(re.search(r"^BLOCKED: .*: \[(secret|account_number)\]", result.stderr, re.MULTILINE))
    assert blocked == must_block, result.stderr
