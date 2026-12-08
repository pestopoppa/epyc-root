import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/operator/ratify_td30e_coherence_eras_20261208.py'
spec = importlib.util.spec_from_file_location('td30e', SCRIPT)
td = importlib.util.module_from_spec(spec)
spec.loader.exec_module(td)


def test_real_validate_only_is_read_only():
    before = td.TARGET.read_bytes()
    result = subprocess.run([sys.executable, str(SCRIPT), '--validate-only'], capture_output=True, text=True, check=False)
    assert result.returncode == 0, result.stderr
    assert '+  - id: OC1-coherence-gate-v1' in result.stdout
    assert '+  - id: CLS1' in result.stdout
    assert td.TARGET.read_bytes() == before


def test_apply_rejects_non_tty(tmp_path):
    target = tmp_path / 'eras.yaml'
    target.write_bytes(td.TARGET.read_bytes())
    result = subprocess.run([sys.executable, str(SCRIPT), '--target', str(target)],
                            input=td.TOKEN + '\n', capture_output=True, text=True, check=False)
    assert result.returncode != 0
    assert 'terminal' in result.stderr
    assert target.read_bytes() == td.TARGET.read_bytes()


def test_apply_rejects_wrong_token(tmp_path, monkeypatch):
    target = tmp_path / 'eras.yaml'
    target.write_bytes(td.TARGET.read_bytes())
    monkeypatch.setattr(sys.stdin, 'isatty', lambda: True)
    monkeypatch.setattr('builtins.input', lambda _: '')
    with pytest.raises(ValueError, match='token'):
        td.main(['--target', str(target)])
    assert target.read_bytes() == td.TARGET.read_bytes()


def test_apply_round_trip_and_duplicate_refusal(tmp_path, monkeypatch):
    target = tmp_path / 'eras.yaml'
    original = td.TARGET.read_text()
    target.write_text(original)
    monkeypatch.setattr(sys.stdin, 'isatty', lambda: True)
    monkeypatch.setattr('builtins.input', lambda _: td.TOKEN)
    td.main(['--target', str(target)])
    updated = target.read_text()
    before = yaml.safe_load(original)
    after = yaml.safe_load(updated)
    assert after['eras'][:-2] == before['eras']
    assert [row['id'] for row in after['eras'][-2:]] == ['OC1-coherence-gate-v1', 'CLS1']
    assert after['eras'][-1]['from'] == td.CLS_FROM
    assert after['known_dead_instrument_items'] == before['known_dead_instrument_items']
    with pytest.raises(ValueError, match='already exists'):
        td.main(['--target', str(target)])
    assert target.read_text() == updated


@pytest.mark.parametrize('bad', [
    'eras: [',
    'eras:\n  - {id: X}\n  - {id: X}\n',
    'eras: []\neras: []\n',
])
def test_invalid_registry_rejected(bad):
    with pytest.raises((ValueError, yaml.YAMLError)):
        td.prepare(bad, '2026-12-08T00:00:00Z')


def test_changed_target_during_confirmation_refused(tmp_path, monkeypatch):
    target = tmp_path / 'eras.yaml'
    target.write_bytes(td.TARGET.read_bytes())
    monkeypatch.setattr(sys.stdin, 'isatty', lambda: True)

    def confirm(_):
        target.write_text('changed')
        return td.TOKEN

    monkeypatch.setattr('builtins.input', confirm)
    with pytest.raises(ValueError, match='changed since review'):
        td.main(['--target', str(target)])
    assert target.read_text() == 'changed'
