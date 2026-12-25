"""CPU affinity for the web release verifier."""

import sys
from pathlib import Path
from unittest.mock import Mock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import verify_web_release as verifier  # noqa: E402


def test_taskset_default_and_precedence(monkeypatch):
    monkeypatch.delenv('WEB_RELEASE_TASKSET_CPUS', raising=False)
    assert verifier._resolve_taskset_cpus() == '22-23'
    monkeypatch.setenv('WEB_RELEASE_TASKSET_CPUS', '24-25')
    assert verifier._resolve_taskset_cpus() == '24-25'
    assert verifier._resolve_taskset_cpus('22,26-28,47') == '22,26-28,47'


@pytest.mark.parametrize('spec', ['48-95', '0-21', '22-48', '25-24', '24;id', '$(id)', '', '24,,25'])
def test_invalid_taskset_specs(monkeypatch, spec):
    monkeypatch.setenv('WEB_RELEASE_TASKSET_CPUS', spec)
    with pytest.raises(ValueError):
        verifier._resolve_taskset_cpus()
    with pytest.raises(ValueError):
        verifier._resolve_taskset_cpus(spec)


def test_no_legacy_taskset_literal():
    assert '72-79' not in Path(verifier.__file__).read_text()


def test_cli_pins_both_node_checks(monkeypatch, tmp_path):
    web = tmp_path / 'web'
    snapshot = tmp_path / 'dashboard/static/amd-ai-lab'
    for directory in (web, snapshot):
        (directory / 'data').mkdir(parents=True)
        (directory / 'data/catalog.json').write_text('{}')
        (directory / 'index.html').write_text('')
        (directory / 'README.md').write_text('')
    (tmp_path / 'data').mkdir()
    (tmp_path / 'data/serving_scoreboard.json').write_text('{"hardware_envelope": {}, "rows": []}')

    monkeypatch.setattr(verifier, 'load_manifest', lambda _: {
        'forbidden_prior_tokens': ['stale'], 'protected_static_files': [], 'cards': [],
    })
    monkeypatch.setattr(verifier, 'validate_catalog', Mock())
    monkeypatch.setattr(verifier, 'build_public_catalog', lambda scoreboard, catalog: catalog)
    run = Mock()
    monkeypatch.setattr(verifier.subprocess, 'run', run)
    monkeypatch.setenv('WEB_RELEASE_TASKSET_CPUS', '22-23')
    monkeypatch.setattr(sys, 'argv', [
        'verify_web_release.py', '--web-dir', str(web), '--root-dir', str(tmp_path),
        '--eir-repo', str(tmp_path), '--taskset-cpus', '24-25',
    ])

    assert verifier.main() == 0
    assert [entry.args[0] for entry in run.call_args_list] == [
        ['nice', '-n', '19', 'taskset', '-c', '24-25',
         'node', '--check', str(directory / 'app.js')]
        for directory in (web, snapshot)
    ]
